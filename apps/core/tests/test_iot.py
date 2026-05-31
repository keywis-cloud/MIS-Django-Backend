"""Unit tests for machine-only IoT flow."""
from django.test import TestCase

from apps.core import iot as iot_service


class ParseUserRfidTests(TestCase):
    def test_splits_hex_uid_and_block_payload(self):
        parsed = iot_service.parse_user_rfid("a1b2c3d4-userdata")
        self.assertEqual(parsed.card_uid, "A1B2C3D4")
        self.assertEqual(parsed.block_payload, "userdata")

    def test_candidates_for_demo_uid_with_block_suffix(self):
        self.assertEqual(
            iot_service.rfid_uid_candidates("WOKWI-SIM-01-sim"),
            ["WOKWI-SIM-01-SIM", "WOKWI-SIM-01", "WOKWI"],
        )

    def test_candidates_for_portal_uid_only(self):
        self.assertEqual(
            iot_service.rfid_uid_candidates("WOKWI-SIM-01"),
            ["WOKWI-SIM-01", "WOKWI-SIM", "WOKWI"],
        )

    def test_uid_only_without_block_suffix(self):
        parsed = iot_service.parse_user_rfid("WOKWI-SIM-01")
        self.assertEqual(parsed.card_uid, "WOKWI-SIM-01")
        self.assertEqual(parsed.block_payload, "")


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
