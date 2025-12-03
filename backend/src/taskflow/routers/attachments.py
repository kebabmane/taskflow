"""Attachment API endpoints."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from taskflow.config import get_settings
from taskflow.dependencies import CurrentUserDep, DynamoDBDep, S3Dep
from taskflow.models import Attachment, Task

router = APIRouter(prefix="/tasks/{task_id}/attachments", tags=["attachments"])


class UploadUrlRequest(BaseModel):
    """Request model for generating upload URL."""

    filename: str
    content_type: str
    size_bytes: int


class UploadUrlResponse(BaseModel):
    """Response model for upload URL generation."""

    upload_url: str
    attachment_id: str
    s3_key: str


class ConfirmUploadRequest(BaseModel):
    """Request model for confirming file upload."""

    attachment_id: str
    filename: str
    content_type: str
    size_bytes: int
    s3_key: str


@router.post("/upload-url", response_model=UploadUrlResponse)
async def get_upload_url(
    task_id: UUID,
    request: UploadUrlRequest,
    user: CurrentUserDep,
    db: DynamoDBDep,
    s3: S3Dep,
) -> UploadUrlResponse:
    """Generate a presigned URL for uploading a file attachment."""
    # Verify task exists and belongs to user
    task = await db.get_task(user.user_id, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    # Validate content type
    settings = get_settings()
    if request.content_type not in settings.allowed_attachment_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type '{request.content_type}' is not allowed",
        )

    # Validate file size
    max_bytes = settings.max_attachment_size_mb * 1024 * 1024
    if request.size_bytes > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum of {settings.max_attachment_size_mb}MB",
        )

    # Generate presigned URL
    upload_url, s3_key, attachment_id = s3.generate_upload_url(
        user.user_id, str(task_id), request.filename, request.content_type
    )

    return UploadUrlResponse(upload_url=upload_url, attachment_id=attachment_id, s3_key=s3_key)


@router.post("/confirm", response_model=Task)
async def confirm_upload(
    task_id: UUID,
    request: ConfirmUploadRequest,
    user: CurrentUserDep,
    db: DynamoDBDep,
    s3: S3Dep,
) -> Task:
    """Confirm a file upload and add attachment metadata to the task."""
    # Verify task exists
    task = await db.get_task(user.user_id, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    # Verify file exists in S3
    metadata = s3.get_file_metadata(request.s3_key)
    if not metadata:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File not found. Upload may have failed or expired.",
        )

    # Create attachment record
    attachment = Attachment(
        attachment_id=request.attachment_id,
        filename=request.filename,
        content_type=request.content_type,
        size_bytes=metadata["size_bytes"],
        s3_key=request.s3_key,
        thumbnail_key=None,  # Will be set by Lambda image processor
        uploaded_at=datetime.utcnow(),
    )

    # Add attachment to task
    updated_task = await db.add_attachment(user.user_id, task_id, attachment)
    if not updated_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    return updated_task


@router.delete("/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_attachment(
    task_id: UUID,
    attachment_id: str,
    user: CurrentUserDep,
    db: DynamoDBDep,
    s3: S3Dep,
) -> None:
    """Delete a file attachment from a task."""
    updated_task, removed_attachment = await db.remove_attachment(
        user.user_id, task_id, attachment_id
    )

    if updated_task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if removed_attachment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found")

    # Delete files from S3
    keys_to_delete = [removed_attachment.s3_key]
    if removed_attachment.thumbnail_key:
        keys_to_delete.append(removed_attachment.thumbnail_key)
    s3.delete_files(keys_to_delete)
