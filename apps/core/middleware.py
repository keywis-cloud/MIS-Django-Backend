"""
Middleware for tenant resolution and request context injection.
TenantResolutionMiddleware attaches the active organisation to request
based on X-Org-Id header or URL kwarg (resolved later by views).
"""
import logging

logger = logging.getLogger(__name__)


class UnhandledExceptionLoggingMiddleware:
    """Log unhandled exceptions (500 responses) with traceback to stderr."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except Exception:
            logger.exception(
                "Internal Server Error: %s %s",
                request.method,
                request.get_full_path(),
            )
            raise


class TenantResolutionMiddleware:
    """
    Lightweight middleware that reads X-Org-Id from headers and
    attaches it to the request for downstream use.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.org_id = request.headers.get("X-Org-Id") or request.META.get(
            "HTTP_X_ORG_ID"
        )
        response = self.get_response(request)
        return response
