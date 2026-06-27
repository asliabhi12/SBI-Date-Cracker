"""Recovery API routes."""

from __future__ import annotations

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError

import pikepdf

from app.config import get_logger
from app.models.request import RecoveryRequest
from app.models.response import (
    HealthResponse,
    JobCreated,
    JobStatusResponse,
)
from app.services.jobs import Job, JobStatus, job_store
from app.services.recovery_service import validate_and_count
from app.services.worker import start_job
from app.utils.file_handling import persist_upload, remove_file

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
    response_model=JobCreated,
    response_model_exclude_none=True,
    tags=["recovery"],
)
def recover(
    file: UploadFile = File(..., description="The password-protected PDF."),
    prefix: str = Form(..., description="Static prefix prepended to DDMMYY."),
    start_year: int = Form(..., description="First year of the search range."),
    end_year: int = Form(..., description="Last year of the search range."),
) -> JobCreated:
    """Queue an asynchronous password-recovery job and return its job ID.

    Input is validated synchronously, so bad requests fail fast with an HTTP
    error. On success the upload is saved and a background worker begins trying
    candidates of the form ``PREFIX + DDMMYY`` across the year range. Poll
    ``GET /jobs/{jobId}`` for progress and the final result.
    """
    _ensure_pdf(file)
    request = _build_request(prefix, start_year, end_year)

    try:
        total = validate_and_count(request)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc

    # Save the upload only after validation passes.
    pdf_path = persist_upload(file)

    try:
        with pikepdf.open(pdf_path):
            is_encrypted = False
    except pikepdf.PasswordError:
        is_encrypted = True
    except pikepdf.PdfError as exc:
        remove_file(pdf_path)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is not a valid or readable PDF.",
        ) from exc
    except Exception:
        remove_file(pdf_path)
        raise

    if not is_encrypted:
        remove_file(pdf_path)
        return JobCreated(
            isEncrypted=False,
            message="This PDF is not password protected. No recovery is required.",
        )

    job = job_store.create(total=total)
    try:
        start_job(job.id, pdf_path, request, job_store)
    except Exception:  # noqa: BLE001 - thread failed to launch; don't leak the file.
        remove_file(pdf_path)
        job_store.mark_failed(job.id, "Failed to start recovery job.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start recovery job.",
        )

    return JobCreated(jobId=job.id, isEncrypted=True)


def _to_status_response(job: Job) -> JobStatusResponse:
    """Map a :class:`Job` to its status-appropriate response payload.

    Unset fields are omitted by the endpoint's ``response_model_exclude_none``,
    so each status yields a minimal payload matching the API contract.
    """
    if job.status is JobStatus.COMPLETED:
        return JobStatusResponse(
            status=job.status.value,
            password=job.password,
            date=job.date,
            elapsed=job.elapsed_seconds,
            attempts=job.attempts,
        )
    if job.status is JobStatus.FAILED:
        return JobStatusResponse(status=job.status.value, message=job.message)
    # queued / running: report live progress.
    return JobStatusResponse(
        status=job.status.value,
        progress=job.progress,
        attempts=job.attempts,
        total=job.total,
    )


@router.get(
    "/jobs/{job_id}",
    response_model=JobStatusResponse,
    response_model_exclude_none=True,
    tags=["recovery"],
)
def job_status(job_id: str) -> JobStatusResponse:
    """Return the current state of a recovery job.

    Raises:
        HTTPException: ``404`` if no job with ``job_id`` exists.
    """
    job = job_store.get(job_id)
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job not found."
        )
    return _to_status_response(job)

