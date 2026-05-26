from django.contrib import admin
from apps.iam.models import Role, Permission, RolePermission


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ["codename", "name", "module", "created_at"]
    list_filter = ["module"]
    search_fields = ["codename", "name"]


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["name", "organisation", "is_system", "created_at"]
    list_filter = ["is_system"]
    search_fields = ["name"]


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ["role", "permission", "created_at"]
