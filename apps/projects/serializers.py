from rest_framework import serializers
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

    class Meta:
        model = ProjectOrderLine
        fields = [
            "id",
            "inventory_item",
            "item_name",
            "unit_symbol",
            "quantity",
            "fulfilled_qty",
            "unit_price",
            "created_at",
        ]
        read_only_fields = ["id", "fulfilled_qty", "created_at"]


class ProjectOrderSerializer(serializers.ModelSerializer):
    lines = ProjectOrderLineSerializer(many=True, read_only=True)

    class Meta:
        model = ProjectOrder
        fields = ["id", "project", "number", "status", "notes", "lines", "created_at", "updated_at"]
        read_only_fields = ["id", "number", "created_at", "updated_at"]


class ProjectOrderCreateSerializer(serializers.ModelSerializer):
    lines = ProjectOrderLineSerializer(many=True, required=False)

    class Meta:
        model = ProjectOrder
        fields = ["notes", "lines"]

    def create(self, validated_data):
        lines_data = validated_data.pop("lines", [])
        order = ProjectOrder.objects.create(**validated_data)
        for line in lines_data:
            ProjectOrderLine.objects.create(project_order=order, **line)
        return order


class ProjectOrderLineReturnSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectOrderLineReturn
        fields = ["id", "project_order_line", "returned_quantity", "returned_at", "returned_by", "notes"]
        read_only_fields = ["id", "returned_at"]


class ProjectOrderActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approve", "reject", "cancel", "fulfill"])
    notes = serializers.CharField(required=False, allow_blank=True)
