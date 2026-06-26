"""Tests for password and date generation."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from password_generator import (  # noqa: E402
    count_candidates,
    generate_passwords,
)


def test_generates_expected_password_format() -> None:
    """Each candidate is PREFIX + DDMMYY with a matching date."""
    first = next(generate_passwords("89990", 1980, 1980))
    password, when = first
    assert password == "89990010180"
    assert when == date(1980, 1, 1)


def test_password_uses_two_digit_year() -> None:
    """Year is encoded as the last two digits, zero-padded."""
    candidates = dict(generate_passwords("X", 2005, 2005))
    assert "X010105" in candidates


def test_count_matches_generated_length() -> None:
    """count_candidates agrees with the number actually yielded."""
    start, end = 1990, 1992
    expected = count_candidates(start, end)
    actual = sum(1 for _ in generate_passwords("p", start, end))
    assert actual == expected


def test_count_accounts_for_leap_years() -> None:
    """A leap year contributes 366 days, a common year 365."""
    assert count_candidates(2000, 2000) == 366  # leap year
    assert count_candidates(2001, 2001) == 365  # common year


def test_skips_invalid_calendar_dates() -> None:
    """Impossible dates such as 30 February never appear."""
    passwords = [pwd for pwd, _ in generate_passwords("", 2001, 2001)]
    assert "3002" + "01" not in [p[:6] for p in passwords]
    # Feb 2001 has 28 days; ensure 29/30/31 Feb are absent.
    feb_dates = {pwd[:4] for pwd in passwords if pwd[2:4] == "02"}
    assert "2902" not in feb_dates
    assert "3002" not in feb_dates


def test_dates_are_ascending_and_valid() -> None:
    """Yielded dates are strictly increasing real calendar dates."""
    dates = [d for _, d in generate_passwords("p", 1980, 1981)]
    assert dates == sorted(dates)
    assert len(set(dates)) == len(dates)
    assert dates[0] == date(1980, 1, 1)
    assert dates[-1] == date(1981, 12, 31)


def test_generator_is_lazy() -> None:
    """The generator yields without materializing the whole range."""
    gen = generate_passwords("p", 1900, 2099)
    # Pulling a single item must not require building the full keyspace.
    first = next(gen)
    assert first[0].startswith("p")
