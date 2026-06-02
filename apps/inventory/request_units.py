"""Resolve requester-entered quantity/unit to stock-unit quantity for cart and orders."""
from decimal import Decimal

from django.core.exceptions import ValidationError
from rest_framework import serializers

from apps.inventory.booking_availability import available_quantity_for_booking
from apps.inventory.models import InventoryItem
from apps.inventory.unit_conversion import convert_to_stock_unit


def resolve_stock_quantity(
    item: InventoryItem,
    requested_qty,
    unit_id: int | None = None,
    *,
    exclude_reservation_id: int | None = None,
) -> tuple[Decimal, Decimal, int]:
    """
    Convert requested quantity to stock unit and validate availability.
    Returns (stock_qty, requested_qty_decimal, requested_unit_id).
    """
    if requested_qty is None or requested_qty == "":
        raise serializers.ValidationError("Quantity is required.")

    try:
        req_decimal = Decimal(str(requested_qty))
    except Exception as exc:
        raise serializers.ValidationError("Invalid quantity.") from exc

    if req_decimal <= 0:
        raise serializers.ValidationError("Quantity must be greater than zero.")

    stock_unit_id = item.unit_id
    req_unit_id = int(unit_id) if unit_id else stock_unit_id

    try:
        stock_qty = convert_to_stock_unit(
            req_decimal, req_unit_id, stock_unit_id, lab_id=item.lab_id
        )
    except ValidationError as exc:
        raise serializers.ValidationError(str(exc)) from exc

    available = available_quantity_for_booking(
        item, exclude_reservation_id=exclude_reservation_id
    )
    if stock_qty > available:
        unit_sym = item.unit.symbol if item.unit else "units"
        raise serializers.ValidationError(
            f"Only {available} {unit_sym} of {item.name} available after pending requests."
        )

    return stock_qty, req_decimal, req_unit_id
