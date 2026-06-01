# Seed the three global system roles on fresh databases.

from django.db import migrations


CANONICAL_ROLES = (
    ("Organisation Admin", "Full organisation control including labs and users."),
    ("Lab Manager", "Manage lab members, machines, and bookings; inventory when granted at invite."),
    (
        "Researcher",
        "Standard lab participant: projects, machine bookings, inventory orders, and attendance.",
    ),
)


def seed_roles(apps, schema_editor):
    Role = apps.get_model("iam", "Role")
    for name, description in CANONICAL_ROLES:
        Role.objects.get_or_create(
            name=name,
            defaults={"description": description, "is_system": True},
        )


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("iam", "0005_role_remove_organisation"),
    ]

    operations = [
        migrations.RunPython(seed_roles, noop_reverse),
    ]
