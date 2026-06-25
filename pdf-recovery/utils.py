"""Small, reusable utility helpers used across the application."""

from __future__ import annotations

import time
from datetime import date

from config import DATE_DISPLAY_FORMAT


def format_date(value: date, fmt: str = DATE_DISPLAY_FORMAT) -> str:
    """Return a human-readable representation of a date.

    Args:
        value: The date to format.
        fmt: A ``strftime`` format string.

    Returns:
        The formatted date string.
    """
    return value.strftime(fmt)


def format_elapsed(seconds: float) -> str:
    """Format an elapsed duration in seconds as ``HH:MM:SS``.

    Args:
        seconds: Number of elapsed seconds.

    Returns:
        A zero-padded ``HH:MM:SS`` string.
    """
    total = int(seconds)
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


class Timer:
    """Context manager that measures wall-clock elapsed time.

    Example:
        >>> with Timer() as t:
        ...     do_work()
        >>> print(t.elapsed)
    """

    def __init__(self) -> None:
        self._start: float = 0.0
        self._end: float | None = None

    def __enter__(self) -> "Timer":
        self._start = time.perf_counter()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._end = time.perf_counter()

    @property
    def elapsed(self) -> float:
        """Elapsed seconds (live if still running, frozen once stopped)."""
        end = self._end if self._end is not None else time.perf_counter()
        return end - self._start
