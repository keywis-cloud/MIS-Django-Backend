"""Bulk create, update, and delete inventory items for lab managers."""
from decimal import Decimal, InvalidOperation

from django.db import transaction

from apps.inventory.models import (
    InventoryItem,
    InventoryMovement,
    InventoryMovementType,
    ItemCategory,
    ItemUnit,
)
from apps.labs.models import Lab


def _parse_decimal(value, field_name: str):
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValueError(f"Invalid {field_name}.")


def _resolve_unit(lab: Lab, row: dict) -> ItemUnit | None:
    unit_id = row.get("unit") or row.get("unit_id")
    unit_symbol = (row.get("unit_symbol") or "").strip()
    if unit_id:
        return ItemUnit.objects.filter(pk=unit_id, lab=lab, deleted_at__isnull=True).first()
    if unit_symbol:
        return ItemUnit.objects.filter(
            lab=lab, symbol__iexact=unit_symbol, deleted_at__isnull=True
        ).first()
    return None


def _resolve_category(lab: Lab, row: dict) -> ItemCategory | None:
    category_id = row.get("category") or row.get("category_id")
    if not category_id:
        return None
    return ItemCategory.objects.filter(pk=category_id, lab=lab).first()


def validate_bulk_create_row(lab: Lab, row: dict, *, row_index: int) -> tuple[dict | None, list[str]]:
    errors = []
    name = (row.get("name") or "").strip()
    sku = (row.get("sku") or "").strip()
    item_type = (row.get("type") or "").strip().upper()

    if not name:
        errors.append("name is required.")
    if not sku:
        errors.append("sku is required.")
    if item_type not in ("REUSABLE", "CONSUMABLE"):
        errors.append("type must be REUSABLE or CONSUMABLE.")

    unit = _resolve_unit(lab, row)
    if not unit:
        errors.append("unit is required (unit id or unit_symbol).")

    if InventoryItem.objects.filter(lab=lab, sku=sku, deleted_at__isnull=True).exists():
        errors.append(f"SKU '{sku}' already exists in this lab.")

    category = _resolve_category(lab, row)
    if (row.get("category") or row.get("category_id")) and not category:
        errors.append("category not found in this lab.")

    quantity = Decimal("0")
    if row.get("quantity") not in (None, ""):
        try:
            quantity = _parse_decimal(row.get("quantity"), "quantity")
            if quantity < 0:
                errors.append("quantity cannot be negative.")
        except ValueError as exc:
            errors.append(str(exc))

    threshold = Decimal("0")
    if row.get("threshold") not in (None, ""):
        try:
            threshold = _parse_decimal(row.get("threshold"), "threshold")
            if threshold < 0:
                errors.append("threshold cannot be negative.")
        except ValueError as exc:
            errors.append(str(exc))

    if errors:
        return None, errors

    return {
        "name": name,
        "sku": sku,
        "type": item_type,
        "unit": unit,
        "category": category,
        "description": row.get("description") or "",
        "image_url": row.get("image_url") or "",
        "threshold": threshold,
        "quantity": quantity,
        "is_active": row.get("is_active", True) is not False,
    }, []


def validate_bulk_update_row(lab: Lab, row: dict, *, row_index: int) -> tuple[tuple[InventoryItem, dict] | None, list[str]]:
    errors = []
    item_id = row.get("id")
    if not item_id:
        errors.append("id is required for update.")
        return None, errors

    item = InventoryItem.objects.filter(pk=item_id, lab=lab, deleted_at__isnull=True).first()
    if not item:
        errors.append(f"Item {item_id} not found.")
        return None, errors

    updates = {}

    if "name" in row and row["name"]:
        updates["name"] = str(row["name"]).strip()
    if "sku" in row and row["sku"]:
        new_sku = str(row["sku"]).strip()
        if (
            InventoryItem.objects.filter(lab=lab, sku=new_sku, deleted_at__isnull=True)
            .exclude(pk=item.pk)
            .exists()
        ):
            errors.append(f"SKU '{new_sku}' already exists.")
        else:
            updates["sku"] = new_sku
    if "type" in row and row["type"]:
        item_type = str(row["type"]).strip().upper()
        if item_type not in ("REUSABLE", "CONSUMABLE"):
            errors.append("type must be REUSABLE or CONSUMABLE.")
        else:
            updates["type"] = item_type
    if "unit" in row or "unit_id" in row or "unit_symbol" in row:
        unit = _resolve_unit(lab, row)
        if not unit:
            errors.append("unit not found in this lab.")
        else:
            updates["unit"] = unit
    if "category" in row or "category_id" in row:
        cat = _resolve_category(lab, row)
        cat_id = row.get("category") or row.get("category_id")
        if cat_id and not cat:
            errors.append("category not found in this lab.")
        else:
            updates["category"] = cat
    if "description" in row:
        updates["description"] = row.get("description") or ""
    if "image_url" in row:
        updates["image_url"] = row.get("image_url") or ""
    if "is_active" in row:
        updates["is_active"] = bool(row["is_active"])
    if "threshold" in row and row["threshold"] not in (None, ""):
        try:
            threshold = _parse_decimal(row["threshold"], "threshold")
            if threshold < 0:
                errors.append("threshold cannot be negative.")
            else:
                updates["threshold"] = threshold
        except ValueError as exc:
            errors.append(str(exc))
    if "quantity" in row and row["quantity"] not in (None, ""):
        try:
            qty = _parse_decimal(row["quantity"], "quantity")
            if qty < 0:
                errors.append("quantity cannot be negative.")
            else:
                updates["quantity"] = qty
        except ValueError as exc:
            errors.append(str(exc))

    if errors:
        return None, errors
    if not updates:
        errors.append("No fields to update.")
        return None, errors

    return (item, updates), []


@transaction.atomic
def bulk_create_items(lab: Lab, rows: list[dict], *, user) -> dict:
    results = []
    created_count = 0

    for index, row in enumerate(rows):
        validated, errors = validate_bulk_create_row(lab, row, row_index=index)
        if errors:
            results.append({"row": index, "success": False, "errors": errors})
            continue

        item = InventoryItem.objects.create(
            lab=lab,
            name=validated["name"],
            sku=validated["sku"],
            type=validated["type"],
            unit=validated["unit"],
            category=validated["category"],
            description=validated["description"] or None,
            image_url=validated["image_url"] or None,
            threshold=validated["threshold"],
            quantity=validated["quantity"],
            is_active=validated["is_active"],
            created_by=user,
        )
        if validated["quantity"] > 0:
            InventoryMovement.objects.create(
                item=item,
                type=InventoryMovementType.IN,
                quantity=validated["quantity"],
                note="Initial stock from bulk import.",
                reference="bulk-create",
                created_by=user,
            )
        created_count += 1
        results.append({"row": index, "success": True, "id": item.pk})

    return {"created": created_count, "results": results}


@transaction.atomic
def bulk_update_items(lab: Lab, rows: list[dict], *, user) -> dict:
    results = []
    updated_count = 0

    for index, row in enumerate(rows):
        validated, errors = validate_bulk_update_row(lab, row, row_index=index)
        if errors:
            results.append({"row": index, "success": False, "errors": errors})
            continue

        item, updates = validated
        new_qty = updates.pop("quantity", None)
        previous_qty = item.quantity
        for field, value in updates.items():
            setattr(item, field, value)
        item.updated_by = user

        if new_qty is not None:
            item.quantity = new_qty

        item.save()

        if new_qty is not None and new_qty != previous_qty:
            InventoryMovement.objects.create(
                item=item,
                type=InventoryMovementType.ADJUST,
                quantity=new_qty,
                note=f"Bulk update: {previous_qty} → {new_qty}",
                reference="bulk-update",
                created_by=user,
            )

        updated_count += 1
        results.append({"row": index, "success": True, "id": item.pk})

    return {"updated": updated_count, "results": results}


@transaction.atomic
def bulk_delete_items(lab: Lab, item_ids: list[int], *, user) -> dict:
    results = []
    deleted_count = 0

    for index, item_id in enumerate(item_ids):
        item = InventoryItem.objects.filter(pk=item_id, lab=lab, deleted_at__isnull=True).first()
        if not item:
            results.append({"row": index, "success": False, "errors": [f"Item {item_id} not found."]})
            continue
        item.soft_delete(deleted_by=user)
        deleted_count += 1
        results.append({"row": index, "success": True, "id": item.pk})

    return {"deleted": deleted_count, "results": results}
