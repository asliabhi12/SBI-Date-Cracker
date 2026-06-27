"""Recovery service: orchestrates the Phase 1 engine for the API.

This layer contains no password logic of its own. It validates already-parsed
inputs against the engine's bounds, drives the existing
:class:`PDFRecoveryEngine`, and translates its result into API-friendly data.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Callable, Iterator, Optional, Tuple

# Importing app.config first puts the Phase 1 engine directory on sys.path.
from app.config import get_logger
from app.models.request import RecoveryRequest

# Phase 1 modules (resolved via the path bootstrap in app.config).
from cli import MAX_YEAR, MIN_YEAR
from password_generator import count_candidates, generate_passwords
from recovery import PDFRecoveryEngine, RecoveryResult

logger = get_logger()

#: A callback invoked with the number of candidates consumed so far.
ProgressCallback = Callable[[int], None]

#: Emit a progress callback at most once per this many candidates, to keep
#: store updates cheap while staying responsive to a 1s frontend poll.
_PROGRESS_EVERY = 50


def _counting(
    candidates: Iterator[Tuple[str, date]],
    on_progress: ProgressCallback,
) -> Iterator[Tuple[str, date]]:
    """Yield from ``candidates``, reporting how many have been consumed.

    The Phase 1 engine pulls candidates one at a time, so wrapping the iterator
    lets us observe live progress without modifying the engine. ``on_progress``
    fires every :data:`_PROGRESS_EVERY` items and once more for the final item.

    Args:
        candidates: The underlying ``(password, date)`` generator.
        on_progress: Called with the running count of consumed candidates.

    Yields:
        Each candidate, unchanged.
    """
    count = 0
    for item in candidates:
        count += 1
        if count % _PROGRESS_EVERY == 0:
            on_progress(count)
        yield item
    # Report the final tally so the last partial batch is not lost.
    if count % _PROGRESS_EVERY != 0:
        on_progress(count)


def _validate_years(start_year: int, end_year: int) -> None:
    """Raise ``ValueError`` if either year is outside the supported bounds.

    Args:
        start_year: First year of the range.
        end_year: Last year of the range.

    Raises:
        ValueError: If a year falls outside ``MIN_YEAR..MAX_YEAR``.
    """
    for label, year in (("start_year", start_year), ("end_year", end_year)):
        if not MIN_YEAR <= year <= MAX_YEAR:
            raise ValueError(
                f"{label} must be between {MIN_YEAR} and {MAX_YEAR}, got {year}."
            )


def validate_and_count(request: RecoveryRequest) -> int:
    """Validate year bounds and return the candidate count for a request.

    Called synchronously by the API before a background job is created, so
    bad input is rejected with an HTTP error rather than failing inside the
    worker thread.

    Args:
        request: Validated recovery parameters.

    Returns:
        The total number of candidates the run will try.

    Raises:
        ValueError: If a year falls outside the supported bounds.
    """
    _validate_years(request.start_year, request.end_year)
    return count_candidates(request.start_year, request.end_year)


def recover_password(
    pdf_path: Path,
    request: RecoveryRequest,
    on_progress: Optional[ProgressCallback] = None,
) -> Optional[RecoveryResult]:
    """Run the Phase 1 engine for the given file and parameters.

    Args:
        pdf_path: Path to the saved, password-protected PDF.
        request: Validated recovery parameters (prefix and year range).
        on_progress: Optional callback receiving the running attempt count as
            the engine consumes candidates. Used for live progress tracking.

    Returns:
        A :class:`RecoveryResult` on success, or ``None`` if no candidate
        password matched.

    Raises:
        ValueError: If the year values are outside the supported bounds.
    """
    _validate_years(request.start_year, request.end_year)

    total = count_candidates(request.start_year, request.end_year)
    candidates = generate_passwords(
        request.prefix, request.start_year, request.end_year
    )
    if on_progress is not None:
        candidates = _counting(candidates, on_progress)

    logger.info(
        "Recovery started: pattern %sDDMMYY, years %d..%d (%d candidates)",
        request.prefix,
        request.start_year,
        request.end_year,
        total,
    )

    engine = PDFRecoveryEngine(pdf_path, candidates, total=total)
    result = engine.recover()

    if result is not None:
        logger.info(
            "Recovery completed: FOUND in %d attempts (%.2fs)",
            result.attempts,
            result.elapsed_seconds,
        )
    else:
        logger.info("Recovery completed: no match found.")
    return result
