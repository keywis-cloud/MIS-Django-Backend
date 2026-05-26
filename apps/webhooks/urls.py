from django.urls import path
from apps.webhooks.views import RazorpayWebhookView

app_name = "webhooks"

urlpatterns = [
    path("razorpay/", RazorpayWebhookView.as_view(), name="razorpay-webhook"),
]
