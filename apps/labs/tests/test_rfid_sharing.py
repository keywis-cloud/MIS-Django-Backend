"""RFID may be shared across labs and members."""
from django.test import TestCase

from apps.core import iot as iot_service
from apps.iam.models import Role
from apps.labs.models import Lab, LabUser, LabUserRFID
from apps.organisations.models import Organisation, OrganisationUser
from apps.users.models import User


class SharedRfidTests(TestCase):
    def setUp(self):
        self.org = Organisation.objects.create(name="Org", slug="org")
        self.lab_a = Lab.objects.create(organisation=self.org, name="Lab A")
        self.lab_b = Lab.objects.create(organisation=self.org, name="Lab B")
        self.role, _ = Role.objects.get_or_create(
            name="Researcher",
            defaults={"description": "Researcher", "is_system": True},
        )
        self.user_one = User.objects.create_user(
            email="one@test.com",
            password="pass",
            first_name="One",
            last_name="User",
        )
        self.user_two = User.objects.create_user(
            email="two@test.com",
            password="pass",
            first_name="Two",
            last_name="User",
        )
        self.lab_user_a = LabUser.objects.create(
            lab=self.lab_a, user=self.user_one, role=self.role
        )
        self.lab_user_b = LabUser.objects.create(
            lab=self.lab_b, user=self.user_two, role=self.role
        )
        OrganisationUser.objects.create(
            organisation=self.org, user=self.user_one, is_admin=False
        )
        OrganisationUser.objects.create(
            organisation=self.org, user=self.user_two, is_admin=False
        )

    def test_same_uid_in_two_labs(self):
        uid = "0232F200-SHARED"
        LabUserRFID.objects.create(lab_user=self.lab_user_a, rfid_uid=uid)
        LabUserRFID.objects.create(lab_user=self.lab_user_b, rfid_uid=uid)

        match_a = iot_service.resolve_rfid_card(self.lab_a, uid)
        match_b = iot_service.resolve_rfid_card(self.lab_b, uid)
        self.assertEqual(match_a.lab_user.user_id, self.user_one.id)
        self.assertEqual(match_b.lab_user.user_id, self.user_two.id)
