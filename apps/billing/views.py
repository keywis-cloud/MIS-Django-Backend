from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import IsAuthenticatedWithJWT
from apps.billing.models import Plan, OrganisationSubscription, OrganisationSubscriptionInvoice
from apps.billing.serializers import (
    PlanSerializer, OrganisationSubscriptionSerializer, InvoiceSerializer
)


@extend_schema(tags=["Billing"])
class PlanListView(generics.ListAPIView):
    """List all public active plans."""
    permission_classes = []  # Public endpoint
    serializer_class = PlanSerializer
    pagination_class = None
    queryset = Plan.objects.filter(is_active=True, is_public=True).prefetch_related("entitlements")


@extend_schema(tags=["Billing"])
class SubscriptionListView(generics.ListAPIView):
    """List subscriptions for an organisation."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = OrganisationSubscriptionSerializer

    def get_queryset(self):
        return OrganisationSubscription.objects.filter(
            organisation_id=self.kwargs["org_id"]
        ).select_related("plan")


@extend_schema(tags=["Billing"])
class InvoiceListView(generics.ListAPIView):
    """List invoices for a subscription."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = InvoiceSerializer

    def get_queryset(self):
        return OrganisationSubscriptionInvoice.objects.filter(
            organisation_subscription_id=self.kwargs["sub_id"]
        )
