"""Tests for utility helpers."""

from __future__ import annotations

import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils import Timer, format_date, format_elapsed  # noqa: E402


def test_format_date_default() -> None:
    """Dates render in ISO-like YYYY-MM-DD form by default."""
    assert format_date(date(1985, 3, 7)) == "1985-03-07"


def test_format_elapsed_zero_padded() -> None:
    """Elapsed seconds render as zero-padded HH:MM:SS."""
    assert format_elapsed(0) == "00:00:00"
    assert format_elapsed(3661) == "01:01:01"
    assert format_elapsed(59) == "00:00:59"


def test_timer_measures_elapsed() -> None:
    """The timer reports a non-negative elapsed duration."""
    with Timer() as timer:
        time.sleep(0.01)
    assert timer.elapsed >= 0.01
