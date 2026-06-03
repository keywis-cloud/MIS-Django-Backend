from django.test import SimpleTestCase
from rest_framework import serializers

from apps.core.exceptions import _format_validation_message, custom_exception_handler
from apps.core.validators import coerce_json_object_field


class CoerceJsonObjectFieldTests(SimpleTestCase):
    def test_accepts_dict(self):
        payload = {"line1": "123 Main St", "city": "Pune"}
        self.assertEqual(coerce_json_object_field(payload), payload)

    def test_accepts_json_string(self):
        self.assertEqual(
            coerce_json_object_field('{"city": "Pune"}'),
            {"city": "Pune"},
        )

    def test_uses_fallback_for_object_object_placeholder(self):
        fallback = {"city": "Pune"}
        self.assertEqual(
            coerce_json_object_field("[object Object]", fallback=fallback),
            fallback,
        )

    def test_rejects_invalid_json(self):
        with self.assertRaises(serializers.ValidationError) as ctx:
            coerce_json_object_field("{not-json")
        self.assertIn("valid address", str(ctx.exception.detail).lower())


class ValidationMessageTests(SimpleTestCase):
    def test_formats_field_errors_in_plain_language(self):
        message = _format_validation_message(
            {
                "slug": ["An organisation with this slug already exists."],
                "address": ["Address must be a JSON object."],
            }
        )
        self.assertIn("organisation link is already taken", message.lower())
        self.assertIn("valid address", message.lower())
        self.assertNotIn("json object", message.lower())
        self.assertNotIn("slug:", message.lower())

    def test_custom_exception_handler_sets_specific_message(self):
        exc = serializers.ValidationError({"name": ["This field may not be blank."]})
        response = custom_exception_handler(exc, context={})
        self.assertEqual(response.data["message"], "Please enter name.")
        self.assertEqual(response.data["code"], "validation_error")
