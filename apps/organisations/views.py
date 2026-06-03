"""
Organisation views.
Endpoints follow: /api/v1/organisations/
"""
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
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
    OrganisationUpdateSerializer,
    OrganisationUserSerializer,
    OrganisationInviteSerializer,
    OrganisationInviteCreateSerializer,
    OrganisationInviteUpdateSerializer,
    OrganisationJoinRequestSerializer,
)
from apps.users.models import User
from apps.labs.models import Lab, LabUser, LabUserRFID
from apps.labs.services import upsert_lab_membership_from_invite
from apps.iam.models import Role
from apps.organisations.notifications import (
    notify_join_request_created,
    notify_join_request_decision,
    notify_org_invitation_created,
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
        can_create_org = OrganisationUser.objects.filter(
            user=self.request.user,
            is_admin=True,
            deleted_at__isnull=True,
        ).exists()
        if not can_create_org:
            raise PermissionDenied("Only organisation admins can create organisations.")
        if Organisation.objects.filter(created_by=self.request.user).exists():
            raise ValidationError({"message": "This email has already created an organisation."})
        org = serializer.save(created_by=self.request.user)
        # Creator automatically becomes admin member
        OrganisationUser.objects.create(
            organisation=org,
            user=self.request.user,
            is_admin=True,
            created_by=self.request.user,
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        output = OrganisationSerializer(
            serializer.instance,
            context=self.get_serializer_context(),
        )
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


@extend_schema(tags=["Organisations"])
class OrganisationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or soft-delete an organisation."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_permissions(self):
        if self.request.method == "DELETE":
            return [IsAuthenticatedWithJWT(), IsOrgAdmin()]
        return [IsAuthenticatedWithJWT()]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return OrganisationUpdateSerializer
        return OrganisationSerializer

    def get_queryset(self):
        return Organisation.objects.filter(
            members__user=self.request.user,
            members__deleted_at__isnull=True,
        )

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["org_id"])

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        output = OrganisationSerializer(
            serializer.instance,
            context=self.get_serializer_context(),
        )
        return Response(output.data)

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
            deleted_at__isnull=True,
        ).select_related("user")


@extend_schema(tags=["Organisations"])
class OrganisationMemberDetailView(generics.DestroyAPIView):
    """Remove a member from the organisation (org admin only)."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]
    serializer_class = OrganisationUserSerializer

    def get_queryset(self):
        return OrganisationUser.objects.filter(
            organisation_id=self.kwargs["org_id"],
            deleted_at__isnull=True,
        )

    def perform_destroy(self, instance):
        if instance.user_id == self.request.user.id:
            raise ValidationError("You cannot remove your own membership.")
        instance.soft_delete(deleted_by=self.request.user)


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

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["org_id"] = self.kwargs["org_id"]
        return context

    def perform_create(self, serializer):
        org = get_object_or_404(Organisation, pk=self.kwargs["org_id"])
        from datetime import timedelta

        invite = serializer.save(
            organisation=org,
            invited_by=self.request.user,
            created_by=self.request.user,
            expires_at=timezone.now() + timedelta(days=7),
        )
        inviter_name = self.request.user.get_full_name() or self.request.user.email
        notify_org_invitation_created(invite, inviter_name=inviter_name)


@extend_schema(tags=["Organisations"])
class OrganisationInviteDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Update or revoke a pending organisation invite."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return OrganisationInviteUpdateSerializer
        return OrganisationInviteSerializer

    def get_queryset(self):
        return OrganisationInvite.objects.filter(organisation_id=self.kwargs["org_id"])

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["org_id"] = self.kwargs["org_id"]
        return context

    def perform_destroy(self, instance):
        if instance.status != OrganisationInviteStatus.PENDING:
            raise ValidationError("Only pending invitations can be revoked.")
        instance.status = OrganisationInviteStatus.REVOKED
        instance.save(update_fields=["status"])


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
        upsert_lab_membership_from_invite(invite, request.user, created_by=request.user)

        # Avoid uq_org_invite unique constraint violation by removing any prior invites
        # for this email in the same organisation.
        OrganisationInvite.objects.filter(
            organisation=invite.organisation,
            email__iexact=invite.email
        ).exclude(id=invite.id).delete()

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
        join_request = serializer.save(
            organisation=org,
            user=self.request.user,
            created_by=self.request.user,
        )
        notify_join_request_created(join_request)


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
        actor_name = request.user.get_full_name() or request.user.email
        notify_join_request_decision(
            join_req,
            approved=action == "approve",
            actor_name=actor_name,
        )
        return Response({"error": False, "message": f"Request {action}d."})


@extend_schema(tags=["Organisations"])
class OrganisationBulkUserImportView(APIView):
    """
    Bulk import users for school onboarding.
    Payload:
    {
      "users": [
        {"email":"student@x.com","first_name":"A","last_name":"B","password":"Pass@1234","lab_id":1,"role_id":2,"rfid_uid":"A1B2"}
      ]
    }
    """

    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def post(self, request, org_id):
        users_payload = request.data.get("users", [])
        if not isinstance(users_payload, list) or not users_payload:
            return Response(
                {"error": True, "message": "users must be a non-empty list."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created = 0
        updated = 0
        for row in users_payload:
            email = (row.get("email") or "").strip().lower()
            if not email:
                continue
            user, user_created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": row.get("first_name", ""),
                    "last_name": row.get("last_name", ""),
                    "phone_number": row.get("phone_number", ""),
                    "is_verified": True,
                    "created_by_id": request.user.id,
                },
            )
            if user_created:
                if row.get("password"):
                    user.set_password(row["password"])
                else:
                    user.set_unusable_password()
                user.save(update_fields=["password"])
                created += 1
            else:
                user.first_name = row.get("first_name", user.first_name)
                user.last_name = row.get("last_name", user.last_name)
                user.phone_number = row.get("phone_number", user.phone_number)
                user.updated_by_id = request.user.id
                user.save(update_fields=["first_name", "last_name", "phone_number", "updated_by_id", "updated_at"])
                updated += 1

            OrganisationUser.objects.get_or_create(
                organisation_id=org_id,
                user=user,
                defaults={"created_by": request.user},
            )

            lab_id = row.get("lab_id")
            role_id = row.get("role_id")
            if lab_id and role_id:
                lab = get_object_or_404(Lab, pk=lab_id, organisation_id=org_id)
                role = get_object_or_404(Role, pk=role_id, is_system=True)
                can_manage_inventory = bool(row.get("can_manage_inventory", False))
                lab_user, _ = LabUser.objects.get_or_create(
                    lab=lab,
                    user=user,
                    defaults={
                        "role": role,
                        "can_manage_inventory": can_manage_inventory,
                        "created_by": request.user,
                    },
                )
                update_fields = []
                if lab_user.role_id != role.id:
                    lab_user.role = role
                    update_fields.extend(["role", "updated_by", "updated_at"])
                if lab_user.can_manage_inventory != can_manage_inventory:
                    lab_user.can_manage_inventory = can_manage_inventory
                    update_fields.extend(["can_manage_inventory", "updated_by", "updated_at"])
                if update_fields:
                    lab_user.updated_by = request.user
                    lab_user.save(update_fields=list(dict.fromkeys(update_fields)))

                rfid_uid = (row.get("rfid_uid") or "").strip()
                if rfid_uid:
                    LabUserRFID.objects.get_or_create(
                        lab_user=lab_user,
                        defaults={"rfid_uid": rfid_uid.upper(), "created_by": request.user},
                    )

        return Response(
            {
                "error": False,
                "message": "Bulk import completed.",
                "data": {"created": created, "updated": updated, "processed": len(users_payload)},
            }
        )
