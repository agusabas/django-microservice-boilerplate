"""QA settings — production-like with extra logging."""

from .base import *  # noqa: F401, F403

DEBUG = False

# Security (same as production)
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_SECONDS = 31536000
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

CORS_ALLOW_ALL_ORIGINS = False

# Logging
LOGGING["loggers"]["celery"]["level"] = "WARNING"  # noqa: F405
LOGGING["root"]["level"] = "INFO"  # noqa: F405
