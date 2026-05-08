"""OCR use cases — application-level business rules for text extraction."""
from __future__ import annotations

from dataclasses import dataclass

from app.core.ports.ocr_service import OCRProcessingError, OCRService


@dataclass
class ExtractTextResult:
    """Result of an OCR text extraction."""

    text: str
    characters: int


class OCRUseCases:
    """Orchestrates OCR operations."""

    def __init__(self, ocr_service: OCRService) -> None:
        self._ocr = ocr_service

    def extract_text_from_image(self, image_bytes: bytes) -> ExtractTextResult:
        """Extract text from raw image bytes.

        Raises
        ------
        OCRProcessingError
            If the image cannot be processed.
        ValueError
            If image_bytes is empty.
        """
        if not image_bytes:
            raise ValueError("Empty image data received.")

        text = self._ocr.extract_text(image_bytes)

        return ExtractTextResult(
            text=text.strip(),
            characters=len(text.strip()),
        )
