from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import IsAuthenticatedWithJWT
from apps.labs.models import Lab
from apps.projects.models import Project, ProjectUser, ProjectOrder, ProjectOrderLine, ProjectOrderLineReturn
from apps.projects.serializers import (
    ProjectSerializer, ProjectCreateSerializer,
    ProjectUserSerializer,
    ProjectOrderSerializer, ProjectOrderCreateSerializer,
    ProjectOrderActionSerializer, ProjectOrderLineSerializer, ProjectOrderLineReturnSerializer,
)


def get_lab(lab_id):
    return get_object_or_404(Lab, pk=lab_id)


@extend_schema(tags=["Projects"])
class ProjectListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        return ProjectCreateSerializer if self.request.method == "POST" else ProjectSerializer

    def get_queryset(self):
        return Project.objects.filter(
            lab_id=self.kwargs["lab_id"],
            project_users__user=self.request.user,
            project_users__deleted_at__isnull=True,
        ).distinct()

    def perform_create(self, serializer):
        lab = get_lab(self.kwargs["lab_id"])
        project = serializer.save(lab=lab, created_by=self.request.user)
        # Creator becomes owner
        ProjectUser.objects.create(project=project, user=self.request.user, is_owner=True, created_by=self.request.user)


@extend_schema(tags=["Projects"])
class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        return ProjectCreateSerializer if self.request.method in ("PUT", "PATCH") else ProjectSerializer

    def get_queryset(self):
        return Project.objects.filter(lab_id=self.kwargs["lab_id"])

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["project_id"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["Projects"])
class ProjectMemberListView(generics.ListAPIView):
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = ProjectUserSerializer

    def get_queryset(self):
        return ProjectUser.objects.filter(project_id=self.kwargs["project_id"], deleted_at__isnull=True).select_related("user")


@extend_schema(tags=["Projects - Orders"])
class ProjectOrderListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        return ProjectOrderCreateSerializer if self.request.method == "POST" else ProjectOrderSerializer

    def get_queryset(self):
        return ProjectOrder.objects.filter(project_id=self.kwargs["project_id"]).prefetch_related("lines")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        project = Project.objects.filter(pk=self.kwargs.get("project_id")).select_related("lab").first()
        if project:
            context["lab"] = project.lab
        return context

    def perform_create(self, serializer):
        project = get_object_or_404(Project, pk=self.kwargs["project_id"])
        serializer.save(project=project, created_by=self.request.user)


@extend_schema(tags=["Projects - Orders"])
class ProjectOrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        return ProjectOrderCreateSerializer if self.request.method in ("PUT", "PATCH") else ProjectOrderSerializer

    def get_queryset(self):
        return ProjectOrder.objects.filter(project_id=self.kwargs["project_id"])

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["order_id"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["Projects - Returns"])
class ProjectOrderLineReturnView(generics.CreateAPIView):
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = ProjectOrderLineReturnSerializer

    def perform_create(self, serializer):
        serializer.save(returned_by=self.request.user, created_by=self.request.user)


@extend_schema(tags=["Projects - Orders"])
class UserProjectOrderListView(generics.ListAPIView):
    """Previous MIS compatible user-level inventory order aggregation."""

    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = ProjectOrderSerializer

    def get_queryset(self):
        qs = ProjectOrder.objects.filter(
            project__project_users__user=self.request.user,
            project__project_users__deleted_at__isnull=True,
        ).select_related("project").prefetch_related("lines").distinct()
        lab_id = self.request.query_params.get("lab_id")
        if lab_id:
            qs = qs.filter(project__lab_id=lab_id)
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs


@extend_schema(tags=["Projects - Orders"])
class PendingProjectOrderListView(generics.ListAPIView):
    """Approval queue for project inventory orders."""

    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = ProjectOrderSerializer

    def get_queryset(self):
        qs = ProjectOrder.objects.filter(status="NEW").select_related("project").prefetch_related("lines")
        lab_id = self.request.query_params.get("lab_id")
        if lab_id:
            qs = qs.filter(project__lab_id=lab_id)
        return qs


@extend_schema(tags=["Projects - Orders"])
class ProjectOrderActionView(APIView):
    """Approve, reject, cancel, or fulfill a project order."""

    permission_classes = [IsAuthenticatedWithJWT]

    def patch(self, request, pk):
        serializer = ProjectOrderActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = get_object_or_404(ProjectOrder, pk=pk)
        action = serializer.validated_data["action"]
        status_map = {
            "approve": "APPROVED",
            "reject": "REJECTED",
            "cancel": "CANCELLED",
            "fulfill": "FULFILLED",
        }
        order.status = status_map[action]
        if serializer.validated_data.get("notes"):
            order.notes = serializer.validated_data["notes"]
        order.updated_by = request.user
        order.save(update_fields=["status", "notes", "updated_by", "updated_at"])
        return Response(ProjectOrderSerializer(order).data)
