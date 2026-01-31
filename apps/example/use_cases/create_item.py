"""Use case: Create a new item."""

import logging
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from django.db import transaction

from apps.example.services import ItemService

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class CreateItemInput:
    title: str
    owner_id: UUID | None = None
    description: str = ""
    price: Decimal = Decimal("0.00")
    priority: int = 2  # NORMAL


@dataclass(frozen=True, slots=True)
class CreateItemOutput:
    success: bool
    item_id: UUID | None = None
    error: str | None = None
    error_code: str | None = None


class CreateItemUseCase:
    """Creates a new item in draft status."""

    def __init__(self, item_service: ItemService | None = None):
        self._item_service = item_service or ItemService()

    @transaction.atomic
    def execute(self, input_dto: CreateItemInput) -> CreateItemOutput:
        logger.info(
            "Creating item",
            extra={"title": input_dto.title, "owner_id": str(input_dto.owner_id)},
        )

        if not input_dto.title.strip():
            return CreateItemOutput(
                success=False,
                error="Title is required",
                error_code="TITLE_REQUIRED",
            )

        item = self._item_service.create(
            title=input_dto.title,
            owner_id=input_dto.owner_id,
            description=input_dto.description,
            price=input_dto.price,
            priority=input_dto.priority,
        )

        logger.info("Item created", extra={"item_id": str(item.id)})

        return CreateItemOutput(success=True, item_id=item.id)
