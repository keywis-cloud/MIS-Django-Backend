from django.core.management.base import BaseCommand
from django.db import transaction
from apps.iam.models import Permission, PermissionModule
from apps.billing.models import Plan, PlanEntitlement, EntitlementResourceType

class Command(BaseCommand):
    help = "Seeds database with global permission nodes and standard SaaS subscription plans."

    def handle(self, *args, **options):
        self.stdout.write("Starting LRP Database Seeding...")

        with transaction.atomic():
            self.seed_permissions()
            self.seed_billing_plans()

        self.stdout.write(self.style.SUCCESS("LRP Database successfully seeded!"))

    def seed_permissions(self):
        self.stdout.write("Seeding permissions...")
        
        # Modules to action mappings
        permissions_data = [
            # Inventory
            ("inventory:read", "Can view inventory categories, items, and movements", PermissionModule.INVENTORY),
            ("inventory:write", "Can create, update, adjust, and archive inventory", PermissionModule.INVENTORY),
            
            # Machines
            ("machines:read", "Can view machines and telemetry attributes", PermissionModule.MACHINES),
            ("machines:write", "Can register, update, and configure machines", PermissionModule.MACHINES),
            ("machines:reserve", "Can book/reserve laboratory machinery", PermissionModule.MACHINES),
            ("machines:status_log", "Can view machine audit trails and change statuses", PermissionModule.MACHINES),
            
            # Projects
            ("projects:read", "Can view project details, team lists, and material orders", PermissionModule.PROJECTS),
            ("projects:write", "Can create, update, and manage research projects", PermissionModule.PROJECTS),
            ("projects:order", "Can issue inventory supply orders for projects", PermissionModule.PROJECTS),
            ("projects:return", "Can process material returns for project orders", PermissionModule.PROJECTS),

            # Labs
            ("labs:read", "Can view physical laboratory profiles", PermissionModule.LABS),
            ("labs:write", "Can register, update, or manage physical labs", PermissionModule.LABS),
            ("labs:rfid", "Can register RFID cards to lab members", PermissionModule.LABS),
            
            # Users
            ("users:read", "Can view member profiles and account details", PermissionModule.USERS),
            ("users:write", "Can update user accounts and active statuses", PermissionModule.USERS),
            
            # Attendance
            ("attendance:read", "Can view RFID log history", PermissionModule.ATTENDANCE),
            ("attendance:write", "Can approve, reject, or manually adjust attendance records", PermissionModule.ATTENDANCE),
            
            # Billing
            ("billing:read", "Can view plan information, invoices, and payment receipts", PermissionModule.BILLING),
            ("billing:write", "Can update SaaS subscriptions, add-ons, or payment plans", PermissionModule.BILLING),
            
            # Reports
            ("reports:read", "Can access analytical data and dashboards", PermissionModule.REPORTS),
            
            # Settings
            ("settings:read", "Can view lab settings", PermissionModule.SETTINGS),
            ("settings:write", "Can edit laboratory parameters and integrations", PermissionModule.SETTINGS),
        ]

        count = 0
        for codename, name, module in permissions_data:
            perm, created = Permission.objects.get_or_create(
                codename=codename,
                defaults={
                    "name": name,
                    "module": module,
                    "description": name
                }
            )
            if created:
                count += 1
                
        self.stdout.write(f"Seeded {count} new system permission nodes.")

    def seed_billing_plans(self):
        self.stdout.write("Seeding standard billing plans...")

        plans_data = [
            {
                "name": "Free Plan",
                "description": "Standard trial tier for independent researchers and small labs.",
                "amount": 0,
                "billing_period": "monthly",
                "entitlements": {
                    EntitlementResourceType.LAB: 1,
                    EntitlementResourceType.USER: 5,
                    EntitlementResourceType.PROJECT: 2,
                    EntitlementResourceType.MACHINE: 2,
                }
            },
            {
                "name": "Growth Plan",
                "description": "Full-suite access designed for growing laboratory networks and collaborative research teams.",
                "amount": 499900,  # 4,999 INR (in paise)
                "billing_period": "monthly",
                "entitlements": {
                    EntitlementResourceType.LAB: 3,
                    EntitlementResourceType.USER: 30,
                    EntitlementResourceType.PROJECT: 15,
                    EntitlementResourceType.MACHINE: 10,
                }
            },
            {
                "name": "Enterprise Plan",
                "description": "High-volume, multi-org access with maximum limits and premium metabase reporting access.",
                "amount": 1999900,  # 19,999 INR (in paise)
                "billing_period": "monthly",
                "entitlements": {
                    EntitlementResourceType.LAB: 10,
                    EntitlementResourceType.USER: 200,
                    EntitlementResourceType.PROJECT: 100,
                    EntitlementResourceType.MACHINE: 50,
                }
            }
        ]

        for pdata in plans_data:
            plan, created = Plan.objects.get_or_create(
                name=pdata["name"],
                defaults={
                    "description": pdata["description"],
                    "amount": pdata["amount"],
                    "billing_period": pdata["billing_period"],
                    "is_active": True,
                    "is_public": True,
                }
            )
            if created:
                self.stdout.write(f"Created new plan: {plan.name}")
                
            # Seed or sync entitlements
            for rtype, qty in pdata["entitlements"].items():
                PlanEntitlement.objects.get_or_create(
                    plan=plan,
                    resource_type=rtype,
                    defaults={"quantity": qty}
                )
