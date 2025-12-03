"""Pytest fixtures for TaskFlow tests."""

import os
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

# Set test environment variables before importing app
os.environ["COGNITO_USER_POOL_ID"] = "us-east-1_test123"
os.environ["COGNITO_CLIENT_ID"] = "test-client-id"
os.environ["AWS_REGION"] = "us-east-1"
os.environ["DYNAMODB_TASKS_TABLE"] = "test-tasks"
os.environ["DYNAMODB_PREFERENCES_TABLE"] = "test-preferences"
os.environ["S3_ATTACHMENTS_BUCKET"] = "test-attachments"
os.environ["DEBUG"] = "true"

from taskflow.dependencies import CurrentUser, get_current_user
from taskflow.main import app


@pytest.fixture
def mock_current_user():
    """Mock current user for testing."""
    return CurrentUser(
        user_id="test-user-123",
        email="test@example.com",
        username="testuser",
    )


@pytest.fixture
def client(mock_current_user):
    """Test client with mocked authentication."""

    async def override_get_current_user():
        return mock_current_user

    app.dependency_overrides[get_current_user] = override_get_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def unauthenticated_client():
    """Test client without authentication override."""
    with TestClient(app) as test_client:
        yield test_client
