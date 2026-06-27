"""Background worker that runs a recovery job off the request thread.

The worker bridges two decoupled pieces: the :mod:`app.services.jobs` store
(pure job state) and :func:`app.services.recovery_service.recover_password`
(pure recovery logic). It owns the saved upload for the job's lifetime and
guarantees the file is deleted once processing ends, success or failure.

A plain ``threading.Thread`` is used rather than an external queue/worker
system, keeping the implementation dependency-free as required for this phase.
"""

from __future__ import annotations

import threading
from pathlib import Path

import pikepdf

from app.config import get_logger
from app.models.request import RecoveryRequest
from app.services.jobs import JobStore
from app.services.recovery_service import recover_password
from app.utils.file_handling import remove_file

logger = get_logger()


def _run_job(
    job_id: str,
    pdf_path: Path,
    request: RecoveryRequest,
    store: JobStore,
) -> None:
    """Execute a recovery job and record its outcome in the store.

    Runs on a background thread. The uploaded file is always removed before
    returning, even when recovery raises.

    Args:
        job_id: Identifier of the job being processed.
        pdf_path: Path to the saved upload owned by this job.
        request: Validated recovery parameters.
        store: The job store to update with progress and the final result.
    """
    store.mark_running(job_id)
    try:
        result = recover_password(
            pdf_path,
            request,
            on_progress=lambda attempts: store.set_attempts(job_id, attempts),
        )
        if result is None:
            store.mark_failed(job_id, "Password not found.")
        else:
            store.mark_completed(
                job_id,
                password=result.password,
                date=result.date,
                attempts=result.attempts,
                elapsed_seconds=round(result.elapsed_seconds, 2),
            )
    except pikepdf.PdfError:
        logger.warning("Job %s: unreadable PDF.", job_id)
        store.mark_failed(
            job_id, "The uploaded file is not a valid or readable PDF."
        )
    except ValueError as exc:
        # Year bounds slipped past validation; surface the message.
        store.mark_failed(job_id, str(exc))
    except Exception:  # noqa: BLE001 - never let the worker thread crash silently.
        logger.exception("Job %s: unexpected error during recovery.", job_id)
        store.mark_failed(
            job_id, "An unexpected error occurred during recovery."
        )
    finally:
        remove_file(pdf_path)


def start_job(
    job_id: str,
    pdf_path: Path,
    request: RecoveryRequest,
    store: JobStore,
) -> None:
    """Launch a recovery job on a daemon background thread.

    Returns immediately; the job's progress is observable via ``store``.

    Args:
        job_id: Identifier of the queued job to run.
        pdf_path: Path to the saved upload owned by this job.
        request: Validated recovery parameters.
        store: The job store the worker will update.
    """
    thread = threading.Thread(
        target=_run_job,
        args=(job_id, pdf_path, request, store),
        name=f"recovery-{job_id[:8]}",
        daemon=True,
    )
    thread.start()
