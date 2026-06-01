"""Inventory availability for machine booking requests (pending holds)."""
from decimal import Decimal

from django.db.models import Sum

from apps.machines.models import MachineReservationMaterial, MachineReservationStatus


def pending_reserved_quantity(
    item_id: int,
    *,
    exclude_reservation_id: int | None = None,
) -> Decimal:
    """
    Sum of material quantities on NEW (unapproved) reservations.
    Approved bookings already reduced InventoryItem.quantity.
    """
    qs = MachineReservationMaterial.objects.filter(
        inventory_item_id=item_id,
        machine_reservation__status=MachineReservationStatus.NEW,
        machine_reservation__deleted_at__isnull=True,
        deleted_at__isnull=True,
    )
    if exclude_reservation_id is not None:
        qs = qs.exclude(machine_reservation_id=exclude_reservation_id)
    total = qs.aggregate(total=Sum("quantity"))["total"]
    return total if total is not None else Decimal("0")


def available_quantity_for_booking(item) -> Decimal:
    """Stock still bookable after pending NEW reservation holds."""
    on_hand = item.quantity if item.quantity is not None else Decimal("0")
    return on_hand - pending_reserved_quantity(item.pk)
