# Secure Document Recovery Platform

A production-ready full-stack web application designed for authorized recovery of passwords for password-protected PDFs. The application targets documents where the user knows the password format (`PREFIX + DDMMYY`) but needs to search candidate dates across a given year range.

---

## 🏗 Architecture Diagram

```text
┌─────────────────────────────────────────────────────────────┐
│                      Next.js Frontend                       │
│             (TypeScript, Tailwind CSS, shadcn/ui)           │
└──────────────┬──────────────────────────────▲───────────────┘
               │                              │
  1. POST /recover (Multipart form)    3. GET /jobs/{jobId} (Polling)
               │                              │
┌──────────────▼──────────────────────────────┴───────────────┐
│                      FastAPI Backend                        │
│          (Middleware, Logging, Exception Handling)          │
└──────────────┬──────────────────────────────▲───────────────┘
               │                              │
   2. Verify encryption & launch      4. Query live progress
               │                              │
┌──────────────▼──────────────┐  ┌────────────┴──────────────┐
│  Background Worker Thread   ├──►   Thread-safe JobStore    │
└──────────────┬──────────────┘  └───────────────────────────┘
               │
   5. Drive candidate evaluation
               │
┌──────────────▼──────────────┐
│   Phase 1 Recovery Engine   │
│      (pikepdf driver)       │
└─────────────────────────────┘
```

---

## ✨ Features

* **Instant Encryption Detection**: Automatically checks if a PDF is unencrypted upon upload. Returns an immediate informational response without queueing background jobs.
* **Asynchronous Background Recovery**: Long-running recoveries execute in background threads without blocking HTTP requests.
* **Live Progress Tracking**: Real-time progress updates (percentage, attempts tried, total keyspace) via 1-second polling.
* **Transient Storage Cleanup**: Temporary PDF uploads are securely deleted immediately upon job completion or termination.
* **Production-Grade Observability**: Structured request logging with request ID tracking (`X-Request-ID`), execution timing, and centralized error masking.
* **Container-Ready**: Multi-stage Dockerfiles and `docker-compose.yml` for effortless orchestration.

---

## 📡 API Overview

### 1. Check Service Health
* **`GET /health`**
  * **Response**: `200 OK` — `{"status": "ok"}`

### 2. Queue Password Recovery Job
* **`POST /recover`** (Multipart Form)
  * **Parameters**: `file` (PDF upload), `prefix` (string), `start_year` (int), `end_year` (int)
  * **Response (Encrypted PDF)**:
    ```json
    {
      "isEncrypted": true,
      "jobId": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
    }
    ```
  * **Response (Unencrypted PDF)**:
    ```json
    {
      "isEncrypted": false,
      "message": "This PDF is not password protected. No recovery is required."
    }
    ```

### 3. Poll Job Status
* **`GET /jobs/{jobId}`**
  * **Response (Running)**:
    ```json
    {
      "status": "running",
      "progress": 45,
      "attempts": 1825,
      "total": 4018
    }
    ```
  * **Response (Completed)**:
    ```json
    {
      "status": "completed",
      "password": "PREFIX150784",
      "date": "1984-07-15",
      "attempts": 1650,
      "elapsed": 1.42
    }
    ```

---

## ⚙️ Configuration & Environment Variables

Create `.env` files based on the provided `.env.example` templates.

### Backend Environment Variables (`backend/.env`)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `LOG_LEVEL` | `INFO` | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `MAX_UPLOAD_SIZE_MB` | `25` | Maximum allowed upload size in megabytes |
| `UPLOAD_DIRECTORY` | `app/uploads` | Transient storage path for incoming files |
| `ENGINE_DIR` | `../pdf-recovery` | Path to the underlying Phase 1 engine |

### Frontend Environment Variables (`frontend/.env.local`)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8000` | Base URL of the FastAPI backend service |

---

## 🐳 Docker Setup

Run the entire application stack using Docker Compose:

```bash
# Build and start services in detached mode
docker compose up --build -d

# View real-time container logs
docker compose logs -f

# Stop and remove containers
docker compose down
```

The services will be accessible at:
* **Frontend**: [http://localhost:3000](http://localhost:3000)
* **Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 💻 Local Development

### Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt -r ../pdf-recovery/requirements.txt

# Start development server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start Next.js development server
npm run dev
```

---

## 🧪 Testing & Verification

### Run Backend Tests
```bash
cd backend
PYTHONPATH=. pytest
```

### Run Frontend Lint & Build
```bash
cd frontend
npm run lint
npm run build
```

---

## 🖼 Screenshots Placeholder

*(Screenshots of the dark/light mode UI, progress bar, and result cards will be added here)*

---

## 🗺 Roadmap

- [x] **Phase 1**: Core recovery engine, candidate generator, and CLI utility.
- [x] **Phase 2**: FastAPI REST wrapper with validation and structured logging.
- [x] **Phase 3**: Next.js single-page application with responsive shadcn/ui components.
- [x] **Phase 4**: Asynchronous background jobs, live polling, and unencrypted PDF auto-detection.
- [x] **Phase 5**: Production readiness (Multi-stage Docker builds, Docker Compose, CI pipeline, centralized exception handling).

---

## ⚖️ Legal Notice

This tool is intended **strictly for recovering passwords to PDF files that you own or are explicitly authorized to access**. Ensure you have explicit authorization before attempting password recovery. Unauthorized access to protected documents is strictly illegal.

---

## 📄 License

MIT License
