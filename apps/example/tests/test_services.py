"""Tests for Example app services."""

import pytest
from decimal import Decimal
from uuid import uuid4

from apps.example.models import Item
from apps.example.services import ItemService
from apps.example.tests.factories import ItemFactory


@pytest.mark.django_db
class TestItemServiceQueries:
    """Tests for ItemService query methods."""

    def test_get_by_id_returns_item(self):
        item = ItemFactory()
        result = ItemService.get_by_id(item.id)
        assert result == item

    def test_get_by_id_returns_none_when_not_found(self):
        result = ItemService.get_by_id(uuid4())
        assert result is None

    def test_list_active_returns_only_active(self):
        ItemFactory(active=True)
        ItemFactory(active=True)
        ItemFactory(status=Item.Status.DRAFT)

        result = list(ItemService.list_active())
        assert len(result) == 2

    def test_exists_returns_true(self):
        item = ItemFactory()
        assert ItemService.exists(item.id) is True

    def test_exists_returns_false(self):
        assert ItemService.exists(uuid4()) is False


@pytest.mark.django_db
class TestItemServiceMutations:
    """Tests for ItemService mutation methods."""

    def test_create_item(self):
        service = ItemService()
        item = service.create(
            title="Test Item",
            description="Test Description",
            price=Decimal("9.99"),
        )
        assert item.title == "Test Item"
        assert item.status == Item.Status.DRAFT

    def test_activate_item(self):
        item = ItemFactory(status=Item.Status.DRAFT)
        service = ItemService()
        result = service.activate(item)
        assert result.status == Item.Status.ACTIVE

    def test_archive_item(self):
        item = ItemFactory(active=True)
        service = ItemService()
        result = service.archive(item)
        assert result.status == Item.Status.ARCHIVED


@pytest.mark.django_db
class TestItemServiceValidations:
    """Tests for ItemService validation methods."""

    def test_validate_can_activate_draft(self):
        item = ItemFactory(publishable=True)
        service = ItemService()
        is_valid, error = service.validate_can_activate(item)
        assert is_valid is True

    def test_validate_cannot_activate_archived(self):
        item = ItemFactory(archived=True)
        service = ItemService()
        is_valid, error = service.validate_can_activate(item)
        assert is_valid is False
        assert "archived" in error.lower()

    def test_validate_can_edit_draft(self):
        item = ItemFactory(status=Item.Status.DRAFT)
        service = ItemService()
        is_valid, _ = service.validate_can_edit(item)
        assert is_valid is True

    def test_validate_cannot_edit_archived(self):
        item = ItemFactory(archived=True)
        service = ItemService()
        is_valid, error = service.validate_can_edit(item)
        assert is_valid is False
