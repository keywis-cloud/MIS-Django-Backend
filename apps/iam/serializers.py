from rest_framework import serializers
from apps.iam.models import Role, Permission
from apps.iam.role_labels import to_display_role_name


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "codename", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ["id", "name", "description", "is_system", "permissions", "created_at"]
        read_only_fields = ["id", "is_system", "created_at"]

    def get_permissions(self, obj):
        perms = Permission.objects.filter(role_permissions__role=obj)
        return PermissionSerializer(perms, many=True).data

    def get_name(self, obj):
        return to_display_role_name(obj.name)

