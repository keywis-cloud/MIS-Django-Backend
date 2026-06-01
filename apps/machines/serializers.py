from rest_framework import serializers
from apps.machines.models import (
    Machine,
    MachineAttribute,
    MachineLog,
    MachineReservation,
    MachineReservationMaterial,
    MachineReservationStatus,
)
from apps.inventory.models import InventoryItem
from apps.inventory.booking_availability import available_quantity_for_booking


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
            "model_number", "serial_number", "purchased_at", "api_key",
            "attributes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "lab", "api_key", "created_at", "updated_at"]


class MachineCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Machine
        fields = ["name", "description", "image_url", "model_number", "serial_number", "purchased_at"]


class MachineApiKeySerializer(serializers.ModelSerializer):
    class Meta:
        model = Machine
        fields = ["id", "name", "api_key"]
        read_only_fields = fields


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
    machine_name = serializers.CharField(source="machine.name", read_only=True)
    project_title = serializers.CharField(source="project.name", read_only=True)
    materials = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        write_only=True,
        allow_empty=True,
    )
    material_details = serializers.SerializerMethodField(read_only=True)
    requested_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = MachineReservation
        fields = [
            "id", "machine", "project", "booked_from", "booked_till",
            "status", "notes", "machine_name", "project_title",
            "machine_detail", "materials", "material_details",
            "requested_by_name", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at"]

    def get_requested_by_name(self, obj):
        if not obj.created_by_id:
            return None
        return obj.created_by.get_full_name() or obj.created_by.email

    def get_material_details(self, obj):
        details = []
        for entry in obj.materials.select_related("inventory_item", "inventory_item__unit"):
            item = entry.inventory_item
            unit_symbol = item.unit.symbol if item.unit else ""
            details.append(
                {
                    "item_id": entry.inventory_item_id,
                    "item_name": item.name,
                    "quantity": entry.quantity,
                    "unit_symbol": unit_symbol,
                    "unit_name": item.unit.name if item.unit else None,
                    "on_hand_quantity": item.quantity,
                    "available_quantity": available_quantity_for_booking(item)
                    + entry.quantity,
                }
            )
        return details

    def validate(self, attrs):
        machine = attrs.get("machine") or getattr(self.instance, "machine", None)
        start = attrs.get("booked_from") or getattr(self.instance, "booked_from", None)
        end = attrs.get("booked_till") or getattr(self.instance, "booked_till", None)

        if machine and start and end:
            from apps.labs.services import validate_reservation_times

            lab = machine.lab
            try:
                validate_reservation_times(lab, start, end)
            except serializers.ValidationError as exc:
                raise serializers.ValidationError(exc.detail) from exc

        overlap_qs = MachineReservation.objects.filter(
            machine=machine,
            status__in=[MachineReservationStatus.NEW, MachineReservationStatus.APPROVED],
            booked_from__lt=end,
            booked_till__gt=start,
            deleted_at__isnull=True,
        )
        if self.instance:
            overlap_qs = overlap_qs.exclude(pk=self.instance.pk)
        if overlap_qs.exists():
            raise serializers.ValidationError("Selected slot overlaps with an existing reservation.")

        return attrs

    def validate_materials(self, value):
        lab = self.context.get("lab")
        machine = self.context.get("machine")
        if machine and not lab:
            lab = machine.lab
        exclude_id = self.context.get("exclude_reservation_id")

        for entry in value:
            if "item_id" not in entry or "quantity" not in entry:
                raise serializers.ValidationError("Each material must include item_id and quantity.")
            qty = entry["quantity"]
            if qty <= 0:
                raise serializers.ValidationError("Material quantity must be greater than zero.")

            item_qs = InventoryItem.objects.select_related("unit").filter(
                pk=entry["item_id"],
                is_active=True,
                deleted_at__isnull=True,
            )
            if lab:
                item_qs = item_qs.filter(lab=lab)
            item = item_qs.first()
            if not item:
                raise serializers.ValidationError(
                    f"Inventory item {entry['item_id']} is not available in this lab."
                )

            from apps.inventory.booking_availability import (
                available_quantity_for_booking,
                pending_reserved_quantity,
            )

            available = available_quantity_for_booking(item)
            if exclude_id is not None:
                pending = pending_reserved_quantity(item.pk, exclude_reservation_id=exclude_id)
                available = item.quantity - pending

            if qty > available:
                unit = item.unit.symbol if item.unit else "units"
                raise serializers.ValidationError(
                    f"Only {available} {unit} of {item.name} available "
                    f"({item.quantity} on hand, {item.quantity - available} pending approval)."
                )
        return value


class MachineReservationActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approve", "reject", "cancel"])
    notes = serializers.CharField(required=False, allow_blank=True)


class MachineReservationConsumeDashboardSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["ACTIVE", "OFF"])
    notes = serializers.CharField(required=False, allow_blank=True)


# ---- IoT Endpoint Serializers ----
# These match the RFID box firmware API contract exactly.

class MachineProvisionSerializer(serializers.Serializer):
    """ESP32 first-time link: setup code from label → full firmware config."""

    setup_code = serializers.CharField(max_length=12)


class MachineConsumeSerializer(serializers.Serializer):
    """
    POST body for /api/v1/machines/iot/consume/ (machine API key only).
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
