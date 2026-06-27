"""Tests for the asynchronous (Phase 4) recovery API.

These exercise the full job lifecycle through the public HTTP surface using a
real encrypted PDF, plus the job store and input validation. The recovery
itself runs on a background thread, so the polling tests wait (with a timeout)
for the job to reach a terminal state.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Tuple

import pikepdf
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.jobs import JobStatus, JobStore

client = TestClient(app)

# A date inside the search range and the password built from it. The engine
# pattern is PREFIX + DDMMYY, so 1990-03-15 with prefix "1234" -> "1234150390".
PREFIX = "1234"
PASSWORD = "1234150390"
SEARCH_YEAR = 1990


def _make_encrypted_pdf(path: Path, password: str) -> None:
    """Write a minimal one-page PDF encrypted with ``password``."""
    pdf = pikepdf.new()
    pdf.add_blank_page(page_size=(200, 200))
    pdf.save(path, encryption=pikepdf.Encryption(user=password, owner=password))


@pytest.fixture
def encrypted_pdf(tmp_path: Path) -> Path:
    """A real encrypted PDF whose password matches the search pattern."""
    path = tmp_path / "secret.pdf"
    _make_encrypted_pdf(path, PASSWORD)
    return path


def _make_unprotected_pdf(path: Path) -> None:
    """Write a minimal one-page unencrypted PDF."""
    pdf = pikepdf.new()
    pdf.add_blank_page(page_size=(200, 200))
    pdf.save(path)


@pytest.fixture
def unprotected_pdf(tmp_path: Path) -> Path:
    """A real unencrypted PDF."""
    path = tmp_path / "plain.pdf"
    _make_unprotected_pdf(path)
    return path



def _wait_for_terminal(job_id: str, timeout: float = 10.0) -> dict:
    """Poll ``GET /jobs/{job_id}`` until completed/failed or timeout."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        response = client.get(f"/jobs/{job_id}")
        assert response.status_code == 200
        body = response.json()
        if body["status"] in {"completed", "failed"}:
            return body
        time.sleep(0.05)
    raise AssertionError(f"Job {job_id} did not finish within {timeout}s")


def _start(pdf: Path, **overrides: object) -> Tuple[int, dict]:
    """POST /recover with the given PDF and form fields; return (status, body)."""
    fields = {
        "prefix": PREFIX,
        "start_year": SEARCH_YEAR,
        "end_year": SEARCH_YEAR,
        **overrides,
    }
    with pdf.open("rb") as handle:
        response = client.post(
            "/recover",
            files={"file": ("secret.pdf", handle, "application/pdf")},
            data=fields,
        )
    return response.status_code, response.json()


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_recover_returns_job_id(encrypted_pdf: Path) -> None:
    status_code, body = _start(encrypted_pdf)
    assert status_code == 200
    assert "jobId" in body and isinstance(body["jobId"], str) and body["jobId"]


def test_successful_recovery_lifecycle(encrypted_pdf: Path) -> None:
    _, body = _start(encrypted_pdf)
    result = _wait_for_terminal(body["jobId"])

    assert result["status"] == "completed"
    assert result["password"] == PASSWORD
    assert result["date"] == "1990-03-15"
    assert result["attempts"] >= 1
    assert "elapsed" in result
    # Failure-only field must be omitted on success.
    assert "message" not in result


def test_recovery_not_found(encrypted_pdf: Path) -> None:
    # Search a year range that cannot contain the password's date.
    _, body = _start(encrypted_pdf, start_year=2000, end_year=2000)
    result = _wait_for_terminal(body["jobId"])

    assert result["status"] == "failed"
    assert result["message"] == "Password not found."
    assert "password" not in result


def test_running_job_reports_progress_shape(encrypted_pdf: Path) -> None:
    # A wide range keeps the job running long enough to observe a non-terminal
    # poll carrying progress fields.
    _, body = _start(encrypted_pdf, start_year=1990, end_year=2099)
    job_id = body["jobId"]
    saw_progress = False
    deadline = time.time() + 10.0
    while time.time() < deadline:
        snapshot = client.get(f"/jobs/{job_id}").json()
        if snapshot["status"] in {"queued", "running"}:
            assert "progress" in snapshot
            assert "attempts" in snapshot
            assert "total" in snapshot
            saw_progress = True
        if snapshot["status"] in {"completed", "failed"}:
            break
        time.sleep(0.02)
    assert saw_progress


def test_unknown_job_is_404() -> None:
    response = client.get("/jobs/does-not-exist")
    assert response.status_code == 404
    assert response.json()["detail"] == "Job not found."


def test_non_pdf_rejected(tmp_path: Path) -> None:
    text = tmp_path / "note.txt"
    text.write_text("not a pdf")
    with text.open("rb") as handle:
        response = client.post(
            "/recover",
            files={"file": ("note.txt", handle, "text/plain")},
            data={"prefix": PREFIX, "start_year": 1990, "end_year": 1990},
        )
    assert response.status_code == 400


def test_empty_prefix_rejected(encrypted_pdf: Path) -> None:
    status_code, _ = _start(encrypted_pdf, prefix="")
    assert status_code == 422


def test_start_after_end_year_rejected(encrypted_pdf: Path) -> None:
    status_code, _ = _start(encrypted_pdf, start_year=2000, end_year=1990)
    assert status_code == 422


def test_year_out_of_bounds_rejected(encrypted_pdf: Path) -> None:
    status_code, _ = _start(encrypted_pdf, start_year=1800, end_year=1800)
    assert status_code == 400


def test_recover_unprotected_pdf(unprotected_pdf: Path) -> None:
    status_code, body = _start(unprotected_pdf)
    assert status_code == 200
    assert body["isEncrypted"] is False
    assert "jobId" not in body
    assert body["message"] == "This PDF is not password protected. No recovery is required."



# --- Job store unit tests ---------------------------------------------------


def test_job_store_progress_percentage() -> None:
    store = JobStore()
    job = store.create(total=200)
    assert job.status is JobStatus.QUEUED
    assert job.progress == 0

    store.set_attempts(job.id, 50)
    assert store.get(job.id).progress == 25

    store.set_attempts(job.id, 200)
    assert store.get(job.id).progress == 100


def test_job_store_get_returns_copy() -> None:
    store = JobStore()
    job = store.create(total=10)
    snapshot = store.get(job.id)
    snapshot.attempts = 999  # mutating the copy must not affect the store
    assert store.get(job.id).attempts == 0


def test_job_store_unknown_id() -> None:
    assert JobStore().get("nope") is None
