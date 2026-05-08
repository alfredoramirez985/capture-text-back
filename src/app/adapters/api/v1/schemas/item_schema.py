"""Pydantic schemas for the Item API adapter."""
from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ItemBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, examples=["My first item"])
    description: str | None = Field(
        default=None, max_length=1000, examples=["A detailed description"]
    )


class ItemCreate(ItemBase):
    """Request body for creating an item."""


class ItemUpdate(BaseModel):
    """Request body for updating an item (all fields optional)."""

    title: str | None = Field(
        default=None, min_length=1, max_length=255, examples=["Updated title"]
    )
    description: str | None = Field(
        default=None, max_length=1000, examples=["Updated description"]
    )


class ItemResponse(ItemBase):
    """Full item representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime


class PaginatedItemsResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[ItemResponse]
