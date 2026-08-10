"""Application configuration, logging, and Phase 1 engine wiring.

The Phase 1 recovery package (``pdf-recovery/``) uses flat, top-level imports
(``from recovery import ...``). To reuse it without copying any logic, this
module prepends its directory to ``sys.path`` at import time. Anything that
needs the engine therefore imports this module first.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# --- Static paths -----------------------------------------------------------

#: ``backend/app`` directory.
APP_DIR: Path = Path(__file__).resolve().parent

#: ``backend`` project directory.
BACKEND_DIR: Path = APP_DIR.parent

#: Default location of the Phase 1 recovery engine (sibling of ``backend/``).
DEFAULT_ENGINE_DIR: Path = BACKEND_DIR.parent / "pdf-recovery"

#: Default directory for transient uploads.
DEFAULT_UPLOAD_DIR: Path = APP_DIR / "uploads"


class Settings(BaseSettings):
    """Runtime settings, overridable via environment or a ``.env`` file."""

    app_name: str = Field(
        "Secure Document Recovery API",
        validation_alias=AliasChoices("APP_APP_NAME", "APP_NAME"),
    )
    engine_dir: Path = Field(
        DEFAULT_ENGINE_DIR,
        validation_alias=AliasChoices("APP_ENGINE_DIR", "ENGINE_DIR"),
    )
    upload_dir: Path = Field(
        DEFAULT_UPLOAD_DIR,
        validation_alias=AliasChoices("APP_UPLOAD_DIR", "UPLOAD_DIRECTORY", "UPLOAD_DIR"),
    )
    max_upload_size_mb: int = Field(
        25,
        validation_alias=AliasChoices("APP_MAX_UPLOAD_SIZE_MB", "MAX_UPLOAD_SIZE_MB"),
    )
    log_level: str = Field(
        "INFO",
        validation_alias=AliasChoices("APP_LOG_LEVEL", "LOG_LEVEL"),
    )
    allowed_origins: str = Field(
        "*",
        validation_alias=AliasChoices("APP_ALLOWED_ORIGINS", "ALLOWED_ORIGINS"),
    )


    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore"
    )


#: Singleton settings instance used across the application.
settings = Settings()

# --- Engine path bootstrap --------------------------------------------------
# Done at import time so that ``from recovery import ...`` works anywhere the
# config module has been imported first.
_engine_path = str(settings.engine_dir)
if _engine_path not in sys.path:
    sys.path.insert(0, _engine_path)

# Ensure the upload directory exists.
settings.upload_dir.mkdir(parents=True, exist_ok=True)

# --- Logging ----------------------------------------------------------------

#: Logger name shared across the backend.
LOGGER_NAME: str = "pdf_recovery_api"

_LOG_FORMAT: str = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
_LOG_DATEFMT: str = "%H:%M:%S"


def configure_logging() -> logging.Logger:
    """Configure and return the backend logger.

    Returns:
        The configured application logger.
    """
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format=_LOG_FORMAT,
        datefmt=_LOG_DATEFMT,
    )
    return logging.getLogger(LOGGER_NAME)


def get_logger() -> logging.Logger:
    """Return the backend logger without reconfiguring handlers."""
    return logging.getLogger(LOGGER_NAME)
