"""S3 service for file attachment operations."""

from datetime import datetime
from uuid import uuid4

import boto3
from botocore.config import Config

from taskflow.config import get_settings


class S3Service:
    """Service for S3 file operations."""

    def __init__(self) -> None:
        settings = get_settings()
        self._s3 = boto3.client(
            "s3",
            region_name=settings.aws_region,
            config=Config(signature_version="s3v4"),
        )
        self._bucket = settings.s3_attachments_bucket
        self._presigned_expiration = settings.s3_presigned_url_expiration

    def generate_upload_url(
        self, user_id: str, task_id: str, filename: str, content_type: str
    ) -> tuple[str, str, str]:
        """
        Generate a presigned URL for uploading a file.

        Returns:
            Tuple of (presigned_url, s3_key, attachment_id)
        """
        attachment_id = str(uuid4())
        ext = filename.rsplit(".", 1)[-1] if "." in filename else ""
        s3_key = f"attachments/{user_id}/{task_id}/{attachment_id}.{ext}"

        presigned_url = self._s3.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": self._bucket,
                "Key": s3_key,
                "ContentType": content_type,
            },
            ExpiresIn=self._presigned_expiration,
        )

        return presigned_url, s3_key, attachment_id

    def generate_download_url(self, s3_key: str) -> str:
        """Generate a presigned URL for downloading a file."""
        return self._s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket, "Key": s3_key},
            ExpiresIn=self._presigned_expiration,
        )

    def delete_file(self, s3_key: str) -> None:
        """Delete a file from S3."""
        self._s3.delete_object(Bucket=self._bucket, Key=s3_key)

    def delete_files(self, s3_keys: list[str]) -> None:
        """Delete multiple files from S3."""
        if not s3_keys:
            return

        objects = [{"Key": key} for key in s3_keys]
        self._s3.delete_objects(Bucket=self._bucket, Delete={"Objects": objects})

    def get_file_metadata(self, s3_key: str) -> dict | None:
        """Get file metadata from S3."""
        try:
            response = self._s3.head_object(Bucket=self._bucket, Key=s3_key)
            return {
                "content_type": response.get("ContentType", "application/octet-stream"),
                "size_bytes": response.get("ContentLength", 0),
                "last_modified": response.get("LastModified", datetime.utcnow()),
            }
        except self._s3.exceptions.ClientError:
            return None
