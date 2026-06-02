"""
Inventory domain models:
  - ItemCategory (hierarchical, lab-scoped)
  - ItemUnit (lab-scoped — fixes global unique constraint)
  - InventoryItem (no hardcoded defaults — fixes lab_id=1 and qty=50)
  - ItemAttribute (EAV for CAS numbers, grades, etc.)
  - InventoryMovement (append-only ledger)
"""
from django.db import models
from apps.core.models import AuditedModel


class InventoryItemType(models.TextChoices):
    REUSABLE = "REUSABLE"
    CONSUMABLE = "CONSUMABLE"


class InventoryMovementType(models.TextChoices):
    IN = "IN"
    OUT = "OUT"
    ADJUST = "ADJUST"


class ItemCategory(AuditedModel):
    """
    Hierarchical category tree for inventory items.
    Lab-scoped (no DEFAULT lab_id=1).
    """

    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="item_categories")
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="children",
    )
    name = models.CharField(max_length=200)

    class Meta:
        db_table = "item_categories"
        constraints = [
            models.UniqueConstraint(
                fields=["lab", "name"],
                name="uq_category_name_lab",
            )
        ]

    def __str__(self):
        return self.name


class ItemUnit(AuditedModel):
    """
    Measurement unit scoped to a lab.
    Fixes the original global UNIQUE on name/symbol that broke multi-tenancy.
    """

    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="item_units")
    name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=20)

    class Meta:
        db_table = "item_units"
        constraints = [
            models.UniqueConstraint(
                fields=["lab", "name"],
                name="uniq_item_units_lab_name",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.UniqueConstraint(
                fields=["lab", "symbol"],
                name="uniq_item_units_lab_symbol",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.symbol})"


class ItemUnitConversion(AuditedModel):
    """
    Converts between two units in the same lab.
    Stored quantity in to_unit = from_quantity * factor.
    Example: g → kg uses factor 0.001 (400 g * 0.001 = 0.4 kg).
    """

    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="unit_conversions")
    from_unit = models.ForeignKey(
        ItemUnit,
        on_delete=models.CASCADE,
        related_name="conversions_from",
    )
    to_unit = models.ForeignKey(
        ItemUnit,
        on_delete=models.CASCADE,
        related_name="conversions_to",
    )
    factor = models.DecimalField(
        max_digits=18,
        decimal_places=10,
        help_text="Multiply quantity in from_unit by this factor to get to_unit.",
    )

    class Meta:
        db_table = "item_unit_conversions"
        constraints = [
            models.UniqueConstraint(
                fields=["lab", "from_unit", "to_unit"],
                name="uq_lab_unit_conversion",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.CheckConstraint(
                condition=models.Q(factor__gt=0),
                name="chk_unit_conversion_factor_positive",
            ),
        ]

    def __str__(self):
        return f"{self.from_unit.symbol}→{self.to_unit.symbol} ×{self.factor}"


class InventoryItem(AuditedModel):
    """
    Stock item in a lab.
    Fixes: no DEFAULT lab_id=1, quantity defaults to 0 (not 50), threshold to 0 (not 10).
    SKU unique per-lab only (partial index, not global).
    """

    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="inventory_items")
    category = models.ForeignKey(
        ItemCategory,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="items",
    )
    unit = models.ForeignKey(ItemUnit, on_delete=models.PROTECT, related_name="items")
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    type = models.CharField(max_length=20, choices=InventoryItemType.choices)
    quantity = models.DecimalField(max_digits=12, decimal_places=4, default=0)  # Fixed: was 50
    threshold = models.DecimalField(max_digits=12, decimal_places=4, default=0)  # Fixed: was 10
    image_url = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "inventory_items"
        constraints = [
            models.UniqueConstraint(
                fields=["lab", "sku"],
                name="idx_unique_lab_sku_active",
                condition=models.Q(deleted_at__isnull=True),
            )
        ]

    def __str__(self):
        return f"{self.sku} - {self.name}"

    @property
    def is_below_threshold(self):
        return self.quantity < self.threshold


class ItemAttribute(AuditedModel):
    """EAV for item custom metadata (CAS numbers, material grades, etc.)."""

    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name="attributes")
    key = models.CharField(max_length=200)
    value = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "item_attributes"
        constraints = [
            models.UniqueConstraint(
                fields=["item", "key"],
                name="uq_item_attr_key",
            )
        ]

    def __str__(self):
        return f"{self.item.sku}: {self.key}={self.value}"


class InventoryMovement(models.Model):
    """
    Append-only stock ledger — immutable audit trail.
    No soft-delete; once recorded, movements cannot be removed.
    """

    item = models.ForeignKey(InventoryItem, on_delete=models.PROTECT, related_name="movements")
    type = models.CharField(max_length=10, choices=InventoryMovementType.choices)
    quantity = models.DecimalField(max_digits=12, decimal_places=4)
    note = models.TextField(null=True, blank=True)
    reference = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        "users.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="inventory_movements",
    )

    class Meta:
        db_table = "inventory_movements"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["item", "created_at"], name="idx_inv_movements_item"),
        ]

    def __str__(self):
        return f"{self.type} {self.quantity} x {self.item.sku}"


class CartItem(AuditedModel):
    """User cart item for the previous MIS inventory checkout workflow."""

    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="cart_items")
    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="cart_items")
    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name="cart_items")
    cart_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        help_text="Quantity in the inventory item's stock unit.",
    )
    requested_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Quantity entered by the requester (may use a different unit).",
    )
    requested_unit = models.ForeignKey(
        ItemUnit,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="cart_item_requests",
    )
    return_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "cart_items"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "lab", "item"],
                name="uq_active_cart_item",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.CheckConstraint(condition=models.Q(cart_quantity__gt=0), name="chk_cart_quantity_positive"),
        ]

    def __str__(self):
        return f"{self.user_id}: {self.cart_quantity} x {self.item.sku}"
