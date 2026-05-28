from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="UserNotification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200)),
                ("message", models.TextField()),
                ("type", models.CharField(choices=[("BOOKING_REQUEST", "BOOKING_REQUEST"), ("BOOKING_APPROVED", "BOOKING_APPROVED"), ("BOOKING_REJECTED", "BOOKING_REJECTED"), ("BOOKING_CANCELLED", "BOOKING_CANCELLED"), ("SLOT_OPEN", "SLOT_OPEN"), ("INVENTORY_ALERT", "INVENTORY_ALERT"), ("GENERAL", "GENERAL")], default="GENERAL", max_length=30)),
                ("action_url", models.TextField(blank=True, null=True)),
                ("metadata", models.JSONField(blank=True, default=dict)),
                ("is_read", models.BooleanField(default=False)),
                ("read_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="notifications", to="users.user")),
            ],
            options={
                "db_table": "user_notifications",
                "ordering": ["-created_at"],
            },
        ),
        migrations.AddIndex(
            model_name="usernotification",
            index=models.Index(fields=["user", "is_read"], name="idx_user_notifications_unread"),
        ),
        migrations.AddIndex(
            model_name="usernotification",
            index=models.Index(fields=["created_at"], name="idx_user_notifications_created"),
        ),
    ]
