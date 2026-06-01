"""
IAM models: Roles, Permissions, RolePermissions.
Roles are global system templates (Organisation Admin, Lab Manager, Researcher).
Permissions are globally seeded by the system.
"""
from django.db import models
from apps.core.models import AuditedModel


class PermissionModule(models.TextChoices):
    INVENTORY = "INVENTORY"
    MACHINES = "MACHINES"
    PROJECTS = "PROJECTS"
    LABS = "LABS"
    USERS = "USERS"
    ATTENDANCE = "ATTENDANCE"
    BILLING = "BILLING"
    REPORTS = "REPORTS"
    SETTINGS = "SETTINGS"


class Permission(models.Model):
    """
    System-seeded fine-grained permissions.
    Codename format: 'module:action' e.g. 'inventory:write', 'machines:reserve'
    """

    codename = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    module = models.CharField(max_length=30, choices=PermissionModule.choices)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "permissions"
        ordering = ["module", "codename"]

    def __str__(self):
        return self.codename


class Role(AuditedModel):
    """
    Global security role template.
    Exactly three system roles are seeded; is_system=True roles cannot be deleted.
    """

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)
    is_system = models.BooleanField(
        default=False,
        help_text="System roles are auto-seeded and cannot be deleted.",
    )

    class Meta:
        db_table = "roles"
        ordering = ["name"]

    def __str__(self):
        return self.name


class RolePermission(models.Model):
    """Many-to-many link between Roles and Permissions."""

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        "users.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    class Meta:
        db_table = "role_permissions"
        constraints = [
            models.UniqueConstraint(
                fields=["role", "permission"],
                name="uq_role_permission",
            )
        ]

    def __str__(self):
        return f"{self.role} -> {self.permission}"
