# Secure Document Recovery API (Phase 4)

An **asynchronous FastAPI** service that recovers passwords for PDFs you
**own or are authorized to access**, by trying candidates of the form
`PREFIX + DDMMYY` across a year range.

Recovery runs on a background thread so the HTTP request never blocks:
`POST /recover` validates the request and returns a `jobId` immediately, then
the client polls `GET /jobs/{jobId}` for live progress until the job completes
or fails.

This phase is a thin REST layer over the Phase 1 recovery engine
(`../pdf-recovery/`). All password generation and recovery logic is **reused**,
not reimplemented — the API only handles HTTP concerns (uploads, validation,
job management, file lifecycle, error mapping).

> **Legal notice:** Use this tool only on documents you own or are explicitly
> authorized to access. Unauthorized access to protected files is illegal.

---

## Project structure

```text
backend/
├── app/
│   ├── main.py                 # FastAPI app + lifespan
│   ├── config.py               # Settings, logging, engine path bootstrap
│   ├── api/
│   │   └── recovery.py         # /health, /recover, /jobs/{id} routes
│   ├── services/
│   │   ├── recovery_service.py # Drives the Phase 1 engine (no duplicated logic)
│   │   ├── jobs.py             # In-memory job store (state only)
│   │   └── worker.py           # Background thread that runs a job
│   ├── models/
│   │   ├── request.py          # RecoveryRequest
│   │   └── response.py         # Health / job-created / job-status / error
│   ├── utils/
│   │   └── file_handling.py    # Save upload + cleanup helpers
│   └── uploads/                # Transient upload storage
├── tests/
│   └── test_recovery_api.py    # Job lifecycle, polling, validation, store
├── requirements.txt
├── .env.example
└── README.md
```

---

## Installation

From the `backend/` directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

This expects the Phase 1 engine to live in the sibling directory
`../pdf-recovery/`. Override the location with `APP_ENGINE_DIR` if needed
(see `.env.example`).

Optionally copy the example environment file:

```bash
cp .env.example .env
```

---

## Running the server

```bash
uvicorn app.main:app --reload
```

The server listens on `http://localhost:8000` by default.

---

## API documentation

Interactive documentation is generated automatically:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Endpoints

| Method | Path             | Description                                   |
| ------ | ---------------- | --------------------------------------------- |
| GET    | `/health`        | Liveness check.                               |
| POST   | `/recover`       | Queue a recovery job (multipart form).        |
| GET    | `/jobs/{jobId}`  | Poll a job's status and result.               |

#### `GET /health`

```json
{ "status": "ok" }
```

#### `POST /recover`

`multipart/form-data` fields:

| Field        | Type    | Description                              |
| ------------ | ------- | ---------------------------------------- |
| `file`       | file    | The password-protected PDF.              |
| `prefix`     | string  | Static string prepended to `DDMMYY`.     |
| `start_year` | integer | First year of the search range.          |
| `end_year`   | integer | Last year of the search range.           |

Validates the request, saves the upload, and starts a background job. Returns
immediately:

```json
{ "jobId": "3f9a1c2e8b7d4f06a1b2c3d4e5f60718" }
```

#### `GET /jobs/{jobId}`

Returns the job's current state. Fields are status-dependent — unset fields are
omitted from the response.

Queued / running:

```json
{ "status": "running", "progress": 37, "attempts": 1480, "total": 4018 }
```

Completed:

```json
{
  "status": "completed",
  "password": "89990150784",
  "date": "1984-07-15",
  "attempts": 1657,
  "elapsed": 2.8
}
```

Failed (no match or processing error):

```json
{ "status": "failed", "message": "Password not found." }
```

### Validation & status codes

`POST /recover` validates synchronously, so bad input is rejected before a job
is created:

| Condition                                   | Status |
| ------------------------------------------- | ------ |
| Job queued (valid request)                  | `200`  |
| Missing file or not a PDF                   | `400`  |
| `start_year > end_year`, year out of bounds | `400` / `422` |
| Empty `prefix`, malformed fields            | `422`  |
| Unknown `jobId` on `GET /jobs/{jobId}`      | `404`  |
| Unexpected server error                     | `500`  |

A corrupt or unreadable PDF surfaces *after* the job starts, as a `failed`
job whose `message` explains the problem (the `POST` already returned `200`).

Years are bounded by the Phase 1 engine (`1900`–`2099`).

---

## Example request

```bash
# 1. Start a job and capture the id.
JOB=$(curl -s -X POST \
  -F "file=@sample.pdf" \
  -F "prefix=89990" \
  -F "start_year=1980" \
  -F "end_year=1990" \
  http://localhost:8000/recover | python3 -c "import sys,json;print(json.load(sys.stdin)['jobId'])")

# 2. Poll until it finishes.
curl -s "http://localhost:8000/jobs/$JOB"
```

---

## File handling

Each request saves the upload under a unique name in `app/uploads/`. The
background worker owns that file for the job's lifetime and **always deletes it
afterwards** — including when recovery raises — in a `finally` block.

---

## Notes

- Recovery is **asynchronous**: `POST /recover` returns a `jobId` immediately
  and the work runs on a daemon background thread. Poll `GET /jobs/{jobId}`
  (about once per second) until `status` is `completed` or `failed`.
- Jobs are stored in an **in-memory dictionary** keyed by UUID. There is no
  persistence — a restart clears all jobs. No Redis, Celery, database, or
  external services, by design.
- The Phase 1 recovery engine is **unchanged**. Live attempt counts are tracked
  by wrapping the candidate iterator in a counting generator in the service
  layer, so the engine needs no progress hooks of its own.

---

## Tests

From the `backend/` directory (with dev deps `pytest` and `httpx` installed):

```bash
python3 -m pytest tests/ -q
```

The suite drives the full job lifecycle against a real encrypted PDF (success,
not-found, in-flight progress shape), checks input validation and the `404`
path, and unit-tests the job store.
