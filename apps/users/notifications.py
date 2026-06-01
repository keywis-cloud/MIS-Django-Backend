from typing import Iterable

from django.db.models import QuerySet

from apps.users.models import User, UserNotification


def notify_users(
    users: Iterable[User],
    *,
    title: str,
    message: str,
    notification_type: str,
    action_url: str = "",
    metadata: dict | None = None,
) -> None:
    payload = []
    for user in users:
        payload.append(
            UserNotification(
                user=user,
                title=title,
                message=message,
                type=notification_type,
                action_url=action_url or None,
                metadata=metadata or {},
            )
        )
    if payload:
        UserNotification.objects.bulk_create(payload)


def notify_user_by_email(
    email: str,
    *,
    title: str,
    message: str,
    notification_type: str,
    action_url: str = "",
    metadata: dict | None = None,
) -> None:
    """Create an in-app notification when a registered user matches the email."""
    user = (
        User.objects.filter(email__iexact=email.strip(), is_active=True, deleted_at__isnull=True)
        .first()
    )
    if user:
        notify_users(
            [user],
            title=title,
            message=message,
            notification_type=notification_type,
            action_url=action_url,
            metadata=metadata,
        )


def notify_org_admins(
    organisation_id: int,
    *,
    title: str,
    message: str,
    notification_type: str,
    action_url: str = "",
    metadata: dict | None = None,
    exclude_user_ids: Iterable[int] | None = None,
) -> None:
    from apps.organisations.models import OrganisationUser

    admin_ids = OrganisationUser.objects.filter(
        organisation_id=organisation_id,
        is_admin=True,
        deleted_at__isnull=True,
    ).values_list("user_id", flat=True)
    admins: QuerySet[User] = User.objects.filter(
        pk__in=admin_ids,
        is_active=True,
        deleted_at__isnull=True,
    )
    if exclude_user_ids:
        admins = admins.exclude(pk__in=exclude_user_ids)
    notify_users(
        admins,
        title=title,
        message=message,
        notification_type=notification_type,
        action_url=action_url,
        metadata=metadata,
    )
