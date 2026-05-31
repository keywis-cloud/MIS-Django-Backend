"""
Attendance views.
  - Lab attendance is auto-recorded via POST /api/v1/machines/iot/consume/ (machine API key).
  - Dashboard list/approve/regularize: JWT auth.
"""
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import IsAuthenticatedWithJWT
from apps.attendance.models import UserAttendance, AttendanceStatus
from apps.attendance.serializers import (
    UserAttendanceSerializer,
    AttendanceApproveSerializer,
    AttendanceRegularizeSerializer,
)

_DEPRECATED_IOT_ATTENDANCE = (
    "Standalone attendance IoT endpoints are retired. "
    "Use POST /api/v1/machines/iot/consume/ with machine_api_key and user_rfid; "
    "attendance for the machine's lab is recorded automatically when the user unlocks the machine."
)


@extend_schema(tags=["Attendance"])
class AttendanceListView(generics.ListAPIView):
    """List attendance records for a lab (JWT auth)."""
    permission_classes = [IsAuthenticatedWithJWT]
    serializer_class = UserAttendanceSerializer

    def get_queryset(self):
        qs = UserAttendance.objects.filter(lab_id=self.kwargs["lab_id"])
        date_from = self.request.query_params.get("from")
        date_to = self.request.query_params.get("to")
        if date_from:
            qs = qs.filter(check_in_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(check_in_at__date__lte=date_to)
        return qs.select_related("user", "lab_user")


@extend_schema(
    tags=["Attendance - IoT"],
    deprecated=True,
    description=_DEPRECATED_IOT_ATTENDANCE,
)
class RFIDCheckInView(APIView):
    """Deprecated — attendance is recorded through machine IoT consume."""

    permission_classes = []

    def post(self, request):
        return Response(
            {"error": True, "message": _DEPRECATED_IOT_ATTENDANCE},
            status=status.HTTP_410_GONE,
        )


@extend_schema(
    tags=["Attendance - IoT"],
    deprecated=True,
    description=_DEPRECATED_IOT_ATTENDANCE,
)
class RFIDCheckOutView(APIView):
    """Deprecated — check-out happens when the user releases the machine via IoT consume."""

    permission_classes = []

    def post(self, request):
        return Response(
            {"error": True, "message": _DEPRECATED_IOT_ATTENDANCE},
            status=status.HTTP_410_GONE,
        )


@extend_schema(tags=["Attendance"])
class AttendanceApproveView(APIView):
    """Approve or reject an attendance record."""
    permission_classes = [IsAuthenticatedWithJWT]

    def patch(self, request, lab_id, pk):
        serializer = AttendanceApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        attendance = get_object_or_404(UserAttendance, pk=pk, lab_id=lab_id)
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
        attendance.save(
            update_fields=["status", "approved_by", "approved_at", "notes", "updated_by"]
        )
        return Response({"error": False, "message": f"Attendance {action}d."})


@extend_schema(tags=["Attendance"])
class MyAttendanceListCreateView(APIView):
    """Self-service attendance: list and submit missing attendance."""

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
            return Response(
                {"error": True, "message": "lab_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        attendance = UserAttendance.objects.create(
            lab_id=lab_id,
            user=request.user,
            check_in_at=serializer.validated_data.get("check_in_at", timezone.now()),
            check_out_at=serializer.validated_data.get("check_out_at"),
            notes=serializer.validated_data.get("notes", ""),
            status=AttendanceStatus.PENDING,
            created_by=request.user,
        )
        return Response(
            UserAttendanceSerializer(attendance).data,
            status=status.HTTP_201_CREATED,
        )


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
        attendance.save(
            update_fields=[
                "check_in_at",
                "check_out_at",
                "notes",
                "status",
                "updated_by",
                "updated_at",
            ]
        )
        return Response(UserAttendanceSerializer(attendance).data)
