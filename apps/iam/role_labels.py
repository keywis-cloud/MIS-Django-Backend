"""Display label helpers for role names shown in API/UI payloads."""

from apps.iam.role_defaults import normalize_role_name


def to_display_role_name(role_name: str) -> str:
    """Convert canonical/internal role names to user-facing labels."""
    canonical = normalize_role_name(role_name)
    return canonical
