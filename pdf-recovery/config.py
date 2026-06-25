"""Default configuration values and logging setup.

Centralizes tunable defaults so the rest of the application does not hard-code
magic numbers. Future phases can extend this module (e.g. new patterns) without
touching business logic.
"""

from __future__ import annotations

import logging

# --- Password / date range defaults ---------------------------------------

#: Default first year (inclusive) of the date search range.
DEFAULT_START_YEAR: int = 1980

#: Default last year (inclusive) of the date search range.
DEFAULT_END_YEAR: int = 1990

# --- Engine defaults --------------------------------------------------------

#: Emit a progress line after every N attempts.
PROGRESS_INTERVAL: int = 250

# --- Formatting -------------------------------------------------------------

#: Human-readable date format used in log output.
DATE_DISPLAY_FORMAT: str = "%Y-%m-%d"

# --- Logging ----------------------------------------------------------------

#: Logger name shared across the package.
LOGGER_NAME: str = "pdf_recovery"

_LOG_FORMAT: str = "%(asctime)s %(levelname)-7s %(message)s"
_LOG_DATEFMT: str = "%H:%M:%S"


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure and return the package logger.

    Args:
        level: Logging level (e.g. ``logging.INFO``, ``logging.DEBUG``).

    Returns:
        The configured package logger.
    """
    logging.basicConfig(level=level, format=_LOG_FORMAT, datefmt=_LOG_DATEFMT)
    return logging.getLogger(LOGGER_NAME)


def get_logger() -> logging.Logger:
    """Return the package logger without reconfiguring handlers."""
    return logging.getLogger(LOGGER_NAME)
