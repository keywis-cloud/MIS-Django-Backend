"""
Labs views.
Endpoints follow: /api/v1/labs/
"""
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import IsAuthenticatedWithJWT, IsOrgAdmin
from apps.inventory.services import ensure_default_units_for_lab
from apps.iam.models import Permission, RolePermission
from apps.labs.models import Lab, LabUser, LabUserRFID
from apps.labs.serializers import (
    LabSerializer,
    LabCreateSerializer,
    LabBookingPolicySerializer,
    LabUserSerializer,
    LabUserAddSerializer,
    LabUserRFIDSerializer,
    LabUserRFIDCreateSerializer,
)
from apps.labs.services import user_can_manage_lab
from apps.organisations.models import OrganisationJoinRequest
from apps.organisations.serializers import OrganisationJoinRequestSerializer
from apps.iam.role_labels import to_display_role_name


@extend_schema(tags=["Labs"])
class LabListCreateView(generics.ListCreateAPIView):
    """List all labs in an org or create a new one."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticatedWithJWT(), IsOrgAdmin()]
        return [IsAuthenticatedWithJWT()]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return LabCreateSerializer
        return LabSerializer

    def get_queryset(self):
        # Org admins should see all labs in the organisation.
        # Regular users (like students and lab managers) should only see labs they are members of.
        from apps.organisations.models import OrganisationUser
        org_id = self.kwargs["org_id"]
        
        is_admin = OrganisationUser.objects.filter(
            organisation_id=org_id,
            user=self.request.user,
            is_admin=True,
            deleted_at__isnull=True
        ).exists()
        
        if is_admin:
            return Lab.objects.filter(organisation_id=org_id)
        
        return Lab.objects.filter(
            organisation_id=org_id,
            lab_users__user=self.request.user,
            lab_users__deleted_at__isnull=True
        ).distinct()

    def perform_create(self, serializer):
        from apps.organisations.models import Organisation
        org = get_object_or_404(Organisation, pk=self.kwargs["org_id"])
        lab = serializer.save(organisation=org, created_by=self.request.user)
        ensure_default_units_for_lab(lab, created_by=self.request.user)


@extend_schema(tags=["Labs"])
class LabDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or soft-delete a lab."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH", "DELETE"):
            return [IsAuthenticatedWithJWT(), IsOrgAdmin()]
        return [IsAuthenticatedWithJWT()]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return LabCreateSerializer
        return LabSerializer

    def get_queryset(self):
        return Lab.objects.filter(organisation_id=self.kwargs["org_id"])

    def get_object(self):
        lab = get_object_or_404(self.get_queryset(), pk=self.kwargs["lab_id"])
        
        # Enforce that either they are an Org Admin or they have an active membership in this lab
        from apps.organisations.models import OrganisationUser
        is_admin = OrganisationUser.objects.filter(
            organisation_id=self.kwargs["org_id"],
            user=self.request.user,
            is_admin=True,
            deleted_at__isnull=True
        ).exists()
        
        if not is_admin:
            has_membership = lab.lab_users.filter(
                user=self.request.user,
                deleted_at__isnull=True
            ).exists()
            if not has_membership:
                self.permission_denied(self.request, message="You do not have access to this lab.")
                
        return lab

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["Labs"])
class LabMyPermissionsView(APIView):
    """Return permission codenames for the current user's role in this lab."""

    permission_classes = [IsAuthenticatedWithJWT]

    def get(self, request, org_id, lab_id):
        lab = get_object_or_404(
            Lab.objects.filter(organisation_id=org_id, deleted_at__isnull=True),
            pk=lab_id,
        )
        from apps.organisations.models import OrganisationUser

        is_org_admin = OrganisationUser.objects.filter(
            organisation_id=org_id,
            user=request.user,
            is_admin=True,
            deleted_at__isnull=True,
        ).exists()

        lab_user = (
            LabUser.objects.select_related("role")
            .filter(
                lab=lab,
                user=request.user,
                deleted_at__isnull=True,
            )
            .first()
        )
        if not lab_user and not is_org_admin:
            return Response(
                {"error": True, "message": "You are not a member of this lab."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if is_org_admin and not lab_user:
            codenames = list(Permission.objects.values_list("codename", flat=True))
            role_name = "Organisation Admin"
        elif lab_user and lab_user.role_id:
            codenames = list(
                RolePermission.objects.filter(role_id=lab_user.role_id).values_list(
                    "permission__codename", flat=True
                )
            )
            role_name = lab_user.role.name
            if role_name:
                from apps.iam.role_defaults import (
                    codenames_for_role_name,
                    normalize_role_name,
                )

                role_name = normalize_role_name(role_name)
                if not codenames:
                    codenames = codenames_for_role_name(role_name)
                elif role_name == "Student":
                    codenames = codenames_for_role_name(role_name)
        else:
            codenames = []
            role_name = ""

        return Response(
            {
                "error": False,
                "data": {
                    "permissions": sorted(set(codenames)),
                    "role_name": to_display_role_name(role_name) if role_name else "",
                    "is_org_admin": is_org_admin,
                },
            }
        )


@extend_schema(tags=["Labs"])
class LabBookingPolicyView(APIView):
    """
    GET/PATCH lab booking policy (hours, slot length, on/off toggle).
    Lab managers and organisation admins may update anytime.
    """

    permission_classes = [IsAuthenticatedWithJWT]

    def _get_lab(self, request, org_id, lab_id):
        lab = get_object_or_404(
            Lab.objects.filter(organisation_id=org_id, deleted_at__isnull=True),
            pk=lab_id,
        )
        from apps.organisations.models import OrganisationUser

        is_admin = OrganisationUser.objects.filter(
            organisation_id=org_id,
            user=request.user,
            is_admin=True,
            deleted_at__isnull=True,
        ).exists()
        if not is_admin:
            has_membership = lab.lab_users.filter(
                user=request.user,
                deleted_at__isnull=True,
            ).exists()
            if not has_membership:
                self.permission_denied(
                    request, message="You do not have access to this lab."
                )
        return lab

    def get(self, request, org_id, lab_id):
        lab = self._get_lab(request, org_id, lab_id)
        return Response(LabBookingPolicySerializer(lab).data)

    def patch(self, request, org_id, lab_id):
        lab = self._get_lab(request, org_id, lab_id)
        if not user_can_manage_lab(request.user, lab):
            return Response(
                {
                    "error": True,
                    "message": "Only lab managers or organisation admins can change booking policy.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = LabBookingPolicySerializer(lab, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(updated_by=request.user)
        return Response(serializer.data)


@extend_schema(tags=["Labs"])
class AvailableLabListView(generics.ListAPIView):
    """Previous MIS lab discovery flow: list active labs the user can request to join."""

    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = LabSerializer

    def get_queryset(self):
        return Lab.objects.filter(is_active=True, deleted_at__isnull=True).exclude(
            lab_users__user=self.request.user,
            lab_users__deleted_at__isnull=True,
        ).distinct()


@extend_schema(tags=["Labs"])
class LabJoinRequestCreateView(APIView):
    """Submit a join request directly from a discovered lab."""

    permission_classes = [IsAuthenticatedWithJWT]

    def post(self, request, lab_id):
        lab = get_object_or_404(Lab, pk=lab_id, is_active=True, deleted_at__isnull=True)
        join_request, _ = OrganisationJoinRequest.objects.get_or_create(
            organisation=lab.organisation,
            lab=lab,
            user=request.user,
            defaults={
                "message": request.data.get("message", ""),
                "created_by": request.user,
            },
        )
        return Response(OrganisationJoinRequestSerializer(join_request).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["Labs"])
class LabUserListView(generics.ListAPIView):
    """List members of a lab."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = LabUserSerializer

    def get_queryset(self):
        return LabUser.objects.filter(
            lab_id=self.kwargs["lab_id"],
        ).select_related("user", "role")


@extend_schema(tags=["Labs"])
class LabUserAddView(APIView):
    """Add a user to a lab with a role."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def post(self, request, org_id, lab_id):
        lab = get_object_or_404(Lab, pk=lab_id, organisation_id=org_id)
        serializer = LabUserAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        from apps.users.models import User
        from apps.iam.models import Role

        user = get_object_or_404(User, pk=serializer.validated_data["user_id"])
        role = get_object_or_404(Role, pk=serializer.validated_data["role_id"], is_system=True)

        can_manage_inventory = serializer.validated_data.get("can_manage_inventory", False)
        lab_user, created = LabUser.objects.get_or_create(
            lab=lab,
            user=user,
            defaults={
                "role": role,
                "can_manage_inventory": can_manage_inventory,
                "created_by": request.user,
            },
        )
        if not created:
            lab_user.role = role
            lab_user.can_manage_inventory = can_manage_inventory
            lab_user.save(update_fields=["role", "can_manage_inventory"])

        return Response(
            LabUserSerializer(lab_user).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


@extend_schema(tags=["Labs"])
class LabUserRemoveView(APIView):
    """Remove a user from a lab (soft delete)."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def delete(self, request, org_id, lab_id, lab_user_id):
        lab_user = get_object_or_404(LabUser, pk=lab_user_id, lab_id=lab_id)
        lab_user.soft_delete(deleted_by=request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(tags=["Labs - RFID"])
class LabUserRFIDListCreateView(generics.ListCreateAPIView):
    """List RFID cards for a lab user, or assign a new card."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return LabUserRFIDCreateSerializer
        return LabUserRFIDSerializer

    def get_queryset(self):
        return LabUserRFID.objects.filter(lab_user_id=self.kwargs["lab_user_id"])

    def perform_create(self, serializer):
        lab_user = get_object_or_404(LabUser, pk=self.kwargs["lab_user_id"])
        serializer.save(lab_user=lab_user, created_by=self.request.user)


@extend_schema(tags=["Labs - RFID"])
class LabUserRFIDDeleteView(generics.DestroyAPIView):
    """Deactivate (soft-delete) an RFID card assignment."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_queryset(self):
        return LabUserRFID.objects.filter(lab_user_id=self.kwargs["lab_user_id"])

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)
