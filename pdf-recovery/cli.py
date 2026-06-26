"""Command-line interface: argument parsing and validation."""

from __future__ import annotations

import argparse
from pathlib import Path

from config import DEFAULT_END_YEAR, DEFAULT_START_YEAR

#: Earliest year the ``DDMMYY`` pattern can represent unambiguously enough
#: to be useful. Years are validated against this lower bound.
MIN_YEAR: int = 1900

#: Latest plausible year for a date-of-birth style password.
MAX_YEAR: int = 2099


def build_parser() -> argparse.ArgumentParser:
    """Construct the argument parser for the recovery CLI.

    Returns:
        A configured :class:`argparse.ArgumentParser`.
    """
    parser = argparse.ArgumentParser(
        prog="pdf-recovery",
        description=(
            "Recover the password of a PDF you own or are authorized to access "
            "by trying candidates of the form PREFIX + DDMMYY across a year range."
        ),
    )
    parser.add_argument("pdf", type=Path, help="Path to the password-protected PDF.")
    parser.add_argument(
        "--prefix",
        required=True,
        help="Static string prepended to each DDMMYY date token.",
    )
    parser.add_argument(
        "--start-year",
        type=int,
        default=DEFAULT_START_YEAR,
        help=f"First year of the search range (default: {DEFAULT_START_YEAR}).",
    )
    parser.add_argument(
        "--end-year",
        type=int,
        default=DEFAULT_END_YEAR,
        help=f"Last year of the search range (default: {DEFAULT_END_YEAR}).",
    )
    return parser


def _validate_year(year: int, label: str) -> None:
    """Raise ``ValueError`` if ``year`` falls outside the supported bounds.

    Args:
        year: The year value to check.
        label: Human-readable name of the argument, for the error message.
    """
    if not MIN_YEAR <= year <= MAX_YEAR:
        raise ValueError(
            f"{label} must be between {MIN_YEAR} and {MAX_YEAR}, got {year}."
        )


def validate_args(args: argparse.Namespace) -> None:
    """Validate parsed arguments, raising on invalid input.

    Args:
        args: The parsed argument namespace.

    Raises:
        FileNotFoundError: If the PDF path does not exist.
        ValueError: If the prefix is empty or the year range is invalid.
    """
    if not args.pdf.exists():
        raise FileNotFoundError(f"PDF file not found: {args.pdf}")
    if not args.pdf.is_file():
        raise ValueError(f"Not a file: {args.pdf}")
    if not args.prefix:
        raise ValueError("--prefix must not be empty.")
    _validate_year(args.start_year, "--start-year")
    _validate_year(args.end_year, "--end-year")
    if args.start_year > args.end_year:
        raise ValueError(
            f"--start-year ({args.start_year}) must not exceed "
            f"--end-year ({args.end_year})."
        )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse and validate command-line arguments.

    Args:
        argv: Optional argument list (defaults to ``sys.argv[1:]``).

    Returns:
        The validated argument namespace.
    """
    args = build_parser().parse_args(argv)
    validate_args(args)
    return args
