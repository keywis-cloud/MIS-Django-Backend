# Generated manually for booking unit display

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0004_itemunitconversion"),
        ("machines", "0005_alter_machinereservationmaterial_created_at_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="machinereservationmaterial",
            name="requested_quantity",
            field=models.DecimalField(
                blank=True,
                decimal_places=4,
                help_text="Quantity entered by the requester (may differ unit).",
                max_digits=12,
                null=True,
            ),
        ),
        migrations.AddField(
            model_name="machinereservationmaterial",
            name="requested_unit",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="reservation_material_requests",
                to="inventory.itemunit",
            ),
        ),
        migrations.AlterField(
            model_name="machinereservationmaterial",
            name="quantity",
            field=models.DecimalField(
                decimal_places=4,
                help_text="Quantity in the inventory item's stock unit.",
                max_digits=12,
            ),
        ),
    ]
