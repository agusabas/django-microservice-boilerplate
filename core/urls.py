"""Root URL configuration."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Health check endpoints
    path("health/", include("apps.health.urls")),

    # API endpoints
    path("api/example/", include("apps.example.urls")),
    # path("api/your-app/", include("apps.your_app.urls")),

    # Admin and monitoring
    path("admin/", admin.site.urls),
    path("", include("django_prometheus.urls")),
]
