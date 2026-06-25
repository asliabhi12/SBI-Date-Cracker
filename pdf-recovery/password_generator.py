"""Lazy candidate-password generation.

Phase 1 supports a single pattern::

    PREFIX + DDMMYY

where ``DDMMYY`` is a valid calendar date within an inclusive year range.
Candidates are produced lazily so the full keyspace is never held in memory.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Iterator, Tuple

#: A yielded candidate: ``(password, date)``.
Candidate = Tuple[str, date]


def _date_range(start_year: int, end_year: int) -> Iterator[date]:
    """Yield every calendar date from Jan 1 of ``start_year`` to Dec 31 of
    ``end_year`` (both inclusive).

    Iterating day-by-day naturally skips impossible dates (e.g. 30 Feb).

    Args:
        start_year: First year, inclusive.
        end_year: Last year, inclusive.

    Yields:
        Each valid :class:`datetime.date` in the range, in ascending order.
    """
    current = date(start_year, 1, 1)
    last = date(end_year, 12, 31)
    one_day = timedelta(days=1)
    while current <= last:
        yield current
        current += one_day


def count_candidates(start_year: int, end_year: int) -> int:
    """Return how many candidates the generator will yield for a year range.

    Computed arithmetically (no iteration), so it is safe for progress display.

    Args:
        start_year: First year, inclusive.
        end_year: Last year, inclusive.

    Returns:
        The total number of valid calendar dates in the range.
    """
    delta = date(end_year, 12, 31) - date(start_year, 1, 1)
    return delta.days + 1


def generate_passwords(
    prefix: str, start_year: int, end_year: int
) -> Iterator[Candidate]:
    """Yield ``(password, date)`` candidates for the ``PREFIX + DDMMYY`` pattern.

    Args:
        prefix: Static string prepended to each date token.
        start_year: First year, inclusive.
        end_year: Last year, inclusive.

    Yields:
        Tuples of ``(password, date)`` for every valid calendar date, ascending.
    """
    for current in _date_range(start_year, end_year):
        ddmmyy = f"{current.day:02d}{current.month:02d}{current.year % 100:02d}"
        yield prefix + ddmmyy, current
