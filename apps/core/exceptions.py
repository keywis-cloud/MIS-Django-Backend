"""
Custom DRF exception handler and error response formatting.
All API errors return a consistent JSON envelope:
  {
    "error": true,
    "message": "Human-readable summary",
    "detail": <original DRF detail>,
    "code": "error_code"
  }
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """Custom exception handler that returns consistent error envelopes."""
    response = exception_handler(exc, context)

    if response is not None:
        detail = response.data

        # Extract a human-readable message
        if isinstance(detail, dict):
            if "detail" in detail:
                message = str(detail["detail"])
                code = getattr(detail["detail"], "code", "error")
            else:
                message = "Validation error"
                code = "validation_error"
        elif isinstance(detail, list):
            message = str(detail[0]) if detail else "Error"
            code = getattr(detail[0], "code", "error") if detail else "error"
        else:
            message = str(detail)
            code = "error"

        response.data = {
            "error": True,
            "message": message,
            "detail": detail,
            "code": code,
        }

    return response


class APIError(Exception):
    """Base class for custom API errors."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "An error occurred."
    default_code = "api_error"

    def __init__(self, message=None, code=None, status_code=None):
        self.message = message or self.default_message
        self.code = code or self.default_code
        if status_code:
            self.status_code = status_code
        super().__init__(self.message)


class NotFoundError(APIError):
    status_code = status.HTTP_404_NOT_FOUND
    default_message = "Resource not found."
    default_code = "not_found"


class PermissionDeniedError(APIError):
    status_code = status.HTTP_403_FORBIDDEN
    default_message = "You do not have permission to perform this action."
    default_code = "permission_denied"


class ConflictError(APIError):
    status_code = status.HTTP_409_CONFLICT
    default_message = "A conflict occurred."
    default_code = "conflict"
