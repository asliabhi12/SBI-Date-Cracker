"""Response models for the recovery endpoint."""

from __future__ import annotations

from datetime import date as date_type
from typing import Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health-check payload."""

    status: str = Field("ok", description="Service health indicator.")


class JobCreated(BaseModel):
    """Returned by ``POST /recover`` once a background job is queued or checked."""

    jobId: Optional[str] = Field(
        None, description="Identifier used to poll job status."
    )
    isEncrypted: bool = Field(
        True,
        description="Whether the document is password-protected and a recovery job was started.",
    )
    message: Optional[str] = Field(
        None, description="Informational message if document is not password-protected."
    )



class JobStatusResponse(BaseModel):
    """State of a recovery job, returned by ``GET /jobs/{jobId}``.

    Fields are status-dependent: progress/attempts/total appear while running,
    the password/date/elapsed appear on completion, and message appears on
    failure. ``None`` fields are omitted from the serialized response so each
    status returns a clean, minimal payload.
    """

    status: str = Field(..., description="queued | running | completed | failed.")
    progress: Optional[int] = Field(
        None, description="Completion percentage (0–100)."
    )
    attempts: Optional[int] = Field(
        None, description="Candidates tried so far."
    )
    total: Optional[int] = Field(
        None, description="Total candidates in the search space."
    )
    password: Optional[str] = Field(
        None, description="Recovered password (completed jobs only)."
    )
    date: Optional[date_type] = Field(
        None, description="Date encoded in the password (completed jobs only)."
    )
    elapsed: Optional[float] = Field(
        None, description="Wall-clock recovery time in seconds."
    )
    message: Optional[str] = Field(
        None, description="Reason for a failed run."
    )



class ErrorResponse(BaseModel):
    """Generic error payload for non-200 responses."""

    success: bool = Field(False, description="Always ``False`` for errors.")
    detail: str = Field(..., description="Human-readable error description.")
