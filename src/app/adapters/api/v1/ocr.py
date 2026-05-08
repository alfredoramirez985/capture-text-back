"""OCR router — FastAPI adapter for OCR use cases."""
from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.adapters.api.v1.dependencies import CurrentUserDep, OCRUseCasesDep
from app.adapters.api.v1.schemas.ocr_schema import OCRResponse
from app.core.ports.ocr_service import OCRProcessingError

router = APIRouter(prefix="/ocr", tags=["OCR"])

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/bmp", "image/tiff", "image/webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post(
    "/extract-text",
    response_model=OCRResponse,
    summary="Extract text from an image",
    description=(
        "Upload an image file (JPEG, PNG, BMP, TIFF, or WebP) and receive "
        "the extracted plain text using Tesseract OCR.\n\n"
        "**Requires authentication** — send `Authorization: Bearer <access_token>`."
    ),
)
async def extract_text(
    current_user: CurrentUserDep,
    use_cases: OCRUseCasesDep,
    file: UploadFile = File(..., description="Image file to extract text from"),
) -> OCRResponse:
    # ── Validate content type ────────────────────────────────────────────
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=(
                f"Unsupported file type: {file.content_type}. "
                f"Allowed types: {', '.join(sorted(ALLOWED_CONTENT_TYPES))}"
            ),
        )

    # ── Read and validate size ───────────────────────────────────────────
    image_bytes = await file.read()

    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024 * 1024)} MB.",
        )

    # ── Process OCR ──────────────────────────────────────────────────────
    try:
        result = use_cases.extract_text_from_image(image_bytes)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except OCRProcessingError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return OCRResponse(text=result.text, characters=result.characters)
