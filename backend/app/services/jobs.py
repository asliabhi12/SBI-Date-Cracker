"""In-memory job store for asynchronous recovery runs.

This module owns *job state only* — it knows nothing about PDFs or password
logic. A background worker mutates a job through the store as a recovery
progresses; the API reads consistent snapshots to report status.

Jobs live in a process-local dictionary keyed by UUID. They are intentionally
ephemeral: there is no persistence, so a restart clears all jobs. That keeps
the implementation dependency-free (no Redis/DB) as required for this phase.
"""

from __future__ import annotations

import threading
import uuid
from dataclasses import dataclass, replace
from datetime import date as date_type
from enum import Enum
from typing import Dict, Optional


class JobStatus(str, Enum):
    """Lifecycle states a recovery job moves through."""

    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Job:
    """A single recovery job and its observable state.

    Attributes:
        id: Opaque UUID used to poll the job.
        status: Current lifecycle state.
        total: Total number of candidates to try (the keyspace size).
        attempts: Candidates tried so far.
        password: Recovered password, set only on success.
        date: Calendar date encoded in the password, set only on success.
        elapsed_seconds: Wall-clock recovery time, set when the run finishes.
        message: Human-readable reason for a failed/exhausted run.
    """

    id: str
    status: JobStatus
    total: int
    attempts: int = 0
    password: Optional[str] = None
    date: Optional[date_type] = None
    elapsed_seconds: Optional[float] = None
    message: Optional[str] = None

    @property
    def progress(self) -> int:
        """Completion percentage (0–100) derived from attempts over total."""
        if self.total <= 0:
            return 0
        return min(100, round(self.attempts * 100 / self.total))


class JobStore:
    """Thread-safe registry of recovery jobs.

    All reads and writes are guarded by a single lock. Mutations happen on the
    stored instance; reads return a copy so callers never observe a job being
    updated mid-flight by the worker thread.
    """

    def __init__(self) -> None:
        self._jobs: Dict[str, Job] = {}
        self._lock = threading.Lock()

    def create(self, total: int) -> Job:
        """Register a new ``queued`` job and return its snapshot.

        Args:
            total: Total candidate count for the run.

        Returns:
            A copy of the freshly created job (carrying its new ``id``).
        """
        job = Job(id=uuid.uuid4().hex, status=JobStatus.QUEUED, total=total)
        with self._lock:
            self._jobs[job.id] = job
        return replace(job)

    def get(self, job_id: str) -> Optional[Job]:
        """Return a consistent snapshot of a job, or ``None`` if unknown.

        Args:
            job_id: The job's UUID.

        Returns:
            A copy of the job, or ``None`` when no such job exists.
        """
        with self._lock:
            job = self._jobs.get(job_id)
            return replace(job) if job is not None else None

    def _update(self, job_id: str, **changes: object) -> None:
        """Apply field updates to a stored job under the lock (no-op if gone)."""
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return
            for key, value in changes.items():
                setattr(job, key, value)

    def mark_running(self, job_id: str) -> None:
        """Transition a job to ``running``."""
        self._update(job_id, status=JobStatus.RUNNING)

    def set_attempts(self, job_id: str, attempts: int) -> None:
        """Record how many candidates have been tried so far."""
        self._update(job_id, attempts=attempts)

    def mark_completed(
        self,
        job_id: str,
        *,
        password: str,
        date: date_type,
        attempts: int,
        elapsed_seconds: float,
    ) -> None:
        """Mark a job ``completed`` with a recovered password."""
        self._update(
            job_id,
            status=JobStatus.COMPLETED,
            password=password,
            date=date,
            attempts=attempts,
            elapsed_seconds=elapsed_seconds,
        )

    def mark_failed(self, job_id: str, message: str) -> None:
        """Mark a job ``failed`` with a human-readable message.

        Used both for an exhausted keyspace ("Password not found.") and for
        unexpected errors during processing.
        """
        self._update(job_id, status=JobStatus.FAILED, message=message)


#: Process-wide singleton used by the API and worker.
job_store = JobStore()
