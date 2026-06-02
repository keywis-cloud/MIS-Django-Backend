"""Seed common g↔kg conversions for labs that have those unit symbols."""
from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.inventory.models import ItemUnit, ItemUnitConversion
from apps.labs.models import Lab


class Command(BaseCommand):
    help = "Create g→kg (0.001) and kg→g (1000) conversions per lab when units exist."

    def handle(self, *args, **options):
        created = 0
        for lab in Lab.objects.filter(deleted_at__isnull=True):
            g = ItemUnit.objects.filter(lab=lab, symbol__iexact="g", deleted_at__isnull=True).first()
            kg = ItemUnit.objects.filter(lab=lab, symbol__iexact="kg", deleted_at__isnull=True).first()
            if not g or not kg:
                continue
            for from_unit, to_unit, factor in (
                (g, kg, Decimal("0.001")),
                (kg, g, Decimal("1000")),
            ):
                _, was_created = ItemUnitConversion.objects.get_or_create(
                    lab=lab,
                    from_unit=from_unit,
                    to_unit=to_unit,
                    defaults={"factor": factor},
                )
                if was_created:
                    created += 1

            # Count-unit equivalence: pcs ↔ nos (factor 1) when both exist.
            pcs = ItemUnit.objects.filter(lab=lab, symbol__iexact="pcs", deleted_at__isnull=True).first()
            nos = ItemUnit.objects.filter(lab=lab, symbol__iexact="nos", deleted_at__isnull=True).first()
            if pcs and nos:
                for from_unit, to_unit in ((pcs, nos), (nos, pcs)):
                    _, was_created = ItemUnitConversion.objects.get_or_create(
                        lab=lab,
                        from_unit=from_unit,
                        to_unit=to_unit,
                        defaults={"factor": Decimal("1")},
                    )
                    if was_created:
                        created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} unit conversion(s)."))
