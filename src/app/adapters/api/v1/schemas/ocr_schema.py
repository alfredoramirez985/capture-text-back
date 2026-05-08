"""Pydantic schemas for OCR endpoints."""
from __future__ import annotations

from pydantic import BaseModel, Field


class OCRResponse(BaseModel):
    """Response containing the extracted text from an image."""

    text: str = Field(..., description="The extracted plain text from the image")
    characters: int = Field(..., description="Number of characters extracted")

    model_config = {"json_schema_extra": {"examples": [{"text": "Hello World", "characters": 11}]}}
