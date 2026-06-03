"""
IoT helpers for machine control boxes (ESP32).

Authentication: **machine API key only** (UUID on each machine).
Lab is derived from `Machine.lab` — no lab API key on hardware.

Firmware contract:
  POST /api/v1/machines/iot/consume/
    Body: { "machine_api_key": "<uuid>", "user_rfid": "<card_uid>-<block8>" }
    Response: { "error": false, "data": { "new_status": "...", "attendance_id": 123 } }

  GET /api/v1/machines/iot/status/?machineApiKey=<uuid>
    Response: { "error": false, "data": [{ "status": "ACTIVE" }] }

Attendance is recorded automatically when a user unlocks (ACTIVE) or
releases (OFF) a machine at that lab.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Optional

from django.core.cache import cache
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response

from apps.attendance.models import AttendanceStatus, UserAttendance
from apps.labs.models import Lab, LabUserRFID
from apps.machines.models import (
    Machine,
    MachineLog,
    MachineMode,
    MachineReservation,
    MachineReservationStatus,
    MachineStatus,
)


@dataclass
class ParsedRfid:
    card_uid: str
    block_payload: str


@dataclass
class ConsumeResult:
    new_status: str
    reservation_id: Optional[int] = None
    attendance_id: Optional[int] = None
    attendance_action: Optional[str] = None  # "check_in" | "check_out"


def rfid_uid_candidates(user_rfid: str) -> list[str]:
    """
    Possible card UIDs to match in the database for one ``user_rfid`` string.

    Order matters: try the full string first (portal UID ``WOKWI-SIM-01``), then
    last-segment split (``WOKWI-SIM-01-sim``), then first-segment (hex ``A1B2C3D4-name``).
    """
    raw = user_rfid.strip()
    if not raw:
        return []
    seen: set[str] = set()
    out: list[str] = []

    def add(value: str) -> None:
        uid = value.strip().upper()
        if uid and uid not in seen:
            seen.add(uid)
            out.append(uid)

    add(raw)
    if "-" in raw:
        add(raw.rsplit("-", 1)[0])
        add(raw.split("-", 1)[0])
    return out


def parse_user_rfid(user_rfid: str) -> ParsedRfid:
    """Legacy helper; RFID DB lookup uses :func:`rfid_uid_candidates` + :func:`resolve_rfid_card`."""
    raw = user_rfid.strip()
    if not raw:
        return ParsedRfid(card_uid="", block_payload="")
    if "-" not in raw:
        return ParsedRfid(card_uid=raw.upper(), block_payload="")
    if raw.count("-") >= 2:
        uid, block = raw.rsplit("-", 1)
        return ParsedRfid(card_uid=uid.upper(), block_payload=block)
    return ParsedRfid(card_uid=raw.upper(), block_payload="")


def iot_error(message: str, http_status: int = status.HTTP_400_BAD_REQUEST) -> Response:
    return Response({"error": True, "data": message}, status=http_status)


def iot_success(data, http_status: int = status.HTTP_200_OK) -> Response:
    return Response({"error": False, "data": data}, status=http_status)


def get_machine_by_api_key(machine_api_key: str) -> Machine:
    """Resolve machine (and lab via machine.lab) from the only IoT credential."""
    return Machine.objects.select_related("lab").get(
        api_key=machine_api_key.strip(),
        deleted_at__isnull=True,
    )


def _rfid_matches_in_lab(lab: Lab, uid: str) -> list[LabUserRFID]:
    return list(
        LabUserRFID.objects.select_related("lab_user__user", "lab_user__lab")
        .filter(
            rfid_uid__iexact=uid,
            deleted_at__isnull=True,
            lab_user__lab=lab,
            lab_user__deleted_at__isnull=True,
        )
    )


def resolve_rfid_card(
    lab: Lab,
    user_rfid: str,
    *,
    machine: Optional[Machine] = None,
) -> LabUserRFID:
    """
    Find RFID for this lab only (machine.lab).
    The same UID may exist on multiple members; prefer one with an active booking at ``machine``.
  """
    candidates = rfid_uid_candidates(user_rfid)
    if not candidates:
        raise LabUserRFID.DoesNotExist

    for uid in candidates:
        matches = _rfid_matches_in_lab(lab, uid)
        if not matches:
            continue
        if len(matches) == 1:
            return matches[0]

        if machine is not None:
            moment = timezone.now()
            for match in matches:
                if find_active_approved_reservation(
                    machine,
                    match.lab_user.user,
                    moment=moment,
                ):
                    return match

        names = ", ".join(
            sorted(
                {
                    m.lab_user.user.get_full_name() or m.lab_user.user.email
                    for m in matches
                }
            )
        )
        raise ValueError(
            f"RFID '{uid}' is registered to multiple members in lab '{lab.name}' ({names}). "
            "Only one member should hold this card in this lab, or the member with the active "
            "booking must tap during their slot."
        )

    raise LabUserRFID.DoesNotExist


def find_active_approved_reservation(
    machine: Machine,
    user,
    *,
    moment=None,
) -> Optional[MachineReservation]:
    moment = moment or timezone.now()
    return (
        MachineReservation.objects.filter(
            machine=machine,
            status=MachineReservationStatus.APPROVED,
            booked_from__lte=moment,
            booked_till__gte=moment,
            deleted_at__isnull=True,
            project__project_users__user=user,
            project__project_users__deleted_at__isnull=True,
        )
        .select_related("project")
        .order_by("booked_from")
        .first()
    )


def auto_check_in(lab: Lab, rfid: LabUserRFID, machine: Machine) -> UserAttendance:
    """Open lab attendance when user starts a machine session."""
    user = rfid.lab_user.user
    existing = (
        UserAttendance.objects.filter(
            lab=lab,
            user=user,
            check_out_at__isnull=True,
            deleted_at__isnull=True,
        )
        .order_by("-check_in_at")
        .first()
    )
    if existing:
        return existing

    now = timezone.now()
    return UserAttendance.objects.create(
        lab=lab,
        user=user,
        lab_user=rfid.lab_user,
        check_in_at=now,
        status=AttendanceStatus.APPROVED,
        approved_at=now,
        notes=f"Auto check-in via machine {machine.name} ({machine.pk})",
        created_by=user,
    )


def auto_check_out(lab: Lab, user) -> Optional[UserAttendance]:
    """Close open lab attendance when user releases the machine."""
    attendance = (
        UserAttendance.objects.filter(
            lab=lab,
            user=user,
            check_out_at__isnull=True,
            deleted_at__isnull=True,
        )
        .order_by("-check_in_at")
        .first()
    )
    if not attendance:
        return None
    attendance.check_out_at = timezone.now()
    attendance.save(update_fields=["check_out_at"])
    return attendance


def toggle_machine_for_rfid(
    machine: Machine,
    rfid: LabUserRFID,
    *,
    require_booking: bool,
) -> ConsumeResult:
    lab = machine.lab
    user = rfid.lab_user.user

    if machine.mode == MachineMode.ATTENDANCE:
        if machine.status in (
            MachineStatus.UNDER_MAINTENANCE,
            MachineStatus.RETIRED,
            MachineStatus.FAULTY,
        ):
            raise ValueError(f"Machine is {machine.status} and cannot be used.")

        open_session = (
            UserAttendance.objects.filter(
                lab=lab,
                user=user,
                check_out_at__isnull=True,
                deleted_at__isnull=True,
            )
            .order_by("-check_in_at")
            .first()
        )
        if open_session:
            record = auto_check_out(lab, user)
            attendance_action = "check_out"
            log_notes = f"Attendance check-out via RFID {rfid.rfid_uid}"
        else:
            record = auto_check_in(lab, rfid, machine)
            attendance_action = "check_in"
            log_notes = f"Attendance check-in via RFID {rfid.rfid_uid}"

        MachineLog.objects.create(
            machine=machine,
            previous_status=machine.status,
            new_status=machine.status,
            notes=log_notes,
            reference=f"attendance:{record.pk}",
            created_by=user,
        )
        return ConsumeResult(
            new_status=machine.status,
            attendance_id=record.pk,
            attendance_action=attendance_action,
        )

    if machine.status in (
        MachineStatus.UNDER_MAINTENANCE,
        MachineStatus.RETIRED,
        MachineStatus.FAULTY,
    ):
        raise ValueError(f"Machine is {machine.status} and cannot be used.")

    old_status = machine.status
    reservation = None
    attendance_id = None
    attendance_action = None

    if old_status in (MachineStatus.OFF,):
        if require_booking:
            reservation = find_active_approved_reservation(machine, user)
            if not reservation:
                raise ValueError("No approved booking for this machine at this time.")
        new_status = MachineStatus.ACTIVE
    elif old_status == MachineStatus.ACTIVE:
        new_status = MachineStatus.OFF
    elif old_status == MachineStatus.OCCUPIED:
        new_status = MachineStatus.ACTIVE
    else:
        new_status = MachineStatus.ACTIVE

    log_reference = f"rfid:{rfid.rfid_uid}"
    if reservation:
        log_reference = f"reservation:{reservation.pk}"

    MachineLog.objects.create(
        machine=machine,
        machine_reservation=reservation,
        previous_status=old_status,
        new_status=new_status,
        notes=f"RFID {rfid.rfid_uid}",
        reference=log_reference,
        created_by=user,
    )

    machine.status = new_status
    machine.save(update_fields=["status", "updated_at"])

    if reservation:
        update_fields = []
        if new_status == MachineStatus.ACTIVE and not reservation.checked_in_at:
            reservation.checked_in_at = timezone.now()
            update_fields.append("checked_in_at")
        if new_status == MachineStatus.OFF and not reservation.checked_out_at:
            reservation.checked_out_at = timezone.now()
            update_fields.append("checked_out_at")
        if update_fields:
            reservation.save(update_fields=update_fields)

    # Attendance follows machine session at this lab (derived from machine API key).
    if new_status == MachineStatus.ACTIVE and old_status in (MachineStatus.OFF, MachineStatus.OCCUPIED):
        record = auto_check_in(lab, rfid, machine)
        attendance_id = record.pk
        attendance_action = "check_in"
    elif new_status == MachineStatus.OFF and old_status == MachineStatus.ACTIVE:
        record = auto_check_out(lab, user)
        if record:
            attendance_id = record.pk
            attendance_action = "check_out"

    return ConsumeResult(
        new_status=new_status,
        reservation_id=reservation.pk if reservation else None,
        attendance_id=attendance_id,
        attendance_action=attendance_action,
    )


def regenerate_machine_api_key(machine: Machine) -> str:
    from apps.machines.models import generate_machine_setup_code

    old_key = machine.api_key
    machine.api_key = str(uuid.uuid4())
    machine.setup_code = generate_machine_setup_code()
    machine.save(update_fields=["api_key", "setup_code", "updated_at"])
    cache.delete(f"machine_api_key:{old_key}")
    cache.delete(f"machine_api_key:{machine.api_key}")
    return machine.api_key


def get_machine_by_setup_code(setup_code: str) -> Machine:
    code = setup_code.strip().upper()
    if not code:
        raise Machine.DoesNotExist
    return Machine.objects.select_related("lab").get(
        setup_code__iexact=code,
        deleted_at__isnull=True,
    )


def touch_machine_iot_seen(machine: Machine) -> None:
    now = timezone.now()
    Machine.objects.filter(pk=machine.pk).update(last_iot_seen_at=now)
    machine.last_iot_seen_at = now


def resolve_public_api_base_url(request=None) -> str:
    """Stable API base for firmware provisioning (env override on Render)."""
    from django.conf import settings

    configured = getattr(settings, "MIS_PUBLIC_API_BASE_URL", "") or ""
    configured = configured.strip()
    if configured:
        return configured if configured.endswith("/") else f"{configured}/"
    if request is not None:
        return request.build_absolute_uri("/api/v1/")
    return "https://technoventor-mis-django-backend.onrender.com/api/v1/"


def build_firmware_config(*, api_base_url: str, machine: Machine) -> dict:
    """ESP32 setup values — machine key only; lab is resolved server-side."""
    base = api_base_url if api_base_url.endswith("/") else f"{api_base_url}/"
    return {
        "apiUrl": base,
        "consumeMachine": "machines/iot/consume/",
        "machineStatus": "machines/iot/status/",
        "machineApiKey": machine.api_key,
    }


def build_device_status_payload(machine: Machine) -> dict:
    linked = False
    if machine.last_iot_seen_at:
        linked = (timezone.now() - machine.last_iot_seen_at).total_seconds() < 300
    return {
        "machine_id": machine.pk,
        "machine_name": machine.name,
        "linked": linked,
        "last_iot_seen_at": (
            machine.last_iot_seen_at.isoformat() if machine.last_iot_seen_at else None
        ),
        "reader_ready": bool(machine.setup_code),
    }
