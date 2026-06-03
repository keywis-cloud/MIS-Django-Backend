from rest_framework import serializers


def normalize_cleared_image_url(value):
    """Treat blank client payloads as a cleared image reference."""
    if value in (None, ""):
        return None
    return value


class NullableImageUrlField(serializers.CharField):
    """Accepts null or blank to clear stored image URLs."""

    def __init__(self, **kwargs):
        kwargs.setdefault("allow_blank", True)
        kwargs.setdefault("allow_null", True)
        kwargs.setdefault("required", False)
        super().__init__(**kwargs)

    def to_internal_value(self, data):
        if data in (None, ""):
            return None
        return super().to_internal_value(data)
