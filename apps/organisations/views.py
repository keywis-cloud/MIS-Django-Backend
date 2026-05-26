"""
Organisation views.
Endpoints follow: /api/v1/organisations/
"""
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import IsAuthenticatedWithJWT, IsOrgAdmin
from apps.organisations.models import (
    Organisation,
    OrganisationUser,
    OrganisationInvite,
    OrganisationInviteStatus,
    OrganisationJoinRequest,
    OrganisationJoinRequestStatus,
)
from apps.organisations.serializers import (
    OrganisationSerializer,
    OrganisationCreateSerializer,
    OrganisationUserSerializer,
    OrganisationInviteSerializer,
    OrganisationInviteCreateSerializer,
    OrganisationJoinRequestSerializer,
)


@extend_schema(tags=["Organisations"])
class OrganisationListCreateView(generics.ListCreateAPIView):
    """List all organisations the user belongs to, or create a new one."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OrganisationCreateSerializer
        return OrganisationSerializer

    def get_queryset(self):
        return Organisation.objects.filter(
            members__user=self.request.user,
            members__deleted_at__isnull=True,
        )

    def perform_create(self, serializer):
        org = serializer.save(created_by=self.request.user)
        # Creator automatically becomes admin member
        OrganisationUser.objects.create(
            organisation=org,
            user=self.request.user,
            is_admin=True,
            created_by=self.request.user,
        )


@extend_schema(tags=["Organisations"])
class OrganisationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or soft-delete an organisation."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return OrganisationCreateSerializer
        return OrganisationSerializer

    def get_queryset(self):
        return Organisation.objects.filter(
            members__user=self.request.user,
            members__deleted_at__isnull=True,
        )

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["org_id"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["Organisations"])
class OrganisationMemberListView(generics.ListAPIView):
    """List members of an organisation."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = OrganisationUserSerializer

    def get_queryset(self):
        return OrganisationUser.objects.filter(
            organisation_id=self.kwargs["org_id"],
        ).select_related("user")


@extend_schema(tags=["Organisations"])
class OrganisationInviteListCreateView(generics.ListCreateAPIView):
    """List pending invites or create a new invite."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OrganisationInviteCreateSerializer
        return OrganisationInviteSerializer

    def get_queryset(self):
        return OrganisationInvite.objects.filter(
            organisation_id=self.kwargs["org_id"],
        )

    def perform_create(self, serializer):
        org = get_object_or_404(Organisation, pk=self.kwargs["org_id"])
        from datetime import timedelta
        serializer.save(
            organisation=org,
            invited_by=self.request.user,
            created_by=self.request.user,
            expires_at=timezone.now() + timedelta(days=7),
        )


@extend_schema(tags=["Organisations"])
class AcceptInviteView(APIView):
    """Accept an organisation invite via token."""
    permission_classes = [IsAuthenticatedWithJWT]

    def post(self, request, token):
        try:
            invite = OrganisationInvite.objects.get(
                token=token,
                status=OrganisationInviteStatus.PENDING,
            )
        except OrganisationInvite.DoesNotExist:
            return Response(
                {"error": True, "message": "Invalid or expired invite token."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if invite.expires_at < timezone.now():
            invite.status = OrganisationInviteStatus.EXPIRED
            invite.save(update_fields=["status"])
            return Response(
                {"error": True, "message": "Invite has expired."},
                status=status.HTTP_410_GONE,
            )

        # Add user to org
        OrganisationUser.objects.get_or_create(
            organisation=invite.organisation,
            user=request.user,
            defaults={"created_by": request.user},
        )

        invite.status = OrganisationInviteStatus.ACCEPTED
        invite.accepted_by = request.user
        invite.accepted_at = timezone.now()
        invite.save(update_fields=["status", "accepted_by", "accepted_at"])

        return Response({"error": False, "message": "Invite accepted."})


@extend_schema(tags=["Organisations"])
class JoinRequestListCreateView(generics.ListCreateAPIView):
    """List join requests or submit a new one."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        return OrganisationJoinRequestSerializer

    def get_queryset(self):
        # Admins see all; users see their own
        org_id = self.kwargs["org_id"]
        qs = OrganisationJoinRequest.objects.filter(organisation_id=org_id)
        is_admin = OrganisationUser.objects.filter(
            organisation_id=org_id,
            user=self.request.user,
            is_admin=True,
            deleted_at__isnull=True,
        ).exists()
        if not is_admin:
            qs = qs.filter(user=self.request.user)
        return qs.select_related("user")

    def perform_create(self, serializer):
        org = get_object_or_404(Organisation, pk=self.kwargs["org_id"])
        serializer.save(
            organisation=org,
            user=self.request.user,
            created_by=self.request.user,
        )


@extend_schema(tags=["Organisations"])
class JoinRequestApproveView(APIView):
    """Approve or reject a join request."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def patch(self, request, org_id, pk):
        join_req = get_object_or_404(OrganisationJoinRequest, pk=pk, organisation_id=org_id)
        action = request.data.get("action")  # 'approve' or 'reject'

        if action == "approve":
            OrganisationUser.objects.get_or_create(
                organisation_id=org_id,
                user=join_req.user,
                defaults={"created_by": request.user},
            )
            join_req.status = OrganisationJoinRequestStatus.APPROVED
        elif action == "reject":
            join_req.status = OrganisationJoinRequestStatus.REJECTED
        else:
            return Response(
                {"error": True, "message": "Action must be 'approve' or 'reject'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        join_req.updated_by = request.user
        join_req.save(update_fields=["status", "updated_by"])
        return Response({"error": False, "message": f"Request {action}d."})
