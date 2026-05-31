"""Default IAM codenames per system role name (used when RolePermission rows are missing)."""

from apps.iam.models import Permission

LAB_MEMBER_CODENAMES = (
    "labs:read",
    "projects:read",
    "machines:read",
    "inventory:read",
    "attendance:read",
)

RESEARCHER_CODENAMES = (
    "labs:read",
    "projects:read",
    "projects:write",
    "projects:order",
    "machines:read",
    "machines:reserve",
    "inventory:read",
    "attendance:read",
)

LAB_MANAGER_EXCLUDED_MODULES = ("BILLING", "SETTINGS")

ROLE_PERMISSION_CODENAMES: dict[str, tuple[str, ...] | None] = {
    "Organisation Admin": None,
    "Lab Manager": None,
    "Lab Member": LAB_MEMBER_CODENAMES,
    "Researcher": RESEARCHER_CODENAMES,
}


def permissions_queryset_for_role(role_name: str):
    spec = ROLE_PERMISSION_CODENAMES.get(role_name)
    if spec is None and role_name == "Organisation Admin":
        return Permission.objects.all()
    if spec is None and role_name == "Lab Manager":
        return Permission.objects.exclude(module__in=LAB_MANAGER_EXCLUDED_MODULES)
    if spec:
        return Permission.objects.filter(codename__in=spec)
    return Permission.objects.none()


def codenames_for_role_name(role_name: str) -> list[str]:
    return list(
        permissions_queryset_for_role(role_name).values_list("codename", flat=True)
    )
