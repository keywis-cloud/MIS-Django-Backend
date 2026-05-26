from django.contrib import admin
from apps.webhooks.models import WebhookEvent


@admin.register(WebhookEvent)
class WebhookEventAdmin(admin.ModelAdmin):
    list_display = ["provider", "event", "event_id", "processed", "created_at", "processed_at"]
    list_filter = ["provider", "processed"]
    search_fields = ["event_id", "event"]
    readonly_fields = ["created_at", "processed_at"]
