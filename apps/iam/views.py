from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import IsAuthenticatedWithJWT, IsOrgAdmin
from apps.iam.models import Role, Permission, RolePermission
from apps.iam.serializers import RoleSerializer, RoleCreateSerializer, PermissionSerializer
from apps.iam.services import ensure_default_roles


@extend_schema(tags=["IAM"])
class PermissionListView(generics.ListAPIView):
    """List all available system permissions."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = PermissionSerializer
    queryset = Permission.objects.all()
    pagination_class = None  # Return all permissions in one shot


@extend_schema(tags=["IAM"])
class RoleListCreateView(generics.ListCreateAPIView):
    """List roles in an organisation or create a new one."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return RoleCreateSerializer
        return RoleSerializer

    def get_queryset(self):
        organisation_id = self.kwargs["org_id"]
        ensure_default_roles(organisation_id, created_by=self.request.user)
        return Role.objects.filter(organisation_id=organisation_id)

    def perform_create(self, serializer):
        from apps.organisations.models import Organisation
        org = get_object_or_404(Organisation, pk=self.kwargs["org_id"])
        serializer.save(
            organisation=org,
            created_by=self.request.user,
        )


@extend_schema(tags=["IAM"])
class RoleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a role."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return RoleCreateSerializer
        return RoleSerializer

    def get_queryset(self):
        return Role.objects.filter(organisation_id=self.kwargs["org_id"])

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])

    def perform_destroy(self, instance):
        if instance.is_system:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("System roles cannot be deleted.")
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["IAM"])
class RolePermissionManageView(APIView):
    """Add or remove permissions from a role."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def post(self, request, org_id, pk):
        """Add permission to role."""
        role = get_object_or_404(Role, pk=pk, organisation_id=org_id)
        perm_id = request.data.get("permission_id")
        perm = get_object_or_404(Permission, pk=perm_id)
        RolePermission.objects.get_or_create(
            role=role, permission=perm,
            defaults={"created_by": request.user},
        )
        return Response({"error": False, "message": "Permission added."})

    def delete(self, request, org_id, pk):
        """Remove permission from role."""
        role = get_object_or_404(Role, pk=pk, organisation_id=org_id)
        perm_id = request.data.get("permission_id")
        RolePermission.objects.filter(role=role, permission_id=perm_id).delete()
        return Response({"error": False, "message": "Permission removed."})
