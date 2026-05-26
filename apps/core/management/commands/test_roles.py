from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model
from apps.organisations.models import Organisation, OrganisationUser
from apps.labs.models import Lab, LabUser
from apps.iam.models import Role, Permission, RolePermission

User = get_user_model()

class Command(BaseCommand):
    help = "Performs an end-to-end live RBAC security and role audit to verify permission enforcement."

    def handle(self, *args, **options):
        self.stdout.write("=================================================================")
        self.stdout.write("              TECHNOVENTOR LRP ROLE ENFORCEMENT AUDIT            ")
        self.stdout.write("=================================================================")

        with transaction.atomic():
            # 1. Setup Shell
            org = self.setup_organisation()
            lab = self.setup_lab(org)
            
            # 2. Setup System Roles
            roles = self.setup_roles(org)
            
            # 3. Associate Permissions to Roles
            self.map_role_permissions(roles)
            
            # 4. Provision User Profiles
            users = self.provision_users()
            
            # 5. Map Users to Organisation and Lab Roles
            self.assign_user_roles(org, lab, users, roles)
            
            # 6. Execute Simulated RBAC Assertions
            self.run_security_audit(lab, users)

        self.stdout.write("=================================================================")
        self.stdout.write(self.style.SUCCESS("           RBAC ENFORCEMENT AUDIT PASSED WITH 100% SUCCESS!      "))
        self.stdout.write("=================================================================")

    def setup_organisation(self):
        org, created = Organisation.objects.get_or_create(
            slug="technoventor-innovations",
            defaults={
                "name": "Technoventor Innovations",
                "description": "A Makerspace Company",
                "is_active": True
            }
        )
        self.stdout.write(f"Organisation: {org.name} ({'Created' if created else 'Existing'})")
        return org

    def setup_lab(self, org):
        lab, created = Lab.objects.get_or_create(
            organisation=org,
            name="Electronics & IoT Lab",
            defaults={
                "description": "State-of-the-art electronics design and prototyping makerspace.",
                "is_active": True
            }
        )
        self.stdout.write(f"Lab Facility: {lab.name} ({'Created' if created else 'Existing'})")
        return lab

    def setup_roles(self, org):
        role_names = ["Org Admin", "Lab Manager", "Researcher", "Viewer"]
        roles = {}
        for rname in role_names:
            role, created = Role.objects.get_or_create(
                organisation=org,
                name=rname,
                defaults={
                    "description": f"Standard LRP {rname} security role",
                    "is_system": True
                }
            )
            roles[rname] = role
        self.stdout.write(f"Roles Scoped to Organisation: {list(roles.keys())}")
        return roles

    def map_role_permissions(self, roles):
        self.stdout.write("Mapping module permission nodes to role definitions...")
        
        # Clear prior permissions to make it idempotent
        for role in roles.values():
            RolePermission.objects.filter(role=role).delete()

        # Fetch permissions
        all_perms = {p.codename: p for p in Permission.objects.all()}

        # 1. Org Admin gets everything
        for perm in all_perms.values():
            RolePermission.objects.create(role=roles["Org Admin"], permission=perm)

        # 2. Lab Manager Permissions
        manager_codenames = [
            "inventory:read", "inventory:write",
            "machines:read", "machines:write", "machines:status_log",
            "projects:read", "projects:write", "projects:order", "projects:return",
            "labs:read", "labs:rfid",
            "attendance:read", "attendance:write",
            "settings:read", "settings:write",
            "reports:read"
        ]
        for cn in manager_codenames:
            if cn in all_perms:
                RolePermission.objects.create(role=roles["Lab Manager"], permission=all_perms[cn])

        # 3. Researcher Permissions
        researcher_codenames = [
            "inventory:read",
            "machines:read", "machines:reserve",
            "projects:read", "projects:order",
            "labs:read"
        ]
        for cn in researcher_codenames:
            if cn in all_perms:
                RolePermission.objects.create(role=roles["Researcher"], permission=all_perms[cn])

        # 4. Viewer Permissions
        viewer_codenames = [
            "inventory:read",
            "machines:read",
            "projects:read",
            "labs:read"
        ]
        for cn in viewer_codenames:
            if cn in all_perms:
                RolePermission.objects.create(role=roles["Viewer"], permission=all_perms[cn])

        self.stdout.write("Successfully completed permission mappings.")

    def provision_users(self):
        self.stdout.write("Provisioning active user accounts for audit...")
        user_profiles = [
            ("admin@technoventor.com", "Alex", "Admin"),
            ("manager@technoventor.com", "Sarah", "Manager"),
            ("researcher@technoventor.com", "David", "Researcher"),
            ("viewer@technoventor.com", "Rohan", "Viewer")
        ]
        users = {}
        for email, fname, lname in user_profiles:
            # Delete if exists to refresh state
            User.objects.filter(email=email).delete()
            user = User.objects.create_user(
                email=email,
                password="password123",
                first_name=fname,
                last_name=lname,
                is_verified=True
            )
            users[email] = user
        return users

    def assign_user_roles(self, org, lab, users, roles):
        self.stdout.write("Mapping users to Tenant Membership and Lab Facilities...")
        
        # Org Membership Mapping
        OrganisationUser.objects.create(organisation=org, user=users["admin@technoventor.com"], is_admin=True)
        OrganisationUser.objects.create(organisation=org, user=users["manager@technoventor.com"], is_admin=False)
        OrganisationUser.objects.create(organisation=org, user=users["researcher@technoventor.com"], is_admin=False)
        OrganisationUser.objects.create(organisation=org, user=users["viewer@technoventor.com"], is_admin=False)

        # Lab Membership Mapping with Scoped Roles
        LabUser.objects.create(lab=lab, user=users["admin@technoventor.com"], role=roles["Org Admin"])
        LabUser.objects.create(lab=lab, user=users["manager@technoventor.com"], role=roles["Lab Manager"])
        LabUser.objects.create(lab=lab, user=users["researcher@technoventor.com"], role=roles["Researcher"])
        LabUser.objects.create(lab=lab, user=users["viewer@technoventor.com"], role=roles["Viewer"])

    def run_security_audit(self, lab, users):
        self.stdout.write("\n------------------ EXECUTING live SECURITY ASSERTIONS ------------------")

        # Assertion Helper
        def assert_permission(user, codename, expected):
            # Evaluate using our standard HasLabPermission database lookup logic
            has_perm = RolePermission.objects.filter(
                role__lab_users__lab=lab,
                role__lab_users__user=user,
                role__lab_users__deleted_at__isnull=True,
                permission__codename=codename,
            ).exists()
            
            status_text = "GRANTED" if has_perm else "DENIED"
            success = (has_perm == expected)
            symbol = "[OK]" if success else "[FAIL]"
            
            msg = f"User: {user.email:<30} | Action: {codename:<18} | Status: {status_text:<8} | Audit: {symbol}"
            if success:
                self.stdout.write(self.style.SUCCESS(msg))
            else:
                self.stdout.write(self.style.ERROR(msg))
                raise AssertionError(f"Security Assertion failed for {user.email} -> {codename}")

        # 1. Test VIEWER permissions (Read-only check)
        assert_permission(users["viewer@technoventor.com"], "inventory:read", expected=True)
        assert_permission(users["viewer@technoventor.com"], "inventory:write", expected=False)
        assert_permission(users["viewer@technoventor.com"], "machines:reserve", expected=False)

        # 2. Test RESEARCHER permissions (Reserve and read, no writing supplies)
        assert_permission(users["researcher@technoventor.com"], "inventory:read", expected=True)
        assert_permission(users["researcher@technoventor.com"], "machines:reserve", expected=True)
        assert_permission(users["researcher@technoventor.com"], "inventory:write", expected=False)

        # 3. Test LAB MANAGER permissions (Full writing control on lab)
        assert_permission(users["manager@technoventor.com"], "inventory:write", expected=True)
        assert_permission(users["manager@technoventor.com"], "machines:write", expected=True)
        assert_permission(users["manager@technoventor.com"], "settings:write", expected=True)

        # 4. Test ORG ADMIN permissions (Universal rights)
        assert_permission(users["admin@technoventor.com"], "inventory:write", expected=True)
        assert_permission(users["admin@technoventor.com"], "billing:write", expected=True)
        assert_permission(users["admin@technoventor.com"], "settings:write", expected=True)

        self.stdout.write("------------------ SECURITY ASSERTIONS PASSED CLEANLY! -----------------\n")
