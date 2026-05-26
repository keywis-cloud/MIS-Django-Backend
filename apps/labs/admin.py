from django.contrib import admin
from apps.labs.models import Lab, LabUser, LabUserRFID, OTPRequest


@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    list_display = ["name", "organisation", "is_active", "created_at"]
    search_fields = ["name"]
    readonly_fields = ["api_key", "created_at", "updated_at"]


@admin.register(LabUser)
class LabUserAdmin(admin.ModelAdmin):
    list_display = ["user", "lab", "role", "created_at"]
    list_filter = ["lab"]


@admin.register(LabUserRFID)
class LabUserRFIDAdmin(admin.ModelAdmin):
    list_display = ["rfid_uid", "lab_user", "created_at"]
    search_fields = ["rfid_uid"]


@admin.register(OTPRequest)
class OTPRequestAdmin(admin.ModelAdmin):
    list_display = ["user", "action_type", "is_verified", "expires_at", "created_at"]
    list_filter = ["action_type", "is_verified"]
