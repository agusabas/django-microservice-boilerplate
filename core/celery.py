"""
Celery application configuration.

Follows best practices:
- Auto-discover tasks in all installed apps
- Separate queues for different task types
- Proper timezone configuration
- Beat schedule for periodic tasks
"""

from __future__ import annotations

import os

from celery import Celery
from celery.schedules import crontab

# Configure settings module
environment = os.getenv("ENVIRONMENT", "local")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"config.settings.{environment}")

app = Celery("django_microservice")
app.config_from_object("django.conf:settings", namespace="CELERY")

# Auto-discover tasks in all INSTALLED_APPS
app.autodiscover_tasks()

# ====================================
# TASK QUEUES
# ====================================

app.conf.task_queues = {
    "default": {
        "exchange": "default",
        "routing_key": "default",
    },
    "bulk": {
        "exchange": "bulk",
        "routing_key": "bulk",
    },
    "scheduled": {
        "exchange": "scheduled",
        "routing_key": "scheduled",
    },
}

app.conf.task_default_queue = "default"
app.conf.task_default_exchange = "default"
app.conf.task_default_routing_key = "default"

# ====================================
# TASK ROUTING
# ====================================

app.conf.task_routes = {
    "example.tasks.cleanup_archived_items": {"queue": "scheduled"},
    # "apps.your_app.tasks.bulk_task": {"queue": "bulk"},
}

# ====================================
# BEAT SCHEDULE (Periodic Tasks)
# ====================================

app.conf.beat_schedule = {
    "cleanup-archived-items": {
        "task": "example.tasks.cleanup_archived_items",
        "schedule": crontab(hour=3, minute=0),  # Daily at 3 AM
        "options": {"queue": "scheduled"},
    },
    # Add your periodic tasks here:
    # "your-periodic-task": {
    #     "task": "apps.your_app.tasks.your_task",
    #     "schedule": crontab(minute="*/15"),
    #     "options": {"queue": "scheduled"},
    # },
}


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Debug task for testing Celery connectivity."""
    print(f"Request: {self.request!r}")
