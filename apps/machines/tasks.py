from celery import shared_task
from datetime import timedelta
from django.db import transaction
from django.utils import timezone

from apps.labs.models import LabUser
from apps.machines.models import MachineReservation, MachineReservationStatus
from apps.users.models import User, UserNotificationType
from apps.users.notifications import notify_users


@shared_task
def auto_cancel_no_show_reservations():
    now = timezone.now()
    candidates = (
        MachineReservation.objects.select_related("machine", "machine__lab")
        .filter(
            status=MachineReservationStatus.APPROVED,
            checked_in_at__isnull=True,
            deleted_at__isnull=True,
            booked_from__lt=now,
        )
        .order_by("booked_from")[:200]
    )

    cancelled = 0
    for reservation in candidates:
        grace_minutes = reservation.machine.lab.no_show_grace_minutes
        if reservation.booked_from + timedelta(minutes=grace_minutes) > now:
            continue
        with transaction.atomic():
            live = MachineReservation.objects.select_for_update().get(pk=reservation.pk)
            if live.status != MachineReservationStatus.APPROVED or live.checked_in_at is not None:
                continue
            live.status = MachineReservationStatus.CANCELLED
            live.auto_cancelled = True
            live.save(update_fields=["status", "auto_cancelled", "updated_at"])

            if live.created_by:
                notify_users(
                    [live.created_by],
                    title="Booking cancelled",
                    message=(
                        f"Your booking for {live.machine.name} was auto-cancelled "
                        f"due to a missed check-in."
                    ),
                    notification_type=UserNotificationType.BOOKING_CANCELLED,
                    action_url="/my-bookings",
                    metadata={"reservation_id": live.id, "machine_id": live.machine_id},
                )

            lab_member_ids = set(
                LabUser.objects.filter(lab=live.machine.lab, deleted_at__isnull=True).values_list(
                    "user_id", flat=True
                )
            )
            if live.created_by_id:
                lab_member_ids.discard(live.created_by_id)
            lab_members = list(User.objects.filter(pk__in=lab_member_ids)) if lab_member_ids else []
            if lab_members:
                notify_users(
                    lab_members,
                    title="Slot reopened",
                    message=(
                        f"{live.machine.name} slot reopened because the previous booking "
                        f"was not checked in within {grace_minutes} minutes."
                    ),
                    notification_type=UserNotificationType.SLOT_OPEN,
                    action_url="/machines",
                    metadata={"reservation_id": live.id, "machine_id": live.machine_id},
                )
            cancelled += 1
    return cancelled
