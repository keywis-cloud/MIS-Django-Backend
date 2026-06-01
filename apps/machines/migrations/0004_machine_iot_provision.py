"""Setup codes for installer provisioning and reader last-seen tracking."""

import secrets

from django.db import migrations, models


def backfill_setup_codes(apps, schema_editor):
    Machine = apps.get_model("machines", "Machine")
    for machine in Machine.objects.all():
        if machine.setup_code:
            continue
        for _ in range(32):
            code = secrets.token_hex(4).upper()
            if not Machine.objects.filter(setup_code=code).exists():
                machine.setup_code = code
                machine.save(update_fields=["setup_code"])
                break


class Migration(migrations.Migration):

    dependencies = [
        ("machines", "0003_reservation_materials_and_tracking"),
    ]

    operations = [
        migrations.AddField(
            model_name="machine",
            name="last_iot_seen_at",
            field=models.DateTimeField(
                blank=True,
                help_text="Last successful IoT status poll or card consume from the reader.",
                null=True,
            ),
        ),
        migrations.AddField(
            model_name="machine",
            name="setup_code",
            field=models.CharField(
                blank=True,
                db_index=True,
                help_text="One-time installer code for ESP32 provisioning (not shown to lab managers).",
                max_length=12,
                null=True,
            ),
        ),
        migrations.RunPython(backfill_setup_codes, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="machine",
            name="setup_code",
            field=models.CharField(
                blank=True,
                db_index=True,
                help_text="One-time installer code for ESP32 provisioning (not shown to lab managers).",
                max_length=12,
                unique=True,
            ),
        ),
    ]
