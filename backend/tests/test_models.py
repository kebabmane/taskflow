"""Tests for Pydantic models."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from taskflow.models import (
    Task,
    TaskCreate,
    TaskList,
    TaskPriority,
    TaskStatus,
    TaskUpdate,
    UserPreferences,
    UserPreferencesUpdate,
)
from taskflow.models.task import TaskSummary
from taskflow.models.user import Theme


class TestTaskModels:
    """Tests for task-related models."""

    def test_task_create_valid(self):
        """Test creating a valid TaskCreate."""
        task = TaskCreate(
            title="Test Task",
            description="Test description",
            priority=TaskPriority.HIGH,
        )
        assert task.title == "Test Task"
        assert task.description == "Test description"
        assert task.priority == TaskPriority.HIGH
        assert task.due_date is None

    def test_task_create_minimal(self):
        """Test creating TaskCreate with only required fields."""
        task = TaskCreate(title="Minimal Task")
        assert task.title == "Minimal Task"
        assert task.description is None
        assert task.priority == TaskPriority.MEDIUM

    def test_task_create_title_too_long(self):
        """Test that title max length is enforced."""
        with pytest.raises(ValidationError):
            TaskCreate(title="x" * 201)

    def test_task_create_title_empty(self):
        """Test that empty title is rejected."""
        with pytest.raises(ValidationError):
            TaskCreate(title="")

    def test_task_create_description_too_long(self):
        """Test that description max length is enforced."""
        with pytest.raises(ValidationError):
            TaskCreate(title="Test", description="x" * 2001)

    def test_task_update_partial(self):
        """Test that TaskUpdate allows partial updates."""
        update = TaskUpdate(title="New Title")
        assert update.title == "New Title"
        assert update.description is None
        assert update.status is None

    def test_task_status_values(self):
        """Test TaskStatus enum values."""
        assert TaskStatus.TODO.value == "todo"
        assert TaskStatus.IN_PROGRESS.value == "in_progress"
        assert TaskStatus.COMPLETED.value == "completed"

    def test_task_priority_values(self):
        """Test TaskPriority enum values."""
        assert TaskPriority.LOW.value == "low"
        assert TaskPriority.MEDIUM.value == "medium"
        assert TaskPriority.HIGH.value == "high"

    def test_task_full(self):
        """Test creating a full Task model."""
        now = datetime.now(UTC)
        task_id = uuid4()
        task = Task(
            task_id=task_id,
            user_id="user-123",
            title="Full Task",
            description="Full description",
            status=TaskStatus.IN_PROGRESS,
            priority=TaskPriority.HIGH,
            due_date=now,
            attachments=[],
            created_at=now,
            updated_at=now,
        )
        assert task.task_id == task_id
        assert task.user_id == "user-123"
        assert task.status == TaskStatus.IN_PROGRESS

    def test_task_summary(self):
        """Test TaskSummary model."""
        now = datetime.now(UTC)
        summary = TaskSummary(
            task_id=uuid4(),
            title="Summary Task",
            status=TaskStatus.TODO,
            priority=TaskPriority.MEDIUM,
            created_at=now,
        )
        assert summary.attachment_count == 0
        assert summary.due_date is None

    def test_task_list(self):
        """Test TaskList model."""
        task_list = TaskList(tasks=[], count=0)
        assert len(task_list.tasks) == 0
        assert task_list.count == 0


class TestUserModels:
    """Tests for user-related models."""

    def test_user_preferences(self):
        """Test UserPreferences model."""
        prefs = UserPreferences(
            user_id="user-123",
            notification_enabled=True,
            theme=Theme.DARK,
            updated_at=datetime.now(UTC),
        )
        assert prefs.user_id == "user-123"
        assert prefs.notification_enabled is True
        assert prefs.theme == Theme.DARK

    def test_user_preferences_defaults(self):
        """Test UserPreferences default values."""
        prefs = UserPreferences(
            user_id="user-123",
            updated_at=datetime.now(UTC),
        )
        assert prefs.notification_enabled is True
        assert prefs.theme == Theme.LIGHT

    def test_user_preferences_update(self):
        """Test UserPreferencesUpdate model."""
        update = UserPreferencesUpdate(theme=Theme.DARK)
        assert update.theme == Theme.DARK
        assert update.notification_enabled is None

    def test_theme_values(self):
        """Test Theme enum values."""
        assert Theme.LIGHT.value == "light"
        assert Theme.DARK.value == "dark"
