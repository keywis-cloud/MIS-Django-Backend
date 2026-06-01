from django.urls import path
from apps.organisations.views import (
    OrganisationListCreateView,
    OrganisationDetailView,
    OrganisationMemberListView,
    OrganisationMemberDetailView,
    OrganisationInviteListCreateView,
    OrganisationInviteDetailView,
    AcceptInviteView,
    JoinRequestListCreateView,
    JoinRequestApproveView,
    OrganisationBulkUserImportView,
)

app_name = "organisations"

urlpatterns = [
    # Organisations CRUD
    path("", OrganisationListCreateView.as_view(), name="org-list-create"),
    path("<int:org_id>/", OrganisationDetailView.as_view(), name="org-detail"),

    # Members
    path("<int:org_id>/members/", OrganisationMemberListView.as_view(), name="org-members"),
    path("<int:org_id>/members/<int:pk>/", OrganisationMemberDetailView.as_view(), name="org-member-detail"),

    # Invites
    path("<int:org_id>/invites/", OrganisationInviteListCreateView.as_view(), name="org-invites"),
    path("<int:org_id>/invites/<int:pk>/", OrganisationInviteDetailView.as_view(), name="org-invite-detail"),
    path("invites/<uuid:token>/accept/", AcceptInviteView.as_view(), name="accept-invite"),

    # Join requests
    path("<int:org_id>/join-requests/", JoinRequestListCreateView.as_view(), name="join-requests"),
    path("<int:org_id>/join-requests/<int:pk>/", JoinRequestApproveView.as_view(), name="join-request-action"),
    path("<int:org_id>/bulk-users/import/", OrganisationBulkUserImportView.as_view(), name="bulk-user-import"),
]
