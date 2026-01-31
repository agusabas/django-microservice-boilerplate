"""Production settings — security-hardened."""

from .base import *  # noqa: F401, F403

DEBUG = False

# ====================================
# SECURITY
# ====================================

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_PRELOAD = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
X_FRAME_OPTIONS = "DENY"

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Disable CORS allow all in production
CORS_ALLOW_ALL_ORIGINS = False

# ====================================
# LOGGING
# ====================================

LOGGING["loggers"]["celery"]["level"] = "WARNING"  # noqa: F405
LOGGING["root"]["level"] = "WARNING"  # noqa: F405
LOGGING["loggers"]["django"]["level"] = "WARNING"  # noqa: F405
LOGGING["loggers"]["apps"]["level"] = "INFO"  # noqa: F405

# ====================================
# SENTRY (Optional — uncomment and configure)
# ====================================

# import sentry_sdk
# from sentry_sdk.integrations.django import DjangoIntegration
# from sentry_sdk.integrations.celery import CeleryIntegration
#
# sentry_sdk.init(
#     dsn=env("SENTRY_DSN"),
#     integrations=[DjangoIntegration(), CeleryIntegration()],
#     traces_sample_rate=0.1,
#     send_default_pii=False,
#     environment="production",
# )
