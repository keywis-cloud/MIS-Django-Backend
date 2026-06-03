from rest_framework import serializers
from apps.organisations.models import (
    Organisation,
    OrganisationUser,
    OrganisationInvite,
    OrganisationInviteStatus,
    OrganisationJoinRequest,
)
from apps.labs.models import Lab
from apps.iam.models import Role
from apps.iam.role_defaults import normalize_role_name
from apps.users.serializers import UserSerializer
from apps.core.image_fields import NullableImageUrlField
from apps.core.validators import coerce_json_object_field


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
    logo_url = NullableImageUrlField()

    class Meta:
        model = Organisation
        fields = ["name", "slug", "description", "phone", "website", "address", "logo_url"]

    def validate_slug(self, value):
        if Organisation.objects.filter(slug=value).exists():
            raise serializers.ValidationError(
                "That organisation link is already taken. Please choose a different one."
            )
        return value

    def validate_address(self, value):
        return coerce_json_object_field(value, field_label="Address")


class OrganisationUpdateSerializer(serializers.ModelSerializer):
    """Partial updates for an existing organisation (slug is immutable)."""

    logo_url = NullableImageUrlField()

    class Meta:
        model = Organisation
        fields = ["name", "description", "phone", "website", "address", "logo_url"]
        extra_kwargs = {
            "name": {"required": False},
            "description": {"required": False},
            "phone": {"required": False},
            "website": {"required": False},
            "address": {"required": False},
        }

    def validate_address(self, value):
        fallback = self.instance.address if self.instance else {}
        return coerce_json_object_field(value, fallback=fallback, field_label="Address")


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
            "can_manage_inventory",
            "expires_at", "accepted_at", "created_at",
        ]
        read_only_fields = ["id", "token", "status", "expires_at", "accepted_at", "created_at"]


class OrganisationInviteCreateSerializer(serializers.ModelSerializer):
    lab = serializers.PrimaryKeyRelatedField(queryset=Lab.objects.none())
    role = serializers.PrimaryKeyRelatedField(queryset=Role.objects.none())
    can_manage_inventory = serializers.BooleanField(required=False, default=False)

    class Meta:
        model = OrganisationInvite
        fields = ["email", "lab", "role", "can_manage_inventory"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        org_id = self.context.get("org_id")
        if org_id:
            self.fields["lab"].queryset = Lab.objects.filter(
                organisation_id=org_id,
                deleted_at__isnull=True,
            )
            self.fields["role"].queryset = Role.objects.filter(is_system=True)

    def validate(self, attrs):
        from apps.users.models import User

        if not attrs.get("lab"):
            raise serializers.ValidationError({"lab": "Lab is required when sending an invitation."})
        if not attrs.get("role"):
            raise serializers.ValidationError({"role": "Role is required when sending an invitation."})
        invite_email = attrs.get("email", "").strip().lower()
        has_registered_user = User.objects.filter(
            email__iexact=invite_email,
            is_active=True,
            deleted_at__isnull=True,
        ).exists()
        if not has_registered_user:
            raise serializers.ValidationError(
                {"email": "This person must have a registered account before they can be invited."}
            )
        role = attrs.get("role")
        can_manage = attrs.get("can_manage_inventory", False)
        if can_manage and normalize_role_name(role.name) != "Lab Manager":
            raise serializers.ValidationError(
                {"can_manage_inventory": "Inventory access can only be granted for Lab Manager invites."}
            )
        return attrs


class OrganisationInviteUpdateSerializer(serializers.ModelSerializer):
    lab = serializers.PrimaryKeyRelatedField(queryset=Lab.objects.none())
    role = serializers.PrimaryKeyRelatedField(queryset=Role.objects.none())

    class Meta:
        model = OrganisationInvite
        fields = ["lab", "role"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        org_id = self.context.get("org_id")
        if org_id:
            self.fields["lab"].queryset = Lab.objects.filter(
                organisation_id=org_id,
                deleted_at__isnull=True,
            )
            self.fields["role"].queryset = Role.objects.filter(is_system=True)

    def validate(self, attrs):
        if self.instance.status != OrganisationInviteStatus.PENDING:
            raise serializers.ValidationError("Only pending invitations can be updated.")
        return attrs


class OrganisationJoinRequestSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = OrganisationJoinRequest
        fields = ["id", "user", "lab", "status", "message", "created_at"]
        read_only_fields = ["id", "status", "created_at"]
