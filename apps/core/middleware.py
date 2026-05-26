"""
Middleware for tenant resolution and request context injection.
TenantResolutionMiddleware attaches the active organisation to request
based on X-Org-Id header or URL kwarg (resolved later by views).
"""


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
