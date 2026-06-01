"""Inventory availability for machine booking and project order holds."""
from decimal import Decimal

from django.db.models import Sum

from apps.machines.models import MachineReservationMaterial, MachineReservationStatus
from apps.projects.models import ProjectOrderLine, ProjectOrderStatus


def pending_order_quantity(
    item_id: int,
    *,
    exclude_order_id: int | None = None,
) -> Decimal:
    """Sum of line quantities on NEW project orders (not yet approved)."""
    qs = ProjectOrderLine.objects.filter(
        inventory_item_id=item_id,
        project_order__status=ProjectOrderStatus.NEW,
        project_order__deleted_at__isnull=True,
        deleted_at__isnull=True,
    )
    if exclude_order_id is not None:
        qs = qs.exclude(project_order_id=exclude_order_id)
    total = qs.aggregate(total=Sum("quantity"))["total"]
    return total if total is not None else Decimal("0")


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


def total_pending_quantity(item_id: int, *, exclude_reservation_id=None, exclude_order_id=None) -> Decimal:
    return pending_reserved_quantity(item_id, exclude_reservation_id=exclude_reservation_id) + pending_order_quantity(
        item_id, exclude_order_id=exclude_order_id
    )


def available_quantity_for_booking(
    item,
    *,
    exclude_reservation_id: int | None = None,
    exclude_order_id: int | None = None,
) -> Decimal:
    """Stock still bookable after pending machine bookings and project orders."""
    on_hand = item.quantity if item.quantity is not None else Decimal("0")
    pending = total_pending_quantity(
        item.pk,
        exclude_reservation_id=exclude_reservation_id,
        exclude_order_id=exclude_order_id,
    )
    return on_hand - pending
