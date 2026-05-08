"""Auth router — register and login endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.adapters.api.v1.dependencies import AuthUseCasesDep
from app.adapters.api.v1.schemas.auth_schema import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description=(
        "Create a new user account.\n\n"
        "- **full_name**: display name (2–255 characters)\n"
        "- **email**: must be unique across the system\n"
        "- **password**: plain-text password (min 8 chars), stored as a bcrypt hash\n\n"
        "Returns the newly created user profile. The password is **never** returned."
    ),
    responses={
        status.HTTP_201_CREATED: {"description": "User successfully registered."},
        status.HTTP_409_CONFLICT: {"description": "Email address is already in use."},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"description": "Validation error."},
    },
)
async def register(
    payload: RegisterRequest,
    auth: AuthUseCasesDep,
) -> UserResponse:
    try:
        user = await auth.register(
            full_name=payload.full_name,
            email=payload.email,
            password=payload.password,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return UserResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        is_active=user.is_active,
        created_at=user.created_at,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Login and obtain JWT tokens",
    description=(
        "Authenticate with **email** and **password**.\n\n"
        "On success returns:\n"
        "- `access_token` — short-lived token (default 30 min), used as `Authorization: Bearer <token>`\n"
        "- `refresh_token` — long-lived token (default 7 days) for obtaining new access tokens\n"
        "- `token_type` — always `bearer`"
    ),
    responses={
        status.HTTP_200_OK: {"description": "Authentication successful, tokens returned."},
        status.HTTP_401_UNAUTHORIZED: {"description": "Invalid credentials."},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"description": "Validation error."},
    },
)
async def login(
    payload: LoginRequest,
    auth: AuthUseCasesDep,
) -> TokenResponse:
    try:
        tokens = await auth.login(email=payload.email, password=payload.password)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    return TokenResponse(**tokens)
