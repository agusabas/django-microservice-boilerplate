"""Use case: Update an existing item."""

import logging
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from django.db import transaction

from apps.example.services import ItemService

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class UpdateItemInput:
    item_id: UUID
    title: str | None = None
    description: str | None = None
    price: Decimal | None = None
    priority: int | None = None
    is_featured: bool | None = None


@dataclass(frozen=True, slots=True)
class UpdateItemOutput:
    success: bool
    error: str | None = None
    error_code: str | None = None


class UpdateItemUseCase:
    """Update an existing item."""

    def __init__(self, item_service: ItemService | None = None):
        self._item_service = item_service or ItemService()

    @transaction.atomic
    def execute(self, input_dto: UpdateItemInput) -> UpdateItemOutput:
        item = self._item_service.get_by_id(input_dto.item_id)
        if not item:
            return UpdateItemOutput(
                success=False, error="Item not found", error_code="NOT_FOUND"
            )

        is_valid, error = self._item_service.validate_can_edit(item)
        if not is_valid:
            return UpdateItemOutput(
                success=False, error=error, error_code="NOT_EDITABLE"
            )

        # Build kwargs from non-None fields
        kwargs = {}
        for field in ("title", "description", "price", "priority", "is_featured"):
            value = getattr(input_dto, field)
            if value is not None:
                kwargs[field] = value

        if kwargs:
            self._item_service.update(item, **kwargs)

        logger.info("Item updated", extra={"item_id": str(item.id)})

        return UpdateItemOutput(success=True)
