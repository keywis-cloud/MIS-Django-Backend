from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from django.db import connection
from django.core.cache import cache
from apps.core.uploads import ImageKitAuthView


def health_check(request):
    """Simple health check endpoint. Verifies DB and cache connectivity."""
    checks = {"db": False, "cache": False}
    try:
        connection.ensure_connection()
        checks["db"] = True
    except Exception:
        pass
    try:
        cache.set("__health__", "ok", timeout=5)
        checks["cache"] = cache.get("__health__") == "ok"
    except Exception:
        pass

    all_ok = all(checks.values())
    return JsonResponse(
        {"status": "ok" if all_ok else "degraded", "checks": checks},
        status=200 if all_ok else 503,
    )


urlpatterns = [
    # Django Admin
    path("admin/", admin.site.urls),

    # Health check
    path("api/v1/health/", health_check, name="health-check"),

    # API documentation
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/v1/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/v1/uploads/imagekit-auth/", ImageKitAuthView.as_view(), name="imagekit-auth"),

    # Users & Auth
    path("api/v1/users/", include("apps.users.urls")),

    # Organisations
    path("api/v1/organisations/", include("apps.organisations.urls")),

    # IAM (roles & permissions)
    path("api/v1/iam/", include("apps.iam.urls")),

    # Labs
    path("api/v1/labs/", include("apps.labs.urls")),

    # Attendance (includes IoT check-in/out)
    path("api/v1/attendance/", include("apps.attendance.urls")),

    # Machines (includes IoT consume/status)
    path("api/v1/machines/", include("apps.machines.urls")),

    # Inventory
    path("api/v1/inventory/", include("apps.inventory.urls")),

    # Projects
    path("api/v1/projects/", include("apps.projects.urls")),

    # Billing
    path("api/v1/billing/", include("apps.billing.urls")),

    # Webhooks
    path("api/v1/webhooks/", include("apps.webhooks.urls")),
]
