"""FastAPI dependency injection wiring."""
from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.repositories.item_repository_impl import ItemRepositoryImpl
from app.adapters.repositories.user_repository_impl import UserRepositoryImpl
from app.infrastructure.database.session import get_db_session
from app.infrastructure.security.password import password_hasher
from app.infrastructure.security.token import token_service
from app.use_cases.auth_use_cases import AuthUseCases
from app.use_cases.item_use_cases import ItemUseCases

DbSession = Annotated[AsyncSession, Depends(get_db_session)]


# ── Items ─────────────────────────────────────────────────────────────

async def get_item_use_cases(session: DbSession) -> AsyncGenerator[ItemUseCases, None]:
    repository = ItemRepositoryImpl(session)
    yield ItemUseCases(repository)


ItemUseCasesDep = Annotated[ItemUseCases, Depends(get_item_use_cases)]


# ── Auth ─────────────────────────────────────────────────────────────

async def get_auth_use_cases(session: DbSession) -> AsyncGenerator[AuthUseCases, None]:
    user_repo = UserRepositoryImpl(session)
    yield AuthUseCases(
        user_repo=user_repo,
        password_hasher=password_hasher,
        token_service=token_service,
    )


AuthUseCasesDep = Annotated[AuthUseCases, Depends(get_auth_use_cases)]


# ── JWT Auth (current user) ──────────────────────────────────────────

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> str:
    """Validate the JWT access token and return the user subject (email).

    Raises HTTP 401 if the token is missing, expired, or invalid.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = token_service.decode_token(token)
        subject: str | None = payload.get("sub")
        token_type: str | None = payload.get("type")

        if subject is None:
            raise credentials_exception
        if token_type != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh tokens cannot be used for authentication.",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except JWTError:
        raise credentials_exception

    return subject


CurrentUserDep = Annotated[str, Depends(get_current_user)]


# ── OCR ──────────────────────────────────────────────────────────────

from app.infrastructure.ocr.tesseract_service import tesseract_ocr_service
from app.use_cases.ocr_use_cases import OCRUseCases


def get_ocr_use_cases() -> OCRUseCases:
    return OCRUseCases(ocr_service=tesseract_ocr_service)


OCRUseCasesDep = Annotated[OCRUseCases, Depends(get_ocr_use_cases)]
