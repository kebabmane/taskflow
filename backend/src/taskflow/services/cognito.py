"""Cognito service for authentication and user management."""

import httpx
from jose import JWTError, jwk, jwt
from jose.utils import base64url_decode

from taskflow.config import get_settings


class CognitoService:
    """Service for Cognito JWT validation."""

    def __init__(self) -> None:
        settings = get_settings()
        self._user_pool_id = settings.cognito_user_pool_id
        self._client_id = settings.cognito_client_id
        self._region = settings.cognito_region
        self._jwks: dict | None = None
        self._issuer = f"https://cognito-idp.{self._region}.amazonaws.com/{self._user_pool_id}"

    async def _get_jwks(self) -> dict:
        """Fetch and cache JWKS from Cognito."""
        if self._jwks is None:
            jwks_url = f"{self._issuer}/.well-known/jwks.json"
            async with httpx.AsyncClient() as client:
                response = await client.get(jwks_url)
                response.raise_for_status()
                self._jwks = response.json()
        return self._jwks

    async def validate_token(self, token: str) -> dict | None:
        """
        Validate a Cognito JWT token.

        Returns:
            The decoded token claims if valid, None otherwise.
        """
        try:
            # Get the key ID from the token header
            headers = jwt.get_unverified_headers(token)
            kid = headers.get("kid")
            if not kid:
                return None

            # Find the matching key in JWKS
            jwks = await self._get_jwks()
            key = None
            for k in jwks.get("keys", []):
                if k.get("kid") == kid:
                    key = k
                    break

            if not key:
                return None

            # Construct the public key
            public_key = jwk.construct(key)

            # Decode and verify the token
            claims = jwt.decode(
                token,
                public_key,
                algorithms=["RS256"],
                audience=self._client_id,
                issuer=self._issuer,
            )

            # Verify token_use claim
            token_use = claims.get("token_use")
            if token_use not in ("id", "access"):
                return None

            return claims

        except (JWTError, httpx.HTTPError, KeyError):
            return None

    def get_user_id(self, claims: dict) -> str:
        """Extract user ID from token claims."""
        return claims.get("sub", "")

    def get_email(self, claims: dict) -> str | None:
        """Extract email from token claims."""
        return claims.get("email")

    def get_username(self, claims: dict) -> str | None:
        """Extract username from token claims."""
        return claims.get("cognito:username") or claims.get("username")
