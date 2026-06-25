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


def _save_stream(source: IO[bytes], destination: Path) -> None:
    """Stream ``source`` to ``destination`` in fixed-size chunks."""
    with destination.open("wb") as out:
        shutil.copyfileobj(source, out, length=_CHUNK_SIZE)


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
    suffix = Path(upload.filename or "").suffix or ".pdf"
    target = settings.upload_dir / f"{uuid.uuid4().hex}{suffix}"
    try:
        _save_stream(upload.file, target)
        logger.info("Upload received: %s (%d bytes)", upload.filename, target.stat().st_size)
        yield target
    finally:
        if target.exists():
            target.unlink()
            logger.info("Cleanup completed: removed %s", target.name)
