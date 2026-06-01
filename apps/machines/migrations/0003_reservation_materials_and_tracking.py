from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0003_cartitem"),
        ("machines", "0002_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="machinereservation",
            name="approved_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="machinereservation",
            name="auto_cancelled",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="machinereservation",
            name="checked_in_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="machinereservation",
            name="checked_out_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="machinereservation",
            name="approved_by",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="approved_machine_reservations", to="users.user"),
        ),
        migrations.CreateModel(
            name="MachineReservationMaterial",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.DecimalField(decimal_places=4, max_digits=12)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("deleted_at", models.DateTimeField(blank=True, db_index=True, null=True)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="+", to="users.user")),
                ("deleted_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="+", to="users.user")),
                ("updated_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="+", to="users.user")),
                ("inventory_item", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="reservation_materials", to="inventory.inventoryitem")),
                ("machine_reservation", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="materials", to="machines.machinereservation")),
            ],
            options={
                "db_table": "machine_reservation_materials",
            },
        ),
        migrations.AddConstraint(
            model_name="machinereservationmaterial",
            constraint=models.UniqueConstraint(fields=("machine_reservation", "inventory_item"), name="uq_machine_reservation_inventory_item"),
        ),
        migrations.AddConstraint(
            model_name="machinereservationmaterial",
            constraint=models.CheckConstraint(condition=models.Q(("quantity__gt", 0)), name="chk_reservation_material_qty_positive"),
        ),
    ]
