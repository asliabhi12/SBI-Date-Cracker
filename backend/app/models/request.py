"""Request models and form parsing for the recovery endpoint."""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class RecoveryRequest(BaseModel):
    """Validated parameters for a password-recovery request.

    The uploaded file itself is handled separately by the endpoint; this model
    captures the scalar form fields and enforces their invariants.
    """

    prefix: str = Field(
        ...,
        min_length=1,
        description="Static string prepended to each DDMMYY date token.",
    )
    start_year: int = Field(..., description="First year of the search range.")
    end_year: int = Field(..., description="Last year of the search range.")

    @model_validator(mode="after")
    def _check_year_range(self) -> "RecoveryRequest":
        """Ensure ``start_year`` does not exceed ``end_year``."""
        if self.start_year > self.end_year:
            raise ValueError(
                f"start_year ({self.start_year}) must not exceed "
                f"end_year ({self.end_year})."
            )
        return self
