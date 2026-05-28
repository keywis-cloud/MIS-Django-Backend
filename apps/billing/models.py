"""
Billing / SaaS Subscription domain models.
Key improvements:
  - Plans decoupled from provider (PlanProviderConfig handles Razorpay IDs)
  - addon_entitlements.resource_type uses proper TextChoices (was TEXT in original)
  - inserted_at renamed to created_at in payments (naming consistency fix)
"""
from django.db import models
from apps.core.models import AuditedModel


class EntitlementResourceType(models.TextChoices):
    LAB = "LAB"
    USER = "USER"
    PROJECT = "PROJECT"
    MACHINE = "MACHINE"


class SubscriptionStatus(models.TextChoices):
    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    CANCELED = "CANCELED"
    EXPIRED = "EXPIRED"
    CANCEL_SCHEDULED = "CANCEL_SCHEDULED"


class Plan(models.Model):
    """SaaS subscription plan — decoupled from payment provider."""

    name = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    amount = models.BigIntegerField(help_text="Amount in smallest currency unit (paise for INR)")
    currency = models.CharField(max_length=3, default="INR")
    billing_period = models.CharField(max_length=20)  # 'monthly', 'yearly'
    is_active = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True, help_text="Hidden enterprise plans")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "plans"

    def __str__(self):
        return f"{self.name} ({self.billing_period})"


class PlanProviderConfig(models.Model):
    """
    Stores provider-specific plan IDs (Razorpay, Stripe etc.)
    Decouples domain plan from vendor coupling.
    """

    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name="provider_configs")
    provider = models.CharField(max_length=50, default="razorpay")
    provider_plan_id = models.TextField()
    config = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "plan_provider_configs"
        constraints = [
            models.UniqueConstraint(fields=["plan", "provider"], name="uq_plan_provider")
        ]


class PlanEntitlement(models.Model):
    """Resource caps enforced by a plan (e.g. max 5 labs, 50 users)."""

    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name="entitlements")
    resource_type = models.CharField(max_length=20, choices=EntitlementResourceType.choices)
    quantity = models.IntegerField(default=0)

    class Meta:
        db_table = "plan_entitlements"
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gte=0), name="chk_entitlement_qty"),
            models.UniqueConstraint(fields=["plan", "resource_type"], name="uq_plan_entitlement"),
        ]


class Addon(AuditedModel):
    """Add-on purchase (e.g. 'Extra 5 Machines Pack')."""

    name = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    amount = models.BigIntegerField()
    currency = models.CharField(max_length=3, default="INR")
    provider = models.CharField(max_length=50, default="razorpay")
    provider_addon_id = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "addons"


class AddonEntitlement(models.Model):
    """Resource additions from a purchased addon. Fixed: uses TextChoices not raw TEXT."""

    addon = models.ForeignKey(Addon, on_delete=models.CASCADE, related_name="entitlements")
    resource_type = models.CharField(
        max_length=20,
        choices=EntitlementResourceType.choices,  # Fixed from original TEXT
    )
    quantity = models.IntegerField()

    class Meta:
        db_table = "addon_entitlements"
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="chk_addon_entitlement_qty"),
            models.UniqueConstraint(fields=["addon", "resource_type"], name="uq_addon_entitlement"),
        ]


class OrganisationSubscription(AuditedModel):
    """Active SaaS subscription linking an org to a plan."""

    organisation = models.ForeignKey(
        "organisations.Organisation",
        on_delete=models.CASCADE,
        related_name="subscriptions",
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    status = models.CharField(max_length=20, choices=SubscriptionStatus.choices, default=SubscriptionStatus.PENDING)
    provider = models.CharField(max_length=50, default="razorpay")
    provider_subscription_id = models.TextField(unique=True, null=True, blank=True)
    provider_customer_id = models.TextField(null=True, blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField(null=True, blank=True)
    next_billing_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "organisation_subscriptions"
        indexes = [
            models.Index(
                fields=["organisation"],
                name="idx_subs_org",
                condition=models.Q(deleted_at__isnull=True),
            )
        ]


class OrganisationSubscriptionAddon(AuditedModel):
    """Active add-ons purchased alongside a subscription."""

    organisation_subscription = models.ForeignKey(
        OrganisationSubscription, on_delete=models.CASCADE, related_name="addons"
    )
    addon = models.ForeignKey(Addon, on_delete=models.PROTECT)
    quantity = models.IntegerField(default=1)
    provider_item_id = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "organisation_subscription_addons"
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="chk_sub_addon_qty")
        ]


class OrganisationSubscriptionInvoice(AuditedModel):
    """Billing receipt generated per billing period."""

    organisation_subscription = models.ForeignKey(
        OrganisationSubscription, on_delete=models.CASCADE, related_name="invoices"
    )
    provider_invoice_id = models.TextField(unique=True)
    provider_order_id = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=50)
    amount = models.BigIntegerField()
    currency = models.CharField(max_length=3, default="INR")
    issued_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    short_url = models.TextField(null=True, blank=True)
    billing_start = models.DateField(null=True, blank=True)
    billing_end = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "organisation_subscription_invoices"


class OrganisationSubscriptionPayment(models.Model):
    """
    Detailed payment transaction log.
    Fixed: renamed inserted_at → created_at (naming consistency).
    """

    invoice = models.ForeignKey(
        OrganisationSubscriptionInvoice, on_delete=models.PROTECT, related_name="payments"
    )
    provider_payment_id = models.TextField(unique=True)
    method = models.CharField(max_length=50)
    status = models.CharField(max_length=50)
    amount = models.BigIntegerField()
    currency = models.CharField(max_length=3)
    fee = models.BigIntegerField(null=True, blank=True)
    tax = models.BigIntegerField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    vpa = models.TextField(null=True, blank=True)
    card_last4 = models.CharField(max_length=4, null=True, blank=True)
    card_network = models.CharField(max_length=50, null=True, blank=True)
    card_type = models.CharField(max_length=50, null=True, blank=True)
    international = models.BooleanField(null=True, blank=True)
    contact = models.TextField(null=True, blank=True)
    email = models.TextField(null=True, blank=True)
    refund_status = models.CharField(max_length=50, null=True, blank=True)
    error_code = models.CharField(max_length=100, null=True, blank=True)
    error_description = models.TextField(null=True, blank=True)
    captured_at = models.DateTimeField(null=True, blank=True)
    payment_metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)  # Fixed: was inserted_at
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "organisation_subscription_payments"
