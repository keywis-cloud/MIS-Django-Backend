from rest_framework import serializers
from apps.labs.models import Lab, LabUser, LabUserRFID
from apps.users.serializers import UserSerializer
from apps.iam.serializers import RoleSerializer
from apps.core.image_fields import NullableImageUrlField


class LabSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lab
        fields = [
            "id", "organisation", "name", "description", "phone",
            "address", "is_active", "image_url",
            "booking_enabled", "slot_duration_minutes", "no_show_grace_minutes",
            "booking_window_start", "booking_window_end",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "organisation", "api_key", "created_at", "updated_at"]


class LabBookingPolicySerializer(serializers.ModelSerializer):
    """Booking policy fields — editable by lab managers and org admins."""

    class Meta:
        model = Lab
        fields = [
            "booking_enabled",
            "slot_duration_minutes",
            "no_show_grace_minutes",
            "booking_window_start",
            "booking_window_end",
        ]

    def validate(self, attrs):
        start = attrs.get("booking_window_start")
        end = attrs.get("booking_window_end")
        if self.instance:
            start = start if start is not None else self.instance.booking_window_start
            end = end if end is not None else self.instance.booking_window_end
        if start and end and start >= end:
            raise serializers.ValidationError(
                {"booking_window_end": "End time must be after start time."}
            )
        slot = attrs.get("slot_duration_minutes")
        if slot is not None and slot < 1:
            raise serializers.ValidationError(
                {"slot_duration_minutes": "Slot duration must be at least 1 minute."}
            )
        return attrs


class LabCreateSerializer(serializers.ModelSerializer):
    image_url = NullableImageUrlField()

    class Meta:
        model = Lab
        fields = [
            "name",
            "description",
            "phone",
            "address",
            "image_url",
        ]


class LabUserSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    role = RoleSerializer(read_only=True)

    class Meta:
        model = LabUser
        fields = ["id", "user", "role", "can_manage_inventory", "created_at"]
        read_only_fields = ["id", "created_at"]


class LabUserAddSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    role_id = serializers.IntegerField()
    can_manage_inventory = serializers.BooleanField(required=False, default=False)

    def validate(self, attrs):
        from apps.iam.models import Role
        from apps.iam.role_defaults import normalize_role_name

        can_manage = attrs.get("can_manage_inventory", False)
        if not can_manage:
            return attrs
        role = Role.objects.filter(pk=attrs["role_id"]).first()
        if not role or normalize_role_name(role.name) != "Lab Manager":
            raise serializers.ValidationError(
                {"can_manage_inventory": "Inventory access can only be granted for Lab Manager members."}
            )
        return attrs


class LabUserRFIDSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabUserRFID
        fields = ["id", "rfid_uid", "created_at"]
        read_only_fields = ["id", "created_at"]


class LabUserRFIDCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabUserRFID
        fields = ["rfid_uid"]

    def validate_rfid_uid(self, value: str) -> str:
        """Accept full tap strings (e.g. 0232F200-BHAIRAVIDEWALKAR) or chip UID only."""
        return value.strip().upper()
