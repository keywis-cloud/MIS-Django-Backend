import re

FIELD_LABELS = {
    "slug": "Organisation link",
    "logo_url": "Logo",
    "image_url": "Image",
    "name": "Name",
    "address": "Address",
    "phone": "Phone number",
    "website": "Website",
    "description": "Description",
    "email": "Email address",
    "password": "Password",
    "first_name": "First name",
    "last_name": "Last name",
    "organisation_name": "Organisation name",
    "organisation_slug": "Organisation link",
    "organisation_phone": "Organisation phone",
    "organisation_website": "Organisation website",
    "organisation_logo_url": "Organisation logo",
    "organisation_description": "Organisation description",
    "organisation_address": "Organisation address",
    "lab": "Lab",
    "role": "Role",
    "can_manage_inventory": "Inventory access",
    "booking_window_start": "Booking start time",
    "booking_window_end": "Booking end time",
    "slot_duration_minutes": "Slot duration",
    "no_show_grace_minutes": "No-show grace period",
}

MESSAGE_REWRITES = [
    (re.compile(r"this field is required\.?", re.I), "Please fill in this field."),
    (re.compile(r"this field may not be blank\.?", re.I), "Please fill in this field."),
    (re.compile(r"may not be null\.?", re.I), "Please fill in this field."),
    (
        re.compile(r"an organisation with this slug already exists\.?", re.I),
        "That organisation link is already taken. Please choose a different one.",
    ),
    (re.compile(r"address must be a json object\.?", re.I), "Please enter a valid address."),
    (re.compile(r"must be a json object\.?", re.I), "Please check this value and try again."),
    (re.compile(r"enter a valid url\.?", re.I), "Please enter a valid website address."),
    (re.compile(r"enter a valid email address\.?", re.I), "Please enter a valid email address."),
    (re.compile(r"valid integer is required\.?", re.I), "Please enter a whole number."),
    (re.compile(r"valid number is required\.?", re.I), "Please enter a number."),
    (re.compile(r"validation error\.?", re.I), "Please check the form and try again."),
]


def humanize_field_label(field_key: str) -> str | None:
    if field_key in {"non_field_errors", "message", "detail"}:
        return None
    if field_key in FIELD_LABELS:
        return FIELD_LABELS[field_key]
    normalized = field_key.replace("_", " ").strip()
    if not normalized:
        return None
    return normalized[0].upper() + normalized[1:]


def humanize_error_message(message: str) -> str:
    text = (message or "").strip()
    if not text:
        return "Something went wrong. Please try again."

    for pattern, replacement in MESSAGE_REWRITES:
        if pattern.search(text):
            return pattern.sub(replacement, text)

    return text


def humanize_field_error(field_key: str, message: str) -> str:
    friendly = humanize_error_message(str(message))
    label = humanize_field_label(field_key)
    if not label or field_key in {"non_field_errors", "message"}:
        return friendly
    if friendly == "Please fill in this field.":
        return f"Please enter {label.lower()}."
    if friendly.lower().startswith(label.lower()):
        return friendly
    return f"{label}: {friendly}"
