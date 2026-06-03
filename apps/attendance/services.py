"""Dashboard attendance actions (JWT). RFID hardware uses machines/iot/consume/."""
from __future__ import annotations

from django.utils import timezone

from apps.attendance.models import AttendanceStatus, UserAttendance
from apps.labs.models import Lab, LabUser


def get_open_attendance(lab: Lab, user) -> UserAttendance | None:
    return (
        UserAttendance.objects.filter(
            lab=lab,
            user=user,
            check_out_at__isnull=True,
            deleted_at__isnull=True,
        )
        .order_by("-check_in_at")
        .first()
    )


def dashboard_check_in(lab: Lab, user) -> UserAttendance:
    """Open a lab attendance session for the signed-in user."""
    existing = get_open_attendance(lab, user)
    if existing:
        return existing

    now = timezone.now()
    lab_user = (
        LabUser.objects.filter(
            lab=lab,
            user=user,
            deleted_at__isnull=True,
        )
        .order_by("-created_at")
        .first()
    )
    return UserAttendance.objects.create(
        lab=lab,
        user=user,
        lab_user=lab_user,
        check_in_at=now,
        status=AttendanceStatus.APPROVED,
        approved_at=now,
        approved_by=user,
        notes="Check-in via portal",
        created_by=user,
    )


def dashboard_check_out(lab: Lab, user) -> UserAttendance:
    """Close the user's open lab attendance session."""
    attendance = get_open_attendance(lab, user)
    if not attendance:
        raise ValueError("No open attendance session to check out.")
    attendance.check_out_at = timezone.now()
    attendance.updated_by = user
    attendance.save(update_fields=["check_out_at", "updated_by", "updated_at"])
    return attendance
