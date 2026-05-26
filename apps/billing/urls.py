from django.urls import path
from apps.billing.views import PlanListView, SubscriptionListView, InvoiceListView

app_name = "billing"

urlpatterns = [
    path("plans/", PlanListView.as_view(), name="plan-list"),
    path("organisations/<int:org_id>/subscriptions/", SubscriptionListView.as_view(), name="subscription-list"),
    path("subscriptions/<int:sub_id>/invoices/", InvoiceListView.as_view(), name="invoice-list"),
]
