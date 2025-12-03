"""Task API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from taskflow.dependencies import CurrentUserDep, DynamoDBDep
from taskflow.models import Task, TaskCreate, TaskList, TaskStatus, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=TaskList)
async def list_tasks(user: CurrentUserDep, db: DynamoDBDep) -> TaskList:
    """List all tasks for the current user."""
    return await db.list_tasks(user.user_id)


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task(task_data: TaskCreate, user: CurrentUserDep, db: DynamoDBDep) -> Task:
    """Create a new task."""
    return await db.create_task(user.user_id, task_data)


@router.get("/{task_id}", response_model=Task)
async def get_task(task_id: UUID, user: CurrentUserDep, db: DynamoDBDep) -> Task:
    """Get a specific task by ID."""
    task = await db.get_task(user.user_id, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=Task)
async def update_task(
    task_id: UUID, task_data: TaskUpdate, user: CurrentUserDep, db: DynamoDBDep
) -> Task:
    """Update a task."""
    task = await db.update_task(user.user_id, task_id, task_data)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: UUID, user: CurrentUserDep, db: DynamoDBDep) -> None:
    """Delete a task."""
    deleted = await db.delete_task(user.user_id, task_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")


@router.patch("/{task_id}/status", response_model=Task)
async def update_task_status(
    task_id: UUID, status_value: TaskStatus, user: CurrentUserDep, db: DynamoDBDep
) -> Task:
    """Update only the status of a task."""
    task = await db.update_task(user.user_id, task_id, TaskUpdate(status=status_value))
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task
