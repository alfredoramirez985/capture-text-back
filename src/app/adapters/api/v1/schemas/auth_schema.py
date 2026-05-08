"""Pydantic schemas for auth endpoints."""
from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


# ── Request schemas ────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    """Payload required to register a new user account."""

    full_name: str = Field(
        ...,
        min_length=2,
        max_length=255,
        examples=["Paul Atreides"],
        description="Full display name of the user.",
    )
    email: EmailStr = Field(
        ...,
        examples=["paul@atreides.com"],
        description="Unique email address used for authentication.",
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        examples=["s3cr3tPass!"],
        description="Plain-text password (minimum 8 characters).",
    )


class LoginRequest(BaseModel):
    """Credentials required to obtain JWT tokens."""

    email: EmailStr = Field(
        ...,
        examples=["paul@atreides.com"],
        description="Registered email address.",
    )
    password: str = Field(
        ...,
        examples=["s3cr3tPass!"],
        description="Account password.",
    )


# ── Response schemas ───────────────────────────────────────────────────────────

class UserResponse(BaseModel):
    """Public representation of a user (no sensitive fields)."""

    id: uuid.UUID
    full_name: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """JWT token pair returned after a successful login."""

    access_token: str = Field(..., description="Short-lived JWT access token.")
    refresh_token: str = Field(..., description="Long-lived JWT refresh token.")
    token_type: str = Field(default="bearer", description="Always 'bearer'.")
