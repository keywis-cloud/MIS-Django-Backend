"""
Attendance views.
  - IoT RFID check-in / check-out: authenticated via X-Lab-Key header
  - Dashboard attendance list + approval: authenticated via JWT
"""
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import IsAuthenticatedWithJWT, IsLabAuthenticated
from apps.attendance.models import UserAttendance, AttendanceStatus
from apps.attendance.serializers import (
    UserAttendanceSerializer,
    CheckInSerializer,
    CheckOutSerializer,
    AttendanceApproveSerializer,
    AttendanceRegularizeSerializer,
)
from apps.labs.models import LabUserRFID


@extend_schema(tags=["Attendance"])
class AttendanceListView(generics.ListAPIView):
    """List attendance records for a lab (JWT auth)."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = UserAttendanceSerializer

    def get_queryset(self):
        qs = UserAttendance.objects.filter(lab_id=self.kwargs["lab_id"])
        # Filter by date range if provided
        date_from = self.request.query_params.get("from")
        date_to = self.request.query_params.get("to")
        if date_from:
            qs = qs.filter(check_in_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(check_in_at__date__lte=date_to)
        return qs.select_related("user", "lab_user")


@extend_schema(tags=["Attendance - IoT"])
class RFIDCheckInView(APIView):
    """
    IoT RFID check-in endpoint.
    Authenticated via X-Lab-Key header (lab API key).
    The RFID terminal sends rfid_uid; we resolve it to a lab user.
    """
    permission_classes = [IsLabAuthenticated]

    def post(self, request):
        serializer = CheckInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rfid_uid = serializer.validated_data["rfid_uid"].strip().upper()

        lab = request.lab  # Set by IsLabAuthenticated

        try:
            rfid = LabUserRFID.objects.select_related("lab_user__user").get(
                rfid_uid=rfid_uid,
                deleted_at__isnull=True,
                lab_user__lab=lab,
                lab_user__deleted_at__isnull=True,
            )
        except LabUserRFID.DoesNotExist:
            return Response(
                {"error": True, "message": "RFID card not registered in this lab."},
                status=status.HTTP_404_NOT_FOUND,
            )

        lab_user = rfid.lab_user
        attendance = UserAttendance.objects.create(
            lab=lab,
            user=lab_user.user,
            lab_user=lab_user,
            check_in_at=timezone.now(),
        )
        return Response(
            {
                "error": False,
                "message": f"Check-in recorded for {lab_user.user.get_full_name()}.",
                "data": UserAttendanceSerializer(attendance).data,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema(tags=["Attendance - IoT"])
class RFIDCheckOutView(APIView):
    """
    IoT RFID check-out endpoint.
    Finds the most recent open check-in for this RFID and closes it.
    """
    permission_classes = [IsLabAuthenticated]

    def post(self, request):
        serializer = CheckOutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rfid_uid = serializer.validated_data["rfid_uid"].strip().upper()

        lab = request.lab

        try:
            rfid = LabUserRFID.objects.select_related("lab_user__user").get(
                rfid_uid=rfid_uid,
                deleted_at__isnull=True,
                lab_user__lab=lab,
                lab_user__deleted_at__isnull=True,
            )
        except LabUserRFID.DoesNotExist:
            return Response(
                {"error": True, "message": "RFID card not registered in this lab."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Find open attendance (most recent without check_out_at)
        attendance = (
            UserAttendance.objects.filter(
                lab=lab,
                user=rfid.lab_user.user,
                check_out_at__isnull=True,
                deleted_at__isnull=True,
            )
            .order_by("-check_in_at")
            .first()
        )

        if not attendance:
            return Response(
                {"error": True, "message": "No open check-in found for this user."},
                status=status.HTTP_404_NOT_FOUND,
            )

        attendance.check_out_at = timezone.now()
        attendance.save(update_fields=["check_out_at"])
        return Response(
            {
                "error": False,
                "message": f"Check-out recorded for {rfid.lab_user.user.get_full_name()}.",
                "data": UserAttendanceSerializer(attendance).data,
            }
        )


@extend_schema(tags=["Attendance"])
class AttendanceApproveView(APIView):
    """Approve or reject an attendance record."""
    permission_classes = [IsAuthenticatedWithJWT]

    def patch(self, request, lab_id, pk):
        attendance = get_object_or_404(UserAttendance, pk=pk, lab_id=lab_id)
        serializer = AttendanceApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data["action"]
        notes = serializer.validated_data.get("notes", "")

        if action == "approve":
            attendance.status = AttendanceStatus.APPROVED
            attendance.approved_by = request.user
            attendance.approved_at = timezone.now()
        else:
            attendance.status = AttendanceStatus.REJECTED

        if notes:
            attendance.notes = notes

        attendance.updated_by = request.user
        attendance.save(update_fields=["status", "approved_by", "approved_at", "notes", "updated_by"])
        return Response({"error": False, "message": f"Attendance {action}d."})


@extend_schema(tags=["Attendance"])
class MyAttendanceListCreateView(APIView):
    """Previous MIS self-service attendance: list and submit missing attendance."""

    permission_classes = [IsAuthenticatedWithJWT]

    def get(self, request):
        qs = UserAttendance.objects.filter(user=request.user).select_related("user", "lab_user")
        lab_id = request.query_params.get("lab_id")
        if lab_id:
            qs = qs.filter(lab_id=lab_id)
        status_filter = request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)
        return Response(UserAttendanceSerializer(qs, many=True).data)

    def post(self, request):
        serializer = AttendanceRegularizeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lab_id = request.data.get("lab_id")
        if not lab_id:
            return Response({"error": True, "message": "lab_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        attendance = UserAttendance.objects.create(
            lab_id=lab_id,
            user=request.user,
            check_in_at=serializer.validated_data.get("check_in_at", timezone.now()),
            check_out_at=serializer.validated_data.get("check_out_at"),
            notes=serializer.validated_data.get("notes", ""),
            status=AttendanceStatus.PENDING,
            created_by=request.user,
        )
        return Response(UserAttendanceSerializer(attendance).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["Attendance"])
class MyAttendanceRegularizeView(APIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def patch(self, request, pk):
        attendance = get_object_or_404(UserAttendance, pk=pk, user=request.user)
        serializer = AttendanceRegularizeSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        for field in ("check_in_at", "check_out_at", "notes"):
            if field in serializer.validated_data:
                setattr(attendance, field, serializer.validated_data[field])
        attendance.status = AttendanceStatus.PENDING
        attendance.updated_by = request.user
        attendance.save(update_fields=["check_in_at", "check_out_at", "notes", "status", "updated_by", "updated_at"])
        return Response(UserAttendanceSerializer(attendance).data)
