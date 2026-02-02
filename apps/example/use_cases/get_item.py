"""Use case: Get item details."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from apps.example.services import ItemService


@dataclass(frozen=True, slots=True)
class GetItemInput:
    item_id: UUID


@dataclass(frozen=True, slots=True)
class ItemDetails:
    id: UUID
    title: str
    description: str
    status: str
    status_display: str
    priority: int
    price: Decimal
    is_featured: bool
    is_editable: bool
    is_publishable: bool
    owner_id: UUID | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class GetItemOutput:
    success: bool
    item: ItemDetails | None = None
    error: str | None = None


class GetItemUseCase:
    """Get item details by ID."""

    def __init__(self, item_service: ItemService | None = None):
        self._item_service = item_service or ItemService()

    def execute(self, input_dto: GetItemInput) -> GetItemOutput:
        item = self._item_service.get_by_id(input_dto.item_id)

        if not item:
            return GetItemOutput(success=False, error="Item not found")

        return GetItemOutput(
            success=True,
            item=ItemDetails(
                id=item.id,
                title=item.title,
                description=item.description,
                status=item.status,
                status_display=item.get_status_display(),
                priority=item.priority,
                price=item.price,
                is_featured=item.is_featured,
                is_editable=item.is_editable,
                is_publishable=item.is_publishable,
                owner_id=item.owner_id,
                created_at=item.created_at,
                updated_at=item.updated_at,
            ),
        )
