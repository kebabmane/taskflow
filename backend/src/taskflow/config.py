"""Application configuration using Pydantic Settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # AWS
    aws_region: str = "us-east-1"

    # DynamoDB
    dynamodb_tasks_table: str = "taskflow-tasks"
    dynamodb_preferences_table: str = "taskflow-user-preferences"

    # S3
    s3_attachments_bucket: str = "taskflow-attachments"
    s3_presigned_url_expiration: int = 3600  # 1 hour

    # Cognito
    cognito_user_pool_id: str = ""
    cognito_client_id: str = ""
    cognito_region: str = "us-east-1"

    # App
    debug: bool = False
    allowed_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Service API Key (for machine-to-machine auth like Marvin agent)
    service_api_key: str = ""
    service_user_id: str = "marvin-agent"  # User ID for service account

    # Attachments
    max_attachment_size_mb: int = 10
    allowed_image_types: list[str] = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    allowed_document_types: list[str] = [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "text/markdown",
        "text/plain",
    ]

    @property
    def allowed_attachment_types(self) -> list[str]:
        """All allowed attachment content types."""
        return self.allowed_image_types + self.allowed_document_types


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
