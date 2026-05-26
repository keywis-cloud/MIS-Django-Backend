from django.contrib import admin
from apps.attendance.models import UserAttendance


@admin.register(UserAttendance)
class UserAttendanceAdmin(admin.ModelAdmin):
    list_display = ["user", "lab", "check_in_at", "check_out_at", "status"]
    list_filter = ["status", "lab"]
    search_fields = ["user__email", "user__first_name", "user__last_name"]
    readonly_fields = ["created_at", "updated_at"]
