# Drop per-organisation scoping from roles after data consolidation.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("iam", "0004_global_system_roles"),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="role",
            name="uq_role_org_name",
        ),
        migrations.RemoveField(
            model_name="role",
            name="organisation",
        ),
        migrations.AlterField(
            model_name="role",
            name="name",
            field=models.CharField(max_length=100, unique=True),
        ),
    ]
