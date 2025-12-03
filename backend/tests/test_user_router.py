"""Tests for user router endpoints."""

from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest

from taskflow.models import UserPreferences
from taskflow.models.user import Theme


@pytest.fixture
def sample_preferences():
    """Create sample user preferences."""
    return UserPreferences(
        user_id="test-user-123",
        notification_enabled=True,
        theme=Theme.LIGHT,
        updated_at=datetime.now(UTC),
    )


class TestUserRouter:
    """Tests for user router."""

    def test_get_profile(self, client):
        """Test getting user profile."""
        response = client.get("/api/v1/user/profile")

        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == "test-user-123"
        assert data["email"] == "test@example.com"

    def test_get_preferences(self, client, sample_preferences):
        """Test getting user preferences."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.get_user_preferences = AsyncMock(return_value=sample_preferences)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        response = client.get("/api/v1/user/preferences")

        assert response.status_code == 200
        data = response.json()
        assert data["notification_enabled"] is True
        assert data["theme"] == "light"

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_get_preferences_defaults(self, client):
        """Test getting preferences when none exist returns defaults."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.get_user_preferences = AsyncMock(return_value=None)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        response = client.get("/api/v1/user/preferences")

        assert response.status_code == 200
        data = response.json()
        assert data["notification_enabled"] is True

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_update_preferences(self, client, sample_preferences):
        """Test updating user preferences."""
        from taskflow.dependencies import get_dynamodb_service

        updated_prefs = sample_preferences.model_copy(update={"theme": Theme.DARK})

        mock_db = AsyncMock()
        mock_db.create_or_update_preferences = AsyncMock(return_value=updated_prefs)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        response = client.put(
            "/api/v1/user/preferences",
            json={"theme": "dark"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["theme"] == "dark"

        app.dependency_overrides.pop(get_dynamodb_service, None)
