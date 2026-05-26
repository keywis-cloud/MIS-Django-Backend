"""
Webhook views.
Razorpay webhook handler with idempotent deduplication.
"""
import hashlib
import hmac
import logging
from django.conf import settings
from django.db import IntegrityError
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.webhooks.models import WebhookEvent

logger = logging.getLogger(__name__)


@extend_schema(tags=["Webhooks"])
class RazorpayWebhookView(APIView):
    """
    Idempotent Razorpay webhook handler.
    1. Verify HMAC signature
    2. Deduplicate via unique constraint on (provider, event_id)
    3. Dispatch to handler (async via Celery in production)
    """
    permission_classes = []  # Webhook endpoint — no JWT auth
    authentication_classes = []

    def post(self, request):
        # 1. Verify Razorpay signature
        webhook_secret = getattr(settings, "RAZORPAY_WEBHOOK_SECRET", None)
        if webhook_secret:
            signature = request.headers.get("X-Razorpay-Signature", "")
            body = request.body
            expected = hmac.new(
                webhook_secret.encode(),
                body,
                hashlib.sha256,
            ).hexdigest()
            if not hmac.compare_digest(expected, signature):
                return Response({"error": "Invalid signature."}, status=400)

        payload = request.data
        event_type = payload.get("event", "")
        event_id = payload.get("payload", {}).get("payment", {}).get("entity", {}).get("id", "")

        if not event_id:
            # Use the account_id + created_at as fallback unique key
            import time
            event_id = f"{event_type}_{int(time.time() * 1000)}"

        # 2. Deduplicate
        try:
            webhook = WebhookEvent.objects.create(
                provider="razorpay",
                event=event_type,
                event_id=event_id,
                payload=payload,
            )
        except IntegrityError:
            # Already processed — idempotent response
            logger.info(f"Duplicate webhook: {event_type} / {event_id}")
            return Response({"status": "duplicate"})

        # 3. Dispatch processing (would be Celery task in production)
        self._dispatch(webhook, payload, event_type)

        return Response({"status": "received"})

    def _dispatch(self, webhook: WebhookEvent, payload: dict, event_type: str):
        """Route to the appropriate handler based on event type."""
        try:
            if event_type == "payment.captured":
                self._handle_payment_captured(payload)
            elif event_type == "payment.failed":
                self._handle_payment_failed(payload)
            elif event_type == "subscription.activated":
                self._handle_subscription_activated(payload)
            elif event_type == "subscription.cancelled":
                self._handle_subscription_cancelled(payload)
            # Add more event types as needed

            webhook.processed = True
            webhook.processed_at = timezone.now()
            webhook.save(update_fields=["processed", "processed_at"])

        except Exception as e:
            logger.exception(f"Webhook processing failed: {webhook.event_id}")
            webhook.error = str(e)
            webhook.save(update_fields=["error"])

    def _handle_payment_captured(self, payload):
        """Update invoice status when payment is captured."""
        entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
        provider_payment_id = entity.get("id")
        if not provider_payment_id:
            return
        from apps.billing.models import OrganisationSubscriptionPayment
        OrganisationSubscriptionPayment.objects.filter(
            provider_payment_id=provider_payment_id
        ).update(status="captured", captured_at=timezone.now())

    def _handle_payment_failed(self, payload):
        entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
        logger.warning(f"Payment failed: {entity.get('id')}")

    def _handle_subscription_activated(self, payload):
        from apps.billing.models import OrganisationSubscription, SubscriptionStatus
        entity = payload.get("payload", {}).get("subscription", {}).get("entity", {})
        sub_id = entity.get("id")
        if sub_id:
            OrganisationSubscription.objects.filter(
                provider_subscription_id=sub_id
            ).update(status=SubscriptionStatus.ACTIVE)

    def _handle_subscription_cancelled(self, payload):
        from apps.billing.models import OrganisationSubscription, SubscriptionStatus
        entity = payload.get("payload", {}).get("subscription", {}).get("entity", {})
        sub_id = entity.get("id")
        if sub_id:
            OrganisationSubscription.objects.filter(
                provider_subscription_id=sub_id
            ).update(status=SubscriptionStatus.CANCELED, cancelled_at=timezone.now())
