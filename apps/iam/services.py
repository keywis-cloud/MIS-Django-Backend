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


def ensure_default_roles(organisation_id: int, created_by=None) -> None:
    for name, description in DEFAULT_ORG_ROLES:
        role, _ = Role.objects.get_or_create(
            organisation_id=organisation_id,
            name=name,
            defaults={
                "description": description,
                "is_system": True,
                "created_by": created_by,
            },
        )
        permissions = permissions_queryset_for_role(name)
        expected_ids = set(permissions.values_list("pk", flat=True))
        if role.is_system:
            RolePermission.objects.filter(role=role).exclude(
                permission_id__in=expected_ids
            ).delete()
        for permission in permissions:
            RolePermission.objects.get_or_create(
                role=role,
                permission=permission,
                defaults={"created_by": created_by},
            )
