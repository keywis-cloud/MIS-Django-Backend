"""Unit tests for machine-only IoT flow."""
from django.test import TestCase

from apps.core import iot as iot_service


class ParseUserRfidTests(TestCase):
    def test_splits_uid_and_block_payload(self):
        parsed = iot_service.parse_user_rfid("a1b2c3d4-userdata")
        self.assertEqual(parsed.card_uid, "A1B2C3D4")
        self.assertEqual(parsed.block_payload, "userdata")


class BuildFirmwareConfigTests(TestCase):
    def test_excludes_lab_key(self):
        class FakeMachine:
            api_key = "machine-uuid"

        config = iot_service.build_firmware_config(
            api_base_url="http://localhost:8000/api/v1",
            machine=FakeMachine(),
        )
        self.assertEqual(config["machineApiKey"], "machine-uuid")
        self.assertNotIn("labApiKey", config)
