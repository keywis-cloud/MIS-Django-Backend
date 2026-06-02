"""Lab Manager inventory access is opt-in via invite flag."""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from apps.core.permissions import HasLabInventoryWrite
from apps.iam.models import Permission, PermissionModule, Role, RolePermission
from apps.iam.services import seed_system_roles
from apps.labs.models import Lab, LabUser
from apps.labs.services import upsert_lab_membership_from_invite, user_can_manage_lab_inventory
from apps.organisations.models import Organisation, OrganisationInvite, OrganisationInviteStatus, OrganisationUser
from apps.users.models import User


class LabManagerInventoryAccessTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@test.com",
            password="pass",
            first_name="Org",
            last_name="Admin",
        )
        self.manager = User.objects.create_user(
            email="manager@test.com",
            password="pass",
            first_name="Lab",
            last_name="Manager",
        )
        self.org = Organisation.objects.create(name="Test Org", slug="test-org-inv")
        OrganisationUser.objects.create(
            organisation=self.org,
            user=self.admin,
            is_admin=True,
            created_by=self.admin,
        )
        seed_system_roles(created_by=self.admin)
        self.lab = Lab.objects.create(organisation=self.org, name="Main Lab")
        self.manager_role = Role.objects.get(name="Lab Manager")

        for codename in ("inventory:read", "inventory:write"):
            Permission.objects.get_or_create(
                codename=codename,
                defaults={
                    "name": codename,
                    "module": PermissionModule.INVENTORY,
                },
            )

    def _invite(self, *, can_manage_inventory: bool) -> OrganisationInvite:
        return OrganisationInvite.objects.create(
            organisation=self.org,
            invited_by=self.admin,
            email=self.manager.email,
            lab=self.lab,
            role=self.manager_role,
            can_manage_inventory=can_manage_inventory,
            status=OrganisationInviteStatus.PENDING,
            expires_at=timezone.now() + timedelta(days=7),
            created_by=self.admin,
        )

    def test_manager_without_flag_cannot_manage_inventory(self):
        invite = self._invite(can_manage_inventory=False)
        upsert_lab_membership_from_invite(invite, self.manager, created_by=self.admin)
        self.assertFalse(user_can_manage_lab_inventory(self.manager, self.lab))

    def test_manager_with_invite_flag_can_manage_inventory(self):
        invite = self._invite(can_manage_inventory=True)
        upsert_lab_membership_from_invite(invite, self.manager, created_by=self.admin)
        self.assertTrue(user_can_manage_lab_inventory(self.manager, self.lab))

    def test_has_lab_inventory_write_uses_flag(self):
        invite = self._invite(can_manage_inventory=True)
        upsert_lab_membership_from_invite(invite, self.manager, created_by=self.admin)

        class View:
            kwargs = {"lab_id": self.lab.id}

        class Request:
            user = self.manager

        permission = HasLabInventoryWrite()
        self.assertTrue(permission.has_permission(Request(), View()))

    def test_lab_manager_role_lacks_inventory_codename_by_default(self):
        has_inventory = RolePermission.objects.filter(
            role=self.manager_role,
            permission__codename="inventory:write",
        ).exists()
        self.assertFalse(has_inventory)

    def test_lab_user_stores_flag_from_invite(self):
        invite = self._invite(can_manage_inventory=True)
        upsert_lab_membership_from_invite(invite, self.manager, created_by=self.admin)
        lab_user = LabUser.objects.get(lab=self.lab, user=self.manager)
        self.assertTrue(lab_user.can_manage_inventory)

    def test_lab_manager_role_has_all_machine_permissions(self):
        expected_machine_permissions = {
            "machines:read",
            "machines:write",
            "machines:reserve",
            "machines:status_log",
        }
        actual_machine_permissions = set(
            RolePermission.objects.filter(
                role=self.manager_role,
                permission__codename__in=expected_machine_permissions,
            ).values_list("permission__codename", flat=True)
        )
        self.assertEqual(actual_machine_permissions, expected_machine_permissions)
