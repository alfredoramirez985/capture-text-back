"""Tesseract OCR adapter — implements the OCRService port using pytesseract."""
from __future__ import annotations

import io
import logging
import re

from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import pytesseract

from app.core.ports.ocr_service import OCRProcessingError, OCRService

logger = logging.getLogger(__name__)

# Minimum dimension (width or height) to consider for upscaling
_MIN_DIMENSION = 1500

# Characters that are almost always OCR noise when isolated
_NOISE_CHARS = set("|—–-~><={}[]()^*#@")


class TesseractOCRService(OCRService):
    """Concrete OCR implementation backed by Tesseract via pytesseract.

    Applies image preprocessing and text post-processing to maximize
    OCR accuracy for photos of printed text (book covers, pages, etc.).
    """

    def __init__(self, lang: str = "eng") -> None:
        self._lang = lang

    # ── Public API ───────────────────────────────────────────────────────

    def extract_text(self, image_bytes: bytes) -> str:
        try:
            image = Image.open(io.BytesIO(image_bytes))
            preprocessed = self._preprocess(image)

            # --oem 3  → LSTM neural-net engine (best accuracy)
            # --psm 3  → fully automatic page segmentation (handles columns, mixed layouts)
            custom_config = r"--oem 3 --psm 3"
            raw_text: str = pytesseract.image_to_string(
                preprocessed,
                lang=self._lang,
                config=custom_config,
            )

            text = self._postprocess(raw_text)

            logger.info(
                "OCR completed: extracted %d characters (lang=%s)",
                len(text),
                self._lang,
            )
            return text

        except pytesseract.TesseractNotFoundError as exc:
            logger.error("Tesseract binary not found: %s", exc)
            raise OCRProcessingError(
                "Tesseract OCR is not installed on the server. "
                "Please install it with: apt-get install tesseract-ocr"
            ) from exc
        except Exception as exc:
            logger.error("OCR processing failed: %s", exc)
            raise OCRProcessingError(f"Failed to process image: {exc}") from exc

    # ── Image preprocessing pipeline ────────────────────────────────────

    @staticmethod
    def _preprocess(image: Image.Image) -> Image.Image:
        """Apply transformations to improve OCR accuracy.

        Pipeline:
        1. Auto-orient using EXIF data
        2. Crop border region (removes decorative frames)
        3. Convert to grayscale
        4. Upscale small images
        5. Denoise with median filter
        6. Enhance sharpness
        7. Enhance contrast
        8. Binarize (threshold)
        """
        # 1. Fix orientation from EXIF metadata
        image = ImageOps.exif_transpose(image)

        # 2. Crop 3% from each edge — removes decorative borders/frames
        #    that Tesseract misreads as | or — characters
        w, h = image.size
        margin_x = int(w * 0.03)
        margin_y = int(h * 0.03)
        image = image.crop((margin_x, margin_y, w - margin_x, h - margin_y))

        # 3. Grayscale
        gray = image.convert("L")

        # 4. Upscale if the image is too small
        w, h = gray.size
        if min(w, h) < _MIN_DIMENSION:
            scale = _MIN_DIMENSION / min(w, h)
            gray = gray.resize(
                (int(w * scale), int(h * scale)),
                Image.LANCZOS,
            )

        # 5. Denoise — median filter removes salt-and-pepper noise
        #    without blurring edges as much as gaussian
        gray = gray.filter(ImageFilter.MedianFilter(size=3))

        # 6. Sharpen
        gray = gray.filter(ImageFilter.SHARPEN)

        # 7. Increase contrast
        enhancer = ImageEnhance.Contrast(gray)
        gray = enhancer.enhance(2.0)

        # 8. Binarize — adaptive-style via threshold
        gray = gray.point(lambda px: 255 if px > 140 else 0, mode="1")

        return gray

    # ── Text post-processing ────────────────────────────────────────────

    @staticmethod
    def _postprocess(raw_text: str) -> str:
        """Clean OCR output by removing noise artifacts.

        Steps:
        1. Remove lines that are purely noise characters
        2. Strip leading/trailing noise chars from each line
        3. Collapse excessive blank lines
        4. Remove very short lines that are just isolated noise
        """
        cleaned_lines: list[str] = []

        for line in raw_text.splitlines():
            # Strip whitespace
            line = line.strip()

            # Remove leading/trailing pipe chars and dashes (border artifacts)
            line = line.strip("|—–-~> ")

            # Skip empty lines (we'll handle blank line collapsing later)
            if not line:
                cleaned_lines.append("")
                continue

            # Skip lines that are ONLY noise characters and whitespace
            stripped = line.translate(str.maketrans("", "", " "))
            if all(ch in _NOISE_CHARS for ch in stripped):
                continue

            # Skip very short lines (1-2 chars) that are just noise
            if len(stripped) <= 2 and not stripped.isalnum():
                continue

            # Remove isolated single-letter artifacts at start/end
            # e.g. "a  Some real text here  i" → "Some real text here"
            line = re.sub(r"^\s*[a-z]\s{2,}", "", line)
            line = re.sub(r"\s{2,}[a-z]\s*$", "", line)

            # Clean up multiple spaces
            line = re.sub(r" {3,}", "  ", line)

            cleaned_lines.append(line.strip())

        # Collapse 3+ consecutive blank lines into one
        result = "\n".join(cleaned_lines)
        result = re.sub(r"\n{3,}", "\n\n", result)

        return result.strip()


# Singleton instance
tesseract_ocr_service = TesseractOCRService()
