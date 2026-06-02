from apps.organisations.models import OrganisationInvite, OrganisationJoinRequest
from apps.users.models import UserNotificationType
from apps.users.notifications import notify_org_admins, notify_user_by_email, notify_users
from apps.iam.role_labels import to_display_role_name


def notify_org_invitation_created(invite: OrganisationInvite, *, inviter_name: str) -> None:
    org = invite.organisation
    lab_name = invite.lab.name if invite.lab else "All Labs"
    role_name = to_display_role_name(invite.role.name) if invite.role else "Member"
    notify_user_by_email(
        invite.email,
        title="Organisation invitation",
        message=f"{inviter_name} invited you to join {org.name}.",
        notification_type=UserNotificationType.ORG_INVITATION,
        action_url="/invitations",
        metadata={
            "invite_id": invite.id,
            "organisation_id": org.id,
            "organisation_name": org.name,
            "lab_id": invite.lab_id,
            "lab_name": lab_name,
            "role_id": invite.role_id,
            "role_name": role_name,
            "expires_at": invite.expires_at.isoformat(),
        },
    )


def notify_join_request_created(join_request: OrganisationJoinRequest) -> None:
    org = join_request.organisation
    requester = join_request.user
    requester_name = requester.get_full_name() or requester.email
    notify_org_admins(
        org.id,
        title="New join request",
        message=f"{requester_name} requested to join {org.name}.",
        notification_type=UserNotificationType.JOIN_REQUEST,
        action_url=f"/organisations/{org.id}/join-requests",
        metadata={
            "join_request_id": join_request.id,
            "organisation_id": org.id,
            "organisation_name": org.name,
            "user_id": requester.id,
        },
        exclude_user_ids=[requester.id],
    )


def notify_join_request_decision(
    join_request: OrganisationJoinRequest,
    *,
    approved: bool,
    actor_name: str,
) -> None:
    org = join_request.organisation
    if approved:
        notification_type = UserNotificationType.JOIN_REQUEST_APPROVED
        title = "Join request approved"
        message = f"{actor_name} approved your request to join {org.name}."
    else:
        notification_type = UserNotificationType.JOIN_REQUEST_REJECTED
        title = "Join request rejected"
        message = f"{actor_name} declined your request to join {org.name}."

    notify_users(
        [join_request.user],
        title=title,
        message=message,
        notification_type=notification_type,
        action_url=f"/organisations/{org.id}",
        metadata={
            "join_request_id": join_request.id,
            "organisation_id": org.id,
            "organisation_name": org.name,
            "approved": approved,
        },
    )
