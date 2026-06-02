from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("machines", "0006_reservation_material_requested_unit"),
    ]

    operations = [
        migrations.AddField(
            model_name="machine",
            name="mode",
            field=models.CharField(
                choices=[("MACHINE", "MACHINE"), ("ATTENDANCE", "ATTENDANCE")],
                db_index=True,
                default="MACHINE",
                help_text="MACHINE requires booking policy; ATTENDANCE records attendance only.",
                max_length=20,
            ),
        ),
    ]
