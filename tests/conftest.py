"""Project-level pytest fixtures."""

import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    """DRF API client."""
    return APIClient()


@pytest.fixture
def authenticated_client(api_client):
    """Factory for authenticated client."""

    def _make_authenticated(user):
        api_client.force_authenticate(user=user)
        return api_client

    return _make_authenticated
