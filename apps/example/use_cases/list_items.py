"""Use case: List items with pagination."""

from dataclasses import dataclass
from uuid import UUID

from apps.example.services import ItemService


@dataclass(frozen=True, slots=True)
class ListItemsInput:
    owner_id: UUID | None = None
    page: int = 1
    page_size: int = 20


@dataclass(frozen=True, slots=True)
class ItemSummary:
    id: UUID
    title: str
    status: str
    priority: int
    price: str
    created_at: str


@dataclass(frozen=True, slots=True)
class ListItemsOutput:
    success: bool
    items: list[ItemSummary] | None = None
    error: str | None = None


class ListItemsUseCase:
    """List items with optional owner filter and pagination."""

    def __init__(self, item_service: ItemService | None = None):
        self._item_service = item_service or ItemService()

    def execute(self, input_dto: ListItemsInput) -> ListItemsOutput:
        offset = (input_dto.page - 1) * input_dto.page_size

        items = self._item_service.list_active(
            owner_id=input_dto.owner_id,
            limit=input_dto.page_size,
            offset=offset,
        )

        return ListItemsOutput(
            success=True,
            items=[
                ItemSummary(
                    id=item.id,
                    title=item.title,
                    status=item.status,
                    priority=item.priority,
                    price=str(item.price),
                    created_at=item.created_at.isoformat(),
                )
                for item in items
            ],
        )
