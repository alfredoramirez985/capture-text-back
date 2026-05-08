"""Port (interface) for OCR services."""
from __future__ import annotations

from abc import ABC, abstractmethod


class OCRService(ABC):
    """Abstract OCR service — converts image bytes to plain text."""

    @abstractmethod
    def extract_text(self, image_bytes: bytes) -> str:
        """Extract text from raw image bytes.

        Parameters
        ----------
        image_bytes:
            The raw bytes of the image file.

        Returns
        -------
        str
            The extracted plain text.

        Raises
        ------
        OCRProcessingError
            If the image cannot be processed.
        """


class OCRProcessingError(Exception):
    """Raised when OCR processing fails."""
