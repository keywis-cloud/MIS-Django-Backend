import os
from datetime import date, timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand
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
    CartItem,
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


DEMO_PASSWORD = "Technoventor@123"

DEMO_USERS = [
    {
        "email": "platform.admin@technoventor.com",
        "first_name": "Platform",
        "last_name": "Admin",
        "is_staff": True,
        "is_superuser": True,
    },
    {
        "email": "org.admin@technoventor.com",
        "first_name": "Organisation",
        "last_name": "Admin",
    },
    {
        "email": "lab.manager@technoventor.com",
        "first_name": "Lab",
        "last_name": "Manager",
    },
    {
        "email": "researcher@technoventor.com",
        "first_name": "Project",
        "last_name": "Researcher",
    },
    {
        "email": "member@technoventor.com",
        "first_name": "Lab",
        "last_name": "Member",
    },
    {
        "email": "join.request@technoventor.com",
        "first_name": "Join",
        "last_name": "Requester",
    },
]


class Command(BaseCommand):
    help = "Seed local demo users and workflow data for premium frontend testing."

    def handle(self, *args, **options):
        if not settings.DEBUG and os.environ.get("ALLOW_DEMO_SEED", "").lower() not in (
            "1",
            "true",
            "yes",
        ):
            self.stdout.write(
                self.style.WARNING(
                    "Skipping seed_demo_workflow in production. "
                    "For local demo data use DEBUG=True or ALLOW_DEMO_SEED=true on staging only."
                )
            )
            return

        users = self.seed_users()
        org = self.seed_organisation(users)
        roles = self.seed_roles(org, users["platform.admin@technoventor.com"])
        lab = self.seed_lab(org, users, roles)
        secondary_lab = self.seed_secondary_lab(org, users, roles)
        inventory_item = self.seed_inventory(lab, users["lab.manager@technoventor.com"])
        extra_inventory_items = self.seed_additional_inventory(
            lab, users["lab.manager@technoventor.com"]
        )
        self.seed_additional_inventory(secondary_lab, users["lab.manager@technoventor.com"])
        project = self.seed_project(lab, users, inventory_item)
        self.seed_additional_projects(
            lab, users, extra_inventory_items[0] if extra_inventory_items else inventory_item
        )
        machine = self.seed_machine(lab, project, users)
        self.seed_machine(secondary_lab, project, users)
        self.seed_attendance(lab, users, roles)
        self.seed_additional_attendance(lab, users, roles)
        self.seed_cart(lab, users["researcher@technoventor.com"], [inventory_item, *extra_inventory_items])
        self.seed_billing(org, users["org.admin@technoventor.com"])
        self.seed_join_request(org, lab, users["join.request@technoventor.com"])

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo workflow data is ready ({len(DEMO_USERS)} users). "
                "Credentials are documented in backend/DEMO_ACCOUNTS.md (local use only)."
            )
        )

    def seed_users(self):
        users = {}
        for demo_user in DEMO_USERS:
            defaults = {
                "first_name": demo_user["first_name"],
                "last_name": demo_user["last_name"],
                "is_verified": True,
                "is_active": True,
                "is_staff": demo_user.get("is_staff", False),
                "is_superuser": demo_user.get("is_superuser", False),
            }
            user, _ = User.objects.update_or_create(
                email=demo_user["email"],
                defaults=defaults,
            )
            user.set_password(DEMO_PASSWORD)
            user.save(update_fields=["password"])
            users[demo_user["email"]] = user
        return users

    def seed_organisation(self, users):
        org, _ = Organisation.objects.update_or_create(
            slug="technoventor-demo",
            defaults={
                "name": "Technoventor Demo Organisation",
                "description": "Local workflow testing tenant for the premium MIS frontend.",
                "phone": "+91-9999999999",
                "website": "https://technoventor.com",
                "address": {
                    "line1": "Demo Makerspace",
                    "city": "Nagpur",
                    "state": "Maharashtra",
                    "country": "India",
                },
                "is_active": True,
                "created_by": users["platform.admin@technoventor.com"],
            },
        )

        for email, user in users.items():
            if email == "join.request@technoventor.com":
                continue
            OrganisationUser.objects.update_or_create(
                organisation=org,
                user=user,
                defaults={
                    "is_admin": email in {
                        "platform.admin@technoventor.com",
                        "org.admin@technoventor.com",
                    },
                    "created_by": users["platform.admin@technoventor.com"],
                },
            )
        return org

    def seed_roles(self, org, creator):
        role_specs = {
            "Organisation Admin": Permission.objects.all(),
            "Lab Manager": Permission.objects.exclude(module__in=["BILLING", "SETTINGS"]),
            "Researcher": Permission.objects.filter(
                codename__in=[
                    "projects:read",
                    "projects:write",
                    "projects:order",
                    "machines:read",
                    "machines:reserve",
                    "inventory:read",
                    "attendance:read",
                ]
            ),
            "Lab Member": Permission.objects.filter(
                codename__in=[
                    "labs:read",
                    "projects:read",
                    "machines:read",
                    "inventory:read",
                    "attendance:read",
                ]
            ),
        }
        roles = {}
        for role_name, permissions in role_specs.items():
            role, _ = Role.objects.update_or_create(
                organisation=org,
                name=role_name,
                defaults={
                    "description": f"Demo {role_name.lower()} role.",
                    "is_system": True,
                    "created_by": creator,
                },
            )
            for permission in permissions:
                RolePermission.objects.get_or_create(
                    role=role,
                    permission=permission,
                    defaults={"created_by": creator},
                )
            roles[role_name] = role
        return roles

    def seed_lab(self, org, users, roles):
        lab, _ = Lab.objects.update_or_create(
            organisation=org,
            name="Premium Workflow Lab",
            defaults={
                "description": "Demo lab for inventory, machines, attendance, and projects.",
                "phone": "+91-8888888888",
                "address": {"city": "Nagpur", "floor": "1"},
                "is_active": True,
                "created_by": users["org.admin@technoventor.com"],
            },
        )

        assignments = {
            "platform.admin@technoventor.com": "Organisation Admin",
            "org.admin@technoventor.com": "Organisation Admin",
            "lab.manager@technoventor.com": "Lab Manager",
            "researcher@technoventor.com": "Researcher",
            "member@technoventor.com": "Lab Member",
        }
        for email, role_name in assignments.items():
            lab_user, _ = LabUser.objects.update_or_create(
                lab=lab,
                user=users[email],
                defaults={
                    "role": roles[role_name],
                    "created_by": users["org.admin@technoventor.com"],
                },
            )
            LabUserRFID.objects.update_or_create(
                lab_user=lab_user,
                defaults={
                    "rfid_uid": f"DEMO-{users[email].id:04d}",
                    "created_by": users["lab.manager@technoventor.com"],
                },
            )
        return lab

    def seed_secondary_lab(self, org, users, roles):
        lab, _ = Lab.objects.update_or_create(
            organisation=org,
            name="Rapid Prototyping Lab",
            defaults={
                "description": "Secondary lab for cross-lab data and realistic dashboard metrics.",
                "phone": "+91-7777777777",
                "address": {"city": "Nagpur", "floor": "2"},
                "is_active": True,
                "created_by": users["org.admin@technoventor.com"],
            },
        )

        assignments = {
            "platform.admin@technoventor.com": "Organisation Admin",
            "org.admin@technoventor.com": "Organisation Admin",
            "lab.manager@technoventor.com": "Lab Manager",
            "researcher@technoventor.com": "Researcher",
        }
        for email, role_name in assignments.items():
            lab_user, _ = LabUser.objects.update_or_create(
                lab=lab,
                user=users[email],
                defaults={
                    "role": roles[role_name],
                    "created_by": users["org.admin@technoventor.com"],
                },
            )
            LabUserRFID.objects.update_or_create(
                lab_user=lab_user,
                defaults={
                    "rfid_uid": f"RAPID-{users[email].id:04d}",
                    "created_by": users["lab.manager@technoventor.com"],
                },
            )
        return lab

    def seed_inventory(self, lab, creator):
        category, _ = ItemCategory.objects.update_or_create(
            lab=lab,
            name="Fabrication Materials",
            defaults={"created_by": creator},
        )
        unit = ItemUnit.objects.filter(lab=lab, symbol="pcs").first()
        if unit:
            unit.name = "Pieces"
            unit.created_by = unit.created_by or creator
            unit.save(update_fields=["name", "created_by", "updated_at"])
        else:
            unit = ItemUnit.objects.create(
                lab=lab,
                name="Pieces",
                symbol="pcs",
                created_by=creator,
            )
        item, _ = InventoryItem.objects.update_or_create(
            lab=lab,
            sku="DEMO-PLA-001",
            defaults={
                "category": category,
                "unit": unit,
                "name": "PLA Filament Spool",
                "description": "Demo consumable used by project order workflows.",
                "type": InventoryItemType.CONSUMABLE,
                "quantity": Decimal("25"),
                "threshold": Decimal("5"),
                "created_by": creator,
            },
        )
        InventoryMovement.objects.get_or_create(
            item=item,
            type=InventoryMovementType.IN,
            reference="DEMO-SEED",
            defaults={
                "quantity": Decimal("25"),
                "note": "Initial demo stock.",
                "created_by": creator,
            },
        )
        return item

    def seed_additional_inventory(self, lab, creator):
        unit = ItemUnit.objects.filter(lab=lab, symbol="pcs").first()
        if not unit:
            unit = ItemUnit.objects.create(
                lab=lab,
                name="Pieces",
                symbol="pcs",
                created_by=creator,
            )

        category_map = {
            "Electronics": [
                ("DEMO-ARDUINO-001", "Arduino Uno R3", InventoryItemType.REUSABLE, Decimal("18"), Decimal("4")),
                ("DEMO-SENSOR-001", "Ultrasonic Sensor HC-SR04", InventoryItemType.CONSUMABLE, Decimal("60"), Decimal("15")),
            ],
            "Mechanical": [
                ("DEMO-BOLT-M4", "M4 Bolt Pack", InventoryItemType.CONSUMABLE, Decimal("500"), Decimal("120")),
            ],
        }
        created_items = []
        for category_name, specs in category_map.items():
            category, _ = ItemCategory.objects.update_or_create(
                lab=lab,
                name=category_name,
                defaults={"created_by": creator},
            )
            for sku, name, item_type, quantity, threshold in specs:
                item, _ = InventoryItem.objects.update_or_create(
                    lab=lab,
                    sku=sku,
                    defaults={
                        "category": category,
                        "unit": unit,
                        "name": name,
                        "description": f"Demo item for {category_name.lower()} workflows.",
                        "type": item_type,
                        "quantity": quantity,
                        "threshold": threshold,
                        "created_by": creator,
                    },
                )
                InventoryMovement.objects.get_or_create(
                    item=item,
                    type=InventoryMovementType.IN,
                    reference=f"DEMO-STOCK-{sku}",
                    defaults={
                        "quantity": quantity,
                        "note": "Initial stock for demo scenarios.",
                        "created_by": creator,
                    },
                )
                created_items.append(item)
        return created_items

    def seed_project(self, lab, users, inventory_item):
        project, _ = Project.objects.update_or_create(
            lab=lab,
            title="Demo Smart Prototype",
            defaults={
                "description": "Project used to test orders and reservations.",
                "priority": "high",
                "status": "ACTIVE",
                "start_date": date.today(),
                "created_by": users["researcher@technoventor.com"],
            },
        )
        for email, is_owner in {
            "researcher@technoventor.com": True,
            "member@technoventor.com": False,
        }.items():
            ProjectUser.objects.update_or_create(
                project=project,
                user=users[email],
                defaults={"is_owner": is_owner, "created_by": users["researcher@technoventor.com"]},
            )
        order, _ = ProjectOrder.objects.get_or_create(
            number="ORD-DEMO001",
            defaults={
                "project": project,
                "status": "NEW",
                "notes": "Demo inventory order.",
                "created_by": users["researcher@technoventor.com"],
            },
        )
        ProjectOrderLine.objects.get_or_create(
            project_order=order,
            inventory_item=inventory_item,
            defaults={
                "quantity": Decimal("2"),
                "unit_price": Decimal("1200"),
                "created_by": users["researcher@technoventor.com"],
            },
        )
        return project

    def seed_additional_projects(self, lab, users, inventory_item):
        manager = users["lab.manager@technoventor.com"]
        researcher = users["researcher@technoventor.com"]

        active_project, _ = Project.objects.update_or_create(
            lab=lab,
            title="Campus Delivery Robot",
            defaults={
                "description": "Autonomous navigation and obstacle-avoidance prototype.",
                "priority": "very high",
                "status": "ACTIVE",
                "start_date": date.today() - timedelta(days=14),
                "created_by": manager,
            },
        )
        ProjectUser.objects.update_or_create(
            project=active_project,
            user=researcher,
            defaults={"is_owner": True, "created_by": manager},
        )

        planning_project, _ = Project.objects.update_or_create(
            lab=lab,
            title="Air Quality Telemetry Node",
            defaults={
                "description": "Low-power edge telemetry unit with cloud dashboard.",
                "priority": "medium",
                "status": "ACTIVE",
                "start_date": date.today() - timedelta(days=5),
                "created_by": researcher,
            },
        )
        ProjectUser.objects.update_or_create(
            project=planning_project,
            user=users["member@technoventor.com"],
            defaults={"is_owner": False, "created_by": researcher},
        )

        approved_order, _ = ProjectOrder.objects.update_or_create(
            number="ORD-DEMO002",
            defaults={
                "project": active_project,
                "status": "APPROVED",
                "notes": "Approved order for robotics prototype assembly.",
                "created_by": researcher,
            },
        )
        ProjectOrderLine.objects.update_or_create(
            project_order=approved_order,
            inventory_item=inventory_item,
            defaults={
                "quantity": Decimal("4"),
                "unit_price": Decimal("950"),
                "created_by": researcher,
            },
        )

    def seed_machine(self, lab, project, users):
        machine, _ = Machine.objects.update_or_create(
            lab=lab,
            name="Demo 3D Printer",
            defaults={
                "description": "Workflow testing machine.",
                "status": MachineStatus.ACTIVE,
                "model_number": "TV-DEMO-3DP",
                "serial_number": "DEMO-3DP-001",
                "created_by": users["lab.manager@technoventor.com"],
            },
        )
        MachineLog.objects.get_or_create(
            machine=machine,
            previous_status=MachineStatus.OFF,
            new_status=MachineStatus.ACTIVE,
            reference="DEMO-SEED",
            defaults={
                "notes": "Machine activated for demo testing.",
                "created_by": users["lab.manager@technoventor.com"],
            },
        )
        MachineReservation.objects.update_or_create(
            machine=machine,
            project=project,
            booked_from=timezone.now() + timedelta(hours=2),
            defaults={
                "booked_till": timezone.now() + timedelta(hours=4),
                "status": "APPROVED",
                "notes": "Demo reservation.",
                "created_by": users["researcher@technoventor.com"],
            },
        )
        MachineReservation.objects.update_or_create(
            machine=machine,
            project=project,
            booked_from=timezone.now() + timedelta(days=1),
            defaults={
                "booked_till": timezone.now() + timedelta(days=1, hours=2),
                "status": "PENDING",
                "notes": "Pending reservation for approval queue demo.",
                "created_by": users["member@technoventor.com"],
            },
        )
        return machine

    def seed_attendance(self, lab, users, roles):
        lab_user = LabUser.objects.get(
            lab=lab,
            user=users["member@technoventor.com"],
            role=roles["Lab Member"],
        )
        check_in = timezone.now() - timedelta(hours=3)
        UserAttendance.objects.update_or_create(
            lab=lab,
            user=users["member@technoventor.com"],
            check_in_at=check_in,
            defaults={
                "lab_user": lab_user,
                "check_out_at": check_in + timedelta(hours=2),
                "status": AttendanceStatus.PENDING,
                "notes": "Demo pending attendance approval.",
                "created_by": users["member@technoventor.com"],
            },
        )

    def seed_additional_attendance(self, lab, users, roles):
        researcher_lab_user = LabUser.objects.get(
            lab=lab,
            user=users["researcher@technoventor.com"],
            role=roles["Researcher"],
        )
        check_in = timezone.now() - timedelta(days=1, hours=2)
        UserAttendance.objects.update_or_create(
            lab=lab,
            user=users["researcher@technoventor.com"],
            check_in_at=check_in,
            defaults={
                "lab_user": researcher_lab_user,
                "check_out_at": check_in + timedelta(hours=3),
                "status": AttendanceStatus.APPROVED,
                "notes": "Approved attendance entry for analytics realism.",
                "created_by": users["lab.manager@technoventor.com"],
            },
        )

    def seed_cart(self, lab, user, items):
        for index, item in enumerate(items[:3]):
            CartItem.objects.update_or_create(
                user=user,
                lab=lab,
                item=item,
                defaults={
                    "cart_quantity": Decimal(str(index + 1)),
                    "return_date": date.today() + timedelta(days=7 + index),
                    "created_by": user,
                },
            )

    def seed_billing(self, org, creator):
        plan = Plan.objects.filter(is_active=True, is_public=True).order_by("amount").first()
        if not plan:
            return
        subscription, _ = OrganisationSubscription.objects.update_or_create(
            organisation=org,
            provider_subscription_id="sub_demo_technoventor",
            defaults={
                "plan": plan,
                "status": SubscriptionStatus.ACTIVE,
                "provider": "razorpay",
                "provider_customer_id": "cust_demo_technoventor",
                "starts_at": timezone.now() - timedelta(days=15),
                "next_billing_at": timezone.now() + timedelta(days=15),
                "created_by": creator,
            },
        )
        invoice, _ = OrganisationSubscriptionInvoice.objects.update_or_create(
            organisation_subscription=subscription,
            provider_invoice_id="inv_demo_technoventor",
            defaults={
                "status": "paid",
                "amount": plan.amount,
                "currency": plan.currency,
                "issued_at": timezone.now() - timedelta(days=15),
                "paid_at": timezone.now() - timedelta(days=14),
                "billing_start": date.today() - timedelta(days=15),
                "billing_end": date.today() + timedelta(days=15),
                "created_by": creator,
            },
        )
        OrganisationSubscriptionPayment.objects.update_or_create(
            invoice=invoice,
            provider_payment_id="pay_demo_technoventor",
            defaults={
                "method": "card",
                "status": "captured",
                "amount": plan.amount,
                "currency": plan.currency,
                "email": creator.email,
                "captured_at": timezone.now() - timedelta(days=14),
            },
        )

    def seed_join_request(self, org, lab, requester):
        OrganisationJoinRequest.objects.update_or_create(
            organisation=org,
            user=requester,
            lab=lab,
            defaults={
                "status": OrganisationJoinRequestStatus.PENDING,
                "message": "Demo request for approval workflow testing.",
                "created_by": requester,
            },
        )
