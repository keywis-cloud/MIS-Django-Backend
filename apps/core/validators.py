import json

from rest_framework import serializers


def coerce_json_object_field(value, *, fallback=None, field_label="Value"):
    """
    Normalize JSON-object model fields from API payloads.
    Accepts dicts, empty values, and JSON strings; preserves fallback when
    the client sends a non-JSON placeholder such as "[object Object]".
    """
    if value in (None, ""):
        return fallback if fallback is not None else {}

    if isinstance(value, dict):
        return value

    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return fallback if fallback is not None else {}
        if stripped == "[object Object]" and fallback is not None:
            return fallback
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise serializers.ValidationError("Please enter a valid address.") from exc
        if not isinstance(parsed, dict):
            raise serializers.ValidationError("Please enter a valid address.")
        return parsed

    raise serializers.ValidationError("Please enter a valid address.")
