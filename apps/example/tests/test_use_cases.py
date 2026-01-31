"""Tests for Example app use cases — unit tests with mocks."""

from decimal import Decimal
from unittest.mock import Mock
from uuid import uuid4

from apps.example.models import Item
from apps.example.services import ItemService
from apps.example.use_cases import (
    CreateItemInput,
    CreateItemUseCase,
    GetItemInput,
    GetItemUseCase,
    UpdateItemInput,
    UpdateItemUseCase,
)


class TestCreateItemUseCase:
    def test_creates_item_successfully(self):
        mock_service = Mock(spec=ItemService)
        mock_item = Mock(id=uuid4())
        mock_service.create.return_value = mock_item

        use_case = CreateItemUseCase(item_service=mock_service)
        output = use_case.execute(
            CreateItemInput(title="Test Item", price=Decimal("9.99"))
        )

        assert output.success is True
        assert output.item_id == mock_item.id
        mock_service.create.assert_called_once()

    def test_fails_with_empty_title(self):
        mock_service = Mock(spec=ItemService)
        use_case = CreateItemUseCase(item_service=mock_service)

        output = use_case.execute(CreateItemInput(title="   "))

        assert output.success is False
        assert output.error_code == "TITLE_REQUIRED"
        mock_service.create.assert_not_called()


class TestGetItemUseCase:
    def test_returns_item_details(self):
        mock_service = Mock(spec=ItemService)
        mock_item = Mock(
            id=uuid4(),
            title="Test",
            description="Desc",
            status=Item.Status.ACTIVE,
            priority=Item.Priority.NORMAL,
            price=Decimal("10.00"),
            is_featured=False,
            is_editable=True,
            is_publishable=True,
            owner_id=None,
        )
        mock_item.get_status_display.return_value = "Active"
        mock_service.get_by_id.return_value = mock_item

        use_case = GetItemUseCase(item_service=mock_service)
        output = use_case.execute(GetItemInput(item_id=mock_item.id))

        assert output.success is True
        assert output.item.title == "Test"

    def test_returns_not_found(self):
        mock_service = Mock(spec=ItemService)
        mock_service.get_by_id.return_value = None

        use_case = GetItemUseCase(item_service=mock_service)
        output = use_case.execute(GetItemInput(item_id=uuid4()))

        assert output.success is False
        assert "not found" in output.error.lower()


class TestUpdateItemUseCase:
    def test_updates_item_successfully(self):
        mock_service = Mock(spec=ItemService)
        mock_item = Mock(id=uuid4())
        mock_service.get_by_id.return_value = mock_item
        mock_service.validate_can_edit.return_value = (True, "")
        mock_service.update.return_value = mock_item

        use_case = UpdateItemUseCase(item_service=mock_service)
        output = use_case.execute(
            UpdateItemInput(item_id=mock_item.id, title="Updated Title")
        )

        assert output.success is True
        mock_service.update.assert_called_once()

    def test_fails_when_not_found(self):
        mock_service = Mock(spec=ItemService)
        mock_service.get_by_id.return_value = None

        use_case = UpdateItemUseCase(item_service=mock_service)
        output = use_case.execute(UpdateItemInput(item_id=uuid4(), title="New"))

        assert output.success is False
        assert output.error_code == "NOT_FOUND"

    def test_fails_when_not_editable(self):
        mock_service = Mock(spec=ItemService)
        mock_item = Mock(id=uuid4())
        mock_service.get_by_id.return_value = mock_item
        mock_service.validate_can_edit.return_value = (False, "Not editable")

        use_case = UpdateItemUseCase(item_service=mock_service)
        output = use_case.execute(
            UpdateItemInput(item_id=mock_item.id, title="New")
        )

        assert output.success is False
        assert output.error_code == "NOT_EDITABLE"
