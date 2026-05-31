"""Booking policy and reservation window validation."""
from datetime import datetime, time, timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework import serializers

from apps.labs.models import Lab
from apps.labs.services import validate_reservation_times
from apps.organisations.models import Organisation


class ValidateReservationTimesTests(TestCase):
    def setUp(self):
        self.org = Organisation.objects.create(name="Test Org", slug="test-org")
        self.lab = Lab.objects.create(
            organisation=self.org,
            name="Test Lab",
            booking_enabled=True,
            booking_window_start=time(9, 0),
            booking_window_end=time(18, 0),
        )

    def _aware(self, hour: int, minute: int = 0) -> datetime:
        tz = timezone.get_current_timezone()
        day = timezone.localdate()
        return timezone.make_aware(datetime.combine(day, time(hour, minute)), tz)

    def test_rejects_when_booking_disabled(self):
        self.lab.booking_enabled = False
        self.lab.save()
        with self.assertRaises(serializers.ValidationError):
            validate_reservation_times(
                self.lab, self._aware(10), self._aware(11)
            )

    def test_rejects_outside_window(self):
        with self.assertRaises(serializers.ValidationError):
            validate_reservation_times(
                self.lab, self._aware(8), self._aware(9)
            )

    def test_accepts_valid_slot(self):
        validate_reservation_times(
            self.lab, self._aware(10), self._aware(11)
        )
