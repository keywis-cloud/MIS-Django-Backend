from django.test import SimpleTestCase

from apps.core.image_fields import NullableImageUrlField, normalize_cleared_image_url


class ImageFieldTests(SimpleTestCase):
    def test_normalize_cleared_image_url(self):
        self.assertIsNone(normalize_cleared_image_url(None))
        self.assertIsNone(normalize_cleared_image_url(""))
        self.assertEqual(normalize_cleared_image_url("https://cdn.example.com/a.png"), "https://cdn.example.com/a.png")

    def test_nullable_image_url_field_accepts_blank_and_null(self):
        field = NullableImageUrlField()
        self.assertIsNone(field.to_internal_value(None))
        self.assertIsNone(field.to_internal_value(""))
        self.assertEqual(field.to_internal_value("https://cdn.example.com/logo.png"), "https://cdn.example.com/logo.png")
