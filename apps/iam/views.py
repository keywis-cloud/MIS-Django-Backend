from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import IsAuthenticatedWithJWT, IsOrgAdmin
from apps.iam.models import Role, Permission, RolePermission
from apps.iam.serializers import RoleSerializer, PermissionSerializer
from apps.iam.services import seed_system_roles


@extend_schema(tags=["IAM"])
class PermissionListView(generics.ListAPIView):
    """List all available system permissions."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = PermissionSerializer
    queryset = Permission.objects.all()
    pagination_class = None  # Return all permissions in one shot


@extend_schema(tags=["IAM"])
class RoleListView(generics.ListAPIView):
    """List the global system roles (Organisation Admin, Lab Manager, Researcher)."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = RoleSerializer
    pagination_class = None

    def get_queryset(self):
        seed_system_roles(created_by=self.request.user)
        return Role.objects.filter(is_system=True)


@extend_schema(tags=["IAM"])
class RoleDetailView(generics.RetrieveAPIView):
    """Retrieve a global system role."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = RoleSerializer

    def get_queryset(self):
        return Role.objects.filter(is_system=True)

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])


@extend_schema(tags=["IAM"])
class RolePermissionManageView(APIView):
    """Add or remove permissions from a role."""
    permission_classes = [IsAuthenticatedWithJWT, IsOrgAdmin]

    def post(self, request, org_id, pk):
        """Add permission to role."""
        role = get_object_or_404(Role, pk=pk, is_system=True)
        if role.is_system:
            raise PermissionDenied("System role permissions are managed by the platform.")
        perm_id = request.data.get("permission_id")
        perm = get_object_or_404(Permission, pk=perm_id)
        RolePermission.objects.get_or_create(
            role=role, permission=perm,
            defaults={"created_by": request.user},
        )
        return Response({"error": False, "message": "Permission added."})

    def delete(self, request, org_id, pk):
        """Remove permission from role."""
        role = get_object_or_404(Role, pk=pk, is_system=True)
        if role.is_system:
            raise PermissionDenied("System role permissions are managed by the platform.")
        perm_id = request.data.get("permission_id")
        RolePermission.objects.filter(role=role, permission_id=perm_id).delete()
        return Response({"error": False, "message": "Permission removed."})
