# Secure Document Recovery API (Phase 2)

A simple, synchronous **FastAPI** service that recovers passwords for PDFs you
**own or are authorized to access**, by trying candidates of the form
`PREFIX + DDMMYY` across a year range.

This phase is a thin REST layer over the Phase 1 recovery engine
(`../pdf-recovery/`). All password generation and recovery logic is **reused**,
not reimplemented — the API only handles HTTP concerns (uploads, validation,
file lifecycle, error mapping).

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
│   │   └── recovery.py         # /health and /recover routes
│   ├── services/
│   │   └── recovery_service.py # Drives the Phase 1 engine (no duplicated logic)
│   ├── models/
│   │   ├── request.py          # RecoveryRequest
│   │   └── response.py         # Health / success / failure / error
│   ├── utils/
│   │   └── file_handling.py    # Save upload + guaranteed cleanup
│   └── uploads/                # Transient upload storage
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

| Method | Path       | Description                              |
| ------ | ---------- | ---------------------------------------- |
| GET    | `/health`  | Liveness check.                          |
| POST   | `/recover` | Recover a PDF password (multipart form). |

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

Success response:

```json
{
  "success": true,
  "password": "89990150784",
  "date": "1984-07-15",
  "attempts": 1657,
  "elapsed_seconds": 2.8
}
```

Not-found response:

```json
{
  "success": false,
  "message": "Password not found."
}
```

### Validation & status codes

| Condition                                   | Status |
| ------------------------------------------- | ------ |
| Match found / no match (valid request)      | `200`  |
| Missing file or not a PDF                   | `400`  |
| `start_year > end_year`, year out of bounds | `400` / `422` |
| Empty `prefix`, malformed fields            | `422`  |
| Invalid or corrupt PDF                      | `422`  |
| Unexpected server error                     | `500`  |

Years are bounded by the Phase 1 engine (`1900`–`2099`).

---

## Example request

```bash
curl -X POST \
  -F "file=@sample.pdf" \
  -F "prefix=89990" \
  -F "start_year=1980" \
  -F "end_year=1990" \
  http://localhost:8000/recover
```

---

## File handling

Each request saves the upload under a unique name in `app/uploads/`, runs the
recovery, and **always deletes the file afterwards** — including when an error
occurs — via a context manager.

---

## Notes

- Recovery is synchronous: the request blocks until a match is found or the
  keyspace for the given year range is exhausted. Large ranges take longer.
- No authentication, database, queue, or background workers — by design. This
  phase is intentionally a simple, clean foundation for later phases.
