"""JWT token service.

Produces and validates HS256 access / refresh tokens.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from app.infrastructure.config.settings import settings


class TokenService:
    """Creates and decodes JWT tokens."""

    def create_access_token(
        self,
        subject: str,
        extra: dict | None = None,
    ) -> str:
        """Return a signed access token that expires after ACCESS_TOKEN_EXPIRE_MINUTES."""
        expires = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        payload: dict = {
            "sub": subject,
            "exp": expires,
            "type": "access",
        }
        if extra:
            payload.update(extra)
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

    def create_refresh_token(self, subject: str) -> str:
        """Return a signed refresh token that expires after REFRESH_TOKEN_EXPIRE_DAYS."""
        expires = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        payload: dict = {
            "sub": subject,
            "exp": expires,
            "type": "refresh",
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

    def decode_token(self, token: str) -> dict:
        """Decode and return the token payload.

        Raises:
            JWTError: if the token is invalid or expired.
        """
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


# Singleton
token_service = TokenService()
