from rest_framework import serializers
from apps.iam.models import Role, Permission, RolePermission


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "codename", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ["id", "name", "description", "is_system", "permissions", "created_at"]
        read_only_fields = ["id", "is_system", "created_at"]

    def get_permissions(self, obj):
        perms = Permission.objects.filter(role_permissions__role=obj)
        return PermissionSerializer(perms, many=True).data


class RoleCreateSerializer(serializers.ModelSerializer):
    permission_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
    )

    class Meta:
        model = Role
        fields = ["name", "description", "permission_ids"]

    def create(self, validated_data):
        permission_ids = validated_data.pop("permission_ids", [])
        role = Role.objects.create(**validated_data)
        for perm_id in permission_ids:
            RolePermission.objects.create(
                role=role,
                permission_id=perm_id,
                created_by=self.context["request"].user,
            )
        return role
