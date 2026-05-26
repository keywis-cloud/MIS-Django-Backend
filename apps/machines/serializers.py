from rest_framework import serializers
from apps.machines.models import Machine, MachineAttribute, MachineLog, MachineReservation


class MachineAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MachineAttribute
        fields = ["id", "key", "value", "created_at"]
        read_only_fields = ["id", "created_at"]


class MachineSerializer(serializers.ModelSerializer):
    attributes = MachineAttributeSerializer(many=True, read_only=True)

    class Meta:
        model = Machine
        fields = [
            "id", "lab", "name", "description", "status", "image_url",
            "model_number", "serial_number", "purchased_at",
            "attributes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "lab", "api_key", "created_at", "updated_at"]


class MachineCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Machine
        fields = ["name", "description", "image_url", "model_number", "serial_number", "purchased_at"]


class MachineStatusUpdateSerializer(serializers.Serializer):
    """Used by dashboard to manually update a machine's status."""
    status = serializers.ChoiceField(choices=Machine.status.field.choices)
    notes = serializers.CharField(required=False, allow_blank=True)
    reference = serializers.CharField(required=False, allow_blank=True)


class MachineLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = MachineLog
        fields = ["id", "previous_status", "new_status", "notes", "reference", "created_at", "created_by"]
        read_only_fields = fields


class MachineReservationSerializer(serializers.ModelSerializer):
    machine_detail = MachineSerializer(source="machine", read_only=True)

    class Meta:
        model = MachineReservation
        fields = [
            "id", "machine", "project", "booked_from", "booked_till",
            "status", "notes", "machine_detail", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at"]


class MachineReservationActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approve", "reject", "cancel"])
    notes = serializers.CharField(required=False, allow_blank=True)


class MachineReservationConsumeDashboardSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["ACTIVE", "OFF"])
    notes = serializers.CharField(required=False, allow_blank=True)


# ---- IoT Endpoint Serializers ----
# These match the RFID box firmware API contract exactly.

class MachineConsumeSerializer(serializers.Serializer):
    """
    POST body for the /iot/machines/consume/ endpoint.
    Sent by the RFID box after a card scan.
    Matches firmware: json["machine_api_key"] + json["user_rfid"]
    """
    machine_api_key = serializers.CharField()
    user_rfid = serializers.CharField(
        help_text="Format: '<card_uid>-<username_from_block8>' e.g. 'A1B2C3D4-johndoe..'"
    )


class MachineStatusResponseSerializer(serializers.Serializer):
    """
    Response body for /iot/machines/status/ endpoint.
    Matches firmware: resJson["data"][0]["status"]
    """
    data = serializers.ListField(
        child=serializers.DictField(),
        help_text='[{"status": "ACTIVE"}]'
    )
    error = serializers.BooleanField(default=False)
    message = serializers.CharField(default="")
