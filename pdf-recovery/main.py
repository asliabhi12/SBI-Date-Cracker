#!/usr/bin/env python3
"""Entry point for the Secure Document Recovery CLI.

Wires together argument parsing, candidate generation, and the recovery engine,
and translates exceptions into clean exit codes.
"""

from __future__ import annotations

import sys

import pikepdf

from cli import parse_args
from config import configure_logging
from password_generator import count_candidates, generate_passwords
from recovery import PDFRecoveryEngine

# Exit codes.
EXIT_FOUND = 0
EXIT_NOT_FOUND = 1
EXIT_FILE_ERROR = 2
EXIT_BAD_ARGS = 3
EXIT_INTERRUPTED = 130


def run() -> int:
    """Execute one recovery run and return a process exit code."""
    logger = configure_logging()
    args = parse_args()

    total = count_candidates(args.start_year, args.end_year)
    candidates = generate_passwords(args.prefix, args.start_year, args.end_year)

    logger.info("File:    %s", args.pdf)
    logger.info(
        "Pattern: %sDDMMYY  (years %d..%d inclusive)",
        args.prefix,
        args.start_year,
        args.end_year,
    )
    logger.info("Trying %d candidate passwords...", total)

    engine = PDFRecoveryEngine(args.pdf, candidates, total=total)
    password = engine.recover()
    return EXIT_FOUND if password is not None else EXIT_NOT_FOUND


def main() -> int:
    """Run the CLI with top-level exception handling.

    Returns:
        A process exit code suitable for :func:`sys.exit`.
    """
    try:
        return run()
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_FILE_ERROR
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_BAD_ARGS
    except pikepdf.PdfError as exc:
        print(f"Error: invalid or unreadable PDF: {exc}", file=sys.stderr)
        return EXIT_FILE_ERROR
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return EXIT_INTERRUPTED


if __name__ == "__main__":
    sys.exit(main())
