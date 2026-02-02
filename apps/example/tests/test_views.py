"""Tests for Example app API views."""

import pytest
from decimal import Decimal
from rest_framework import status
from rest_framework.test import APIClient

from apps.example.models import Item
from apps.example.tests.factories import ItemFactory


@pytest.mark.django_db
class TestItemListCreateView:
    """Tests for GET /api/example/items/ and POST /api/example/items/."""

    def test_list_returns_only_active_items(self, api_client: APIClient):
        ItemFactory(active=True)
        ItemFactory(active=True)
        ItemFactory(status=Item.Status.DRAFT)

        response = api_client.get("/api/example/items/")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 2

    def test_list_empty(self, api_client: APIClient):
        response = api_client.get("/api/example/items/")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 0

    def test_list_includes_pagination_meta(self, api_client: APIClient):
        ItemFactory(active=True)

        response = api_client.get("/api/example/items/")

        assert "meta" in response.data
        assert "count" in response.data["meta"]

    def test_create_requires_authentication(self, api_client: APIClient):
        response = api_client.post(
            "/api/example/items/",
            {"title": "New Item"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_item_authenticated(self, api_client: APIClient, django_user_model):
        user = django_user_model.objects.create_user(
            username="testuser", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        response = api_client.post(
            "/api/example/items/",
            {"title": "New Item", "description": "A test item", "price": "9.99"},
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["title"] == "New Item"
        assert response.data["status"] == Item.Status.DRAFT

    def test_create_item_invalid_data(self, api_client: APIClient, django_user_model):
        user = django_user_model.objects.create_user(
            username="testuser", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        response = api_client.post(
            "/api/example/items/",
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestItemDetailView:
    """Tests for GET/PATCH /api/example/items/<uuid:pk>/."""

    def test_get_existing_item(self, api_client: APIClient):
        item = ItemFactory(active=True)

        response = api_client.get(f"/api/example/items/{item.id}/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["id"] == str(item.id)
        assert response.data["title"] == item.title

    def test_get_nonexistent_item(self, api_client: APIClient):
        import uuid

        response = api_client.get(f"/api/example/items/{uuid.uuid4()}/")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_patch_requires_authentication(self, api_client: APIClient):
        item = ItemFactory(active=True)

        response = api_client.patch(
            f"/api/example/items/{item.id}/",
            {"title": "Updated"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_patch_updates_item(self, api_client: APIClient, django_user_model):
        user = django_user_model.objects.create_user(
            username="testuser", password="testpass123"
        )
        api_client.force_authenticate(user=user)
        item = ItemFactory(status=Item.Status.DRAFT)

        response = api_client.patch(
            f"/api/example/items/{item.id}/",
            {"title": "Updated Title"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Updated Title"
