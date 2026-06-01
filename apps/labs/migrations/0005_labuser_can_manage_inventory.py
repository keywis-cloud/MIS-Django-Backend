from django.db import migrations, models


def grant_inventory_to_existing_lab_managers(apps, schema_editor):
    LabUser = apps.get_model("labs", "LabUser")
    LabUser.objects.filter(
        deleted_at__isnull=True,
        role__name__iexact="Lab Manager",
    ).update(can_manage_inventory=True)


class Migration(migrations.Migration):

    dependencies = [
        ("labs", "0004_allow_shared_rfid_across_labs"),
        ("iam", "0003_merge_lab_member_into_researcher"),
    ]

    operations = [
        migrations.AddField(
            model_name="labuser",
            name="can_manage_inventory",
            field=models.BooleanField(
                default=False,
                help_text="When true, this member may manage lab inventory (set by org admin at invite).",
            ),
        ),
        migrations.RunPython(
            grant_inventory_to_existing_lab_managers,
            migrations.RunPython.noop,
        ),
    ]
