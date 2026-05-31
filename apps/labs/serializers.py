from rest_framework import serializers
from apps.labs.models import Lab, LabUser, LabUserRFID
from apps.users.serializers import UserSerializer
from apps.iam.serializers import RoleSerializer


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


class LabCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lab
        fields = [
            "name",
            "description",
            "phone",
            "address",
            "image_url",
            "booking_enabled",
            "slot_duration_minutes",
            "no_show_grace_minutes",
            "booking_window_start",
            "booking_window_end",
        ]


class LabUserSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    role = RoleSerializer(read_only=True)

    class Meta:
        model = LabUser
        fields = ["id", "user", "role", "created_at"]
        read_only_fields = ["id", "created_at"]


class LabUserAddSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    role_id = serializers.IntegerField()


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
        return value.strip().upper()
