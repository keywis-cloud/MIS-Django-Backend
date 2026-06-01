from apps.iam.models import Role, RolePermission
from apps.iam.role_defaults import permissions_queryset_for_role


DEFAULT_ORG_ROLES = (
    ("Organisation Admin", "Full organisation control including labs and users."),
    ("Lab Manager", "Manage lab members, machines, and bookings; inventory when granted at invite."),
    (
        "Researcher",
        "Standard lab participant: projects, machine bookings, inventory orders, and attendance.",
    ),
)


def seed_system_roles(created_by=None) -> dict[str, Role]:
    """Ensure the three global system roles exist and have default permissions."""
    roles: dict[str, Role] = {}
    for name, description in DEFAULT_ORG_ROLES:
        role, _ = Role.objects.get_or_create(
            name=name,
            defaults={
                "description": description,
                "is_system": True,
                "created_by": created_by,
            },
        )
        if not role.is_system:
            role.is_system = True
            role.save(update_fields=["is_system", "updated_at"])
        permissions = permissions_queryset_for_role(name)
        expected_ids = set(permissions.values_list("pk", flat=True))
        RolePermission.objects.filter(role=role).exclude(
            permission_id__in=expected_ids
        ).delete()
        for permission in permissions:
            RolePermission.objects.get_or_create(
                role=role,
                permission=permission,
                defaults={"created_by": created_by},
            )
        roles[name] = role
    return roles
