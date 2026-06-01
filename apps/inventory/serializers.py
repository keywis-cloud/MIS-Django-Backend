from decimal import Decimal
from rest_framework import serializers
from django.db import transaction
from apps.inventory.models import (
    CartItem,
    ItemCategory,
    ItemUnit,
    ItemUnitConversion,
    InventoryItem,
    ItemAttribute,
    InventoryMovement,
)


class ItemCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemCategory
        fields = ["id", "lab", "parent", "name", "created_at"]
        read_only_fields = ["id", "lab", "created_at"]


class ItemCategoryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemCategory
        fields = ["parent", "name"]


class ItemUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemUnit
        fields = ["id", "lab", "name", "symbol", "created_at"]
        read_only_fields = ["id", "lab", "created_at"]


class ItemUnitCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemUnit
        fields = ["name", "symbol"]


class ItemUnitConversionSerializer(serializers.ModelSerializer):
    from_unit_symbol = serializers.CharField(source="from_unit.symbol", read_only=True)
    to_unit_symbol = serializers.CharField(source="to_unit.symbol", read_only=True)

    class Meta:
        model = ItemUnitConversion
        fields = [
            "id",
            "lab",
            "from_unit",
            "to_unit",
            "from_unit_symbol",
            "to_unit_symbol",
            "factor",
            "created_at",
        ]
        read_only_fields = ["id", "lab", "created_at"]


class ItemUnitConversionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemUnitConversion
        fields = ["from_unit", "to_unit", "factor"]

    def validate(self, attrs):
        lab = self.context.get("lab")
        from_unit = attrs["from_unit"]
        to_unit = attrs["to_unit"]
        if from_unit.pk == to_unit.pk:
            raise serializers.ValidationError("From and to units must be different.")
        if lab and (from_unit.lab_id != lab.id or to_unit.lab_id != lab.id):
            raise serializers.ValidationError("Units must belong to this lab.")
        return attrs


class ItemAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemAttribute
        fields = ["id", "key", "value", "created_at"]
        read_only_fields = ["id", "created_at"]


class InventoryItemSerializer(serializers.ModelSerializer):
    attributes = ItemAttributeSerializer(many=True, read_only=True)
    is_below_threshold = serializers.BooleanField(read_only=True)
    unit_symbol = serializers.CharField(source="unit.symbol", read_only=True)
    unit_name = serializers.CharField(source="unit.name", read_only=True)
    pending_reserved = serializers.SerializerMethodField()
    available_quantity = serializers.SerializerMethodField()

    class Meta:
        model = InventoryItem
        fields = [
            "id", "lab", "category", "unit", "name", "sku", "description",
            "type", "quantity", "threshold", "image_url", "is_active",
            "attributes", "is_below_threshold", "unit_symbol", "unit_name",
            "pending_reserved", "available_quantity",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "lab", "quantity", "created_at", "updated_at"]

    def get_pending_reserved(self, obj):
        from apps.inventory.booking_availability import total_pending_quantity

        return total_pending_quantity(obj.pk)

    def get_available_quantity(self, obj):
        from apps.inventory.booking_availability import available_quantity_for_booking

        return available_quantity_for_booking(obj)


class InventoryItemCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryItem
        fields = ["category", "unit", "name", "sku", "description", "type", "threshold", "image_url"]


class InventoryMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryMovement
        fields = ["id", "item", "type", "quantity", "note", "reference", "created_at", "created_by"]
        read_only_fields = ["id", "created_at", "created_by"]


class StockAdjustSerializer(serializers.Serializer):
    """Used to record IN/OUT/ADJUST movements and update item quantity atomically."""
    type = serializers.ChoiceField(choices=InventoryMovement.type.field.choices)
    quantity = serializers.DecimalField(max_digits=12, decimal_places=4, min_value=Decimal("0"))
    note = serializers.CharField(required=False, allow_blank=True)
    reference = serializers.CharField(required=False, allow_blank=True)


class CartItemSerializer(serializers.ModelSerializer):
    item_id = serializers.IntegerField(source="item.id", read_only=True)
    name = serializers.CharField(source="item.name", read_only=True)
    sku = serializers.CharField(source="item.sku", read_only=True)
    quantity = serializers.DecimalField(source="item.quantity", max_digits=12, decimal_places=4, read_only=True)
    threshold = serializers.DecimalField(source="item.threshold", max_digits=12, decimal_places=4, read_only=True)
    description = serializers.CharField(source="item.description", read_only=True)
    type = serializers.CharField(source="item.type", read_only=True)
    image_url = serializers.CharField(source="item.image_url", read_only=True)
    unit = ItemUnitSerializer(source="item.unit", read_only=True)
    category = ItemCategorySerializer(source="item.category", read_only=True)

    class Meta:
        model = CartItem
        fields = [
            "id", "item", "item_id", "cart_quantity", "return_date",
            "name", "sku", "quantity", "threshold", "description", "type",
            "image_url", "unit", "category", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class CartPayloadSerializer(serializers.Serializer):
    payload = serializers.ListField(
        child=serializers.DictField(),
        allow_empty=False,
    )


class CartCheckoutSerializer(serializers.Serializer):
    project_id = serializers.IntegerField()
