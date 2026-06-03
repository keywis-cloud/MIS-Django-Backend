from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from apps.users.models import User, UserNotification
from apps.iam.role_labels import to_display_role_name
from apps.core.image_fields import NullableImageUrlField


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    account_type = serializers.SerializerMethodField()
    can_create_organisation = serializers.SerializerMethodField()
    lab_roles = serializers.SerializerMethodField()
    ui_context = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone_number",
            "image_url",
            "is_verified",
            "is_active",
            "last_login_at",
            "account_type",
            "can_create_organisation",
            "lab_roles",
            "ui_context",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "email", "is_verified", "created_at", "updated_at", "last_login_at"]

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_account_type(self, obj):
        from apps.organisations.models import Organisation

        has_created_org = Organisation.objects.filter(created_by=obj).exists()
        return "organisation_owner" if has_created_org else "member"

    def get_can_create_organisation(self, obj):
        from apps.organisations.models import OrganisationUser

        return OrganisationUser.objects.filter(user=obj, is_admin=True, deleted_at__isnull=True).exists()

    def get_lab_roles(self, obj):
        from apps.labs.models import LabUser

        memberships = (
            LabUser.objects.filter(user=obj)
            .select_related("lab", "lab__organisation", "role")
            .order_by("lab_id")
        )
        return [
            {
                "lab_id": membership.lab_id,
                "lab_name": membership.lab.name,
                "organisation_id": membership.lab.organisation_id,
                "organisation_name": membership.lab.organisation.name,
                "role_id": membership.role_id,
                "role_name": to_display_role_name(membership.role.name),
                "can_manage_inventory": membership.can_manage_inventory,
            }
            for membership in memberships
        ]

    def get_ui_context(self, obj):
        from apps.labs.models import LabUser
        from apps.organisations.models import Organisation, OrganisationInvite, OrganisationInviteStatus, OrganisationUser

        account_type = self.get_account_type(obj)
        is_owner = account_type == "organisation_owner"
        now = timezone.now()

        created_org_qs = Organisation.objects.filter(created_by=obj).order_by("id")
        created_org = created_org_qs.first()
        created_org_ids = list(created_org_qs.values_list("id", flat=True))

        joined_org_qs = OrganisationUser.objects.filter(user=obj).order_by("id")
        joined_org_ids = list(joined_org_qs.values_list("organisation_id", flat=True))

        pending_invites_count = OrganisationInvite.objects.filter(
            email__iexact=obj.email,
            status=OrganisationInviteStatus.PENDING,
            expires_at__gt=now,
        ).count()

        lab_memberships = LabUser.objects.filter(user=obj).select_related("role").order_by("id")
        has_lab_manager_role = any(
            membership.role and "manager" in membership.role.name.lower() for membership in lab_memberships
        )
        can_manage_inventory_any_lab = any(membership.can_manage_inventory for membership in lab_memberships)

        if created_org:
            default_organisation_id = created_org.id
        else:
            default_organisation_id = joined_org_ids[0] if joined_org_ids else None
        default_lab_id = lab_memberships[0].lab_id if lab_memberships else None

        is_org_admin_anywhere = joined_org_qs.filter(is_admin=True, deleted_at__isnull=True).exists()

        if is_owner:
            onboarding_state = {
                "organisation_created": bool(created_org_ids),
                "labs_count": 0 if not created_org_ids else self._count_owner_labs(created_org_ids),
            }
            navigation_sections = [
                "organisations",
                "overview",
                "labs",
                "members",
                "organisation_settings",
                "billing",
                "profile",
            ]
        elif is_org_admin_anywhere:
            onboarding_state = {
                "joined_organisations_count": len(joined_org_ids),
                "pending_invites_count": pending_invites_count,
            }
            navigation_sections = [
                "organisations",
                "overview",
                "labs",
                "members",
                "organisation_settings",
                "profile",
            ]
        else:
            onboarding_state = {
                "joined_organisations_count": len(joined_org_ids),
                "pending_invites_count": pending_invites_count,
            }
            navigation_sections = ["organisations", "overview", "my_labs", "bookings", "profile"]

        badges = []
        if is_owner:
            badges.append("ORGANISATION_OWNER")
        if has_lab_manager_role:
            badges.append("LAB_MANAGER")

        return {
            "primary_experience": "organisation_owner" if is_owner else "member",
            "dashboard_variant": "owner_dashboard" if is_owner else "member_dashboard",
            "onboarding_state": onboarding_state,
            "capabilities": {
                "can_create_organisation": is_org_admin_anywhere,
                "can_manage_org_settings": is_owner or is_org_admin_anywhere,
                "can_invite_members": is_owner or is_org_admin_anywhere,
                "can_view_billing": is_owner,
                "can_manage_inventory_any_lab": can_manage_inventory_any_lab,
            },
            "default_context": {
                "default_organisation_id": default_organisation_id,
                "default_lab_id": default_lab_id,
            },
            "navigation_sections": navigation_sections,
            "badges": badges,
        }

    def _count_owner_labs(self, owner_org_ids):
        from apps.labs.models import Lab

        return Lab.objects.filter(organisation_id__in=owner_org_ids).count()


class UserUpdateSerializer(serializers.ModelSerializer):
    image_url = NullableImageUrlField()

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone_number", "image_url"]


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Used internally after SuperTokens verifies signup."""
    password = serializers.CharField(write_only=True, required=False)
    signup_type = serializers.ChoiceField(choices=["member", "organisation"], write_only=True)
    organisation_name = serializers.CharField(required=False, write_only=True)
    organisation_slug = serializers.SlugField(required=False, write_only=True)
    organisation_description = serializers.CharField(required=False, allow_blank=True, write_only=True)
    organisation_phone = serializers.CharField(required=False, allow_blank=True, write_only=True)
    organisation_website = serializers.CharField(required=False, allow_blank=True, write_only=True)
    organisation_address = serializers.JSONField(required=False, write_only=True)
    organisation_logo_url = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "identity_provider_id",
            "password",
            "signup_type",
            "organisation_name",
            "organisation_slug",
            "organisation_description",
            "organisation_phone",
            "organisation_website",
            "organisation_address",
            "organisation_logo_url",
        ]

    def validate(self, attrs):
        signup_type = attrs.get("signup_type")
        if signup_type == "member":
            self._validate_member_signup(attrs)
        elif signup_type == "organisation":
            self._validate_organisation_signup(attrs)
        return attrs

    def _validate_member_signup(self, attrs):
        return attrs

    def _validate_organisation_signup(self, attrs):
        required_fields = ("organisation_name", "organisation_slug")
        missing_fields = [field for field in required_fields if not attrs.get(field)]
        if missing_fields:
            raise serializers.ValidationError(
                {field: "This field is required for organisation signup." for field in missing_fields}
            )

        organisation_payload = {
            "name": attrs.get("organisation_name"),
            "slug": attrs.get("organisation_slug"),
            "description": attrs.get("organisation_description", ""),
            "phone": attrs.get("organisation_phone", ""),
            "website": attrs.get("organisation_website", ""),
            "address": attrs.get("organisation_address", {}),
            "logo_url": attrs.get("organisation_logo_url", ""),
        }

        # Lazy import to avoid circular import at module import time.
        from apps.organisations.serializers import OrganisationCreateSerializer
        org_serializer = OrganisationCreateSerializer(data=organisation_payload)
        org_serializer.is_valid(raise_exception=True)
        attrs["_validated_org_payload"] = org_serializer.validated_data

    def create(self, validated_data):
        signup_type = validated_data.pop("signup_type")
        validated_org_payload = validated_data.pop("_validated_org_payload", None)
        validated_data.pop("organisation_name", None)
        validated_data.pop("organisation_slug", None)
        validated_data.pop("organisation_description", None)
        validated_data.pop("organisation_phone", None)
        validated_data.pop("organisation_website", None)
        validated_data.pop("organisation_address", None)
        validated_data.pop("organisation_logo_url", None)
        password = validated_data.pop("password", None)
        request = self.context.get("request")

        with transaction.atomic():
            user = User(**validated_data)
            if password:
                user.set_password(password)
            else:
                user.set_unusable_password()
            user.save()

            if signup_type == "organisation":
                from apps.organisations.models import Organisation, OrganisationUser

                if Organisation.objects.filter(created_by=user).exists():
                    raise serializers.ValidationError(
                        {"signup_type": "This email has already created an organisation."}
                    )

                organisation = Organisation.objects.create(
                    **validated_org_payload,
                    created_by=user,
                )
                OrganisationUser.objects.create(
                    organisation=organisation,
                    user=user,
                    is_admin=True,
                    created_by=user if request is None else request.user if request.user.is_authenticated else user,
                )

            return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Adds user data to the JWT token response."""

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        data["user"] = UserSerializer(user).data
        return data


class UserNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserNotification
        fields = [
            "id",
            "title",
            "message",
            "type",
            "action_url",
            "metadata",
            "is_read",
            "read_at",
            "created_at",
        ]
        read_only_fields = ["id", "read_at", "created_at"]
