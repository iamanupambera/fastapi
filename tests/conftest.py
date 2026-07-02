"""
Shared test fixtures.

Equivalent to NestJS: Test.createTestingModule() setup in spec files.
Provides a TestClient configured for the app.
"""

import os

# Set environment variables for testing before importing application modules
os.environ["APP_ENV"] = "test"
os.environ["RATE_LIMIT_MAX_REQUESTS"] = "99999"

import pytest
from fastapi.testclient import TestClient

from app.core.dependencies import get_user_repository
from app.main import app


@pytest.fixture
def client():
    """Fresh TestClient — clears in-memory store between tests."""
    repo = get_user_repository()
    repo._store.clear()
    with TestClient(app) as c:
        yield c
