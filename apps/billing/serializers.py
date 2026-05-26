from rest_framework import serializers
from apps.billing.models import (
    Plan, PlanEntitlement, OrganisationSubscription,
    OrganisationSubscriptionInvoice, OrganisationSubscriptionPayment,
)


class PlanEntitlementSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanEntitlement
        fields = ["id", "resource_type", "quantity"]


class PlanSerializer(serializers.ModelSerializer):
    entitlements = PlanEntitlementSerializer(many=True, read_only=True)

    class Meta:
        model = Plan
        fields = ["id", "name", "description", "amount", "currency", "billing_period", "is_active", "is_public", "entitlements"]


class OrganisationSubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)

    class Meta:
        model = OrganisationSubscription
        fields = [
            "id", "plan", "status", "provider", "provider_subscription_id",
            "starts_at", "ends_at", "next_billing_at", "cancelled_at",
            "cancellation_reason", "created_at",
        ]
        read_only_fields = fields


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganisationSubscriptionInvoice
        fields = [
            "id", "provider_invoice_id", "status", "amount", "currency",
            "issued_at", "paid_at", "short_url", "billing_start", "billing_end",
        ]
        read_only_fields = fields


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganisationSubscriptionPayment
        fields = [
            "id", "provider_payment_id", "method", "status", "amount", "currency",
            "fee", "tax", "captured_at", "refund_status", "created_at",
        ]
        read_only_fields = fields
