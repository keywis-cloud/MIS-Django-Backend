"""
Machine views.
Two endpoint families:
  1. Dashboard (JWT auth) — CRUD, status management, logs, reservations
  2. IoT / Machine — consume + status (machine API key only; lab from Machine.lab)
       POST /api/v1/machines/iot/consume/
         Body: {machine_api_key, user_rfid}
       GET /api/v1/machines/iot/status/?machineApiKey=<key>
"""
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import transaction
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes

from apps.core import iot as iot_service
from rest_framework.permissions import AllowAny

from apps.core.permissions import IsAuthenticatedWithJWT
from apps.labs.models import LabUserRFID
from apps.machines.models import (
    Machine,
    MachineAttribute,
    MachineLog,
    MachineReservation,
    MachineStatus,
    MachineReservationMaterial,
    MachineReservationStatus,
)
from apps.machines.serializers import (
    MachineSerializer,
    MachineCreateSerializer,
    MachineApiKeySerializer,
    MachineStatusUpdateSerializer,
    MachineLogSerializer,
    MachineReservationSerializer,
    MachineReservationActionSerializer,
    MachineReservationConsumeDashboardSerializer,
    MachineConsumeSerializer,
    MachineProvisionSerializer,
    MachineUsageSerializer,
)
from apps.labs.models import LabUserRFID
from apps.labs.models import LabUser
from apps.inventory.models import InventoryItem, InventoryMovement, InventoryMovementType
from apps.inventory.notifications import maybe_notify_threshold_crossed
from apps.users.notifications import notify_users
from apps.users.models import UserNotificationType
from apps.labs.models import Lab
from apps.labs.services import user_can_manage_lab
from django.utils.dateparse import parse_datetime
from rest_framework.exceptions import PermissionDenied


def _filter_reservations_by_range(queryset, request):
    """Optional ?from=&to= ISO datetimes (overlap) and ?status=."""
    qs = queryset
    from_raw = request.query_params.get("from")
    to_raw = request.query_params.get("to")
    if from_raw and to_raw:
        from_dt = parse_datetime(from_raw)
        to_dt = parse_datetime(to_raw)
        if from_dt and to_dt:
            if timezone.is_naive(from_dt):
                from_dt = timezone.make_aware(from_dt)
            if timezone.is_naive(to_dt):
                to_dt = timezone.make_aware(to_dt)
            qs = qs.filter(booked_from__lt=to_dt, booked_till__gt=from_dt)
    status = request.query_params.get("status")
    if status:
        qs = qs.filter(status=status.upper())
    return qs.order_by("booked_from")


def _user_is_org_admin(user, organisation_id: int) -> bool:
    from apps.organisations.models import OrganisationUser

    return OrganisationUser.objects.filter(
        organisation_id=organisation_id,
        user=user,
        is_admin=True,
        deleted_at__isnull=True,
    ).exists()


def _forbidden_response(message: str, *, code: str = "forbidden") -> Response:
    return Response(
        {"error": True, "code": code, "message": message},
        status=status.HTTP_403_FORBIDDEN,
    )


# ==================== Dashboard Views ====================

@extend_schema(tags=["Machines"])
class MachineListCreateView(generics.ListCreateAPIView):
    """List machines in a lab or create a new one."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return MachineCreateSerializer
        return MachineSerializer

    def get_queryset(self):
        return Machine.objects.filter(lab_id=self.kwargs["lab_id"]).prefetch_related("attributes")

    def perform_create(self, serializer):
        from apps.labs.models import Lab
        lab = get_object_or_404(Lab, pk=self.kwargs["lab_id"], deleted_at__isnull=True)
        if not (_user_is_org_admin(self.request.user, lab.organisation_id) or user_can_manage_lab(self.request.user, lab)):
            raise PermissionDenied(
                "Lab manager or organisation admin access required to register machines."
            )
        machine = serializer.save(lab=lab, created_by=self.request.user)
        MachineLog.objects.create(
            machine=machine,
            previous_status=MachineStatus.OFF,
            new_status=MachineStatus.OFF,
            notes="Machine created.",
            created_by=self.request.user,
        )
        self.created_machine = machine

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(
            MachineSerializer(self.created_machine).data,
            status=status.HTTP_201_CREATED,
        )


@extend_schema(tags=["Machines"])
class MachineDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or soft-delete a machine."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return MachineCreateSerializer
        return MachineSerializer

    def get_queryset(self):
        return Machine.objects.filter(lab_id=self.kwargs["lab_id"])

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["machine_id"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


def _user_can_manage_lab_iot(user, lab) -> bool:
    from apps.labs.services import user_can_manage_lab

    return user_can_manage_lab(user, lab)




def _user_can_view_lab_machine(user, lab) -> bool:
    if _user_is_org_admin(user, lab.organisation_id):
        return True
    if _user_can_manage_lab_iot(user, lab):
        return True
    from apps.labs.models import LabUser

    return LabUser.objects.filter(
        lab=lab,
        user=user,
        deleted_at__isnull=True,
    ).exists()


@extend_schema(tags=["Machines"])
class MachineApiKeyView(APIView):
    """Return or regenerate the IoT API key (UUID) for a machine."""
    permission_classes = [IsAuthenticatedWithJWT]

    def _get_machine(self, lab_id, machine_id):
        return get_object_or_404(
            Machine.objects.select_related("lab", "lab__organisation"),
            pk=machine_id,
            lab_id=lab_id,
            deleted_at__isnull=True,
        )

    def get(self, request, lab_id, machine_id):
        machine = self._get_machine(lab_id, machine_id)
        if not _user_can_manage_lab_iot(request.user, machine.lab):
            return _forbidden_response(
                "Only lab managers or organisation admins can view IoT keys.",
                code="machine_iot_key_forbidden",
            )
        return Response(MachineApiKeySerializer(machine).data)

    def post(self, request, lab_id, machine_id):
        """Regenerate machine API key (invalidates old ESP32 machineApiKey setting)."""
        machine = self._get_machine(lab_id, machine_id)
        if not _user_can_manage_lab_iot(request.user, machine.lab):
            return _forbidden_response(
                "Only lab managers or organisation admins can regenerate IoT keys.",
                code="machine_iot_key_forbidden",
            )
        iot_service.regenerate_machine_api_key(machine)
        machine.refresh_from_db()
        return Response(MachineApiKeySerializer(machine).data)


@extend_schema(tags=["Machines"])
class MachineStatusView(APIView):
    """Manually update a machine's status (dashboard use)."""
    permission_classes = [IsAuthenticatedWithJWT]

    def patch(self, request, lab_id, machine_id):
        machine = get_object_or_404(Machine, pk=machine_id, lab_id=lab_id)
        serializer = MachineStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data["status"]
        old_status = machine.status

        # Log before changing
        MachineLog.objects.create(
            machine=machine,
            previous_status=old_status,
            new_status=new_status,
            notes=serializer.validated_data.get("notes", ""),
            reference=serializer.validated_data.get("reference", ""),
            created_by=request.user,
        )

        machine.status = new_status
        machine.updated_by = request.user
        machine.save(update_fields=["status", "updated_by", "updated_at"])

        return Response(
            {
                "error": False,
                "message": f"Machine status updated to {new_status}.",
                "data": {"status": new_status},
            }
        )


@extend_schema(tags=["Machines"])
class MachineLogListView(generics.ListAPIView):
    """List the status change audit log for a machine."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = MachineLogSerializer

    def get_queryset(self):
        return MachineLog.objects.filter(machine_id=self.kwargs["machine_id"])


@extend_schema(tags=["Machines"])
class MachineReservationListCreateView(generics.ListCreateAPIView):
    """List reservations for a machine or create a new booking."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = MachineReservationSerializer

    def get_queryset(self):
        return MachineReservation.objects.filter(machine_id=self.kwargs["machine_id"])

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.method == "POST":
            machine = get_object_or_404(
                Machine.objects.select_related("lab"),
                pk=self.kwargs["machine_id"],
                deleted_at__isnull=True,
            )
            context["machine"] = machine
            context["lab"] = machine.lab
        return context

    def perform_create(self, serializer):
        machine = get_object_or_404(
            Machine.objects.select_related("lab"),
            pk=self.kwargs["machine_id"],
            deleted_at__isnull=True,
        )
        materials_payload = serializer.validated_data.pop("materials", [])
        with transaction.atomic():
            reservation = serializer.save(machine=machine, created_by=self.request.user)
            for entry in materials_payload:
                item = get_object_or_404(
                    InventoryItem,
                    pk=entry["item_id"],
                    lab=machine.lab,
                    deleted_at__isnull=True,
                )
                MachineReservationMaterial.objects.create(
                    machine_reservation=reservation,
                    inventory_item=item,
                    quantity=entry["quantity"],
                    requested_quantity=entry.get("requested_quantity"),
                    requested_unit_id=entry.get("requested_unit_id"),
                    created_by=self.request.user,
                )

            managers = [
                member.user
                for member in LabUser.objects.select_related("user", "role").filter(
                    lab=machine.lab,
                    deleted_at__isnull=True,
                    role__name__icontains="manager",
                )
            ]
            notify_users(
                managers,
                title="New machine booking request",
                message=f"{self.request.user.get_full_name()} requested {machine.name}.",
                notification_type=UserNotificationType.BOOKING_REQUEST,
                action_url="/approvals",
                metadata={"reservation_id": reservation.id},
            )


@extend_schema(tags=["Machines - Reservations"])
class UserMachineReservationListView(generics.ListAPIView):
    """Previous MIS compatible user-level machine request aggregation."""

    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = MachineReservationSerializer

    def get_queryset(self):
        qs = MachineReservation.objects.filter(
            project__project_users__user=self.request.user,
            project__project_users__deleted_at__isnull=True,
            deleted_at__isnull=True,
        ).select_related("machine", "project", "machine__lab").distinct()
        lab_id = self.request.query_params.get("lab_id")
        if lab_id:
            qs = qs.filter(machine__lab_id=lab_id)
        return _filter_reservations_by_range(qs, self.request)


@extend_schema(tags=["Machine Usage"])
class MachineUsageMeListView(generics.ListAPIView):
    """Self-service machine usage: approved bookings and RFID session timestamps."""

    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = MachineUsageSerializer

    def get_queryset(self):
        qs = MachineReservation.objects.filter(
            project__project_users__user=self.request.user,
            project__project_users__deleted_at__isnull=True,
            deleted_at__isnull=True,
        ).select_related("machine", "project", "machine__lab").distinct()
        lab_id = self.request.query_params.get("lab_id")
        if lab_id:
            qs = qs.filter(machine__lab_id=lab_id)
        return _filter_reservations_by_range(qs, self.request).order_by("-booked_from")


@extend_schema(tags=["Machines - Reservations"])
class LabMachineReservationCalendarView(generics.ListAPIView):
    """All machine bookings in a lab (managers / org admins) for calendar views."""

    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = MachineReservationSerializer

    def get_queryset(self):
        lab = get_object_or_404(Lab, pk=self.kwargs["lab_id"], deleted_at__isnull=True)
        user = self.request.user
        if not (_user_is_org_admin(user, lab.organisation_id) or user_can_manage_lab(user, lab)):
            raise PermissionDenied("Lab manager or organisation admin access required.")
        qs = MachineReservation.objects.filter(
            machine__lab=lab,
            deleted_at__isnull=True,
        ).select_related("machine", "project")
        return _filter_reservations_by_range(qs, self.request)


@extend_schema(tags=["Machines - Reservations"])
class PendingMachineReservationListView(generics.ListAPIView):
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = MachineReservationSerializer

    def get_queryset(self):
        qs = (
            MachineReservation.objects.filter(status="NEW", deleted_at__isnull=True)
            .select_related("machine", "project", "created_by")
            .prefetch_related("materials__inventory_item__unit")
        )
        lab_id = self.request.query_params.get("lab_id")
        if lab_id:
            qs = qs.filter(machine__lab_id=lab_id)
        return qs


@extend_schema(tags=["Machines - Reservations"])
class CurrentMachineReservationView(generics.ListAPIView):
    """Current approved reservation for the signed-in user and scanned machine."""

    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = MachineReservationSerializer

    def get_queryset(self):
        now = timezone.now()
        return MachineReservation.objects.filter(
            machine_id=self.kwargs["machine_id"],
            status="APPROVED",
            booked_from__lte=now,
            booked_till__gte=now,
            project__project_users__user=self.request.user,
            project__project_users__deleted_at__isnull=True,
        ).select_related("machine", "project")


@extend_schema(tags=["Machines - Reservations"])
class MachineReservationActionView(APIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def patch(self, request, pk):
        serializer = MachineReservationActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reservation = get_object_or_404(
            MachineReservation.objects.select_related("machine", "machine__lab"),
            pk=pk,
        )
        status_map = {
            "approve": "APPROVED",
            "reject": "REJECTED",
            "cancel": "CANCELLED",
        }
        action = serializer.validated_data["action"]
        with transaction.atomic():
            reservation = MachineReservation.objects.select_for_update().get(pk=reservation.pk)
            if action == "approve":
                overlapping = MachineReservation.objects.select_for_update().filter(
                    machine=reservation.machine,
                    status=MachineReservationStatus.APPROVED,
                    booked_from__lt=reservation.booked_till,
                    booked_till__gt=reservation.booked_from,
                    deleted_at__isnull=True,
                ).exclude(pk=reservation.pk)
                if overlapping.exists():
                    return Response(
                        {"error": True, "message": "Overlapping approved booking already exists."},
                        status=status.HTTP_409_CONFLICT,
                    )

                for material in reservation.materials.select_related("inventory_item"):
                    item = InventoryItem.objects.select_for_update().get(pk=material.inventory_item_id)
                    if item.quantity < material.quantity:
                        return Response(
                            {
                                "error": True,
                                "message": f"Insufficient inventory for {item.name}.",
                            },
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    previous_quantity = item.quantity
                    item.quantity -= material.quantity
                    item.updated_by = request.user
                    item.save(update_fields=["quantity", "updated_by", "updated_at"])
                    InventoryMovement.objects.create(
                        item=item,
                        type=InventoryMovementType.OUT,
                        quantity=material.quantity,
                        note="Reserved via machine booking approval",
                        reference=f"machine_reservation:{reservation.pk}",
                        created_by=request.user,
                    )
                    maybe_notify_threshold_crossed(item, previous_quantity=previous_quantity)

                reservation.approved_by = request.user
                reservation.approved_at = timezone.now()

            reservation.status = status_map[action]
            if serializer.validated_data.get("notes"):
                reservation.notes = serializer.validated_data["notes"]
            reservation.updated_by = request.user
            
            # Build update_fields list based on action
            update_fields = [
                "status",
                "updated_by",
                "updated_at",
            ]
            if serializer.validated_data.get("notes"):
                update_fields.append("notes")
            if action == "approve":
                update_fields.extend(["approved_by", "approved_at"])
            
            reservation.save(update_fields=update_fields)

        actor_name = request.user.get_full_name() or request.user.email
        if action == "approve":
            notify_users(
                [reservation.created_by] if reservation.created_by else [],
                title="Booking approved",
                message=f"{actor_name} approved your booking for {reservation.machine.name}.",
                notification_type=UserNotificationType.BOOKING_APPROVED,
                action_url="/my-bookings",
                metadata={"reservation_id": reservation.id},
            )
        elif action == "reject":
            notify_users(
                [reservation.created_by] if reservation.created_by else [],
                title="Booking rejected",
                message=f"{actor_name} rejected your booking for {reservation.machine.name}.",
                notification_type=UserNotificationType.BOOKING_REJECTED,
                action_url="/my-bookings",
                metadata={"reservation_id": reservation.id},
            )
        elif action == "cancel":
            notify_users(
                [reservation.created_by] if reservation.created_by else [],
                title="Booking cancelled",
                message=f"Your booking for {reservation.machine.name} was cancelled.",
                notification_type=UserNotificationType.BOOKING_CANCELLED,
                action_url="/my-bookings",
                metadata={"reservation_id": reservation.id},
            )
        return Response(MachineReservationSerializer(reservation).data)


@extend_schema(tags=["Machines - Reservations"])
class MachineReservationConsumeDashboardView(APIView):
    """Browser scan-machine flow: start or stop a reserved machine."""

    permission_classes = [IsAuthenticatedWithJWT]

    def post(self, request, pk):
        serializer = MachineReservationConsumeDashboardSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reservation = get_object_or_404(
            MachineReservation,
            pk=pk,
            project__project_users__user=request.user,
            project__project_users__deleted_at__isnull=True,
        )
        machine = reservation.machine
        old_status = machine.status
        new_status = serializer.validated_data["status"]
        machine.status = new_status
        machine.updated_by = request.user
        machine.save(update_fields=["status", "updated_by", "updated_at"])
        MachineLog.objects.create(
            machine=machine,
            machine_reservation=reservation,
            previous_status=old_status,
            new_status=new_status,
            notes=serializer.validated_data.get("notes", "Browser scan-machine flow"),
            reference=f"reservation:{reservation.pk}",
            created_by=request.user,
        )
        return Response({"error": False, "data": {"new_status": new_status}})


# ==================== IoT Endpoints ====================
# These match the RFID box firmware exactly.

@extend_schema(
    tags=["IoT - Machines"],
    description="""
    IoT RFID card scan → machine consume endpoint.

    **Authentication**: `machine_api_key` in body (no lab API key).

    **Request body** (matches firmware):
    ```json
    {
      "machine_api_key": "<machine uuid>",
      "user_rfid": "<card_uid>-<block8_data>"
    }
    ```

    **Response** (firmware reads `resJson["data"]["new_status"]`):
    ```json
    {
      "error": false,
      "data": {
        "new_status": "ACTIVE"
      }
    }
    ```

    Logic:
    1. Resolve `machine_api_key` → Machine
    2. Parse `user_rfid` → split on first `-` to get card_uid and username
    3. Look up LabUserRFID by card_uid in this lab
    4. Check if there is an APPROVED reservation for this user's project
    5. Toggle machine status: OFF/UNDER_MAINTENANCE → deny; ACTIVE/OCCUPIED toggle
    6. Create MachineLog
    7. Return new_status
    """,
)
class MachineConsumeView(APIView):
    """
    IoT endpoint: RFID card scan unlocks/releases a machine.
    Lab is derived from the machine. Attendance is auto-recorded for that lab.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = MachineConsumeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        machine_api_key = serializer.validated_data["machine_api_key"]
        user_rfid = serializer.validated_data["user_rfid"]

        try:
            machine = iot_service.get_machine_by_api_key(machine_api_key)
        except Machine.DoesNotExist:
            return iot_service.iot_error(
                "Machine not found or invalid API key.",
                status.HTTP_404_NOT_FOUND,
            )

        iot_service.touch_machine_iot_seen(machine)

        lab = machine.lab
        parsed = iot_service.parse_user_rfid(user_rfid)
        tried = iot_service.rfid_uid_candidates(user_rfid)
        try:
            rfid = iot_service.resolve_rfid_card(lab, user_rfid, machine=machine)
        except ValueError as exc:
            return iot_service.iot_error(str(exc), status.HTTP_404_NOT_FOUND)
        except LabUserRFID.DoesNotExist:
            tried_hint = ", ".join(tried) if tried else parsed.card_uid
            return iot_service.iot_error(
                f"RFID not registered in lab '{lab.name}' (tried: {tried_hint}). "
                f"Register the exact UID in Lab → Users → Manage card.",
                status.HTTP_404_NOT_FOUND,
            )

        try:
            result = iot_service.toggle_machine_for_rfid(
                machine,
                rfid,
                require_booking=lab.booking_enabled and machine.requires_booking(),
            )
        except ValueError as exc:
            return iot_service.iot_error(str(exc), status.HTTP_403_FORBIDDEN)

        payload = {"new_status": result.new_status}
        if result.reservation_id:
            payload["reservation_id"] = result.reservation_id
        if result.attendance_id:
            payload["attendance_id"] = result.attendance_id
        if result.attendance_action:
            payload["attendance_action"] = result.attendance_action
        return iot_service.iot_success(payload)


@extend_schema(
    tags=["IoT - Machines"],
    parameters=[
        OpenApiParameter(
            name="machineApiKey",
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description="Machine API key (UUID)",
            required=True,
        )
    ],
    description="""
    IoT polling endpoint for machine status.
    **Authentication**: `machineApiKey` query param (machine API key only).
    **Response** (firmware reads `resJson["data"][0]["status"]`):
    ```json
    {
      "error": false,
      "data": [{"status": "ACTIVE"}]
    }
    ```
    """,
)
class MachineStatusIoTView(APIView):
    """
    IoT endpoint: poll current machine status.
    Called every ~60 seconds by the RFID box firmware.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        machine_api_key = request.query_params.get("machineApiKey", "").strip()
        if not machine_api_key:
            return iot_service.iot_error(
                "machineApiKey query parameter is required.",
                status.HTTP_400_BAD_REQUEST,
            )

        try:
            machine = iot_service.get_machine_by_api_key(machine_api_key)
        except Machine.DoesNotExist:
            return iot_service.iot_error("Machine not found.", status.HTTP_404_NOT_FOUND)

        iot_service.touch_machine_iot_seen(machine)
        return iot_service.iot_success([{"status": machine.status}])


@extend_schema(tags=["IoT - Machines"])
class MachineProvisionView(APIView):
    """
    ESP32 first-time provisioning: installer enters setup code from machine label.
    Returns machine API key and endpoint paths (no lab key).
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = MachineProvisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            machine = iot_service.get_machine_by_setup_code(
                serializer.validated_data["setup_code"]
            )
        except Machine.DoesNotExist:
            return iot_service.iot_error(
                "Invalid setup code. Use the code on the reader label from MIS.",
                status.HTTP_404_NOT_FOUND,
            )

        config = iot_service.build_firmware_config(
            api_base_url=iot_service.resolve_public_api_base_url(request),
            machine=machine,
        )
        return iot_service.iot_success(config)


@extend_schema(tags=["Machines - IoT"])
class MachineIoTDeviceView(APIView):
    """Reader link status for lab staff (no API keys)."""

    permission_classes = [IsAuthenticatedWithJWT]

    def get(self, request, lab_id, machine_id):
        machine = get_object_or_404(
            Machine.objects.select_related("lab"),
            pk=machine_id,
            lab_id=lab_id,
            deleted_at__isnull=True,
        )
        if not _user_can_view_lab_machine(request.user, machine.lab):
            return _forbidden_response(
                "You are not allowed to view this machine's IoT status.",
                code="machine_iot_status_forbidden",
            )
        return Response(
            {
                "error": False,
                "data": iot_service.build_device_status_payload(machine),
            }
        )


@extend_schema(tags=["Machines - IoT"])
class MachineIoTInstallView(APIView):
    """One-time installer sticker: setup code (lab manager or organisation admin)."""

    permission_classes = [IsAuthenticatedWithJWT]

    def get(self, request, lab_id, machine_id):
        machine = get_object_or_404(
            Machine.objects.select_related("lab"),
            pk=machine_id,
            lab_id=lab_id,
            deleted_at__isnull=True,
        )
        if not _user_can_manage_lab_iot(request.user, machine.lab):
            return _forbidden_response(
                "Only lab managers or organisation admins can view installer setup codes.",
                code="machine_iot_install_forbidden",
            )
        return Response(
            {
                "error": False,
                "data": {
                    "setup_code": machine.setup_code,
                    "machine_name": machine.name,
                    "api_url": iot_service.resolve_public_api_base_url(request),
                    "instructions": (
                        "Print this code on the reader label. Installer enters WiFi + setup code "
                        "in the device setup page once. Students tap RFID at the machine during "
                        "approved booking slots."
                    ),
                },
            }
        )


@extend_schema(tags=["Machines - IoT"])
class MachineIoTFirmwareConfigView(APIView):
    """Legacy: full firmware JSON (lab manager or org admin — use setup code for new installs)."""

    permission_classes = [IsAuthenticatedWithJWT]

    def get(self, request, lab_id, machine_id):
        machine = get_object_or_404(
            Machine.objects.select_related("lab"),
            pk=machine_id,
            lab_id=lab_id,
            deleted_at__isnull=True,
        )
        if not _user_can_manage_lab_iot(request.user, machine.lab):
            return _forbidden_response(
                "Use machine reader status. Installer setup requires lab manager or organisation admin access.",
                code="machine_iot_firmware_forbidden",
            )
        return Response(
            {
                "error": False,
                "data": iot_service.build_firmware_config(
                    api_base_url=iot_service.resolve_public_api_base_url(request),
                    machine=machine,
                ),
            }
        )


class MachineAttributeUpdateView(APIView):
    """Update or create a machine attribute (e.g. default materials)."""
    permission_classes = [IsAuthenticatedWithJWT]

    def post(self, request, lab_id, machine_id):
        from apps.machines.models import Machine, MachineAttribute
        machine = get_object_or_404(Machine, pk=machine_id, lab_id=lab_id)
        
        # Enforce Org Admin or Lab Manager permissions
        from apps.labs.models import LabUser
        is_admin_or_manager = request.user.organisation_memberships.filter(
            organisation=machine.lab.organisation, is_admin=True
        ).exists() or LabUser.objects.filter(
            lab=machine.lab, user=request.user, role__name__icontains="manager"
        ).exists()
        
        if not is_admin_or_manager:
            return Response(
                {"error": True, "message": "Only Lab Managers or Org Admins can manage machine settings."},
                status=status.HTTP_403_FORBIDDEN
            )

        key = request.data.get("key")
        value = request.data.get("value")
        if not key:
            return Response({"error": True, "message": "Key is required."}, status=status.HTTP_400_BAD_REQUEST)

        attribute, created = MachineAttribute.objects.update_or_create(
            machine=machine,
            key=key,
            defaults={"value": value}
        )
        return Response({"error": False, "data": {"id": attribute.id, "key": attribute.key, "value": attribute.value}})
