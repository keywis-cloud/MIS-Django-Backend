"""Convert quantities between lab-scoped measurement units."""
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError

from apps.inventory.models import ItemUnit, ItemUnitConversion


def _decimal(value) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError) as exc:
        raise ValidationError("Invalid quantity.") from exc


def convert_quantity(
    quantity,
    from_unit_id: int,
    to_unit_id: int,
    *,
    lab_id: int,
) -> Decimal:
    """
    Convert quantity from from_unit to to_unit within a lab.
    Uses ItemUnitConversion rows: to_qty = from_qty * factor.
    """
    qty = _decimal(quantity)
    if from_unit_id == to_unit_id:
        return qty

    direct = ItemUnitConversion.objects.filter(
        lab_id=lab_id,
        from_unit_id=from_unit_id,
        to_unit_id=to_unit_id,
        deleted_at__isnull=True,
    ).first()
    if direct:
        return qty * direct.factor

    reverse = ItemUnitConversion.objects.filter(
        lab_id=lab_id,
        from_unit_id=to_unit_id,
        to_unit_id=from_unit_id,
        deleted_at__isnull=True,
    ).first()
    if reverse and reverse.factor != 0:
        return qty / reverse.factor

    from_unit = ItemUnit.objects.filter(pk=from_unit_id, lab_id=lab_id).first()
    to_unit = ItemUnit.objects.filter(pk=to_unit_id, lab_id=lab_id).first()
    from_sym = from_unit.symbol if from_unit else from_unit_id
    to_sym = to_unit.symbol if to_unit else to_unit_id
    raise ValidationError(
        f"No conversion defined from {from_sym} to {to_sym}. "
        "Ask your lab manager to add a unit conversion."
    )


def convert_to_stock_unit(quantity, unit_id: int, stock_unit_id: int, *, lab_id: int) -> Decimal:
    return convert_quantity(quantity, unit_id, stock_unit_id, lab_id=lab_id)


def units_convertible(from_unit_id: int, to_unit_id: int, *, lab_id: int) -> bool:
    if from_unit_id == to_unit_id:
        return True
    try:
        convert_quantity(Decimal("1"), from_unit_id, to_unit_id, lab_id=lab_id)
        return True
    except ValidationError:
        return False
