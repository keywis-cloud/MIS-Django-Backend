from decimal import Decimal

from apps.inventory.models import InventoryItem
from apps.labs.models import LabUser
from apps.users.models import UserNotificationType
from apps.users.notifications import notify_users


def notify_inventory_below_threshold(item: InventoryItem) -> None:
    """Notify lab managers when stock drops below the configured threshold."""
    if item.threshold <= 0 or item.quantity >= item.threshold:
        return

    from apps.organisations.models import OrganisationUser

    org_admin_ids = set(
        OrganisationUser.objects.filter(
            organisation=item.lab.organisation_id,
            is_admin=True,
            deleted_at__isnull=True,
        ).values_list("user_id", flat=True)
    )
    manager_user_ids = set(
        LabUser.objects.filter(
            lab=item.lab,
            deleted_at__isnull=True,
            can_manage_inventory=True,
        ).values_list("user_id", flat=True)
    )
    recipient_ids = org_admin_ids | manager_user_ids
    if not recipient_ids:
        return

    from apps.users.models import User

    managers = list(User.objects.filter(pk__in=recipient_ids))
    if not managers:
        return

    notify_users(
        managers,
        title="Low stock alert",
        message=f"{item.name} ({item.sku}) is below the reorder threshold.",
        notification_type=UserNotificationType.INVENTORY_ALERT,
        action_url=f"/labs/{item.lab_id}/inventory",
        metadata={
            "item_id": item.id,
            "lab_id": item.lab_id,
            "sku": item.sku,
            "quantity": str(item.quantity),
            "threshold": str(item.threshold),
        },
    )


def maybe_notify_threshold_crossed(
    item: InventoryItem,
    *,
    previous_quantity: Decimal,
) -> None:
    """Fire an alert only when quantity crosses from at/above threshold to below."""
    if item.threshold <= 0:
        return
    if previous_quantity >= item.threshold and item.quantity < item.threshold:
        notify_inventory_below_threshold(item)
