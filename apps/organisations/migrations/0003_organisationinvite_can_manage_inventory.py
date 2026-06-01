from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("organisations", "0002_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="organisationinvite",
            name="can_manage_inventory",
            field=models.BooleanField(
                default=False,
                help_text="For Lab Manager invites: grant inventory management when accepted.",
            ),
        ),
    ]
