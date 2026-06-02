from decimal import Decimal

from django.test import TestCase

from apps.inventory.bulk_services import bulk_create_items, bulk_delete_items, bulk_update_items
from apps.inventory.models import (
    InventoryItem,
    InventoryItemType,
    InventoryMovement,
    InventoryMovementType,
    ItemCategory,
    ItemUnit,
    ItemUnitConversion,
)
from apps.inventory.request_units import resolve_stock_quantity
from apps.inventory.services import ensure_default_units_for_lab
from apps.labs.models import Lab
from apps.organisations.models import Organisation


class InventoryBulkAndUnitTests(TestCase):
    def setUp(self):
        self.org = Organisation.objects.create(name="Test Org", slug="test-org-inv")
        self.lab = Lab.objects.create(organisation=self.org, name="Main Lab")

        # Ensure default units exist (including Nos after our change).
        ensure_default_units_for_lab(self.lab)

        self.nos = ItemUnit.objects.get(lab=self.lab, symbol__iexact="nos")
        self.pcs = ItemUnit.objects.filter(lab=self.lab, symbol__iexact="pcs").first()

        # Category required by bulk item creation.
        self.category = ItemCategory.objects.create(lab=self.lab, name="Demo Category")

        # Create conversions between pcs and nos (factor 1) if pcs exists.
        if self.pcs:
            for from_unit, to_unit in ((self.pcs, self.nos), (self.nos, self.pcs)):
                ItemUnitConversion.objects.get_or_create(
                    lab=self.lab,
                    from_unit=from_unit,
                    to_unit=to_unit,
                    defaults={"factor": Decimal("1")},
                )

    def test_seed_default_units_includes_nos(self):
        self.assertTrue(ItemUnit.objects.filter(lab=self.lab, symbol__iexact="nos").exists())

    def test_bulk_create_items_creates_inventory_movements(self):
        user = None
        # Bulk creation expects created_by for audit fields; allow None user in tests.
        payload = [
            {
                "name": "Test Item",
                "sku": "INV-TEST-001",
                "type": InventoryItemType.REUSABLE,
                "unit": self.nos.id,
                "category": self.category.id,
                "description": "x",
                "image_url": "",
                "threshold": Decimal("0"),
                "quantity": Decimal("10"),
                "is_active": True,
            }
        ]
        result = bulk_create_items(self.lab, payload, user=user)

        self.assertEqual(result["created"], 1)
        item = InventoryItem.objects.get(lab=self.lab, sku="INV-TEST-001")
        self.assertEqual(item.quantity, Decimal("10"))
        self.assertTrue(
            InventoryMovement.objects.filter(item=item, type=InventoryMovementType.IN).exists()
        )

    def test_bulk_update_items_quantity_creates_adjust_movement(self):
        user = None
        item = InventoryItem.objects.create(
            lab=self.lab,
            category=self.category,
            unit=self.nos,
            name="Test Item",
            sku="INV-TEST-002",
            type=InventoryItemType.REUSABLE,
            quantity=Decimal("5"),
            threshold=Decimal("0"),
            created_by=user,
        )

        update_payload = [{"id": item.id, "quantity": Decimal("8")}]
        bulk_update_items(self.lab, update_payload, user=user)

        item.refresh_from_db()
        self.assertEqual(item.quantity, Decimal("8"))
        self.assertTrue(
            InventoryMovement.objects.filter(
                item=item, type=InventoryMovementType.ADJUST, reference="bulk-update"
            ).exists()
        )

    def test_bulk_delete_items_soft_deletes(self):
        user = None
        item = InventoryItem.objects.create(
            lab=self.lab,
            category=self.category,
            unit=self.nos,
            name="Test Item",
            sku="INV-TEST-003",
            type=InventoryItemType.REUSABLE,
            quantity=Decimal("1"),
            threshold=Decimal("0"),
            created_by=user,
        )
        bulk_delete_items(self.lab, [item.id], user=user)

        item.refresh_from_db()
        self.assertIsNotNone(item.deleted_at)

    def test_resolve_stock_quantity_converts_between_units(self):
        if not self.pcs:
            self.skipTest("pcs unit not present in this lab.")

        item = InventoryItem.objects.create(
            lab=self.lab,
            category=self.category,
            unit=self.pcs,
            name="Test Item",
            sku="INV-TEST-004",
            type=InventoryItemType.REUSABLE,
            quantity=Decimal("20"),
            threshold=Decimal("0"),
            created_by=None,
        )

        stock_qty, req_qty, req_unit_id = resolve_stock_quantity(
            item, Decimal("10"), self.nos.id
        )
        self.assertEqual(req_qty, Decimal("10"))
        # With factor 1, 10 nos should equal 10 pcs.
        self.assertEqual(stock_qty, Decimal("10"))
        self.assertEqual(req_unit_id, self.nos.id)

