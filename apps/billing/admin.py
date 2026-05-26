from django.contrib import admin
from apps.billing.models import Plan, PlanProviderConfig, PlanEntitlement, Addon, OrganisationSubscription


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ["name", "billing_period", "amount", "currency", "is_active", "is_public"]
    list_filter = ["is_active", "is_public", "billing_period"]


@admin.register(Addon)
class AddonAdmin(admin.ModelAdmin):
    list_display = ["name", "amount", "currency", "is_active"]


@admin.register(OrganisationSubscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ["organisation", "plan", "status", "starts_at", "ends_at"]
    list_filter = ["status"]
