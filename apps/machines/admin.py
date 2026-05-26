from django.contrib import admin
from apps.machines.models import Machine, MachineAttribute, MachineLog, MachineReservation


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = ["name", "lab", "status", "model_number", "serial_number", "created_at"]
    list_filter = ["status", "lab"]
    search_fields = ["name", "serial_number", "api_key"]
    readonly_fields = ["api_key", "created_at", "updated_at"]


@admin.register(MachineAttribute)
class MachineAttributeAdmin(admin.ModelAdmin):
    list_display = ["machine", "key", "value"]
    search_fields = ["key", "value"]


@admin.register(MachineLog)
class MachineLogAdmin(admin.ModelAdmin):
    list_display = ["machine", "previous_status", "new_status", "created_at", "created_by"]
    list_filter = ["new_status"]
    readonly_fields = ["created_at"]


@admin.register(MachineReservation)
class MachineReservationAdmin(admin.ModelAdmin):
    list_display = ["machine", "project", "status", "booked_from", "booked_till"]
    list_filter = ["status"]
