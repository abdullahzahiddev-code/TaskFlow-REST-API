"""Custom DRF exception handler for standardized JSON error responses."""

from rest_framework import status
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF exceptions in a consistent JSON error envelope.

    Standardizes error responses while preserving HTTP status codes and
    field-level validation details.
    """
    response = exception_handler(exc, context)

    if response is None:
        return None

    error_payload = {
        'success': False,
        'status_code': response.status_code,
        'error': _get_error_title(response.status_code),
        'details': response.data,
    }
    response.data = error_payload
    return response


def _get_error_title(status_code: int) -> str:
    """Return a concise human-readable error title for common HTTP status codes."""
    titles = {
        status.HTTP_400_BAD_REQUEST: 'Validation error',
        status.HTTP_401_UNAUTHORIZED: 'Authentication failed',
        status.HTTP_403_FORBIDDEN: 'Permission denied',
        status.HTTP_404_NOT_FOUND: 'Resource not found',
        status.HTTP_405_METHOD_NOT_ALLOWED: 'Method not allowed',
    }
    return titles.get(status_code, 'Request error')
