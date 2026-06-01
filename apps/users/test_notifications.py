import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

from apps.organisations.models import Organisation, OrganisationInvite, OrganisationInviteStatus
from apps.organisations.notifications import notify_org_invitation_created
from apps.users.models import UserNotification, UserNotificationType
from apps.users.notifications import notify_user_by_email

User = get_user_model()


@pytest.mark.django_db
def test_notify_user_by_email_creates_notification():
    user = User.objects.create_user(
        email="invitee@example.com",
        password="pass",
        first_name="Invite",
        last_name="Ee",
    )
    notify_user_by_email(
        "invitee@example.com",
        title="Test",
        message="Hello",
        notification_type=UserNotificationType.GENERAL,
    )
    notification = UserNotification.objects.get(user=user)
    assert notification.title == "Test"
    assert notification.type == UserNotificationType.GENERAL


@pytest.mark.django_db
def test_org_invitation_creates_sse_deliverable_notification():
    admin = User.objects.create_user(
        email="admin@example.com",
        password="pass",
        first_name="Admin",
        last_name="User",
    )
    invitee = User.objects.create_user(
        email="member@example.com",
        password="pass",
        first_name="Member",
        last_name="User",
    )
    org = Organisation.objects.create(
        name="Test Org",
        slug="test-org",
        created_by=admin,
    )
    invite = OrganisationInvite.objects.create(
        organisation=org,
        invited_by=admin,
        email=invitee.email,
        status=OrganisationInviteStatus.PENDING,
        expires_at=timezone.now() + timedelta(days=7),
        created_by=admin,
    )
    notify_org_invitation_created(invite, inviter_name="Admin User")

    notification = UserNotification.objects.get(user=invitee)
    assert notification.type == UserNotificationType.ORG_INVITATION
    assert notification.metadata["invite_id"] == invite.id
    assert notification.metadata["organisation_name"] == "Test Org"
