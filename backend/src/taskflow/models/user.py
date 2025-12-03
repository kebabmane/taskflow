"""User-related Pydantic models."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, EmailStr


class Theme(str, Enum):
    """UI theme enumeration."""

    LIGHT = "light"
    DARK = "dark"


class UserProfile(BaseModel):
    """User profile model."""

    user_id: str
    email: EmailStr
    display_name: str | None = None
    created_at: datetime


class UserPreferences(BaseModel):
    """User preferences model."""

    user_id: str
    notification_enabled: bool = True
    theme: Theme = Theme.LIGHT
    updated_at: datetime


class UserPreferencesUpdate(BaseModel):
    """Request model for updating user preferences."""

    notification_enabled: bool | None = None
    theme: Theme | None = None
