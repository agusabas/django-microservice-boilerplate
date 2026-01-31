"""
Example app models demonstrating Clean Architecture domain entities.

Models contain:
- Data definitions and relationships
- Domain logic via @property (read-only, no side effects)
- TextChoices for enums
- UUID primary keys (inherited from BaseModel)
- Strategic indexes for query performance
"""

from decimal import Decimal

from django.conf import settings
from django.db import models

from core.models import BaseModel


class Item(BaseModel):
    """
    Example domain entity representing an item.

    Domain logic is implemented via properties.
    State changes are handled by services.
    """

    # ====================================
    # ENUMS (TextChoices)
    # ====================================
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        ARCHIVED = "archived", "Archived"

    class Priority(models.IntegerChoices):
        LOW = 1, "Low"
        NORMAL = 2, "Normal"
        HIGH = 3, "High"
        URGENT = 4, "Urgent"

    # ====================================
    # FIELDS
    # ====================================
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    priority = models.IntegerField(
        choices=Priority.choices,
        default=Priority.NORMAL,
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    is_featured = models.BooleanField(default=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="items",
        null=True,
        blank=True,
    )

    # ====================================
    # META
    # ====================================
    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Item"
        verbose_name_plural = "Items"
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["owner", "status"]),
            models.Index(fields=["priority", "-created_at"]),
        ]

    # ====================================
    # STRING REPRESENTATION
    # ====================================
    def __str__(self) -> str:
        return f"{self.title} ({self.get_status_display()})"

    # ====================================
    # DOMAIN PROPERTIES (Read-Only Logic)
    # ====================================
    @property
    def is_draft(self) -> bool:
        return self.status == self.Status.DRAFT

    @property
    def is_active(self) -> bool:
        return self.status == self.Status.ACTIVE

    @property
    def is_archived(self) -> bool:
        return self.status == self.Status.ARCHIVED

    @property
    def is_editable(self) -> bool:
        """Items can only be edited in draft or active status."""
        return self.status in (self.Status.DRAFT, self.Status.ACTIVE)

    @property
    def is_high_priority(self) -> bool:
        return self.priority >= self.Priority.HIGH

    @property
    def is_publishable(self) -> bool:
        """Check if item has enough data to be published."""
        return bool(self.title and self.description and self.price > 0)
