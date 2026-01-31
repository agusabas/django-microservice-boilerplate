"""Pytest fixtures for Example app tests."""

import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    """Return DRF API client."""
    return APIClient()
