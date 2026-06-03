from django.urls import path
from apps.attendance.views import (
    AttendanceListView,
    RFIDCheckInView,
    RFIDCheckOutView,
    AttendanceApproveView,
    MyAttendanceListCreateView,
    MyAttendanceCheckInView,
    MyAttendanceCheckOutView,
    MyAttendanceRegularizeView,
)

app_name = "attendance"

urlpatterns = [
    # Dashboard
    path("labs/<int:lab_id>/", AttendanceListView.as_view(), name="attendance-list"),
    path("labs/<int:lab_id>/<int:pk>/approve/", AttendanceApproveView.as_view(), name="attendance-approve"),
    path("me/", MyAttendanceListCreateView.as_view(), name="my-attendance"),
    path("me/check-in/", MyAttendanceCheckInView.as_view(), name="my-attendance-check-in"),
    path("me/check-out/", MyAttendanceCheckOutView.as_view(), name="my-attendance-check-out"),
    path("me/<int:pk>/", MyAttendanceRegularizeView.as_view(), name="my-attendance-regularize"),

    # Deprecated — use machines/iot/consume/ instead
    path("iot/checkin/", RFIDCheckInView.as_view(), name="iot-checkin"),
    path("iot/checkout/", RFIDCheckOutView.as_view(), name="iot-checkout"),
]
