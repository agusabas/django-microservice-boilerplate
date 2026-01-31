"""Custom middleware for request logging and context."""

import logging
import time
import uuid

logger = logging.getLogger("api.requests")


class RequestLoggingMiddleware:
    """Log all API requests with timing and user info."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = str(uuid.uuid4())
        start_time = time.time()

        response = self.get_response(request)

        duration = time.time() - start_time

        logger.info(
            "API Request",
            extra={
                "request_id": request.request_id,
                "method": request.method,
                "path": request.path,
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2),
                "user_id": (
                    str(request.user.id) if request.user.is_authenticated else None
                ),
            },
        )

        response["X-Request-ID"] = request.request_id
        return response
