from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from apps.core.permissions import IsAuthenticatedWithJWT
from apps.users.models import User
from apps.users.serializers import (
    UserSerializer,
    UserUpdateSerializer,
    UserRegistrationSerializer,
    CustomTokenObtainPairSerializer,
)
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes


@extend_schema(tags=["Auth"])
class CustomTokenObtainPairView(TokenObtainPairView):
    """Login endpoint — returns JWT access/refresh tokens + user profile."""
    serializer_class = CustomTokenObtainPairSerializer


@extend_schema(tags=["Users"])
class MeView(generics.RetrieveUpdateAPIView):
    """Get or update the authenticated user's own profile."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return UserUpdateSerializer
        return UserSerializer

    def get_object(self):
        user = self.request.user
        user.last_login_at = timezone.now()
        user.save(update_fields=["last_login_at"])
        return user


@extend_schema(tags=["Users"])
class UserRegistrationView(generics.CreateAPIView):
    """
    Internal endpoint to create a user record after SuperTokens signup.
    Typically called by the backend itself, not the end user directly.
    """
    permission_classes = []  # No auth — called server-side after SSO
    serializer_class = UserRegistrationSerializer


@extend_schema(tags=["Users"])
class UserDetailView(generics.RetrieveAPIView):
    """Get a specific user's profile (admin/internal use)."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = UserSerializer
    queryset = User.objects.all()
