from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("labs", "0002_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="lab",
            name="booking_enabled",
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name="lab",
            name="booking_window_end",
            field=models.TimeField(default="18:00"),
        ),
        migrations.AddField(
            model_name="lab",
            name="booking_window_start",
            field=models.TimeField(default="09:00"),
        ),
        migrations.AddField(
            model_name="lab",
            name="no_show_grace_minutes",
            field=models.PositiveIntegerField(default=30),
        ),
        migrations.AddField(
            model_name="lab",
            name="slot_duration_minutes",
            field=models.PositiveIntegerField(default=60),
        ),
    ]
