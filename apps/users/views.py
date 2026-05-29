from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from django.http import StreamingHttpResponse
import json
import time
from apps.core.permissions import IsAuthenticatedWithJWT
from apps.users.models import User, UserNotification
from apps.users.serializers import (
    UserSerializer,
    UserUpdateSerializer,
    UserRegistrationSerializer,
    CustomTokenObtainPairSerializer,
    UserNotificationSerializer,
)
from django.utils import timezone
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes


@extend_schema(tags=["Auth"])
class CustomTokenObtainPairView(TokenObtainPairView):
    """Login endpoint — returns JWT access/refresh tokens + user profile."""
    serializer_class = CustomTokenObtainPairSerializer


@extend_schema(tags=["Users"])
class MeView(generics.RetrieveUpdateAPIView):
    """Get or update the authenticated user's own profile."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return UserUpdateSerializer
        return UserSerializer

    def get_object(self):
        user = self.request.user
        user.last_login_at = timezone.now()
        user.save(update_fields=["last_login_at"])
        return user


@extend_schema(tags=["Users"])
class UserRegistrationView(generics.CreateAPIView):
    """
    Internal endpoint to create a user record after SuperTokens signup.
    Typically called by the backend itself, not the end user directly.
    """
    permission_classes = []  # No auth — called server-side after SSO
    serializer_class = UserRegistrationSerializer


@extend_schema(tags=["Users"])
class UserDetailView(generics.RetrieveAPIView):
    """Get a specific user's profile (admin/internal use)."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = UserSerializer
    queryset = User.objects.all()


@extend_schema(tags=["Users - Notifications"])
class NotificationListView(generics.ListAPIView):
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = UserNotificationSerializer

    def get_queryset(self):
        return UserNotification.objects.filter(user=self.request.user)


@extend_schema(tags=["Users - Notifications"])
class NotificationReadView(APIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def patch(self, request, pk):
        notification = get_object_or_404(UserNotification, pk=pk, user=request.user)
        if not notification.is_read:
            notification.is_read = True
            notification.read_at = timezone.now()
            notification.save(update_fields=["is_read", "read_at"])
        return Response({"error": False, "message": "Notification marked as read."})


@extend_schema(tags=["Users - Notifications"])
class NotificationStreamView(APIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def get(self, request):
        since_id = int(request.query_params.get("since_id", "0"))
        user_id = request.user.id

        def event_stream():
            last_seen = since_id
            heartbeat_ticks = 0
            while heartbeat_ticks < 300:
                queryset = UserNotification.objects.filter(
                    user_id=user_id, id__gt=last_seen
                ).order_by("id")
                sent = False
                for notification in queryset:
                    payload = UserNotificationSerializer(notification).data
                    payload_json = json.dumps(payload)
                    yield f"data: {payload_json}\n\n"
                    last_seen = notification.id
                    sent = True
                if not sent:
                    yield "event: heartbeat\ndata: {}\n\n"
                heartbeat_ticks += 1
                time.sleep(2)

        response = StreamingHttpResponse(event_stream(), content_type="text/event-stream")
        response["Cache-Control"] = "no-cache"
        return response


@extend_schema(tags=["Users"])
class UserInvitationsView(APIView):
    """List pending organization invitations for the current user."""
    permission_classes = [IsAuthenticatedWithJWT]

    def get(self, request):
        from apps.organisations.models import OrganisationInvite, OrganisationInviteStatus
        now = timezone.now()
        invites = OrganisationInvite.objects.filter(
            email__iexact=request.user.email,
            status=OrganisationInviteStatus.PENDING,
            expires_at__gt=now
        ).select_related("organisation", "lab", "role")

        data = []
        for invite in invites:
            data.append({
                "id": invite.id,
                "organisation_name": invite.organisation.name,
                "lab_name": invite.lab.name if invite.lab else "All Labs",
                "role_name": invite.role.name if invite.role else "Member",
                "status": invite.status,
                "expires_at": invite.expires_at.isoformat(),
                "created_at": invite.created_at.isoformat(),
            })

        return Response({"error": False, "data": data}, status=status.HTTP_200_OK)


@extend_schema(tags=["Users"])
class UserInvitationDetailView(APIView):
    """Accept or reject a pending invitation."""
    permission_classes = [IsAuthenticatedWithJWT]

    def patch(self, request, pk):
        from apps.organisations.models import OrganisationInvite, OrganisationInviteStatus, OrganisationUser
        from apps.labs.models import LabUser
        try:
            invite = OrganisationInvite.objects.get(
                id=pk,
                email__iexact=request.user.email,
                status=OrganisationInviteStatus.PENDING
            )
        except OrganisationInvite.DoesNotExist:
            return Response(
                {"error": True, "message": "Invitation not found or already processed."},
                status=status.HTTP_404_NOT_FOUND
            )

        if invite.expires_at < timezone.now():
            invite.status = OrganisationInviteStatus.EXPIRED
            invite.save(update_fields=["status"])
            return Response(
                {"error": True, "message": "Invitation has expired."},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_status = request.data.get("status")
        if new_status not in ("ACCEPTED", "REJECTED"):
            return Response(
                {"error": True, "message": "Invalid status. Must be 'ACCEPTED' or 'REJECTED'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_status == "ACCEPTED":
            # Add user to organisation
            OrganisationUser.objects.get_or_create(
                organisation=invite.organisation,
                user=request.user,
                defaults={"created_by": request.user}
            )

            # Add user to lab if specified
            if invite.lab and invite.role:
                LabUser.objects.get_or_create(
                    lab=invite.lab,
                    user=request.user,
                    defaults={
                        "role": invite.role,
                        "created_by": request.user
                    }
                )

            message = "Invitation accepted successfully."
        else:
            message = "Invitation rejected successfully."

        # Avoid uq_org_invite unique constraint violation by removing any prior invites
        # for this email in the same organisation.
        OrganisationInvite.objects.filter(
            organisation=invite.organisation,
            email__iexact=invite.email
        ).exclude(id=invite.id).delete()

        invite.status = new_status
        if new_status == "ACCEPTED":
            invite.accepted_by = request.user
            invite.accepted_at = timezone.now()
            invite.save(update_fields=["status", "accepted_by", "accepted_at"])
        else:
            invite.save(update_fields=["status"])

        return Response({"error": False, "message": message}, status=status.HTTP_200_OK)

    def put(self, request, pk):
        return self.patch(request, pk)
