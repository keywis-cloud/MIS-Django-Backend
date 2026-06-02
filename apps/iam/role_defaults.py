"""Default IAM codenames per system role name (used when RolePermission rows are missing)."""

from apps.iam.models import Permission

STUDENT_CODENAMES = (
    "labs:read",
    "projects:read",
    "projects:write",
    "projects:order",
    "machines:read",
    "machines:reserve",
    "inventory:read",
    "attendance:read",
)

LAB_MANAGER_EXCLUDED_MODULES = ("BILLING", "SETTINGS", "INVENTORY")
LAB_MANAGER_REQUIRED_MACHINE_CODENAMES = (
    "machines:read",
    "machines:write",
    "machines:reserve",
    "machines:status_log",
)

ROLE_PERMISSION_CODENAMES: dict[str, tuple[str, ...] | None] = {
    "Organisation Admin": None,
    "Lab Manager": None,
    "Student": STUDENT_CODENAMES,
}


def normalize_role_name(role_name: str) -> str:
    """Normalize legacy/display variants to the canonical Student role."""
    normalized = role_name.strip().lower()
    if normalized in {"lab member", "researcher", "student"}:
        return "Student"
    return role_name


def permissions_queryset_for_role(role_name: str):
    role_name = normalize_role_name(role_name)
    spec = ROLE_PERMISSION_CODENAMES.get(role_name)
    if spec is None and role_name == "Organisation Admin":
        return Permission.objects.all()
    if spec is None and role_name == "Lab Manager":
        # Keep the existing broad manager access policy while guaranteeing all
        # machine capabilities regardless of future module/policy tweaks.
        base_permissions = Permission.objects.exclude(module__in=LAB_MANAGER_EXCLUDED_MODULES)
        machine_permissions = Permission.objects.filter(codename__in=LAB_MANAGER_REQUIRED_MACHINE_CODENAMES)
        return Permission.objects.filter(
            pk__in=base_permissions.values("pk")
        ) | Permission.objects.filter(
            pk__in=machine_permissions.values("pk")
        )
    if spec:
        return Permission.objects.filter(codename__in=spec)
    return Permission.objects.none()


def codenames_for_role_name(role_name: str) -> list[str]:
    return list(
        permissions_queryset_for_role(role_name).values_list("codename", flat=True)
    )
