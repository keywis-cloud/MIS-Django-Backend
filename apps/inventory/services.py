from apps.inventory.models import ItemUnit

# Default measurement units seeded for every lab (symbol unique per lab).
DEFAULT_LAB_UNITS = (
    ("Number", "Nos"),
    ("Kilogram", "kg"),
    ("Liter", "L"),
    ("Meter", "m"),
    ("Box", "box"),
)

# Legacy count unit symbol kept for labs seeded before Nos was introduced.
LEGACY_COUNT_UNIT_SYMBOL = "pcs"


def ensure_default_units_for_lab(lab, created_by=None) -> int:
    """
    Create the standard unit set for a lab if missing.
    Idempotent: existing units matched by lab + symbol are left unchanged.
    Returns the number of units created.
    """
    created_count = 0
    for name, symbol in DEFAULT_LAB_UNITS:
        _, created = ItemUnit.objects.get_or_create(
            lab=lab,
            symbol=symbol,
            defaults={"name": name, "created_by": created_by},
        )
        if created:
            created_count += 1
    return created_count
