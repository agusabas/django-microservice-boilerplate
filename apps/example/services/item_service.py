"""
Service layer for Item entity.

Queries: Static methods (read-only)
Mutations: Instance methods (state changes)
Validations: Return tuple[bool, str]
"""

from decimal import Decimal
from uuid import UUID

from django.db.models import Count, QuerySet
from django.utils import timezone

from apps.example.models import Item


class ItemService:
    """Service for item-related business logic."""

    # ====================================
    # QUERIES (Static Methods)
    # ====================================

    @staticmethod
    def get_by_id(item_id: UUID) -> Item | None:
        """Get item by ID with optimized relations."""
        return (
            Item.objects.select_related("owner").filter(id=item_id).first()
        )

    @staticmethod
    def list_active_queryset(
        owner_id: UUID | None = None,
    ) -> QuerySet[Item]:
        """Return active items queryset (unsliced, for filtering/pagination)."""
        qs = (
            Item.objects.filter(status=Item.Status.ACTIVE)
            .select_related("owner")
            .order_by("-created_at")
        )
        if owner_id:
            qs = qs.filter(owner_id=owner_id)
        return qs

    @staticmethod
    def list_active(
        owner_id: UUID | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> QuerySet[Item]:
        """List active items with optional owner filter and slicing."""
        qs = ItemService.list_active_queryset(owner_id=owner_id)
        return qs[offset : offset + limit]

    @staticmethod
    def list_for_owner(owner_id: UUID) -> QuerySet[Item]:
        """List all items for a specific owner."""
        return (
            Item.objects.filter(owner_id=owner_id)
            .select_related("owner")
            .order_by("-created_at")
        )

    @staticmethod
    def count_by_status(owner_id: UUID) -> dict[str, int]:
        """Count items by status for an owner."""
        result = (
            Item.objects.filter(owner_id=owner_id)
            .values("status")
            .annotate(count=Count("id"))
        )
        return {item["status"]: item["count"] for item in result}

    @staticmethod
    def exists(item_id: UUID) -> bool:
        """Check if item exists."""
        return Item.objects.filter(id=item_id).exists()

    @staticmethod
    def search(query: str, limit: int = 20) -> QuerySet[Item]:
        """Search items by title or description."""
        from django.db.models import Q

        return (
            Item.objects.filter(status=Item.Status.ACTIVE)
            .filter(Q(title__icontains=query) | Q(description__icontains=query))
            .select_related("owner")[:limit]
        )

    # ====================================
    # MUTATIONS (Instance Methods)
    # ====================================

    def create(
        self,
        title: str,
        owner_id: UUID | None = None,
        description: str = "",
        price: Decimal = Decimal("0.00"),
        priority: int = Item.Priority.NORMAL,
    ) -> Item:
        """Create a new item in draft status."""
        return Item.objects.create(
            title=title,
            description=description,
            price=price,
            priority=priority,
            owner_id=owner_id,
            status=Item.Status.DRAFT,
        )

    def update(self, item: Item, **kwargs) -> Item:
        """Update item fields."""
        update_fields = ["updated_at"]
        for key, value in kwargs.items():
            setattr(item, key, value)
            update_fields.append(key)
        item.save(update_fields=update_fields)
        return item

    def activate(self, item: Item) -> Item:
        """Activate (publish) an item."""
        item.status = Item.Status.ACTIVE
        item.save(update_fields=["status", "updated_at"])
        return item

    def archive(self, item: Item) -> Item:
        """Archive an item."""
        item.status = Item.Status.ARCHIVED
        item.save(update_fields=["status", "updated_at"])
        return item

    # ====================================
    # VALIDATIONS (Return tuple[bool, str])
    # ====================================

    def validate_can_activate(self, item: Item) -> tuple[bool, str]:
        """Check if item can be activated."""
        if item.status == Item.Status.ACTIVE:
            return False, "Item is already active"
        if item.status == Item.Status.ARCHIVED:
            return False, "Archived items cannot be activated"
        if not item.is_publishable:
            return False, "Item must have title, description, and price > 0"
        return True, ""

    def validate_can_archive(self, item: Item) -> tuple[bool, str]:
        """Check if item can be archived."""
        if item.status == Item.Status.ARCHIVED:
            return False, "Item is already archived"
        return True, ""

    def validate_can_edit(self, item: Item) -> tuple[bool, str]:
        """Check if item can be edited."""
        if not item.is_editable:
            return False, f"Cannot edit item in {item.get_status_display()} status"
        return True, ""
