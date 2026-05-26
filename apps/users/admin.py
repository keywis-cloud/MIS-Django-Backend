from django.contrib import admin
from apps.users.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["email", "first_name", "last_name", "is_verified", "is_active", "created_at"]
    list_filter = ["is_verified", "is_active", "is_staff"]
    search_fields = ["email", "first_name", "last_name", "identity_provider_id"]
    readonly_fields = ["created_at", "updated_at", "last_login_at"]
    ordering = ["-created_at"]
