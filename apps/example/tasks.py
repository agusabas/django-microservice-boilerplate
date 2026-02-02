"""
Celery tasks for the Example app.

Demonstrates proper task patterns:
- Pass IDs, not objects
- Idempotent operations
- Retry with exponential backoff
- Proper error handling
"""

import logging

from celery import shared_task
from django.core.cache import cache

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    name="example.tasks.process_item_async",
    max_retries=3,
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=60,
    retry_backoff_max=600,
    retry_jitter=True,
)
def process_item_async(self, item_id: str) -> dict:
    """
    Example async task: Process an item in the background.

    Demonstrates:
    - Bound task (self) for retry access
    - Explicit task name
    - Auto-retry with backoff
    - Pass ID not object
    - Idempotent design
    """
    from apps.example.models import Item

    try:
        item = Item.objects.get(id=item_id)
    except Item.DoesNotExist:
        logger.warning("Item %s not found, skipping", item_id)
        return {"status": "skipped", "reason": "not_found"}

    # Idempotent check
    cache_key = f"item_processed:{item_id}"
    if cache.get(cache_key):
        logger.info("Item %s already processed, skipping", item_id)
        return {"status": "skipped", "reason": "already_processed"}

    # Simulate processing
    logger.info("Processing item %s: %s", item_id, item.title)

    # Mark as processed (idempotency flag)
    cache.set(cache_key, True, timeout=3600)

    return {"status": "processed", "item_id": item_id}


@shared_task(name="example.tasks.cleanup_archived_items")
def cleanup_archived_items(batch_size: int = 500) -> dict:
    """
    Periodic task: Clean up old archived items in batches.

    Designed to be scheduled via Celery Beat.
    Deletes in batches to avoid long-running database locks.
    """
    from datetime import timedelta

    from django.utils import timezone

    from apps.example.models import Item

    cutoff = timezone.now() - timedelta(days=90)
    total_deleted = 0

    while True:
        item_ids = list(
            Item.objects.filter(
                status=Item.Status.ARCHIVED,
                updated_at__lt=cutoff,
            )
            .values_list("id", flat=True)[:batch_size]
        )

        if not item_ids:
            break

        deleted, _ = Item.objects.filter(id__in=item_ids).delete()
        total_deleted += deleted
        logger.info("Deleted batch of %d archived items", deleted)

    if total_deleted > 0:
        logger.info("Cleaned up %d archived items older than 90 days", total_deleted)

    return {"deleted_count": total_deleted}


@shared_task(
    bind=True,
    name="example.tasks.send_item_notification",
    max_retries=3,
    soft_time_limit=60,
    time_limit=120,
)
def send_item_notification(self, item_id: str, notification_type: str) -> dict:
    """
    Example task with manual retry and soft time limit.

    Demonstrates:
    - Manual retry with exponential backoff
    - Soft/hard time limits
    - Structured return value
    """
    from celery.exceptions import SoftTimeLimitExceeded

    from apps.example.models import Item

    try:
        item = Item.objects.select_related("owner").get(id=item_id)

        if not item.owner:
            return {"status": "skipped", "reason": "no_owner"}

        # Simulate notification sending
        logger.info(
            "Sending %s notification for item %s to %s",
            notification_type,
            item_id,
            item.owner.email if hasattr(item.owner, "email") else "unknown",
        )

        return {"status": "sent", "item_id": item_id, "type": notification_type}

    except Item.DoesNotExist:
        return {"status": "skipped", "reason": "not_found"}
    except SoftTimeLimitExceeded:
        logger.warning("Notification task timed out for item %s", item_id)
        return {"status": "timeout"}
    except Exception as exc:
        countdown = 60 * (2**self.request.retries)
        logger.warning(
            "Notification failed for item %s, retrying in %ds: %s",
            item_id,
            countdown,
            exc,
        )
        raise self.retry(exc=exc, countdown=countdown)
