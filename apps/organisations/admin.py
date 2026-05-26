from django.contrib import admin
from apps.organisations.models import Organisation, OrganisationUser, OrganisationInvite, OrganisationJoinRequest


@admin.register(Organisation)
class OrganisationAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "is_active", "created_at"]
    search_fields = ["name", "slug"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(OrganisationUser)
class OrganisationUserAdmin(admin.ModelAdmin):
    list_display = ["organisation", "user", "is_admin", "created_at"]
    list_filter = ["is_admin"]


@admin.register(OrganisationInvite)
class OrganisationInviteAdmin(admin.ModelAdmin):
    list_display = ["email", "organisation", "status", "expires_at", "created_at"]
    list_filter = ["status"]
    search_fields = ["email"]


@admin.register(OrganisationJoinRequest)
class OrganisationJoinRequestAdmin(admin.ModelAdmin):
    list_display = ["user", "organisation", "status", "created_at"]
    list_filter = ["status"]
