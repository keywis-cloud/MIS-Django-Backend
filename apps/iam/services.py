from apps.iam.models import Role


DEFAULT_ORG_ROLES = (
    ("Organisation Admin", "Full organisation control including labs and users."),
    ("Lab Manager", "Manage lab members, machines, bookings, and inventory."),
    ("Lab Member", "Standard lab access for booking and project work."),
)


def ensure_default_roles(organisation_id: int, created_by=None) -> None:
    for name, description in DEFAULT_ORG_ROLES:
        Role.objects.get_or_create(
            organisation_id=organisation_id,
            name=name,
            defaults={
                "description": description,
                "is_system": True,
                "created_by": created_by,
            },
        )
