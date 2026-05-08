"""Auth use cases: register and login."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.core.entities.user import User
from app.core.ports.user_repository import UserRepositoryPort
from app.infrastructure.security.password import PasswordHasher
from app.infrastructure.security.token import TokenService


class AuthUseCases:
    def __init__(
        self,
        user_repo: UserRepositoryPort,
        password_hasher: PasswordHasher,
        token_service: TokenService,
    ) -> None:
        self._user_repo = user_repo
        self._password_hasher = password_hasher
        self._token_service = token_service

    # ── Register ──────────────────────────────────────────────────────────────

    async def register(
        self,
        full_name: str,
        email: str,
        password: str,
    ) -> User:
        """Register a new user.

        Raises:
            ValueError: if the email is already taken.
        """
        if await self._user_repo.exists_by_email(email):
            raise ValueError(f"Email '{email}' is already registered.")

        hashed = self._password_hasher.hash(password)
        user = User(full_name=full_name, email=email, hashed_password=hashed)
        return await self._user_repo.create(user)

    # ── Login ─────────────────────────────────────────────────────────────────

    async def login(self, email: str, password: str) -> dict:
        """Authenticate a user and return access/refresh tokens.

        Raises:
            ValueError: if credentials are invalid.
        """
        user = await self._user_repo.get_by_email(email)
        if user is None or not self._password_hasher.verify(password, user.hashed_password):
            raise ValueError("Invalid email or password.")

        if not user.is_active:
            raise ValueError("User account is inactive.")

        access_token = self._token_service.create_access_token(
            subject=str(user.id), extra={"email": user.email}
        )
        refresh_token = self._token_service.create_refresh_token(subject=str(user.id))

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }
