"""
Webhooks domain model: WebhookEvent.
Idempotent store — unique constraint on (provider, event_id) prevents double processing.
"""
from django.db import models


class WebhookEvent(models.Model):
    """
    Immutable incoming webhook payload store.
    The unique index on (provider, event_id) ensures idempotence:
    if Razorpay retries a webhook, we deduplicate automatically.
    """

    provider = models.CharField(max_length=50, default="razorpay")
    event = models.CharField(max_length=100)
    event_id = models.TextField()
    payload = models.JSONField()
    processed = models.BooleanField(default=False, db_index=True)
    error = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "webhook_events"
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "event_id"],
                name="uq_webhook_event",
            )
        ]
        indexes = [
            models.Index(
                fields=["processed", "created_at"],
                name="idx_webhook_unprocessed",
                condition=models.Q(processed=False),
            )
        ]

    def __str__(self):
        return f"{self.provider}:{self.event} [{self.event_id}]"
