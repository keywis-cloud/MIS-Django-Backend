from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import F
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.core.permissions import (
    HasLabInventoryRead,
    HasLabInventoryWrite,
    IsAuthenticatedWithJWT,
)
from apps.labs.models import Lab
from apps.inventory.models import (
    CartItem,
    ItemCategory,
    ItemUnit,
    ItemUnitConversion,
    InventoryItem,
    InventoryMovement,
    InventoryMovementType,
)
from apps.inventory.booking_availability import available_quantity_for_booking
from apps.inventory.notifications import maybe_notify_threshold_crossed
from apps.inventory.bulk_services import bulk_create_items, bulk_delete_items, bulk_update_items
from apps.inventory.request_units import resolve_stock_quantity
from apps.inventory.serializers import (
    CartCheckoutSerializer, CartItemSerializer, CartPayloadSerializer,
    InventoryBulkActionSerializer,
    ItemCategorySerializer, ItemCategoryCreateSerializer,
    ItemUnitSerializer,
    ItemUnitCreateSerializer,
    ItemUnitConversionSerializer,
    ItemUnitConversionCreateSerializer,
    InventoryItemSerializer, InventoryItemCreateSerializer,
    InventoryMovementSerializer, StockAdjustSerializer,
)
from apps.projects.models import Project, ProjectOrder, ProjectOrderLine


def get_lab(lab_id):
    return get_object_or_404(Lab, pk=lab_id)


class LabInventoryPermissionMixin:
    """Read for GET; write for mutating methods."""

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [IsAuthenticatedWithJWT(), HasLabInventoryRead()]
        return [IsAuthenticatedWithJWT(), HasLabInventoryWrite()]


@extend_schema(tags=["Inventory - Categories"])
class CategoryListCreateView(LabInventoryPermissionMixin, generics.ListCreateAPIView):

    def get_serializer_class(self):
        return ItemCategoryCreateSerializer if self.request.method == "POST" else ItemCategorySerializer

    def get_queryset(self):
        return ItemCategory.objects.filter(lab_id=self.kwargs["lab_id"])

    def perform_create(self, serializer):
        serializer.save(lab=get_lab(self.kwargs["lab_id"]), created_by=self.request.user)


@extend_schema(tags=["Inventory - Categories"])
class CategoryDetailView(LabInventoryPermissionMixin, generics.RetrieveUpdateDestroyAPIView):

    def get_serializer_class(self):
        return ItemCategoryCreateSerializer if self.request.method in ("PUT", "PATCH") else ItemCategorySerializer

    def get_queryset(self):
        return ItemCategory.objects.filter(lab_id=self.kwargs["lab_id"])

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["Inventory - Units"])
class UnitListCreateView(LabInventoryPermissionMixin, generics.ListCreateAPIView):

    def get_serializer_class(self):
        return ItemUnitCreateSerializer if self.request.method == "POST" else ItemUnitSerializer

    def get_queryset(self):
        return ItemUnit.objects.filter(lab_id=self.kwargs["lab_id"])

    def perform_create(self, serializer):
        serializer.save(lab=get_lab(self.kwargs["lab_id"]), created_by=self.request.user)


@extend_schema(tags=["Inventory - Units"])
class UnitDetailView(LabInventoryPermissionMixin, generics.RetrieveUpdateDestroyAPIView):

    def get_serializer_class(self):
        return ItemUnitCreateSerializer if self.request.method in ("PUT", "PATCH") else ItemUnitSerializer

    def get_queryset(self):
        return ItemUnit.objects.filter(lab_id=self.kwargs["lab_id"])

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["Inventory - Unit conversions"])
class UnitConversionListCreateView(LabInventoryPermissionMixin, generics.ListCreateAPIView):
    """Define factors between units (e.g. g → kg with factor 0.001)."""

    def get_serializer_class(self):
        return (
            ItemUnitConversionCreateSerializer
            if self.request.method == "POST"
            else ItemUnitConversionSerializer
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["lab"] = get_lab(self.kwargs["lab_id"])
        return context

    def get_queryset(self):
        return ItemUnitConversion.objects.filter(
            lab_id=self.kwargs["lab_id"],
            deleted_at__isnull=True,
        ).select_related("from_unit", "to_unit")

    def perform_create(self, serializer):
        serializer.save(lab=get_lab(self.kwargs["lab_id"]), created_by=self.request.user)


@extend_schema(tags=["Inventory - Unit conversions"])
class UnitConversionDetailView(LabInventoryPermissionMixin, generics.RetrieveUpdateDestroyAPIView):

    def get_serializer_class(self):
        return (
            ItemUnitConversionCreateSerializer
            if self.request.method in ("PUT", "PATCH")
            else ItemUnitConversionSerializer
        )

    def get_queryset(self):
        return ItemUnitConversion.objects.filter(
            lab_id=self.kwargs["lab_id"],
            deleted_at__isnull=True,
        ).select_related("from_unit", "to_unit")

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["Inventory - Items"])
class InventoryItemListCreateView(LabInventoryPermissionMixin, generics.ListCreateAPIView):

    def get_serializer_class(self):
        return InventoryItemCreateSerializer if self.request.method == "POST" else InventoryItemSerializer

    def get_queryset(self):
        qs = InventoryItem.objects.filter(lab_id=self.kwargs["lab_id"]).prefetch_related("attributes")
        # Optional filters
        item_type = self.request.query_params.get("type")
        is_active = self.request.query_params.get("is_active")
        below_threshold = self.request.query_params.get("below_threshold")
        if item_type:
            qs = qs.filter(type=item_type)
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")
        if below_threshold == "true":
            qs = qs.filter(quantity__lt=F("threshold"))
        return qs

    def perform_create(self, serializer):
        serializer.save(lab=get_lab(self.kwargs["lab_id"]), created_by=self.request.user)


@extend_schema(tags=["Inventory - Items"])
class InventoryItemDetailView(LabInventoryPermissionMixin, generics.RetrieveUpdateDestroyAPIView):

    def get_serializer_class(self):
        return InventoryItemCreateSerializer if self.request.method in ("PUT", "PATCH") else InventoryItemSerializer

    def get_queryset(self):
        return InventoryItem.objects.filter(lab_id=self.kwargs["lab_id"])

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])

    def perform_destroy(self, instance):
        instance.soft_delete(deleted_by=self.request.user)


@extend_schema(tags=["Inventory - Items"])
class InventoryItemBulkView(APIView):
    """Bulk create, update, or soft-delete inventory items."""

    permission_classes = [IsAuthenticatedWithJWT, HasLabInventoryWrite]

    def post(self, request, lab_id):
        lab = get_lab(lab_id)
        serializer = InventoryBulkActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        action = serializer.validated_data["action"]

        if action == "create":
            payload = bulk_create_items(
                lab, serializer.validated_data["items"], user=request.user
            )
        elif action == "update":
            payload = bulk_update_items(
                lab, serializer.validated_data["items"], user=request.user
            )
        else:
            payload = bulk_delete_items(
                lab, serializer.validated_data["ids"], user=request.user
            )

        has_failures = any(not row.get("success") for row in payload.get("results", []))
        return Response(
            {
                "error": has_failures,
                "message": "Bulk operation completed with errors." if has_failures else "Bulk operation completed.",
                "data": payload,
            },
            status=status.HTTP_207_MULTI_STATUS if has_failures else status.HTTP_200_OK,
        )


@extend_schema(tags=["Inventory - Movements"])
class StockAdjustView(APIView):
    """
    Record a stock movement (IN/OUT/ADJUST) and atomically update quantity.
    Uses select_for_update() to prevent race conditions.
    """
    permission_classes = [IsAuthenticatedWithJWT, HasLabInventoryWrite]

    def post(self, request, lab_id, pk):
        item = get_object_or_404(InventoryItem, pk=pk, lab_id=lab_id)
        serializer = StockAdjustSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        move_type = serializer.validated_data["type"]
        qty = serializer.validated_data["quantity"]

        with transaction.atomic():
            # Lock the row to prevent concurrent quantity corruption
            item = InventoryItem.objects.select_for_update().get(pk=item.pk)
            previous_quantity = item.quantity

            if move_type == InventoryMovementType.IN:
                item.quantity = F("quantity") + qty
            elif move_type == InventoryMovementType.OUT:
                if item.quantity < qty:
                    return Response(
                        {"error": True, "message": "Insufficient stock."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                item.quantity = F("quantity") - qty
            elif move_type == InventoryMovementType.ADJUST:
                item.quantity = qty  # Hard set

            item.save(update_fields=["quantity", "updated_at"])
            item.refresh_from_db()

            movement = InventoryMovement.objects.create(
                item=item,
                type=move_type,
                quantity=qty,
                note=serializer.validated_data.get("note", ""),
                reference=serializer.validated_data.get("reference", ""),
                created_by=request.user,
            )

        maybe_notify_threshold_crossed(item, previous_quantity=previous_quantity)

        return Response(
            {
                "error": False,
                "message": "Stock updated.",
                "data": {
                    "new_quantity": str(item.quantity),
                    "movement_id": movement.pk,
                },
            }
        )


@extend_schema(tags=["Inventory - Movements"])
class MovementListView(generics.ListAPIView):
    """List all stock movements for an inventory item."""
    permission_classes = [IsAuthenticatedWithJWT, HasLabInventoryRead]
    serializer_class = InventoryMovementSerializer

    def get_queryset(self):
        return InventoryMovement.objects.filter(item_id=self.kwargs["pk"], item__lab_id=self.kwargs["lab_id"])


@extend_schema(tags=["Cart"])
class CartListUpsertView(APIView):
    """Previous MIS compatible cart: list, add, or update cart items for a lab."""

    permission_classes = [IsAuthenticatedWithJWT]

    def get(self, request, lab_id):
        items = CartItem.objects.filter(
            user=request.user,
            lab_id=lab_id,
        ).select_related("item", "item__unit", "item__category")
        return Response(CartItemSerializer(items, many=True).data)

    def post(self, request, lab_id):
        serializer = CartPayloadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart_items = self.upsert_items(request, lab_id, serializer.validated_data["payload"])
        return Response(CartItemSerializer(cart_items, many=True).data, status=status.HTTP_201_CREATED)

    def put(self, request, lab_id):
        serializer = CartPayloadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart_items = self.upsert_items(request, lab_id, serializer.validated_data["payload"])
        return Response(CartItemSerializer(cart_items, many=True).data)

    def upsert_items(self, request, lab_id, payload):
        lab = get_lab(lab_id)
        saved = []
        for row in payload:
            item_id = row.get("item_id")
            return_date = row.get("return_date")
            item = get_object_or_404(
                InventoryItem.objects.select_related("unit"),
                pk=item_id,
                lab=lab,
            )
            requested_qty = row.get("cart_quantity") if row.get("cart_quantity") is not None else row.get("quantity")
            unit_id = row.get("unit_id") or row.get("requested_unit")
            try:
                stock_qty, req_decimal, req_unit_id = resolve_stock_quantity(
                    item, requested_qty, unit_id
                )
            except Exception as exc:
                from rest_framework.exceptions import ValidationError

                raise ValidationError(str(exc)) from exc

            cart_item, _ = CartItem.objects.update_or_create(
                user=request.user,
                lab=lab,
                item=item,
                defaults={
                    "cart_quantity": stock_qty,
                    "requested_quantity": req_decimal,
                    "requested_unit_id": req_unit_id,
                    "return_date": return_date or None,
                    "created_by": request.user,
                    "updated_by": request.user,
                },
            )
            saved.append(cart_item)
        return saved


@extend_schema(tags=["Cart"])
class CartItemDeleteView(APIView):
    permission_classes = [IsAuthenticatedWithJWT]

    def delete(self, request, lab_id, pk):
        cart_item = get_object_or_404(CartItem, pk=pk, user=request.user, lab_id=lab_id)
        cart_item.soft_delete(deleted_by=request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(tags=["Cart"])
class CartCheckoutView(APIView):
    """Checkout cart items into a project inventory order."""

    permission_classes = [IsAuthenticatedWithJWT]

    def post(self, request, lab_id):
        serializer = CartCheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = get_object_or_404(
            Project,
            pk=serializer.validated_data["project_id"],
            lab_id=lab_id,
            project_users__user=request.user,
            project_users__deleted_at__isnull=True,
        )
        cart_items = list(
            CartItem.objects.filter(user=request.user, lab_id=lab_id).select_related(
                "item", "item__unit", "requested_unit"
            )
        )
        if not cart_items:
            return Response({"error": True, "message": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            for cart_item in cart_items:
                item = InventoryItem.objects.select_for_update().get(pk=cart_item.item_id)
                available = available_quantity_for_booking(item)
                if cart_item.cart_quantity > available:
                    unit = item.unit.symbol if item.unit else "units"
                    return Response(
                        {
                            "error": True,
                            "message": (
                                f"Only {available} {unit} of {item.name} available "
                                f"after pending bookings and orders."
                            ),
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            order = ProjectOrder.objects.create(
                project=project,
                notes="Created from cart checkout.",
                created_by=request.user,
            )
            for cart_item in cart_items:
                ProjectOrderLine.objects.create(
                    project_order=order,
                    inventory_item=cart_item.item,
                    quantity=cart_item.cart_quantity,
                    requested_quantity=cart_item.requested_quantity,
                    requested_unit=cart_item.requested_unit,
                    created_by=request.user,
                )
                cart_item.soft_delete(deleted_by=request.user)

        return Response({"error": False, "message": "Cart checked out.", "data": {"order_id": order.pk}})
