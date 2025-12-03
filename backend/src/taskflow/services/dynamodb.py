"""DynamoDB service for task and user data operations."""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import boto3
from boto3.dynamodb.conditions import Key

from taskflow.config import get_settings
from taskflow.models import (
    Attachment,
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


class DynamoDBService:
    """Service for DynamoDB operations."""

    def __init__(self) -> None:
        settings = get_settings()
        self._dynamodb = boto3.resource("dynamodb", region_name=settings.aws_region)
        self._tasks_table = self._dynamodb.Table(settings.dynamodb_tasks_table)
        self._preferences_table = self._dynamodb.Table(settings.dynamodb_preferences_table)

    def _serialize_task(self, task: dict[str, Any]) -> Task:
        """Convert DynamoDB item to Task model."""
        attachments = []
        for att in task.get("attachments", []):
            attachments.append(
                Attachment(
                    attachment_id=att["attachmentId"],
                    filename=att["filename"],
                    content_type=att["contentType"],
                    size_bytes=int(att["sizeBytes"]),
                    s3_key=att["s3Key"],
                    thumbnail_key=att.get("thumbnailKey"),
                    uploaded_at=datetime.fromisoformat(att["uploadedAt"]),
                )
            )

        return Task(
            task_id=UUID(task["taskId"]),
            user_id=task["userId"],
            title=task["title"],
            description=task.get("description"),
            status=TaskStatus(task["status"]),
            priority=TaskPriority(task.get("priority", "medium")),
            due_date=datetime.fromisoformat(task["dueDate"]) if task.get("dueDate") else None,
            attachments=attachments,
            created_at=datetime.fromisoformat(task["createdAt"]),
            updated_at=datetime.fromisoformat(task["updatedAt"]),
            completed_at=(
                datetime.fromisoformat(task["completedAt"]) if task.get("completedAt") else None
            ),
        )

    def _serialize_task_summary(self, task: dict[str, Any]) -> TaskSummary:
        """Convert DynamoDB item to TaskSummary model."""
        return TaskSummary(
            task_id=UUID(task["taskId"]),
            title=task["title"],
            status=TaskStatus(task["status"]),
            priority=TaskPriority(task.get("priority", "medium")),
            due_date=datetime.fromisoformat(task["dueDate"]) if task.get("dueDate") else None,
            attachment_count=len(task.get("attachments", [])),
            created_at=datetime.fromisoformat(task["createdAt"]),
        )

    async def create_task(self, user_id: str, task_data: TaskCreate) -> Task:
        """Create a new task."""
        now = datetime.now(UTC)
        task_id = uuid4()

        item: dict[str, Any] = {
            "userId": user_id,
            "taskId": str(task_id),
            "title": task_data.title,
            "status": TaskStatus.TODO.value,
            "priority": task_data.priority.value,
            "attachments": [],
            "createdAt": now.isoformat(),
            "updatedAt": now.isoformat(),
        }

        if task_data.description:
            item["description"] = task_data.description
        if task_data.due_date:
            item["dueDate"] = task_data.due_date.isoformat()

        self._tasks_table.put_item(Item=item)

        return self._serialize_task(item)

    async def get_task(self, user_id: str, task_id: UUID) -> Task | None:
        """Get a single task by ID."""
        response = self._tasks_table.get_item(Key={"userId": user_id, "taskId": str(task_id)})

        item = response.get("Item")
        if not item:
            return None

        return self._serialize_task(item)

    async def list_tasks(self, user_id: str) -> TaskList:
        """List all tasks for a user."""
        response = self._tasks_table.query(KeyConditionExpression=Key("userId").eq(user_id))

        tasks = [self._serialize_task_summary(item) for item in response.get("Items", [])]
        return TaskList(tasks=tasks, count=len(tasks))

    async def update_task(self, user_id: str, task_id: UUID, task_data: TaskUpdate) -> Task | None:
        """Update a task."""
        existing = await self.get_task(user_id, task_id)
        if not existing:
            return None

        update_expr_parts = ["#updatedAt = :updatedAt"]
        expr_attr_names = {"#updatedAt": "updatedAt"}
        expr_attr_values: dict[str, Any] = {":updatedAt": datetime.now(UTC).isoformat()}

        if task_data.title is not None:
            update_expr_parts.append("#title = :title")
            expr_attr_names["#title"] = "title"
            expr_attr_values[":title"] = task_data.title

        if task_data.description is not None:
            update_expr_parts.append("#description = :description")
            expr_attr_names["#description"] = "description"
            expr_attr_values[":description"] = task_data.description

        if task_data.priority is not None:
            update_expr_parts.append("#priority = :priority")
            expr_attr_names["#priority"] = "priority"
            expr_attr_values[":priority"] = task_data.priority.value

        if task_data.due_date is not None:
            update_expr_parts.append("#dueDate = :dueDate")
            expr_attr_names["#dueDate"] = "dueDate"
            expr_attr_values[":dueDate"] = task_data.due_date.isoformat()

        if task_data.status is not None:
            update_expr_parts.append("#status = :status")
            expr_attr_names["#status"] = "status"
            expr_attr_values[":status"] = task_data.status.value

            if task_data.status == TaskStatus.COMPLETED:
                update_expr_parts.append("#completedAt = :completedAt")
                expr_attr_names["#completedAt"] = "completedAt"
                expr_attr_values[":completedAt"] = datetime.now(UTC).isoformat()

        response = self._tasks_table.update_item(
            Key={"userId": user_id, "taskId": str(task_id)},
            UpdateExpression="SET " + ", ".join(update_expr_parts),
            ExpressionAttributeNames=expr_attr_names,
            ExpressionAttributeValues=expr_attr_values,
            ReturnValues="ALL_NEW",
        )

        return self._serialize_task(response["Attributes"])

    async def delete_task(self, user_id: str, task_id: UUID) -> bool:
        """Delete a task."""
        existing = await self.get_task(user_id, task_id)
        if not existing:
            return False

        self._tasks_table.delete_item(Key={"userId": user_id, "taskId": str(task_id)})
        return True

    async def add_attachment(
        self, user_id: str, task_id: UUID, attachment: Attachment
    ) -> Task | None:
        """Add an attachment to a task."""
        existing = await self.get_task(user_id, task_id)
        if not existing:
            return None

        attachment_item = {
            "attachmentId": attachment.attachment_id,
            "filename": attachment.filename,
            "contentType": attachment.content_type,
            "sizeBytes": attachment.size_bytes,
            "s3Key": attachment.s3_key,
            "uploadedAt": attachment.uploaded_at.isoformat(),
        }
        if attachment.thumbnail_key:
            attachment_item["thumbnailKey"] = attachment.thumbnail_key

        response = self._tasks_table.update_item(
            Key={"userId": user_id, "taskId": str(task_id)},
            UpdateExpression="SET attachments = list_append(attachments, :att), #updatedAt = :updatedAt",
            ExpressionAttributeNames={"#updatedAt": "updatedAt"},
            ExpressionAttributeValues={
                ":att": [attachment_item],
                ":updatedAt": datetime.now(UTC).isoformat(),
            },
            ReturnValues="ALL_NEW",
        )

        return self._serialize_task(response["Attributes"])

    async def remove_attachment(
        self, user_id: str, task_id: UUID, attachment_id: str
    ) -> tuple[Task | None, Attachment | None]:
        """Remove an attachment from a task. Returns the updated task and removed attachment."""
        task = await self.get_task(user_id, task_id)
        if not task:
            return None, None

        attachment_to_remove = None
        attachment_index = -1
        for i, att in enumerate(task.attachments):
            if att.attachment_id == attachment_id:
                attachment_to_remove = att
                attachment_index = i
                break

        if attachment_index == -1:
            return task, None

        response = self._tasks_table.update_item(
            Key={"userId": user_id, "taskId": str(task_id)},
            UpdateExpression=f"REMOVE attachments[{attachment_index}] SET #updatedAt = :updatedAt",
            ExpressionAttributeNames={"#updatedAt": "updatedAt"},
            ExpressionAttributeValues={":updatedAt": datetime.now(UTC).isoformat()},
            ReturnValues="ALL_NEW",
        )

        return self._serialize_task(response["Attributes"]), attachment_to_remove

    async def get_user_preferences(self, user_id: str) -> UserPreferences | None:
        """Get user preferences."""
        response = self._preferences_table.get_item(Key={"userId": user_id})
        item = response.get("Item")

        if not item:
            return None

        return UserPreferences(
            user_id=item["userId"],
            notification_enabled=item.get("notificationEnabled", True),
            theme=Theme(item.get("theme", "light")),
            updated_at=datetime.fromisoformat(item["updatedAt"]),
        )

    async def create_or_update_preferences(
        self, user_id: str, prefs_data: UserPreferencesUpdate
    ) -> UserPreferences:
        """Create or update user preferences."""
        now = datetime.now(UTC)

        existing = await self.get_user_preferences(user_id)

        item = {
            "userId": user_id,
            "notificationEnabled": (
                prefs_data.notification_enabled
                if prefs_data.notification_enabled is not None
                else (existing.notification_enabled if existing else True)
            ),
            "theme": (
                prefs_data.theme.value
                if prefs_data.theme is not None
                else (existing.theme.value if existing else "light")
            ),
            "updatedAt": now.isoformat(),
        }

        self._preferences_table.put_item(Item=item)

        return UserPreferences(
            user_id=user_id,
            notification_enabled=item["notificationEnabled"],
            theme=Theme(item["theme"]),
            updated_at=now,
        )
