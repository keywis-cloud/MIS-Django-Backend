from rest_framework import serializers
from apps.attendance.models import UserAttendance
from apps.users.serializers import UserSerializer


class UserAttendanceSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserAttendance
        fields = [
            "id", "lab", "user", "lab_user", "check_in_at", "check_out_at",
            "status", "notes", "approved_by", "approved_at", "created_at",
        ]
        read_only_fields = ["id", "status", "approved_by", "approved_at", "created_at"]


class AttendanceLabActionSerializer(serializers.Serializer):
    lab_id = serializers.IntegerField()


class AttendanceApproveSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approve", "reject"])
    notes = serializers.CharField(required=False, allow_blank=True)


class AttendanceRegularizeSerializer(serializers.Serializer):
    check_in_at = serializers.DateTimeField(required=False)
    check_out_at = serializers.DateTimeField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True)
