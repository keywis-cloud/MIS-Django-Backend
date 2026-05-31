from django.urls import path
from apps.labs.views import (
    AvailableLabListView,
    LabListCreateView,
    LabDetailView,
    LabBookingPolicyView,
    LabMyPermissionsView,
    LabJoinRequestCreateView,
    LabUserListView,
    LabUserAddView,
    LabUserRemoveView,
    LabUserRFIDListCreateView,
    LabUserRFIDDeleteView,
)

app_name = "labs"

urlpatterns = [
    # Previous MIS discovery/request flow
    path("available/", AvailableLabListView.as_view(), name="available-labs"),
    path("<int:lab_id>/join-request/", LabJoinRequestCreateView.as_view(), name="lab-join-request"),

    # Lab CRUD (scoped to org)
    path("organisations/<int:org_id>/labs/", LabListCreateView.as_view(), name="lab-list-create"),
    path("organisations/<int:org_id>/labs/<int:lab_id>/", LabDetailView.as_view(), name="lab-detail"),
    path(
        "organisations/<int:org_id>/labs/<int:lab_id>/booking-policy/",
        LabBookingPolicyView.as_view(),
        name="lab-booking-policy",
    ),
    path(
        "organisations/<int:org_id>/labs/<int:lab_id>/my-permissions/",
        LabMyPermissionsView.as_view(),
        name="lab-my-permissions",
    ),

    # Lab membership
    path("organisations/<int:org_id>/labs/<int:lab_id>/members/", LabUserListView.as_view(), name="lab-members"),
    path("organisations/<int:org_id>/labs/<int:lab_id>/members/add/", LabUserAddView.as_view(), name="lab-member-add"),
    path("organisations/<int:org_id>/labs/<int:lab_id>/members/<int:lab_user_id>/remove/", LabUserRemoveView.as_view(), name="lab-member-remove"),

    # RFID cards
    path("<int:lab_id>/users/<int:lab_user_id>/rfids/", LabUserRFIDListCreateView.as_view(), name="lab-user-rfid-list"),
    path("<int:lab_id>/users/<int:lab_user_id>/rfids/<int:pk>/", LabUserRFIDDeleteView.as_view(), name="lab-user-rfid-delete"),
]
