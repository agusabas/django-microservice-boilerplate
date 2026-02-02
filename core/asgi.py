"""ASGI config."""

import os

from django.core.asgi import get_asgi_application

environment = os.getenv("ENVIRONMENT", "local")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"config.settings.{environment}")

application = get_asgi_application()

# Optional: WebSocket support (uncomment if needed)
# from channels.routing import ProtocolTypeRouter, URLRouter
# from core import routing
#
# application = ProtocolTypeRouter({
#     "http": get_asgi_application(),
#     "websocket": URLRouter(routing.websocket_urlpatterns),
# })
