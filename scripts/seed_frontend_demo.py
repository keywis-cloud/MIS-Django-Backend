from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from apps.attendance.models import AttendanceStatus, UserAttendance
from apps.billing.models import (
    OrganisationSubscription,
    OrganisationSubscriptionInvoice,
    OrganisationSubscriptionPayment,
    Plan,
    SubscriptionStatus,
)
from apps.iam.models import Permission, Role, RolePermission
from apps.inventory.models import (
    InventoryItem,
    InventoryItemType,
    InventoryMovement,
    InventoryMovementType,
    ItemCategory,
    ItemUnit,
)
from apps.labs.models import Lab, LabUser, LabUserRFID
from apps.machines.models import Machine, MachineLog, MachineReservation, MachineStatus
from apps.organisations.models import (
    Organisation,
    OrganisationJoinRequest,
    OrganisationJoinRequestStatus,
    OrganisationUser,
)
from apps.projects.models import Project, ProjectOrder, ProjectOrderLine, ProjectUser
from apps.users.models import User


PASSWORD = "Technoventor@123"
ORG_SLUG = "technoventor-demo"

ACCOUNTS = [
    {
        "email": "platform.admin@technoventor.test",
        "first_name": "Platform",
        "last_name": "Admin",
        "is_staff": True,
        "is_superuser": True,
        "org_admin": True,
        "role": "Organisation Admin",
    },
    {
        "email": "org.admin@technoventor.test",
        "first_name": "Organisation",
        "last_name": "Admin",
        "org_admin": True,
        "role": "Organisation Admin",
    },
    {
        "email": "lab.manager@technoventor.test",
        "first_name": "Lab",
        "last_name": "Manager",
        "role": "Lab Manager",
    },
    {
        "email": "researcher@technoventor.test",
        "first_name": "Project",
        "last_name": "Researcher",
        "role": "Researcher",
    },
    {
        "email": "lab.member@technoventor.test",
        "first_name": "Lab",
        "last_name": "Member",
        "role": "Lab Member",
    },
    {
        "email": "join.requester@technoventor.test",
        "first_name": "Join",
        "last_name": "Requester",
        "role": None,
    },
]


def user_identity(email: str) -> str:
    return f"demo::{email}"


def upsert_user(account: dict) -> User:
    user, _ = User.objects.get_or_create(
        email=account["email"],
        defaults={
            "identity_provider_id": user_identity(account["email"]),
            "first_name": account["first_name"],
            "last_name": account["last_name"],
            "is_verified": True,
            "is_active": True,
            "is_staff": account.get("is_staff", False),
            "is_superuser": account.get("is_superuser", False),
        },
    )
    user.identity_provider_id = user.identity_provider_id or user_identity(account["email"])
    user.first_name = account["first_name"]
    user.last_name = account["last_name"]
    user.is_verified = True
    user.is_active = True
    user.is_staff = account.get("is_staff", user.is_staff)
    user.is_superuser = account.get("is_superuser", user.is_superuser)
    user.set_password(PASSWORD)
    user.save()
    return user


def role_permissions(role_name: str):
    all_permissions = Permission.objects.all()
    if role_name == "Organisation Admin":
        return all_permissions
    if role_name == "Lab Manager":
        return all_permissions.exclude(module="BILLING")
    if role_name == "Researcher":
        return all_permissions.filter(
            codename__in=[
                "labs:read",
                "projects:read",
                "projects:write",
                "projects:order",
                "inventory:read",
                "machines:read",
                "machines:reserve",
                "attendance:read",
            ]
        )
    return all_permissions.filter(codename__in=["labs:read", "machines:read", "attendance:read"])


def run():
    users = {account["email"]: upsert_user(account) for account in ACCOUNTS}
    owner = users["platform.admin@technoventor.test"]

    org, _ = Organisation.objects.get_or_create(
        slug=ORG_SLUG,
        defaults={
            "name": "Technoventor Demo Organisation",
            "description": "Local demo tenant for premium MIS workflow testing.",
            "phone": "+91 99999 00000",
            "website": "https://technoventor.com",
            "address": {"city": "Nagpur", "state": "Maharashtra", "country": "India"},
            "created_by": owner,
        },
    )
    org.name = "Technoventor Demo Organisation"
    org.description = "Local demo tenant for premium MIS workflow testing."
    org.is_active = True
    org.save()

    lab, _ = Lab.objects.get_or_create(
        organisation=org,
        name="Premium Workflow Lab",
        defaults={
            "description": "Seeded lab with machines, inventory, projects, attendance, and RFID.",
            "phone": "+91 88888 00000",
            "address": {"city": "Nagpur", "floor": "2"},
            "created_by": owner,
        },
    )
    lab.description = "Seeded lab with machines, inventory, projects, attendance, and RFID."
    lab.is_active = True
    lab.save()

    role_map = {}
    for role_name in ["Organisation Admin", "Lab Manager", "Researcher", "Lab Member"]:
        role, _ = Role.objects.get_or_create(
            organisation=org,
            name=role_name,
            defaults={"description": f"Demo {role_name} role", "is_system": True, "created_by": owner},
        )
        role.description = f"Demo {role_name} role"
        role.is_system = True
        role.save()
        role_map[role_name] = role
        for permission in role_permissions(role_name):
            RolePermission.objects.get_or_create(role=role, permission=permission, defaults={"created_by": owner})

    for account in ACCOUNTS:
        user = users[account["email"]]
        if account["email"] == "join.requester@technoventor.test":
            continue
        OrganisationUser.objects.get_or_create(
            organisation=org,
            user=user,
            defaults={"is_admin": account.get("org_admin", False), "created_by": owner},
        )
        org_user = OrganisationUser.objects.get(organisation=org, user=user)
        org_user.is_admin = account.get("org_admin", False)
        org_user.save()

        role = role_map.get(account["role"])
        if role:
            LabUser.objects.get_or_create(
                lab=lab,
                user=user,
                defaults={"role": role, "created_by": owner},
            )

    lab_member = LabUser.objects.get(lab=lab, user=users["lab.member@technoventor.test"])
    LabUserRFID.objects.get_or_create(
        lab_user=lab_member,
        defaults={"rfid_uid": "DEMO-RFID-001", "created_by": owner},
    )

    OrganisationJoinRequest.objects.get_or_create(
        organisation=org,
        lab=lab,
        user=users["join.requester@technoventor.test"],
        defaults={
            "status": OrganisationJoinRequestStatus.PENDING,
            "message": "Please add me to the demo workflow lab.",
            "created_by": users["join.requester@technoventor.test"],
        },
    )

    unit, _ = ItemUnit.objects.get_or_create(
        lab=lab,
        name="Piece",
        defaults={"symbol": "pcs", "created_by": owner},
    )
    category, _ = ItemCategory.objects.get_or_create(
        lab=lab,
        name="Electronics",
        defaults={"created_by": owner},
    )
    item, _ = InventoryItem.objects.get_or_create(
        lab=lab,
        sku="TV-DEMO-ARDUINO",
        defaults={
            "name": "Arduino Uno R3",
            "description": "Demo inventory item for workflow testing.",
            "category": category,
            "unit": unit,
            "type": InventoryItemType.REUSABLE,
            "quantity": Decimal("25"),
            "threshold": Decimal("5"),
            "created_by": owner,
        },
    )
    item.name = "Arduino Uno R3"
    item.category = category
    item.unit = unit
    item.type = InventoryItemType.REUSABLE
    item.quantity = Decimal("25")
    item.threshold = Decimal("5")
    item.save()

    InventoryMovement.objects.get_or_create(
        item=item,
        reference="DEMO-STOCK-OPENING",
        defaults={
            "type": InventoryMovementType.IN,
            "quantity": Decimal("25"),
            "note": "Opening demo stock",
            "created_by": owner,
        },
    )

    machine, _ = Machine.objects.get_or_create(
        lab=lab,
        name="Prusa MK4 3D Printer",
        defaults={
            "description": "Demo machine for reservation and status workflow.",
            "status": MachineStatus.ACTIVE,
            "model_number": "MK4",
            "serial_number": "DEMO-MK4-001",
            "created_by": owner,
        },
    )
    machine.status = MachineStatus.ACTIVE
    machine.save()
    MachineLog.objects.get_or_create(
        machine=machine,
        reference="DEMO-MACHINE-READY",
        defaults={
            "previous_status": MachineStatus.OFF,
            "new_status": MachineStatus.ACTIVE,
            "notes": "Machine prepared for demo testing.",
            "created_by": owner,
        },
    )

    project, _ = Project.objects.get_or_create(
        lab=lab,
        title="Demo Smart Dustbin Prototype",
        defaults={
            "description": "Demo project for project, order, and machine reservation workflows.",
            "priority": "high",
            "start_date": timezone.localdate(),
            "created_by": users["researcher@technoventor.test"],
        },
    )
    ProjectUser.objects.get_or_create(
        project=project,
        user=users["researcher@technoventor.test"],
        defaults={"is_owner": True, "created_by": owner},
    )
    ProjectUser.objects.get_or_create(
        project=project,
        user=users["lab.member@technoventor.test"],
        defaults={"is_owner": False, "created_by": owner},
    )
    order, _ = ProjectOrder.objects.get_or_create(
        project=project,
        notes="Demo inventory order for Arduino boards.",
        defaults={"created_by": users["researcher@technoventor.test"]},
    )
    ProjectOrderLine.objects.get_or_create(
        project_order=order,
        inventory_item=item,
        defaults={"quantity": Decimal("2"), "unit_price": Decimal("850"), "created_by": owner},
    )
    MachineReservation.objects.get_or_create(
        machine=machine,
        project=project,
        booked_from=timezone.now() + timedelta(hours=2),
        booked_till=timezone.now() + timedelta(hours=4),
        defaults={"status": "APPROVED", "notes": "Demo reservation", "created_by": owner},
    )

    UserAttendance.objects.get_or_create(
        lab=lab,
        user=users["lab.member@technoventor.test"],
        check_in_at=timezone.now() - timedelta(hours=3),
        defaults={
            "lab_user": lab_member,
            "check_out_at": timezone.now() - timedelta(hours=1),
            "status": AttendanceStatus.APPROVED,
            "approved_by": users["lab.manager@technoventor.test"],
            "approved_at": timezone.now() - timedelta(minutes=30),
            "created_by": owner,
        },
    )

    plan = Plan.objects.order_by("amount").first()
    if plan:
        subscription, _ = OrganisationSubscription.objects.get_or_create(
            organisation=org,
            provider_subscription_id="sub_demo_technoventor",
            defaults={
                "plan": plan,
                "status": SubscriptionStatus.ACTIVE,
                "provider_customer_id": "cust_demo_technoventor",
                "starts_at": timezone.now(),
                "next_billing_at": timezone.now() + timedelta(days=30),
                "created_by": owner,
            },
        )
        invoice, _ = OrganisationSubscriptionInvoice.objects.get_or_create(
            organisation_subscription=subscription,
            provider_invoice_id="inv_demo_technoventor_001",
            defaults={
                "status": "paid",
                "amount": plan.amount,
                "currency": plan.currency,
                "issued_at": timezone.now() - timedelta(days=1),
                "paid_at": timezone.now(),
                "billing_start": timezone.localdate(),
                "billing_end": timezone.localdate() + timedelta(days=30),
                "created_by": owner,
            },
        )
        OrganisationSubscriptionPayment.objects.get_or_create(
            invoice=invoice,
            provider_payment_id="pay_demo_technoventor_001",
            defaults={
                "method": "upi",
                "status": "captured",
                "amount": plan.amount,
                "currency": plan.currency,
                "email": "platform.admin@technoventor.test",
                "captured_at": timezone.now(),
            },
        )

    print("Demo frontend users created/updated.")
    print("See backend/DEMO_ACCOUNTS.md for local demo credentials (not printed here).")
    for account in ACCOUNTS:
        print(f"{account['email']} | {account.get('role') or 'External join requester'}")
    print(f"Organisation: {org.name} (id={org.id}, slug={org.slug})")
    print(f"Lab: {lab.name} (id={lab.id})")


run()
