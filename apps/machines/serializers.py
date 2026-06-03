from rest_framework import serializers
from apps.machines.models import (
    Machine,
    MachineMode,
    MachineAttribute,
    MachineLog,
    MachineReservation,
    MachineReservationMaterial,
    MachineReservationStatus,
)
from apps.inventory.models import InventoryItem
from apps.inventory.booking_availability import available_quantity_for_booking
from apps.inventory.unit_conversion import convert_to_stock_unit
from apps.core.image_fields import NullableImageUrlField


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
            "mode",
            "model_number", "serial_number", "purchased_at", "api_key",
            "attributes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "lab", "api_key", "created_at", "updated_at"]


class MachineCreateSerializer(serializers.ModelSerializer):
    mode = serializers.ChoiceField(choices=MachineMode.choices, required=False)
    image_url = NullableImageUrlField()

    class Meta:
        model = Machine
        fields = [
            "name",
            "description",
            "image_url",
            "mode",
            "model_number",
            "serial_number",
            "purchased_at",
        ]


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
            "checked_in_at", "checked_out_at",
            "status", "notes", "machine_name", "project_title",
            "machine_detail", "materials", "material_details",
            "requested_by_name", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "checked_in_at",
            "checked_out_at",
            "created_at",
            "updated_at",
        ]

    def get_requested_by_name(self, obj):
        if not obj.created_by_id:
            return None
        return obj.created_by.get_full_name() or obj.created_by.email

    def get_material_details(self, obj):
        details = []
        for entry in obj.materials.select_related(
            "inventory_item", "inventory_item__unit", "requested_unit"
        ):
            item = entry.inventory_item
            stock_symbol = item.unit.symbol if item.unit else ""
            req_qty = entry.requested_quantity if entry.requested_quantity is not None else entry.quantity
            req_symbol = (
                entry.requested_unit.symbol
                if entry.requested_unit
                else stock_symbol
            )
            details.append(
                {
                    "item_id": entry.inventory_item_id,
                    "item_name": item.name,
                    "quantity": entry.quantity,
                    "unit_symbol": stock_symbol,
                    "unit_name": item.unit.name if item.unit else None,
                    "requested_quantity": req_qty,
                    "requested_unit_symbol": req_symbol,
                    "stock_quantity": entry.quantity,
                    "stock_unit_symbol": stock_symbol,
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
        if not lab:
            raise serializers.ValidationError("Lab context is required for materials.")
        exclude_id = self.context.get("exclude_reservation_id")

        normalized = []
        seen_items = set()

        for entry in value:
            if "item_id" not in entry or "quantity" not in entry:
                raise serializers.ValidationError(
                    "Each material must include item_id and quantity."
                )
            item_id = int(entry["item_id"])
            if item_id in seen_items:
                raise serializers.ValidationError(
                    "Duplicate material lines for the same item are not allowed."
                )
            seen_items.add(item_id)

            requested_qty = entry["quantity"]
            if requested_qty <= 0:
                raise serializers.ValidationError("Material quantity must be greater than zero.")

            item = (
                InventoryItem.objects.select_related("unit")
                .filter(pk=item_id, lab=lab, is_active=True, deleted_at__isnull=True)
                .first()
            )
            if not item:
                raise serializers.ValidationError(
                    f"Inventory item {item_id} is not available in this lab."
                )

            unit_id = int(entry.get("unit_id") or item.unit_id)
            try:
                stock_qty = convert_to_stock_unit(
                    requested_qty, unit_id, item.unit_id, lab_id=lab.id
                )
            except Exception as exc:
                raise serializers.ValidationError(str(exc)) from exc

            available = available_quantity_for_booking(
                item, exclude_reservation_id=exclude_id
            )
            if stock_qty > available:
                unit = item.unit.symbol if item.unit else "units"
                raise serializers.ValidationError(
                    f"Only {available} {unit} of {item.name} available after pending requests."
                )

            normalized.append(
                {
                    "item_id": item.pk,
                    "quantity": stock_qty,
                    "requested_quantity": requested_qty,
                    "requested_unit_id": unit_id,
                }
            )
        return normalized


class MachineUsageSerializer(serializers.ModelSerializer):
    """Self-service machine session history (bookings + RFID usage timestamps)."""

    machine_name = serializers.CharField(source="machine.name", read_only=True)
    project_title = serializers.CharField(source="project.name", read_only=True)
    lab_id = serializers.IntegerField(source="machine.lab_id", read_only=True)
    lab_name = serializers.CharField(source="machine.lab.name", read_only=True)

    class Meta:
        model = MachineReservation
        fields = [
            "id",
            "lab_id",
            "lab_name",
            "machine",
            "machine_name",
            "project",
            "project_title",
            "booked_from",
            "booked_till",
            "checked_in_at",
            "checked_out_at",
            "status",
            "notes",
            "created_at",
        ]
        read_only_fields = fields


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
