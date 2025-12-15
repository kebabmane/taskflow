"""FastAPI dependencies for authentication and services."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from taskflow.config import get_settings
from taskflow.services.cognito import CognitoService
from taskflow.services.dynamodb import DynamoDBService
from taskflow.services.s3 import S3Service

# Security scheme - auto_error=False to allow API key fallback
security = HTTPBearer(auto_error=False)


# Service singletons
_cognito_service: CognitoService | None = None
_dynamodb_service: DynamoDBService | None = None
_s3_service: S3Service | None = None


def get_cognito_service() -> CognitoService:
    """Get or create Cognito service singleton."""
    global _cognito_service
    if _cognito_service is None:
        _cognito_service = CognitoService()
    return _cognito_service


def get_dynamodb_service() -> DynamoDBService:
    """Get or create DynamoDB service singleton."""
    global _dynamodb_service
    if _dynamodb_service is None:
        _dynamodb_service = DynamoDBService()
    return _dynamodb_service


def get_s3_service() -> S3Service:
    """Get or create S3 service singleton."""
    global _s3_service
    if _s3_service is None:
        _s3_service = S3Service()
    return _s3_service


class CurrentUser:
    """Represents the currently authenticated user."""

    def __init__(self, user_id: str, email: str | None = None, username: str | None = None):
        self.user_id = user_id
        self.email = email
        self.username = username


async def get_current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    cognito: Annotated[CognitoService, Depends(get_cognito_service)],
) -> CurrentUser:
    """Validate JWT token or API key and return current user."""
    settings = get_settings()

    # Check for API key in X-API-Key header (for service accounts like Marvin)
    api_key = request.headers.get("X-API-Key")
    if api_key and settings.service_api_key:
        if api_key == settings.service_api_key:
            return CurrentUser(
                user_id=settings.service_user_id,
                email=None,
                username="marvin",
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    # Fall back to Bearer token auth
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    claims = await cognito.validate_token(token)
    if not claims:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = cognito.get_user_id(claims)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing user ID",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return CurrentUser(
        user_id=user_id,
        email=cognito.get_email(claims),
        username=cognito.get_username(claims),
    )


# Type aliases for dependency injection
CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]
DynamoDBDep = Annotated[DynamoDBService, Depends(get_dynamodb_service)]
S3Dep = Annotated[S3Service, Depends(get_s3_service)]
