"""
Attendance domain model: UserAttendance.
Tracks RFID-based check-in/out at lab facilities.
"""
from django.db import models
from apps.core.models import AuditedModel


class AttendanceStatus(models.TextChoices):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class UserAttendance(AuditedModel):
    """
    Records a physical check-in / check-out at a lab.
    lab_id is NOT NULL (fixed from original schema).
    """

    lab = models.ForeignKey(
        "labs.Lab",
        on_delete=models.PROTECT,
        related_name="attendance_records",
    )
    user = models.ForeignKey(
        "users.User",
        on_delete=models.PROTECT,
        related_name="attendance_records",
    )
    lab_user = models.ForeignKey(
        "labs.LabUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="attendance_records",
    )
    check_in_at = models.DateTimeField()
    check_out_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.PENDING,
    )
    notes = models.TextField(null=True, blank=True)
    approved_by = models.ForeignKey(
        "users.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_attendance",
    )
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "user_attendance"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(check_out_at__isnull=True) | models.Q(check_out_at__gt=models.F("check_in_at")),
                name="chk_checkout_after_checkin",
            )
        ]
        indexes = [
            models.Index(
                fields=["lab", "user", "check_in_at"],
                name="idx_attendance_lab_user",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.Index(
                fields=["status"],
                name="idx_attendance_status",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]
        ordering = ["-check_in_at"]

    def __str__(self):
        return f"{self.user} @ {self.lab} ({self.check_in_at:%Y-%m-%d %H:%M})"
