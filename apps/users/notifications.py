from typing import Iterable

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
