"""Lab access and booking policy helpers."""
from __future__ import annotations

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings
from django.utils import timezone
from rest_framework import serializers

from apps.labs.models import Lab


def user_can_manage_lab(user, lab: Lab) -> bool:
    """Organisation admin or lab manager role for this lab."""
    from apps.organisations.models import OrganisationUser

    if OrganisationUser.objects.filter(
        organisation=lab.organisation,
        user=user,
        is_admin=True,
        deleted_at__isnull=True,
    ).exists():
        return True
    return lab.lab_users.filter(
        user=user,
        deleted_at__isnull=True,
        role__name__icontains="manager",
    ).exists()


def upsert_lab_membership_from_invite(invite, user, *, created_by=None):
    """Create or update lab membership when an organisation invite is accepted."""
    from apps.labs.models import LabUser

    if not invite.lab_id or not invite.role_id:
        return None

    lab_user, created = LabUser.objects.get_or_create(
        lab_id=invite.lab_id,
        user=user,
        defaults={
            "role_id": invite.role_id,
            "can_manage_inventory": invite.can_manage_inventory,
            "created_by": created_by or user,
        },
    )
    if created:
        return lab_user

    update_fields = []
    if lab_user.role_id != invite.role_id:
        lab_user.role_id = invite.role_id
        update_fields.append("role_id")
    if lab_user.can_manage_inventory != invite.can_manage_inventory:
        lab_user.can_manage_inventory = invite.can_manage_inventory
        update_fields.append("can_manage_inventory")
    if update_fields:
        lab_user.save(update_fields=update_fields)
    return lab_user


def user_can_manage_lab_inventory(user, lab: Lab) -> bool:
    """Organisation admin or lab member explicitly granted inventory at invite."""
    from apps.labs.models import LabUser
    from apps.organisations.models import OrganisationUser

    if OrganisationUser.objects.filter(
        organisation=lab.organisation,
        user=user,
        is_admin=True,
        deleted_at__isnull=True,
    ).exists():
        return True
    return LabUser.objects.filter(
        lab=lab,
        user=user,
        deleted_at__isnull=True,
        can_manage_inventory=True,
    ).exists()


def _ensure_aware(moment: datetime) -> datetime:
    if timezone.is_naive(moment):
        return timezone.make_aware(moment, timezone.get_current_timezone())
    return moment


def lab_booking_zone(_lab: Lab | None = None) -> ZoneInfo:
    """Timezone for interpreting lab open hours (independent of TIME_ZONE=UTC)."""
    name = getattr(settings, "LAB_BOOKING_TIMEZONE", "Asia/Kolkata")
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        return ZoneInfo("Asia/Kolkata")


def _to_lab_local(moment: datetime, lab: Lab) -> datetime:
    """DRF normalizes datetimes to UTC; convert to lab TZ before hour/minute checks."""
    return _ensure_aware(moment).astimezone(lab_booking_zone(lab))


def _wall_clock_minutes(moment: datetime, lab: Lab) -> int:
    local = _to_lab_local(moment, lab)
    return local.hour * 60 + local.minute


def validate_reservation_times(lab: Lab, booked_from: datetime, booked_till: datetime) -> None:
    """
    Enforce lab booking policy: enabled flag, same-day window, and ordering.
    Raises serializers.ValidationError on violation.
    """
    if not lab.booking_enabled:
        raise serializers.ValidationError(
            "Bookings are currently disabled for this lab. Contact the lab manager."
        )

    start_utc = _ensure_aware(booked_from)
    end_utc = _ensure_aware(booked_till)

    if start_utc >= end_utc:
        raise serializers.ValidationError("End time must be after start time.")

    if start_utc < timezone.now():
        raise serializers.ValidationError("Cannot book a slot in the past.")

    start = _to_lab_local(booked_from, lab)
    end = _to_lab_local(booked_till, lab)

    if start.date() != end.date():
        raise serializers.ValidationError(
            "Bookings must start and end on the same calendar day."
        )

    window_start: time = lab.booking_window_start
    window_end: time = lab.booking_window_end
    if window_start >= window_end:
        raise serializers.ValidationError(
            "Lab booking hours are misconfigured (start must be before end)."
        )

    window_start_min = window_start.hour * 60 + window_start.minute
    window_end_min = window_end.hour * 60 + window_end.minute
    start_min = _wall_clock_minutes(booked_from, lab)
    end_min = _wall_clock_minutes(booked_till, lab)

    if start_min < window_start_min:
        raise serializers.ValidationError(
            f"Booking cannot start before {window_start.strftime('%H:%M')} "
            f"(lab hours {window_start.strftime('%H:%M')}–{window_end.strftime('%H:%M')})."
        )

    if end_min > window_end_min:
        raise serializers.ValidationError(
            f"Booking cannot end after {window_end.strftime('%H:%M')} "
            f"(lab hours {window_start.strftime('%H:%M')}–{window_end.strftime('%H:%M')})."
        )


def iter_slot_times(
    booking_date: str,
    window_start: time,
    window_end: time,
    slot_minutes: int,
) -> list[tuple[datetime, datetime]]:
    """Generate [start, end) slot pairs for a calendar date within the lab window."""
    if slot_minutes < 1:
        slot_minutes = 60
    day = datetime.strptime(booking_date, "%Y-%m-%d").date()
    tz = timezone.get_current_timezone()
    cursor = timezone.make_aware(datetime.combine(day, window_start), tz)
    window_close = timezone.make_aware(datetime.combine(day, window_end), tz)
    step = timedelta(minutes=slot_minutes)
    slots: list[tuple[datetime, datetime]] = []
    while cursor + step <= window_close:
        slots.append((cursor, cursor + step))
        cursor += step
    return slots
