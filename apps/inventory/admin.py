from django.contrib import admin
from apps.inventory.models import ItemCategory, ItemUnit, InventoryItem, ItemAttribute, InventoryMovement


@admin.register(ItemCategory)
class ItemCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "lab", "parent", "created_at"]
    search_fields = ["name"]


@admin.register(ItemUnit)
class ItemUnitAdmin(admin.ModelAdmin):
    list_display = ["name", "symbol", "lab", "created_at"]
    search_fields = ["name", "symbol"]


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ["sku", "name", "lab", "type", "quantity", "threshold", "is_active"]
    list_filter = ["type", "is_active", "lab"]
    search_fields = ["name", "sku"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(ItemAttribute)
class ItemAttributeAdmin(admin.ModelAdmin):
    list_display = ["item", "key", "value"]


@admin.register(InventoryMovement)
class InventoryMovementAdmin(admin.ModelAdmin):
    list_display = ["item", "type", "quantity", "created_at", "created_by"]
    list_filter = ["type"]
    readonly_fields = ["created_at"]
