"""
Organisation domain models:
  - Organisation (multi-tenant root)
  - OrganisationUser (membership)
  - OrganisationInvite (email-based invitations)
  - OrganisationJoinRequest (self-service join)
"""
import uuid
from django.db import models
from apps.core.models import AuditedModel


class Organisation(AuditedModel):
    """Multi-tenant root entity."""

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)
    phone = models.CharField(max_length=30, null=True, blank=True)
    website = models.TextField(null=True, blank=True)
    # Structured address: {line1, line2, city, state, country, zipcode}
    address = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    # Razorpay / payment gateway customer reference (nullable — not 'NOT_CREATED_YET')
    payment_provider_customer_id = models.TextField(null=True, blank=True)
    logo_url = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "organisations"
        indexes = [
            models.Index(
                fields=["slug"],
                name="idx_orgs_slug",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]

    def __str__(self):
        return self.name


class OrganisationUser(AuditedModel):
    """Maps a user to an organisation; tracks admin status."""

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="organisation_memberships",
    )
    is_admin = models.BooleanField(default=False)

    class Meta:
        db_table = "organisation_users"
        constraints = [
            models.UniqueConstraint(
                fields=["organisation", "user"],
                name="uq_org_user",
            )
        ]
        indexes = [
            models.Index(
                fields=["organisation"],
                name="idx_org_users_org",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.Index(
                fields=["user"],
                name="idx_org_users_user",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]

    def __str__(self):
        return f"{self.user} @ {self.organisation}"


class OrganisationInviteStatus(models.TextChoices):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"
    REJECTED = "REJECTED"


class OrganisationInvite(models.Model):
    """Email-based invitations to join an organisation."""

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="invites",
    )
    invited_by = models.ForeignKey(
        "users.User",
        on_delete=models.PROTECT,
        related_name="sent_invites",
    )
    accepted_by = models.ForeignKey(
        "users.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="accepted_invites",
    )
    email = models.EmailField(max_length=300)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    status = models.CharField(
        max_length=20,
        choices=OrganisationInviteStatus.choices,
        default=OrganisationInviteStatus.PENDING,
    )
    # Pre-assigned lab and role (optional)
    lab = models.ForeignKey(
        "labs.Lab",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    role = models.ForeignKey(
        "iam.Role",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    can_manage_inventory = models.BooleanField(
        default=False,
        help_text="For Lab Manager invites: grant inventory management when accepted.",
    )
    expires_at = models.DateTimeField()
    accepted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        "users.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    class Meta:
        db_table = "organisation_invites"
        constraints = [
            models.UniqueConstraint(
                fields=["organisation", "email", "status"],
                name="uq_org_invite",
            )
        ]
        indexes = [
            models.Index(fields=["token"], name="idx_invites_token"),
            models.Index(fields=["email"], name="idx_invites_email"),
        ]

    def __str__(self):
        return f"Invite({self.email} -> {self.organisation})"


class OrganisationJoinRequestStatus(models.TextChoices):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class OrganisationJoinRequest(AuditedModel):
    """Self-service request to join an organisation."""

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="join_requests",
    )
    user = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="join_requests",
    )
    lab = models.ForeignKey(
        "labs.Lab",
        on_delete=models.PROTECT,
        related_name="join_requests",
    )
    status = models.CharField(
        max_length=20,
        choices=OrganisationJoinRequestStatus.choices,
        default=OrganisationJoinRequestStatus.PENDING,
    )
    message = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "organisation_join_requests"

    def __str__(self):
        return f"JoinRequest({self.user} -> {self.organisation})"
