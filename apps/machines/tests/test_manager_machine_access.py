from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from apps.iam.models import Role
from apps.iam.services import seed_system_roles
from apps.labs.models import Lab, LabUser
from apps.machines.models import Machine
from apps.organisations.models import Organisation, OrganisationUser
from apps.users.models import User


class ManagerMachineAccessTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.org_admin = User.objects.create_user(
            email="orgadmin@mis.test",
            password="pass",
            first_name="Org",
            last_name="Admin",
        )
        self.manager = User.objects.create_user(
            email="manager@mis.test",
            password="pass",
            first_name="Lab",
            last_name="Manager",
        )
        self.student = User.objects.create_user(
            email="student@mis.test",
            password="pass",
            first_name="Lab",
            last_name="Member",
        )
        self.org = Organisation.objects.create(name="Machine Org", slug="machine-org")
        OrganisationUser.objects.create(
            organisation=self.org,
            user=self.org_admin,
            is_admin=True,
            created_by=self.org_admin,
        )
        seed_system_roles(created_by=self.org_admin)

        self.lab = Lab.objects.create(organisation=self.org, name="Machine Lab")
        self.manager_role = Role.objects.get(name="Lab Manager")
        self.member_role = Role.objects.get(name="Lab Member")
        LabUser.objects.create(
            lab=self.lab,
            user=self.manager,
            role=self.manager_role,
            created_by=self.org_admin,
        )
        LabUser.objects.create(
            lab=self.lab,
            user=self.student,
            role=self.member_role,
            created_by=self.org_admin,
        )
        self.machine = Machine.objects.create(
            lab=self.lab,
            name="Laser Cutter",
            serial_number="LC-001",
            created_by=self.org_admin,
        )

    def _path(self, suffix: str) -> str:
        return f"/api/v1/machines/{suffix}"

    def test_manager_can_list_machines(self):
        self.client.force_authenticate(user=self.manager)

        response = self.client.get(self._path(f"labs/{self.lab.id}/"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Laser Cutter")

    def test_manager_can_create_machine(self):
        self.client.force_authenticate(user=self.manager)

        response = self.client.post(
            self._path(f"labs/{self.lab.id}/"),
            {
                "name": "3D Printer",
                "serial_number": "PR-002",
                "description": "FDM printer",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Machine.objects.filter(lab=self.lab, name="3D Printer").exists()
        )

    def test_manager_can_view_iot_device_status(self):
        self.client.force_authenticate(user=self.manager)

        response = self.client.get(
            self._path(f"labs/{self.lab.id}/{self.machine.id}/iot-device/")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["error"], False)
        self.assertIn("linked", response.data["data"])

    def test_manager_can_view_iot_install_setup_code(self):
        self.client.force_authenticate(user=self.manager)

        response = self.client.get(
            self._path(f"labs/{self.lab.id}/{self.machine.id}/iot-install/")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["error"], False)
        self.assertEqual(response.data["data"]["setup_code"], self.machine.setup_code)
        self.assertEqual(response.data["data"]["machine_name"], self.machine.name)
