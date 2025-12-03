"""User API endpoints."""

from datetime import UTC, datetime

from fastapi import APIRouter

from taskflow.dependencies import CurrentUserDep, DynamoDBDep
from taskflow.models import UserPreferences, UserPreferencesUpdate, UserProfile

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/profile", response_model=UserProfile)
async def get_profile(user: CurrentUserDep) -> UserProfile:
    """Get the current user's profile."""
    return UserProfile(
        user_id=user.user_id,
        email=user.email or "",
        display_name=user.username,
        created_at=datetime.now(UTC),  # Cognito doesn't expose this easily
    )


@router.get("/preferences", response_model=UserPreferences)
async def get_preferences(user: CurrentUserDep, db: DynamoDBDep) -> UserPreferences:
    """Get the current user's preferences."""
    prefs = await db.get_user_preferences(user.user_id)
    if not prefs:
        # Return defaults if no preferences exist
        return UserPreferences(
            user_id=user.user_id,
            notification_enabled=True,
            updated_at=datetime.now(UTC),
        )
    return prefs


@router.put("/preferences", response_model=UserPreferences)
async def update_preferences(
    prefs_data: UserPreferencesUpdate, user: CurrentUserDep, db: DynamoDBDep
) -> UserPreferences:
    """Update the current user's preferences."""
    return await db.create_or_update_preferences(user.user_id, prefs_data)
