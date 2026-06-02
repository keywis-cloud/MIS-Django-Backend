"""
Projects domain models:
  - Project
  - ProjectUser (fixed: now has id PK + full audit trail)
  - ProjectOrder (procurement orders)
  - ProjectOrderLine
  - ProjectOrderLineReturn (fixed: now has full audit trail)
"""
import uuid
from django.db import models
from apps.core.models import AuditedModel


class ProjectPriority(models.TextChoices):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very high"


class ProjectStatus(models.TextChoices):
    ACTIVE = "ACTIVE"
    ON_HOLD = "ON_HOLD"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class ProjectOrderStatus(models.TextChoices):
    NEW = "NEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    FULFILLED = "FULFILLED"
    PARTIALLY_FULFILLED = "PARTIALLY_FULFILLED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"


class Project(AuditedModel):
    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="projects")
    title = models.CharField(max_length=300)
    description = models.TextField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=ProjectPriority.choices, default=ProjectPriority.MEDIUM)
    status = models.CharField(max_length=20, choices=ProjectStatus.choices, default=ProjectStatus.ACTIVE)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "projects"
        indexes = [
            models.Index(
                fields=["lab"],
                name="idx_projects_lab",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.Index(
                fields=["lab", "status"],
                name="idx_projects_status",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]

    def __str__(self):
        return self.title


class ProjectUser(models.Model):
    """
    Project team membership.
    Fixed: now has id PK + full audit trail (was composite PK only).
    """

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="project_users")
    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="project_memberships")
    is_owner = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        "users.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        "users.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    class Meta:
        db_table = "project_users"
        constraints = [
            models.UniqueConstraint(fields=["project", "user"], name="uq_project_user")
        ]


class ProjectOrder(AuditedModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="orders")
    number = models.CharField(max_length=12, unique=True)  # e.g. ORD-0000001
    status = models.CharField(max_length=25, choices=ProjectOrderStatus.choices, default=ProjectOrderStatus.NEW)
    notes = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "project_orders"
        indexes = [
            models.Index(
                fields=["project"],
                name="idx_project_orders_project",
                condition=models.Q(deleted_at__isnull=True),
            )
        ]

    def __str__(self):
        return self.number

    def save(self, *args, **kwargs):
        if not self.number:
            last = ProjectOrder.objects.order_by("-pk").first()
            next_num = (last.pk + 1) if last else 1
            self.number = f"ORD-{next_num:07d}"
        super().save(*args, **kwargs)


class ProjectOrderLine(AuditedModel):
    project_order = models.ForeignKey(ProjectOrder, on_delete=models.CASCADE, related_name="lines")
    inventory_item = models.ForeignKey("inventory.InventoryItem", on_delete=models.PROTECT, related_name="order_lines")
    quantity = models.DecimalField(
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
        "inventory.ItemUnit",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="order_line_requests",
    )
    fulfilled_qty = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    unit_price = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)

    class Meta:
        db_table = "project_order_lines"
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="chk_order_line_qty_positive")
        ]


class ProjectOrderLineReturn(models.Model):
    """
    Returns of reusable items back to inventory.
    Fixed: now has full audit trail (was missing).
    """

    project_order_line = models.ForeignKey(ProjectOrderLine, on_delete=models.PROTECT, related_name="returns")
    returned_quantity = models.DecimalField(max_digits=12, decimal_places=4)
    returned_at = models.DateTimeField(auto_now_add=True)
    returned_by = models.ForeignKey("users.User", on_delete=models.PROTECT, related_name="returns")
    notes = models.TextField(null=True, blank=True)
    # Full audit trail (fixed)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        "users.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        "users.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        "users.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    class Meta:
        db_table = "project_order_line_returns"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(returned_quantity__gt=0), name="chk_return_qty_positive"
            )
        ]
