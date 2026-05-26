from django.urls import path
from apps.projects.views import (
    ProjectListCreateView, ProjectDetailView, ProjectMemberListView,
    ProjectOrderListCreateView, ProjectOrderDetailView,
    PendingProjectOrderListView, ProjectOrderActionView,
    ProjectOrderLineReturnView, UserProjectOrderListView,
)

app_name = "projects"

urlpatterns = [
    path("labs/<int:lab_id>/", ProjectListCreateView.as_view(), name="project-list"),
    path("labs/<int:lab_id>/<int:project_id>/", ProjectDetailView.as_view(), name="project-detail"),
    path("labs/<int:lab_id>/<int:project_id>/members/", ProjectMemberListView.as_view(), name="project-members"),
    path("labs/<int:lab_id>/<int:project_id>/orders/", ProjectOrderListCreateView.as_view(), name="project-orders"),
    path("labs/<int:lab_id>/<int:project_id>/orders/<int:order_id>/", ProjectOrderDetailView.as_view(), name="project-order-detail"),
    path("orders/me/", UserProjectOrderListView.as_view(), name="user-project-orders"),
    path("orders/pending/", PendingProjectOrderListView.as_view(), name="pending-project-orders"),
    path("orders/<int:pk>/action/", ProjectOrderActionView.as_view(), name="project-order-action"),
    path("orders/lines/<int:pk>/returns/", ProjectOrderLineReturnView.as_view(), name="order-line-return"),
]
