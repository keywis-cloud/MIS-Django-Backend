"""Merge legacy Lab Member system role into Researcher."""

from django.db import migrations


def merge_lab_member_roles(apps, schema_editor):
    Role = apps.get_model("iam", "Role")
    RolePermission = apps.get_model("iam", "RolePermission")
    LabUser = apps.get_model("labs", "LabUser")

    for lab_member_role in Role.objects.filter(name="Lab Member"):
        org_id = lab_member_role.organisation_id
        researcher_role, _ = Role.objects.get_or_create(
            organisation_id=org_id,
            name="Researcher",
            defaults={
                "description": (
                    "Standard lab participant: projects, machine bookings, "
                    "inventory orders, and attendance."
                ),
                "is_system": True,
                "created_by_id": lab_member_role.created_by_id,
            },
        )
        LabUser.objects.filter(role_id=lab_member_role.id).update(role_id=researcher_role.id)
        RolePermission.objects.filter(role_id=lab_member_role.id).delete()
        lab_member_role.delete()


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("iam", "0002_initial"),
        ("labs", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(merge_lab_member_roles, noop_reverse),
    ]
