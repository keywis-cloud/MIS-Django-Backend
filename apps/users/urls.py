from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from apps.users.views import (
    CustomTokenObtainPairView,
    MeView,
    UserRegistrationView,
    UserDetailView,
)

app_name = "users"

urlpatterns = [
    # Auth
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="token-obtain"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),

    # User profile
    path("me/", MeView.as_view(), name="me"),
    path("register/", UserRegistrationView.as_view(), name="register"),
    path("<int:pk>/", UserDetailView.as_view(), name="user-detail"),
]
