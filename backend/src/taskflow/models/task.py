"""Task-related Pydantic models."""

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Task status enumeration."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TaskPriority(str, Enum):
    """Task priority enumeration."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Attachment(BaseModel):
    """File attachment model."""

    attachment_id: str
    filename: str
    content_type: str
    size_bytes: int
    s3_key: str
    thumbnail_key: str | None = None
    uploaded_at: datetime


class TaskCreate(BaseModel):
    """Request model for creating a task."""

    title: str = Field(..., min_length=1, max_length=200)
    description: str | None = Field(None, max_length=2000)
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None


class TaskUpdate(BaseModel):
    """Request model for updating a task."""

    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None, max_length=2000)
    priority: TaskPriority | None = None
    due_date: datetime | None = None
    status: TaskStatus | None = None


class Task(BaseModel):
    """Full task model."""

    task_id: UUID
    user_id: str
    title: str
    description: str | None = None
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None
    attachments: list[Attachment] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None = None


class TaskSummary(BaseModel):
    """Summary task model for list responses."""

    task_id: UUID
    title: str
    status: TaskStatus
    priority: TaskPriority
    due_date: datetime | None = None
    attachment_count: int = 0
    created_at: datetime


class TaskList(BaseModel):
    """Response model for task list."""

    tasks: list[TaskSummary]
    count: int
