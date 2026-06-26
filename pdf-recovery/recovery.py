"""The recovery engine that drives password attempts against a PDF."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable, Optional, Tuple

import pikepdf

from config import PROGRESS_INTERVAL, get_logger
from utils import Timer, format_date, format_elapsed

logger = get_logger()


@dataclass(frozen=True)
class RecoveryResult:
    """Outcome of a successful recovery run.

    Attributes:
        password: The discovered password.
        date: The calendar date encoded in the password.
        attempts: Number of candidates tried before the match (inclusive).
        elapsed_seconds: Wall-clock time spent recovering, in seconds.
    """

    password: str
    date: date
    attempts: int
    elapsed_seconds: float


class PDFRecoveryEngine:
    """Attempt candidate passwords against a password-protected PDF.

    The engine tries candidates one at a time and stops immediately on the
    first success, so it never decrypts more than necessary.
    """

    def __init__(
        self,
        pdf_path: Path,
        candidates: Iterable[Tuple[str, date]],
        total: Optional[int] = None,
        progress_interval: int = PROGRESS_INTERVAL,
    ) -> None:
        """Initialize the engine.

        Args:
            pdf_path: Path to the protected PDF.
            candidates: Iterable of ``(password, date)`` tuples to try.
            total: Optional total candidate count, used for progress display.
            progress_interval: Emit progress every N attempts.
        """
        self.pdf_path = pdf_path
        self.candidates = candidates
        self.total = total
        self.progress_interval = progress_interval
        self._timer = Timer()

    def try_password(self, password: str) -> bool:
        """Return ``True`` if ``password`` opens the PDF, else ``False``.

        Args:
            password: The candidate password to test.

        Returns:
            Whether the password successfully decrypted the document.
        """
        try:
            with pikepdf.open(self.pdf_path, password=password):
                return True
        except pikepdf.PasswordError:
            return False

    def progress(self, attempts: int, last_password: str, last_date: date) -> None:
        """Log a progress line for the current attempt count.

        Args:
            attempts: Number of passwords tried so far.
            last_password: The most recently attempted password.
            last_date: The date encoded in the most recent password.
        """
        of_total = f"/{self.total}" if self.total is not None else ""
        logger.info(
            "...%d%s tried (elapsed %s, last: %s / %s)",
            attempts,
            of_total,
            format_elapsed(self._timer.elapsed),
            last_password,
            format_date(last_date),
        )

    def recover(self) -> Optional[RecoveryResult]:
        """Try candidates until one succeeds or the keyspace is exhausted.

        Returns:
            A :class:`RecoveryResult` for the first match, or ``None`` if no
            candidate password matched.
        """
        with self._timer:
            for attempts, (password, when) in enumerate(self.candidates, start=1):
                if self.try_password(password):
                    elapsed = self._timer.elapsed
                    logger.info(
                        "FOUND password '%s' (date %s) after %d attempts in %s",
                        password,
                        format_date(when),
                        attempts,
                        format_elapsed(elapsed),
                    )
                    return RecoveryResult(
                        password=password,
                        date=when,
                        attempts=attempts,
                        elapsed_seconds=elapsed,
                    )
                if attempts % self.progress_interval == 0:
                    self.progress(attempts, password, when)
        logger.info("No candidate password matched.")
        return None
