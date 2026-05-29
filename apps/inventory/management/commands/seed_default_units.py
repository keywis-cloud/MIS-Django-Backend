from django.core.management.base import BaseCommand

from apps.inventory.models import ItemUnit
from apps.inventory.services import ensure_default_units_for_lab
from apps.labs.models import Lab


class Command(BaseCommand):
    help = "Seed default inventory units (pcs, kg, L, m, box) for all active labs."

    def add_arguments(self, parser):
        parser.add_argument(
            "--lab-id",
            type=int,
            help="Only seed units for this lab id.",
        )

    def handle(self, *args, **options):
        labs = Lab.objects.all()
        lab_id = options.get("lab_id")
        if lab_id is not None:
            labs = labs.filter(pk=lab_id)
            if not labs.exists():
                self.stderr.write(self.style.ERROR(f"Lab {lab_id} not found or is deleted."))
                return

        lab_count = labs.count()
        total_created = 0
        for lab in labs.iterator():
            created = ensure_default_units_for_lab(lab)
            total_created += created
            self.stdout.write(
                f"Lab {lab.pk} ({lab.name}): {created} unit(s) created, "
                f"{ItemUnit.objects.filter(lab=lab).count()} total active"
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. {total_created} unit(s) created across {lab_count} lab(s)."
            )
        )
