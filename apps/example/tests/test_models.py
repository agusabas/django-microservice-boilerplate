"""Tests for Example app model properties."""

import pytest
from decimal import Decimal

from apps.example.models import Item
from apps.example.tests.factories import ItemFactory


@pytest.mark.django_db
class TestItemModel:
    """Tests for Item model domain properties."""

    def test_is_draft_when_draft(self):
        item = ItemFactory(status=Item.Status.DRAFT)
        assert item.is_draft is True

    def test_is_active_when_active(self):
        item = ItemFactory(active=True)
        assert item.is_active is True

    def test_is_editable_when_draft(self):
        item = ItemFactory(status=Item.Status.DRAFT)
        assert item.is_editable is True

    def test_is_editable_when_active(self):
        item = ItemFactory(active=True)
        assert item.is_editable is True

    def test_not_editable_when_archived(self):
        item = ItemFactory(archived=True)
        assert item.is_editable is False

    def test_is_publishable_with_required_fields(self):
        item = ItemFactory(
            title="Test",
            description="Description",
            price=Decimal("10.00"),
        )
        assert item.is_publishable is True

    def test_not_publishable_without_description(self):
        item = ItemFactory(title="Test", description="", price=Decimal("10.00"))
        assert item.is_publishable is False

    def test_not_publishable_with_zero_price(self):
        item = ItemFactory(
            title="Test", description="Desc", price=Decimal("0.00")
        )
        assert item.is_publishable is False

    def test_str_representation(self):
        item = ItemFactory(title="My Item", status=Item.Status.ACTIVE)
        assert "My Item" in str(item)

    @pytest.mark.parametrize(
        "priority,expected",
        [
            (Item.Priority.LOW, False),
            (Item.Priority.NORMAL, False),
            (Item.Priority.HIGH, True),
            (Item.Priority.URGENT, True),
        ],
    )
    def test_is_high_priority(self, priority, expected):
        item = ItemFactory(priority=priority)
        assert item.is_high_priority is expected
