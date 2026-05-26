from django.contrib import admin
from apps.projects.models import Project, ProjectUser, ProjectOrder, ProjectOrderLine, ProjectOrderLineReturn


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["title", "lab", "status", "priority", "start_date", "end_date"]
    list_filter = ["status", "priority"]
    search_fields = ["title"]


@admin.register(ProjectOrder)
class ProjectOrderAdmin(admin.ModelAdmin):
    list_display = ["number", "project", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["number"]


@admin.register(ProjectOrderLine)
class ProjectOrderLineAdmin(admin.ModelAdmin):
    list_display = ["project_order", "inventory_item", "quantity", "fulfilled_qty"]
