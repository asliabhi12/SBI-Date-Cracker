#!/usr/bin/env python3
"""
Try to open a password-protected PDF using passwords of the form:

    89850DDMMYY

where DDMMYY is a calendar date in the range 1 Jan 1980 .. 1 Jan 1990
(inclusive). Only valid calendar dates are tried (e.g. 30 Feb is skipped).

Intended for recovering access to YOUR OWN file.

Usage:
    python3 pdf_date_crack.py [path/to/file.pdf]
"""

import sys
from datetime import date, timedelta

import pikepdf

PREFIX = "89990" # Change Last 5 digits of phone number

#choose the range of date

START = date(1980, 1, 1)
END = date(1990, 1, 1)  # inclusive


def candidate_passwords():
    """Yield (password, human_date) for every valid date in range."""
    d = START
    one_day = timedelta(days=1)
    while d <= END:
        ddmmyy = f"{d.day:02d}{d.month:02d}{d.year % 100:02d}"
        yield PREFIX + ddmmyy, d.isoformat()
        d += one_day


def try_open(pdf_path, password):
    """Return True if the password opens the PDF."""
    try:
        with pikepdf.open(pdf_path, password=password):
            return True
    except pikepdf.PasswordError:
        return False


def main():
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else "8743342736531052026.pdf"

    candidates = list(candidate_passwords())
    total = len(candidates)
    print(f"File:    {pdf_path}")
    print(f"Format:  {PREFIX}DDMMYY  ({START.isoformat()} .. {END.isoformat()})")
    print(f"Trying {total} candidate passwords...\n")

    for i, (pwd, human) in enumerate(candidates, 1):
        if try_open(pdf_path, pwd):
            print(f"\n[FOUND] Password: {pwd}   (date {human})")
            return 0
        if i % 250 == 0:
            print(f"  ...{i}/{total} tried (last: {pwd} / {human})")

    print(f"\n[NOT FOUND] None of the {total} candidates worked.")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except FileNotFoundError:
        print(f"Error: PDF file not found. Pass the correct path as an argument.")
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(130)
