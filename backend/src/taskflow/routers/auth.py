"""Auth API endpoints.

Note: Actual authentication is handled by Cognito on the frontend.
These endpoints provide supporting functionality.
"""

from fastapi import APIRouter

from taskflow.dependencies import CurrentUserDep

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/logout")
async def logout(user: CurrentUserDep) -> dict:
    """
    Logout endpoint.

    Note: Actual token invalidation happens client-side with Cognito.
    This endpoint can be used for any server-side cleanup if needed.
    """
    return {"message": "Logged out successfully", "user_id": user.user_id}


@router.post("/refresh")
async def refresh(user: CurrentUserDep) -> dict:
    """
    Token refresh info endpoint.

    Note: Token refresh is handled directly with Cognito on the frontend.
    This endpoint validates that the current token is still valid.
    """
    return {"message": "Token is valid", "user_id": user.user_id}
