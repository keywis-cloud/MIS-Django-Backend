from django.core.management.base import BaseCommand

from apps.iam.services import seed_system_roles


class Command(BaseCommand):
    help = "Sync default IAM permissions onto the three global system roles."

    def handle(self, *args, **options):
        roles = seed_system_roles()
        self.stdout.write(
            self.style.SUCCESS(
                f"Synced permissions for {len(roles)} system role(s): {', '.join(roles)}."
            )
        )
