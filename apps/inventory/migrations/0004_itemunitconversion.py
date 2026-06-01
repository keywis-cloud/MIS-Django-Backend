# Generated manually for unit conversion support

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("labs", "0005_labuser_can_manage_inventory"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("inventory", "0003_cartitem"),
    ]

    operations = [
        migrations.CreateModel(
            name="ItemUnitConversion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                (
                    "factor",
                    models.DecimalField(
                        decimal_places=10,
                        help_text="Multiply quantity in from_unit by this factor to get to_unit.",
                        max_digits=18,
                    ),
                ),
                (
                    "created_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="+",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "deleted_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="+",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "from_unit",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="conversions_from",
                        to="inventory.itemunit",
                    ),
                ),
                (
                    "lab",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="unit_conversions",
                        to="labs.lab",
                    ),
                ),
                (
                    "to_unit",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="conversions_to",
                        to="inventory.itemunit",
                    ),
                ),
                (
                    "updated_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="+",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "db_table": "item_unit_conversions",
            },
        ),
        migrations.AddConstraint(
            model_name="itemunitconversion",
            constraint=models.UniqueConstraint(
                condition=models.Q(("deleted_at__isnull", True)),
                fields=("lab", "from_unit", "to_unit"),
                name="uq_lab_unit_conversion",
            ),
        ),
        migrations.AddConstraint(
            model_name="itemunitconversion",
            constraint=models.CheckConstraint(
                condition=models.Q(("factor__gt", 0)),
                name="chk_unit_conversion_factor_positive",
            ),
        ),
    ]
