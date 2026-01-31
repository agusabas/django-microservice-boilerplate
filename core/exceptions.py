"""Custom exception handler for consistent API error responses."""

from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns consistent error format.

    Response format:
        {
            "error": {
                "code": 400,
                "message": "Human-readable message",
                "details": {...}
            }
        }
    """
    response = exception_handler(exc, context)

    if response is not None:
        message = _get_error_message(exc)
        response.data = {
            "error": {
                "code": response.status_code,
                "message": message,
                "details": (
                    response.data
                    if isinstance(response.data, dict)
                    else {"detail": response.data}
                ),
            }
        }

    return response


def _get_error_message(exc) -> str:
    """Extract human-readable error message from exception."""
    if hasattr(exc, "detail"):
        if isinstance(exc.detail, str):
            return exc.detail
        if isinstance(exc.detail, list) and exc.detail:
            return str(exc.detail[0])
    return str(exc)
