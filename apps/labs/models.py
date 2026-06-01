"""
Labs domain models:
  - Lab (physical laboratory facility)
  - LabUser (membership with role)
  - LabUserRFID (RFID card registered to a lab user)
  - OTPRequest (verification codes)
"""
import uuid
from django.db import models
from apps.core.models import AuditedModel


class Lab(AuditedModel):
    """Physical laboratory facility belonging to an organisation."""

    organisation = models.ForeignKey(
        "organisations.Organisation",
        on_delete=models.CASCADE,
        related_name="labs",
    )
    name = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    phone = models.CharField(max_length=30, null=True, blank=True)
    address = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    # Unique API key used by IoT hardware (RFID terminals)
    api_key = models.TextField(
        unique=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Internal lab identifier; hardware uses machine API keys only.",
    )
    image_url = models.TextField(null=True, blank=True)
    booking_enabled = models.BooleanField(default=True)
    slot_duration_minutes = models.PositiveIntegerField(default=60)
    no_show_grace_minutes = models.PositiveIntegerField(default=30)
    booking_window_start = models.TimeField(default="09:00")
    booking_window_end = models.TimeField(default="18:00")

    class Meta:
        db_table = "labs"
        indexes = [
            models.Index(
                fields=["organisation"],
                name="idx_labs_org",
                condition=models.Q(deleted_at__isnull=True),
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.organisation})"


class LabUser(AuditedModel):
    """
    Maps a user to a lab with a specific role.
    One user can only be in a lab once (active at a time).
    """

    lab = models.ForeignKey(Lab, on_delete=models.CASCADE, related_name="lab_users")
    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="lab_memberships")
    role = models.ForeignKey("iam.Role", on_delete=models.PROTECT, related_name="lab_users")

    class Meta:
        db_table = "lab_users"
        constraints = [
            models.UniqueConstraint(
                fields=["lab", "user"],
                name="uq_lab_user",
            )
        ]
        indexes = [
            models.Index(
                fields=["lab"],
                name="idx_lab_users_lab",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.Index(
                fields=["user"],
                name="idx_lab_users_user",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]

    def __str__(self):
        return f"{self.user} @ {self.lab}"


class LabUserRFID(AuditedModel):
    """
    Physical RFID card assignment.
    One active card per lab user (enforced by partial unique index).
    One card cannot be assigned to multiple users (enforced by second partial unique index).
    """

    lab_user = models.ForeignKey(LabUser, on_delete=models.CASCADE, related_name="rfid_cards")
    rfid_uid = models.TextField(
        help_text="Card identifier from the reader, e.g. '0232F200' or full '0232F200-NAME'."
    )

    class Meta:
        db_table = "lab_user_rfids"
        constraints = [
            models.UniqueConstraint(
                fields=["lab_user"],
                name="uniq_active_rfid_per_lab_user",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.UniqueConstraint(
                fields=["rfid_uid"],
                name="uniq_active_rfid_uid",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]

    def __str__(self):
        return f"RFID:{self.rfid_uid} -> {self.lab_user}"


class OTPActionType(models.TextChoices):
    VERIFY_USER_EMAIL = "VERIFY_USER_EMAIL"
    DELETE_ACCOUNT = "DELETE_ACCOUNT"
    DELETE_ORGANISATION = "DELETE_ORGANISATION"
    MARK_ORGANISATION_AS_INACTIVE = "MARK_ORGANISATION_AS_INACTIVE"
    DELETE_LAB = "DELETE_LAB"
    RESET_PASSWORD = "RESET_PASSWORD"
    CHANGE_EMAIL = "CHANGE_EMAIL"


class OTPRequest(models.Model):
    """
    Time-limited OTP verification request.
    Used for sensitive actions (email verify, account delete, etc.)
    """

    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="otp_requests")
    action_type = models.CharField(max_length=50, choices=OTPActionType.choices)
    otp_code_hash = models.TextField()
    otp_channel = models.CharField(max_length=20, default="EMAIL")
    is_verified = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    verified_at = models.DateTimeField(null=True, blank=True)
    consumed_at = models.DateTimeField(null=True, blank=True)
    verification_token = models.TextField(unique=True, null=True, blank=True)
    verification_expires_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "otp_requests"
        indexes = [
            models.Index(
                fields=["user", "action_type"],
                name="idx_otp_user_action",
                condition=models.Q(is_verified=False, deleted_at__isnull=True),
            ),
            models.Index(
                fields=["expires_at"],
                name="idx_otp_expires",
                condition=models.Q(is_verified=False),
            ),
        ]

    def __str__(self):
        return f"OTP({self.action_type}) for {self.user}"
