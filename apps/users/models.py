"""
User model — central identity registry.
Uses AbstractBaseUser + PermissionsMixin so Django's auth machinery still works.
identity_provider_id links to the SuperTokens/JWT external user ID.
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_verified", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Central user identity.
    - identity_provider_id: external SSO ID (SuperTokens / JWT sub claim)
    - Soft-delete supported via deleted_at
    """

    identity_provider_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        help_text="SuperTokens / external auth provider user ID",
    )
    email = models.EmailField(max_length=300, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=30, null=True, blank=True)
    image_url = models.TextField(null=True, blank=True)

    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)  # Django admin access

    last_login_at = models.DateTimeField(null=True, blank=True)

    # Audit fields (self-referential; no ForeignKey to avoid circular dep)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)
    created_by_id = models.BigIntegerField(null=True, blank=True)
    updated_by_id = models.BigIntegerField(null=True, blank=True)
    deleted_by_id = models.BigIntegerField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        db_table = "users"
        indexes = [
            models.Index(
                fields=["email"],
                name="idx_users_email",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]

    def __str__(self):
        return f"{self.get_full_name()} <{self.email}>"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name

    @property
    def is_deleted(self):
        return self.deleted_at is not None

    def soft_delete(self, deleted_by=None):
        self.deleted_at = timezone.now()
        if deleted_by:
            self.deleted_by_id = deleted_by.pk
        self.save(update_fields=["deleted_at", "deleted_by_id"])


class UserNotificationType(models.TextChoices):
    BOOKING_REQUEST = "BOOKING_REQUEST"
    BOOKING_APPROVED = "BOOKING_APPROVED"
    BOOKING_REJECTED = "BOOKING_REJECTED"
    BOOKING_CANCELLED = "BOOKING_CANCELLED"
    SLOT_OPEN = "SLOT_OPEN"
    INVENTORY_ALERT = "INVENTORY_ALERT"
    ORG_INVITATION = "ORG_INVITATION"
    JOIN_REQUEST = "JOIN_REQUEST"
    JOIN_REQUEST_APPROVED = "JOIN_REQUEST_APPROVED"
    JOIN_REQUEST_REJECTED = "JOIN_REQUEST_REJECTED"
    GENERAL = "GENERAL"


class UserNotification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=200)
    message = models.TextField()
    type = models.CharField(
        max_length=30,
        choices=UserNotificationType.choices,
        default=UserNotificationType.GENERAL,
    )
    action_url = models.TextField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_notifications"
        indexes = [
            models.Index(fields=["user", "is_read"], name="idx_user_notifications_unread"),
            models.Index(fields=["created_at"], name="idx_user_notifications_created"),
        ]
        ordering = ["-created_at"]
