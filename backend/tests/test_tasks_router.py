"""Tests for tasks router endpoints."""

from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest

from taskflow.models import Task, TaskCreate, TaskList, TaskPriority, TaskStatus
from taskflow.models.task import TaskSummary


@pytest.fixture
def mock_dynamodb_service():
    """Mock DynamoDB service."""
    with patch("taskflow.routers.tasks.DynamoDBDep") as mock:
        yield mock


@pytest.fixture
def sample_task():
    """Create a sample task for testing."""
    now = datetime.now(UTC)
    return Task(
        task_id=uuid4(),
        user_id="test-user-123",
        title="Test Task",
        description="Test description",
        status=TaskStatus.TODO,
        priority=TaskPriority.MEDIUM,
        attachments=[],
        created_at=now,
        updated_at=now,
    )


@pytest.fixture
def sample_task_list():
    """Create a sample task list for testing."""
    now = datetime.now(UTC)
    return TaskList(
        tasks=[
            TaskSummary(
                task_id=uuid4(),
                title="Task 1",
                status=TaskStatus.TODO,
                priority=TaskPriority.HIGH,
                created_at=now,
            ),
            TaskSummary(
                task_id=uuid4(),
                title="Task 2",
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.MEDIUM,
                created_at=now,
            ),
        ],
        count=2,
    )


class TestTasksRouter:
    """Tests for tasks router."""

    def test_list_tasks(self, client, sample_task_list):
        """Test listing tasks."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.list_tasks = AsyncMock(return_value=sample_task_list)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        response = client.get("/api/v1/tasks")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 2
        assert len(data["tasks"]) == 2

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_create_task(self, client, sample_task):
        """Test creating a task."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.create_task = AsyncMock(return_value=sample_task)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        response = client.post(
            "/api/v1/tasks",
            json={
                "title": "Test Task",
                "description": "Test description",
                "priority": "medium",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Task"

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_get_task(self, client, sample_task):
        """Test getting a single task."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.get_task = AsyncMock(return_value=sample_task)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        response = client.get(f"/api/v1/tasks/{sample_task.task_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Test Task"

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_get_task_not_found(self, client):
        """Test getting a non-existent task."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.get_task = AsyncMock(return_value=None)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        task_id = uuid4()
        response = client.get(f"/api/v1/tasks/{task_id}")

        assert response.status_code == 404

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_update_task(self, client, sample_task):
        """Test updating a task."""
        from taskflow.dependencies import get_dynamodb_service

        updated_task = sample_task.model_copy(update={"title": "Updated Task"})

        mock_db = AsyncMock()
        mock_db.update_task = AsyncMock(return_value=updated_task)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        response = client.put(
            f"/api/v1/tasks/{sample_task.task_id}",
            json={"title": "Updated Task"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Task"

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_update_task_not_found(self, client):
        """Test updating a non-existent task."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.update_task = AsyncMock(return_value=None)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        task_id = uuid4()
        response = client.put(
            f"/api/v1/tasks/{task_id}",
            json={"title": "Updated Task"},
        )

        assert response.status_code == 404

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_delete_task(self, client):
        """Test deleting a task."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.delete_task = AsyncMock(return_value=True)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        task_id = uuid4()
        response = client.delete(f"/api/v1/tasks/{task_id}")

        assert response.status_code == 204

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_delete_task_not_found(self, client):
        """Test deleting a non-existent task."""
        from taskflow.dependencies import get_dynamodb_service

        mock_db = AsyncMock()
        mock_db.delete_task = AsyncMock(return_value=False)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        task_id = uuid4()
        response = client.delete(f"/api/v1/tasks/{task_id}")

        assert response.status_code == 404

        app.dependency_overrides.pop(get_dynamodb_service, None)

    def test_update_task_status(self, client, sample_task):
        """Test updating task status."""
        from taskflow.dependencies import get_dynamodb_service

        updated_task = sample_task.model_copy(update={"status": TaskStatus.COMPLETED})

        mock_db = AsyncMock()
        mock_db.update_task = AsyncMock(return_value=updated_task)

        from taskflow.main import app

        app.dependency_overrides[get_dynamodb_service] = lambda: mock_db

        response = client.patch(
            f"/api/v1/tasks/{sample_task.task_id}/status?status_value=completed"
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "completed"

        app.dependency_overrides.pop(get_dynamodb_service, None)
