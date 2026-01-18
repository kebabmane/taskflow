"""Security and verification endpoints - public routes."""

from fastapi import APIRouter

router = APIRouter(tags=["security"])


@router.get("/.well-known/aws/securityagent-domain-verification.json")
async def security_agent_verification():
    """AWS Security Agent domain verification endpoint."""
    return {"tokens": ["qg6xEnGBzJjrQyWN7W2thw"]}
