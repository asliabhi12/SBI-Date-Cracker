"""Response models for the recovery endpoint."""

from __future__ import annotations

from datetime import date as date_type

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health-check payload."""

    status: str = Field("ok", description="Service health indicator.")


class RecoverySuccess(BaseModel):
    """Returned when a matching password is found."""

    success: bool = Field(True, description="Always ``True`` for this model.")
    password: str = Field(..., description="The recovered password.")
    date: date_type = Field(..., description="Date encoded in the password.")
    attempts: int = Field(..., description="Candidates tried before the match.")
    elapsed_seconds: float = Field(
        ..., description="Wall-clock recovery time in seconds."
    )


class RecoveryFailure(BaseModel):
    """Returned when no candidate password matches."""

    success: bool = Field(False, description="Always ``False`` for this model.")
    message: str = Field("Password not found.", description="Human-readable reason.")


class ErrorResponse(BaseModel):
    """Generic error payload for non-200 responses."""

    success: bool = Field(False, description="Always ``False`` for errors.")
    detail: str = Field(..., description="Human-readable error description.")
