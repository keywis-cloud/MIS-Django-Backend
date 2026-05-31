from django.core.management.base import BaseCommand

from apps.iam.services import ensure_default_roles
from apps.organisations.models import Organisation


class Command(BaseCommand):
    help = "Attach default IAM permissions to system roles for every organisation."

    def handle(self, *args, **options):
        count = 0
        for org in Organisation.objects.filter(deleted_at__isnull=True):
            ensure_default_roles(org.id)
            count += 1
        self.stdout.write(
            self.style.SUCCESS(f"Synced default role permissions for {count} organisation(s).")
        )
