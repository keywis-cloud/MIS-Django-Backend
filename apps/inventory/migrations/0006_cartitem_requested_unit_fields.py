from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0005_alter_itemunitconversion_created_at_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="cartitem",
            name="requested_quantity",
            field=models.DecimalField(
                blank=True,
                decimal_places=4,
                help_text="Quantity entered by the requester (may use a different unit).",
                max_digits=12,
                null=True,
            ),
        ),
        migrations.AddField(
            model_name="cartitem",
            name="requested_unit",
            field=models.ForeignKey(
                blank=True,
                help_text=None,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="cart_item_requests",
                to="inventory.itemunit",
            ),
        ),
        migrations.AlterField(
            model_name="cartitem",
            name="cart_quantity",
            field=models.DecimalField(
                decimal_places=4,
                help_text="Quantity in the inventory item's stock unit.",
                max_digits=12,
            ),
        ),
    ]
