"""
Custom authentication utilities.

For JWT authentication, use djangorestframework-simplejwt (configured in settings).
This module provides additional utilities for service-to-service communication.
"""

import logging
from datetime import datetime, timezone

import jwt
from django.conf import settings

logger = logging.getLogger(__name__)


def generate_service_token(secret: str) -> str:
    """Generate a JWT token for service-to-service communication."""
    payload = {
        "iss": "microservice",
        "aud": "monolith",
        "iat": datetime.now(tz=timezone.utc),
        "type": "service",
        "service_id": "microservice",
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def verify_service_token(token: str, secret: str) -> dict | None:
    """
    Verify a service-to-service JWT token.

    Returns:
        Decoded payload dict, or None if invalid.
    """
    try:
        return jwt.decode(token, secret, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        logger.warning("Service token has expired")
        return None
    except jwt.InvalidTokenError:
        logger.warning("Invalid service token")
        return None
