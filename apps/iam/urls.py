from django.urls import path
from apps.iam.views import (
    PermissionListView,
    RoleListCreateView,
    RoleDetailView,
    RolePermissionManageView,
)

app_name = "iam"

urlpatterns = [
    path("permissions/", PermissionListView.as_view(), name="permission-list"),
    path("<int:org_id>/roles/", RoleListCreateView.as_view(), name="role-list-create"),
    path("<int:org_id>/roles/<int:pk>/", RoleDetailView.as_view(), name="role-detail"),
    path("<int:org_id>/roles/<int:pk>/permissions/", RolePermissionManageView.as_view(), name="role-permissions"),
]
