from django.urls import path
from apps.machines.views import (
    MachineListCreateView,
    MachineDetailView,
    MachineApiKeyView,
    MachineStatusView,
    MachineLogListView,
    MachineReservationListCreateView,
    CurrentMachineReservationView,
    MachineReservationActionView,
    MachineReservationConsumeDashboardView,
    PendingMachineReservationListView,
    UserMachineReservationListView,
    MachineUsageMeListView,
    LabMachineReservationCalendarView,
    MachineConsumeView,
    MachineStatusIoTView,
    MachineProvisionView,
    MachineIoTDeviceView,
    MachineIoTInstallView,
    MachineIoTFirmwareConfigView,
    MachineAttributeUpdateView,
)

app_name = "machines"

urlpatterns = [
    # Dashboard endpoints (JWT auth)
    path("labs/<int:lab_id>/", MachineListCreateView.as_view(), name="machine-list-create"),
    path("labs/<int:lab_id>/<int:machine_id>/", MachineDetailView.as_view(), name="machine-detail"),
    path("labs/<int:lab_id>/<int:machine_id>/api-key/", MachineApiKeyView.as_view(), name="machine-api-key"),
    path(
        "labs/<int:lab_id>/<int:machine_id>/iot-config/",
        MachineIoTFirmwareConfigView.as_view(),
        name="machine-iot-config",
    ),
    path(
        "labs/<int:lab_id>/<int:machine_id>/iot-device/",
        MachineIoTDeviceView.as_view(),
        name="machine-iot-device",
    ),
    path(
        "labs/<int:lab_id>/<int:machine_id>/iot-install/",
        MachineIoTInstallView.as_view(),
        name="machine-iot-install",
    ),
    path("labs/<int:lab_id>/<int:machine_id>/status/", MachineStatusView.as_view(), name="machine-status-update"),
    path("labs/<int:lab_id>/<int:machine_id>/logs/", MachineLogListView.as_view(), name="machine-logs"),
    path("labs/<int:lab_id>/<int:machine_id>/attributes/", MachineAttributeUpdateView.as_view(), name="machine-attributes-update"),
    path("labs/<int:lab_id>/reservations/", LabMachineReservationCalendarView.as_view(), name="lab-machine-reservations"),
    path("labs/<int:lab_id>/<int:machine_id>/reservations/", MachineReservationListCreateView.as_view(), name="machine-reservations"),
    path("labs/<int:lab_id>/<int:machine_id>/reservations/current/", CurrentMachineReservationView.as_view(), name="machine-current-reservation"),
    path("reservations/me/", UserMachineReservationListView.as_view(), name="user-machine-reservations"),
    path("machine-usage/me/", MachineUsageMeListView.as_view(), name="machine-usage-me"),
    path("reservations/pending/", PendingMachineReservationListView.as_view(), name="pending-machine-reservations"),
    path("reservations/<int:pk>/action/", MachineReservationActionView.as_view(), name="machine-reservation-action"),
    path("reservations/<int:pk>/consume/", MachineReservationConsumeDashboardView.as_view(), name="machine-reservation-consume"),

    # IoT endpoints (machine API key only — no lab API key on hardware)
    #   POST .../iot/consume/  body: machine_api_key, user_rfid
    #   GET  .../iot/status/?machineApiKey=<uuid>
    path("iot/provision/", MachineProvisionView.as_view(), name="iot-provision"),
    path("iot/consume/", MachineConsumeView.as_view(), name="iot-consume"),
    path("iot/status/", MachineStatusIoTView.as_view(), name="iot-status"),
]
