from rest_framework import serializers
from apps.inventory.models import InventoryItem
from apps.inventory.request_units import resolve_stock_quantity
from apps.projects.models import Project, ProjectUser, ProjectOrder, ProjectOrderLine, ProjectOrderLineReturn
from apps.users.serializers import UserSerializer


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["id", "lab", "title", "description", "priority", "status", "start_date", "end_date", "created_at", "updated_at"]
        read_only_fields = ["id", "lab", "created_at", "updated_at"]


class ProjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["title", "description", "start_date", "end_date"]


class ProjectUserSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = ProjectUser
        fields = ["id", "user", "is_owner", "created_at"]
        read_only_fields = ["id", "created_at"]


class ProjectOrderLineSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source="inventory_item.name", read_only=True)
    unit_symbol = serializers.CharField(source="inventory_item.unit.symbol", read_only=True)
    requested_unit_symbol = serializers.CharField(source="requested_unit.symbol", read_only=True)
    stock_unit_symbol = serializers.CharField(source="inventory_item.unit.symbol", read_only=True)
    display_quantity = serializers.SerializerMethodField()

    class Meta:
        model = ProjectOrderLine
        fields = [
            "id",
            "inventory_item",
            "item_name",
            "unit_symbol",
            "requested_unit_symbol",
            "stock_unit_symbol",
            "display_quantity",
            "quantity",
            "requested_quantity",
            "requested_unit",
            "fulfilled_qty",
            "unit_price",
            "created_at",
        ]
        read_only_fields = ["id", "fulfilled_qty", "quantity", "created_at"]

    def get_display_quantity(self, obj):
        req_qty = obj.requested_quantity if obj.requested_quantity is not None else obj.quantity
        req_unit = (
            obj.requested_unit.symbol
            if obj.requested_unit
            else (obj.inventory_item.unit.symbol if obj.inventory_item.unit else "")
        )
        stock_sym = obj.inventory_item.unit.symbol if obj.inventory_item.unit else ""
        if req_unit and stock_sym and str(req_unit) != str(stock_sym):
            return f"{req_qty} {req_unit} (= {obj.quantity} {stock_sym})"
        unit = req_unit or stock_sym
        return f"{req_qty} {unit}" if unit else str(req_qty)


class ProjectOrderLineWriteSerializer(serializers.Serializer):
    inventory_item = serializers.IntegerField()
    quantity = serializers.DecimalField(max_digits=12, decimal_places=4)
    unit_id = serializers.IntegerField(required=False, allow_null=True)
    unit_price = serializers.DecimalField(
        max_digits=12, decimal_places=4, required=False, allow_null=True
    )

    def validate(self, attrs):
        lab = self.context.get("lab")
        if not lab:
            raise serializers.ValidationError("Lab context is required.")

        item = (
            InventoryItem.objects.select_related("unit")
            .filter(pk=attrs["inventory_item"], lab=lab, is_active=True, deleted_at__isnull=True)
            .first()
        )
        if not item:
            raise serializers.ValidationError("Inventory item is not available in this lab.")

        stock_qty, req_decimal, req_unit_id = resolve_stock_quantity(
            item, attrs["quantity"], attrs.get("unit_id")
        )
        attrs["_item"] = item
        attrs["_stock_qty"] = stock_qty
        attrs["_req_decimal"] = req_decimal
        attrs["_req_unit_id"] = req_unit_id
        return attrs


class ProjectOrderSerializer(serializers.ModelSerializer):
    lines = ProjectOrderLineSerializer(many=True, read_only=True)

    class Meta:
        model = ProjectOrder
        fields = ["id", "project", "number", "status", "notes", "lines", "created_at", "updated_at"]
        read_only_fields = ["id", "number", "created_at", "updated_at"]


class ProjectOrderCreateSerializer(serializers.ModelSerializer):
    lines = ProjectOrderLineWriteSerializer(many=True, required=False)

    class Meta:
        model = ProjectOrder
        fields = ["notes", "lines"]

    def create(self, validated_data):
        lines_data = validated_data.pop("lines", [])
        order = ProjectOrder.objects.create(**validated_data)
        for line in lines_data:
            ProjectOrderLine.objects.create(
                project_order=order,
                inventory_item=line["_item"],
                quantity=line["_stock_qty"],
                requested_quantity=line["_req_decimal"],
                requested_unit_id=line["_req_unit_id"],
                unit_price=line.get("unit_price"),
                created_by=self.context["request"].user,
            )
        return order


class ProjectOrderLineReturnSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectOrderLineReturn
        fields = ["id", "project_order_line", "returned_quantity", "returned_at", "returned_by", "notes"]
        read_only_fields = ["id", "returned_at"]


class ProjectOrderActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approve", "reject", "cancel", "fulfill"])
    notes = serializers.CharField(required=False, allow_blank=True)
