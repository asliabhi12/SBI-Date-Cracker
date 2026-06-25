"""Recovery API routes."""

from __future__ import annotations

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError

import pikepdf

from app.config import get_logger
from app.models.request import RecoveryRequest
from app.models.response import (
    HealthResponse,
    RecoveryFailure,
    RecoverySuccess,
)
from app.services.recovery_service import recover_password
from app.utils.file_handling import saved_upload

logger = get_logger()

router = APIRouter()

#: Accepted content types for the uploaded document.
_PDF_CONTENT_TYPES = {"application/pdf", "application/x-pdf"}


@router.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    """Return a simple liveness indicator."""
    return HealthResponse(status="ok")


def _build_request(prefix: str, start_year: int, end_year: int) -> RecoveryRequest:
    """Validate scalar form fields into a :class:`RecoveryRequest`.

    Args:
        prefix: Static password prefix.
        start_year: First year of the search range.
        end_year: Last year of the search range.

    Returns:
        A validated request model.

    Raises:
        HTTPException: ``422`` if the fields fail validation.
    """
    try:
        return RecoveryRequest(
            prefix=prefix, start_year=start_year, end_year=end_year
        )
    except ValidationError as exc:
        messages = [error["msg"] for error in exc.errors()]
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="; ".join(messages),
        ) from exc


def _ensure_pdf(upload: UploadFile) -> None:
    """Reject uploads that are not PDFs.

    Args:
        upload: The incoming file.

    Raises:
        HTTPException: ``400`` if the file is missing or not a PDF.
    """
    filename = (upload.filename or "").lower()
    is_pdf = upload.content_type in _PDF_CONTENT_TYPES or filename.endswith(".pdf")
    if not is_pdf:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must be a PDF.",
        )


@router.post(
    "/recover",
    response_model=RecoverySuccess | RecoveryFailure,
    tags=["recovery"],
)
def recover(
    file: UploadFile = File(..., description="The password-protected PDF."),
    prefix: str = Form(..., description="Static prefix prepended to DDMMYY."),
    start_year: int = Form(..., description="First year of the search range."),
    end_year: int = Form(..., description="Last year of the search range."),
) -> RecoverySuccess | RecoveryFailure:
    """Attempt to recover a PDF password using the ``PREFIX + DDMMYY`` pattern.

    The uploaded file is saved to disk, processed by the Phase 1 engine, and
    deleted before the response is returned.
    """
    _ensure_pdf(file)
    request = _build_request(prefix, start_year, end_year)

    try:
        with saved_upload(file) as pdf_path:
            result = recover_password(pdf_path, request)
    except ValueError as exc:
        # Year bounds or other input-level problems.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    except pikepdf.PdfError as exc:
        logger.warning("Rejected unreadable PDF: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="The uploaded file is not a valid or readable PDF.",
        ) from exc
    except Exception as exc:  # noqa: BLE001 - surface as a clean 500.
        logger.exception("Unexpected error during recovery.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during recovery.",
        ) from exc

    if result is None:
        return RecoveryFailure(success=False, message="Password not found.")

    return RecoverySuccess(
        success=True,
        password=result.password,
        date=result.date,
        attempts=result.attempts,
        elapsed_seconds=round(result.elapsed_seconds, 2),
    )
