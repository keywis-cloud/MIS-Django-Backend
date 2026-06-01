# Consolidate per-org roles into three global system roles (data only).

from django.db import migrations, models


CANONICAL_ROLES = (
    ("Organisation Admin", "Full organisation control including labs and users."),
    ("Lab Manager", "Manage lab members, machines, and bookings; inventory when granted at invite."),
    (
        "Researcher",
        "Standard lab participant: projects, machine bookings, inventory orders, and attendance.",
    ),
)

ROLE_NAME_ALIASES = {
    "Org Admin": "Organisation Admin",
    "Lab Member": "Researcher",
}


def _repoint_role_references(apps, canonical_id, duplicate_id):
    RolePermission = apps.get_model("iam", "RolePermission")
    LabUser = apps.get_model("labs", "LabUser")
    OrganisationInvite = apps.get_model("organisations", "OrganisationInvite")

    LabUser.objects.filter(role_id=duplicate_id).update(role_id=canonical_id)
    OrganisationInvite.objects.filter(role_id=duplicate_id).update(role_id=canonical_id)

    for permission_id in RolePermission.objects.filter(role_id=duplicate_id).values_list(
        "permission_id", flat=True
    ):
        RolePermission.objects.get_or_create(
            role_id=canonical_id,
            permission_id=permission_id,
        )
    RolePermission.objects.filter(role_id=duplicate_id).delete()


def consolidate_global_roles(apps, schema_editor):
    Role = apps.get_model("iam", "Role")

    for old_name, new_name in ROLE_NAME_ALIASES.items():
        Role.objects.filter(name=old_name).update(name=new_name)

    canonical_ids = {}
    for name, description in CANONICAL_ROLES:
        rows = list(Role.objects.filter(name=name).order_by("id"))
        if rows:
            canonical_id = rows[0].id
            Role.objects.filter(pk=canonical_id).update(
                description=description,
                is_system=True,
            )
            duplicate_ids = [row.id for row in rows[1:]]
        else:
            # Fresh DBs seed roles in 0006 after organisation_id is removed.
            continue

        canonical_ids[name] = canonical_id
        for duplicate_id in duplicate_ids:
            _repoint_role_references(apps, canonical_id, duplicate_id)
            Role.objects.filter(pk=duplicate_id).delete()

    if not canonical_ids:
        return

    fallback_id = canonical_ids["Researcher"]
    for role in Role.objects.exclude(pk__in=canonical_ids.values()):
        _repoint_role_references(apps, fallback_id, role.pk)
        role.delete()


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("iam", "0003_merge_lab_member_into_researcher"),
        ("labs", "0002_initial"),
        ("organisations", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(consolidate_global_roles, noop_reverse, atomic=False),
    ]
