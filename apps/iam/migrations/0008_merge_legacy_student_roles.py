from django.db import migrations


LEGACY_STUDENT_ROLE_NAMES = ("Researcher", "Lab Member")
CANONICAL_STUDENT_ROLE_NAME = "Student"


def merge_legacy_student_roles(apps, schema_editor):
    Role = apps.get_model("iam", "Role")
    RolePermission = apps.get_model("iam", "RolePermission")
    LabUser = apps.get_model("labs", "LabUser")
    OrganisationInvite = apps.get_model("organisations", "OrganisationInvite")

    student_role = Role.objects.filter(name=CANONICAL_STUDENT_ROLE_NAME).first()
    legacy_roles = list(Role.objects.filter(name__in=LEGACY_STUDENT_ROLE_NAMES).order_by("id"))

    if not legacy_roles:
        return

    if student_role is None:
        primary_legacy_role = legacy_roles[0]
        primary_legacy_role.name = CANONICAL_STUDENT_ROLE_NAME
        primary_legacy_role.is_system = True
        primary_legacy_role.save(update_fields=["name", "is_system", "updated_at"])
        student_role = primary_legacy_role
        legacy_roles = [role for role in legacy_roles if role.id != student_role.id]

    for legacy_role in legacy_roles:
        LabUser.objects.filter(role=legacy_role).update(role=student_role)
        OrganisationInvite.objects.filter(role=legacy_role).update(role=student_role)

        for role_permission in RolePermission.objects.filter(role=legacy_role).iterator():
            RolePermission.objects.get_or_create(
                role=student_role,
                permission=role_permission.permission,
                defaults={"created_by": role_permission.created_by},
            )
        RolePermission.objects.filter(role=legacy_role).delete()
        legacy_role.delete()


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("iam", "0007_alter_role_options"),
    ]

    operations = [
        migrations.RunPython(merge_legacy_student_roles, noop_reverse),
    ]

