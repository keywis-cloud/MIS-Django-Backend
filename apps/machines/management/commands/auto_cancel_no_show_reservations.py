from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.labs.models import LabUser
from apps.machines.models import MachineReservation, MachineReservationStatus
from apps.users.models import User, UserNotificationType
from apps.users.notifications import notify_users


def cancel_no_show_reservations(limit: int = 200) -> int:
    now = timezone.now()
    candidates = (
        MachineReservation.objects.select_related("machine", "machine__lab")
        .filter(
            status=MachineReservationStatus.APPROVED,
            checked_in_at__isnull=True,
            deleted_at__isnull=True,
            booked_from__lt=now,
        )
        .order_by("booked_from")[:limit]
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
                        "due to a missed check-in."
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


class Command(BaseCommand):
    help = "Cancel approved machine reservations where users did not check in within grace time."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit",
            type=int,
            default=200,
            help="Maximum reservations to process in one run.",
        )

    def handle(self, *args, **options):
        limit = options["limit"]
        cancelled = cancel_no_show_reservations(limit=limit)
        self.stdout.write(self.style.SUCCESS(f"Auto-cancelled reservations: {cancelled}"))
