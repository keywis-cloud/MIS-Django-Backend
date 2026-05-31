from rest_framework import serializers
from apps.organisations.models import (
    Organisation,
    OrganisationUser,
    OrganisationInvite,
    OrganisationJoinRequest,
)
from apps.users.serializers import UserSerializer


class OrganisationSerializer(serializers.ModelSerializer):
    is_admin = serializers.SerializerMethodField()

    class Meta:
        model = Organisation
        fields = [
            "id", "name", "slug", "description", "phone", "website",
            "address", "is_active", "logo_url", "is_admin",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "slug", "is_admin", "created_at", "updated_at"]

    def get_is_admin(self, obj) -> bool:
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return OrganisationUser.objects.filter(
            organisation=obj,
            user=request.user,
            is_admin=True,
            deleted_at__isnull=True,
        ).exists()


class OrganisationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organisation
        fields = ["name", "slug", "description", "phone", "website", "address", "logo_url"]

    def validate_slug(self, value):
        if Organisation.objects.filter(slug=value).exists():
            raise serializers.ValidationError("An organisation with this slug already exists.")
        return value


class OrganisationUserSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = OrganisationUser
        fields = ["id", "user", "is_admin", "created_at"]
        read_only_fields = ["id", "created_at"]


class OrganisationInviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganisationInvite
        fields = [
            "id", "email", "status", "token", "lab", "role",
            "expires_at", "accepted_at", "created_at",
        ]
        read_only_fields = ["id", "token", "status", "expires_at", "accepted_at", "created_at"]


class OrganisationInviteCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganisationInvite
        fields = ["email", "lab", "role"]


class OrganisationJoinRequestSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = OrganisationJoinRequest
        fields = ["id", "user", "lab", "status", "message", "created_at"]
        read_only_fields = ["id", "status", "created_at"]
