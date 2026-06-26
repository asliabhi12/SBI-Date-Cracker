"""Tests for command-line argument validation."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cli import parse_args, validate_args  # noqa: E402


def _make_pdf(tmp_path: Path) -> Path:
    """Create a dummy file to satisfy the existence check."""
    pdf = tmp_path / "sample.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    return pdf


def test_valid_arguments_parse(tmp_path: Path) -> None:
    """A well-formed invocation parses successfully."""
    pdf = _make_pdf(tmp_path)
    args = parse_args([str(pdf), "--prefix", "89990",
                       "--start-year", "1980", "--end-year", "1990"])
    assert args.prefix == "89990"
    assert args.start_year == 1980
    assert args.end_year == 1990


def test_defaults_applied(tmp_path: Path) -> None:
    """Year range falls back to configured defaults when omitted."""
    pdf = _make_pdf(tmp_path)
    args = parse_args([str(pdf), "--prefix", "89990"])
    assert args.start_year == 1980
    assert args.end_year == 1990


def test_missing_file_raises(tmp_path: Path) -> None:
    """A non-existent PDF path raises FileNotFoundError."""
    missing = tmp_path / "nope.pdf"
    with pytest.raises(FileNotFoundError):
        parse_args([str(missing), "--prefix", "89990"])


def test_start_after_end_raises(tmp_path: Path) -> None:
    """start-year greater than end-year is rejected."""
    pdf = _make_pdf(tmp_path)
    with pytest.raises(ValueError):
        parse_args([str(pdf), "--prefix", "x",
                    "--start-year", "1995", "--end-year", "1990"])


def test_out_of_bounds_year_raises(tmp_path: Path) -> None:
    """Years outside the supported window are rejected."""
    pdf = _make_pdf(tmp_path)
    with pytest.raises(ValueError):
        parse_args([str(pdf), "--prefix", "x", "--start-year", "1800"])


def test_empty_prefix_raises(tmp_path: Path) -> None:
    """An empty prefix is rejected by validation."""
    pdf = _make_pdf(tmp_path)
    import argparse

    args = argparse.Namespace(
        pdf=pdf, prefix="", start_year=1980, end_year=1990
    )
    with pytest.raises(ValueError):
        validate_args(args)
