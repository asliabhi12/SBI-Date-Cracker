"""File-handling helpers for transient uploads.

Provides a context manager that saves an uploaded file to disk and guarantees
it is removed afterwards, even when an error occurs mid-request.
"""

from __future__ import annotations

import shutil
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import IO, Iterator

from fastapi import UploadFile

from app.config import get_logger, settings

logger = get_logger()

#: Read uploads in 1 MiB chunks to avoid loading large files entirely in memory.
_CHUNK_SIZE = 1024 * 1024


def _save_stream(source: IO[bytes], destination: Path, max_bytes: int) -> None:
    """Stream ``source`` to ``destination`` in fixed-size chunks while checking max size limit."""
    written = 0
    with destination.open("wb") as out:
        while True:
            chunk = source.read(_CHUNK_SIZE)
            if not chunk:
                break
            written += len(chunk)
            if written > max_bytes:
                out.close()
                destination.unlink(missing_ok=True)
                raise ValueError(
                    f"File size exceeds maximum allowed limit of {settings.max_upload_size_mb} MB."
                )
            out.write(chunk)


@contextmanager
def saved_upload(upload: UploadFile) -> Iterator[Path]:
    """Persist an uploaded file to the upload directory for the request's life.

    The file is written under a unique name and deleted on exit, regardless of
    whether the body raised. The original filename's suffix is preserved.

    Args:
        upload: The incoming FastAPI ``UploadFile``.

    Yields:
        The path to the saved temporary file.
    """
    target = persist_upload(upload)
    try:
        yield target
    finally:
        remove_file(target)


def persist_upload(upload: UploadFile) -> Path:
    """Save an uploaded file to disk and return its path (no auto-cleanup).

    Unlike :func:`saved_upload`, the caller owns the returned file and must
    delete it (see :func:`remove_file`). This is used for background jobs,
    whose lifetime extends beyond the originating request, so a request-scoped
    context manager cannot manage the file.

    Args:
        upload: The incoming FastAPI ``UploadFile``.

    Returns:
        Path to the saved temporary file.
    """
    suffix = Path(upload.filename or "").suffix or ".pdf"
    target = settings.upload_dir / f"{uuid.uuid4().hex}{suffix}"
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    _save_stream(upload.file, target, max_bytes)
    logger.info(
        "Upload received: %s (%d bytes)", upload.filename, target.stat().st_size
    )
    return target


def remove_file(target: Path) -> None:
    """Delete a previously saved upload if it still exists.

    Args:
        target: Path returned by :func:`persist_upload`.
    """
    if target.exists():
        target.unlink()
        logger.info("Cleanup completed: removed %s", target.name)
