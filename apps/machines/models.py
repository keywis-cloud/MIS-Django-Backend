"""
Machines domain models:
  - Machine (physical equipment with its own API key)
  - MachineAttribute (EAV for device-specific telemetry)
  - MachineLog (immutable status audit trail)
  - MachineReservation (scheduling)
"""
import secrets
import uuid

from django.db import models

from apps.core.models import AuditedModel


class MachineStatus(models.TextChoices):
    ACTIVE = "ACTIVE"
    OCCUPIED = "OCCUPIED"
    OFF = "OFF"
    UNDER_MAINTENANCE = "UNDER_MAINTENANCE"
    RETIRED = "RETIRED"
    FAULTY = "FAULTY"


class MachineReservationStatus(models.TextChoices):
    NEW = "NEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"


class MachineMode(models.TextChoices):
    MACHINE = "MACHINE"
    ATTENDANCE = "ATTENDANCE"


class Machine(AuditedModel):
    """
    Physical laboratory machine / equipment.
    Each machine has its own api_key for IoT direct authentication
    (used by the RFID box: machine_api_key in the request body).
    """

    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="machines")
    name = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    status = models.CharField(
        max_length=30,
        choices=MachineStatus.choices,
        default=MachineStatus.OFF,
        db_index=True,
    )
    image_url = models.TextField(null=True, blank=True)
    mode = models.CharField(
        max_length=20,
        choices=MachineMode.choices,
        default=MachineMode.MACHINE,
        db_index=True,
        help_text="MACHINE requires booking policy; ATTENDANCE records attendance only.",
    )
    # Unique API key for machine-to-server authentication (X-API-Key or request body)
    api_key = models.TextField(
        unique=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Machine's own API key for IoT endpoint authentication.",
    )
    setup_code = models.CharField(
        max_length=12,
        unique=True,
        blank=True,
        db_index=True,
        help_text="One-time installer code for ESP32 provisioning (not shown to lab managers).",
    )
    last_iot_seen_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last successful IoT status poll or card consume from the reader.",
    )
    model_number = models.CharField(max_length=100, null=True, blank=True)
    serial_number = models.CharField(max_length=100, null=True, blank=True)
    purchased_at = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "machines"
        indexes = [
            models.Index(
                fields=["lab"],
                name="idx_machines_lab",
                condition=models.Q(deleted_at__isnull=True),
            ),
            models.Index(
                fields=["lab", "status"],
                name="idx_machines_status",
                condition=models.Q(deleted_at__isnull=True),
            ),
        ]

    def save(self, *args, **kwargs):
        if not self.setup_code:
            self.setup_code = generate_machine_setup_code()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.status})"

    def requires_booking(self) -> bool:
        return self.mode == MachineMode.MACHINE


def generate_machine_setup_code() -> str:
    """Short code printed on the reader label — not the machine API key."""
    for _ in range(32):
        code = secrets.token_hex(4).upper()
        if not Machine.objects.filter(setup_code=code).exists():
            return code
    raise RuntimeError("Could not generate unique machine setup code")


class MachineAttribute(AuditedModel):
    """EAV store for device-specific telemetry (e.g. 'Operational Voltage': '220V')."""

    machine = models.ForeignKey(Machine, on_delete=models.CASCADE, related_name="attributes")
    key = models.CharField(max_length=200)
    value = models.TextField()

    class Meta:
        db_table = "machine_attributes"
        constraints = [
            models.UniqueConstraint(
                fields=["machine", "key"],
                name="uq_machine_attr_key",
            )
        ]

    def __str__(self):
        return f"{self.machine.name}: {self.key}={self.value}"


class MachineLog(models.Model):
    """
    Immutable chronological audit trail of machine status changes.
    machine_id is NOT NULL (fixed from original schema).
    No soft-delete: audit logs are immutable.
    """

    machine = models.ForeignKey(
        Machine,
        on_delete=models.PROTECT,
        related_name="logs",
    )
    machine_reservation = models.ForeignKey(
        "MachineReservation",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="logs",
    )
    previous_status = models.CharField(max_length=30, choices=MachineStatus.choices)
    new_status = models.CharField(max_length=30, choices=MachineStatus.choices)
    notes = models.TextField(null=True, blank=True)
    reference = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        "users.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="machine_logs_created",
    )

    class Meta:
        db_table = "machine_logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["machine", "created_at"], name="idx_machine_logs_machine"),
        ]

    def __str__(self):
        return f"{self.machine}: {self.previous_status}->{self.new_status}"


class MachineReservation(AuditedModel):
    """Equipment reservation scheduling (time-slot booking)."""

    machine = models.ForeignKey(Machine, on_delete=models.CASCADE, related_name="reservations")
    project = models.ForeignKey("projects.Project", on_delete=models.CASCADE, related_name="machine_reservations")
    booked_from = models.DateTimeField()
    booked_till = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=MachineReservationStatus.choices,
        default=MachineReservationStatus.NEW,
    )
    notes = models.TextField(null=True, blank=True)
    approved_by = models.ForeignKey(
        "users.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_machine_reservations",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_out_at = models.DateTimeField(null=True, blank=True)
    auto_cancelled = models.BooleanField(default=False)

    class Meta:
        db_table = "machine_reservations"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(booked_till__gt=models.F("booked_from")),
                name="chk_booked_till_after_from",
            )
        ]

    def __str__(self):
        return f"Reservation: {self.machine} [{self.booked_from} - {self.booked_till}]"


class MachineReservationMaterial(AuditedModel):
    machine_reservation = models.ForeignKey(
        MachineReservation,
        on_delete=models.CASCADE,
        related_name="materials",
    )
    inventory_item = models.ForeignKey(
        "inventory.InventoryItem",
        on_delete=models.PROTECT,
        related_name="reservation_materials",
    )
    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        help_text="Quantity in the inventory item's stock unit.",
    )
    requested_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Quantity entered by the requester (may differ unit).",
    )
    requested_unit = models.ForeignKey(
        "inventory.ItemUnit",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="reservation_material_requests",
    )

    class Meta:
        db_table = "machine_reservation_materials"
        constraints = [
            models.UniqueConstraint(
                fields=["machine_reservation", "inventory_item"],
                name="uq_machine_reservation_inventory_item",
            ),
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name="chk_reservation_material_qty_positive",
            ),
        ]
