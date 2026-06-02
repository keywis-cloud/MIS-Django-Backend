from django.urls import path
from apps.inventory.views import (
    CartCheckoutView, CartItemDeleteView, CartListUpsertView,
    CategoryListCreateView, CategoryDetailView,
    UnitListCreateView, UnitDetailView,
    UnitConversionListCreateView, UnitConversionDetailView,
    InventoryItemBulkView,
    InventoryItemListCreateView, InventoryItemDetailView,
    StockAdjustView, MovementListView,
)

app_name = "inventory"

urlpatterns = [
    # Categories
    path("labs/<int:lab_id>/categories/", CategoryListCreateView.as_view(), name="category-list"),
    path("labs/<int:lab_id>/categories/<int:pk>/", CategoryDetailView.as_view(), name="category-detail"),

    # Units
    path("labs/<int:lab_id>/units/", UnitListCreateView.as_view(), name="unit-list"),
    path("labs/<int:lab_id>/units/<int:pk>/", UnitDetailView.as_view(), name="unit-detail"),
    path(
        "labs/<int:lab_id>/unit-conversions/",
        UnitConversionListCreateView.as_view(),
        name="unit-conversion-list",
    ),
    path(
        "labs/<int:lab_id>/unit-conversions/<int:pk>/",
        UnitConversionDetailView.as_view(),
        name="unit-conversion-detail",
    ),

    # Items
    path("labs/<int:lab_id>/items/", InventoryItemListCreateView.as_view(), name="item-list"),
    path("labs/<int:lab_id>/items/bulk/", InventoryItemBulkView.as_view(), name="item-bulk"),
    path("labs/<int:lab_id>/items/<int:pk>/", InventoryItemDetailView.as_view(), name="item-detail"),

    # Stock movements
    path("labs/<int:lab_id>/items/<int:pk>/adjust/", StockAdjustView.as_view(), name="item-adjust"),
    path("labs/<int:lab_id>/items/<int:pk>/movements/", MovementListView.as_view(), name="item-movements"),

    # Cart
    path("labs/<int:lab_id>/cart/", CartListUpsertView.as_view(), name="cart-list-upsert"),
    path("labs/<int:lab_id>/cart/<int:pk>/", CartItemDeleteView.as_view(), name="cart-delete"),
    path("labs/<int:lab_id>/cart/checkout/", CartCheckoutView.as_view(), name="cart-checkout"),
]
