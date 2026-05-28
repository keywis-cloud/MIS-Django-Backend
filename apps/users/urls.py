from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from apps.users.views import (
    CustomTokenObtainPairView,
    MeView,
    UserRegistrationView,
    UserDetailView,
    NotificationListView,
    NotificationReadView,
    NotificationStreamView,
    UserInvitationsView,
    UserInvitationDetailView,
)

app_name = "users"

urlpatterns = [
    # Auth
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="token-obtain"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),

    # User profile
    path("me/", MeView.as_view(), name="me"),
    path("notifications/", NotificationListView.as_view(), name="notifications-list"),
    path("notifications/<int:pk>/read/", NotificationReadView.as_view(), name="notifications-read"),
    path("notifications/stream/", NotificationStreamView.as_view(), name="notifications-stream"),
    path("me/invitations/", UserInvitationsView.as_view(), name="me-invitations"),
    path("me/invitations/<int:pk>/", UserInvitationDetailView.as_view(), name="me-invitations-detail"),
    path("register/", UserRegistrationView.as_view(), name="register"),
    path("<int:pk>/", UserDetailView.as_view(), name="user-detail"),
]
