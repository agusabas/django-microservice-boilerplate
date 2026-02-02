"""Signals for the Example app — cross-cutting concerns only."""

import logging

from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.example.models import Item

logger = logging.getLogger(__name__)


@receiver([post_save, post_delete], sender=Item)
def invalidate_item_cache(sender, instance, **kwargs):
    """Invalidate cache when item changes."""
    cache.delete(f"item:{instance.id}")
    cache.delete("items:list")
    logger.debug("Item cache invalidated", extra={"item_id": str(instance.id)})
