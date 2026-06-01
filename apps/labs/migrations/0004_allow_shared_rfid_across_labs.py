"""Allow the same RFID UID on multiple lab members and labs."""
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("labs", "0003_lab_booking_policy_fields"),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="labuserrfid",
            name="uniq_active_rfid_uid",
        ),
    ]
