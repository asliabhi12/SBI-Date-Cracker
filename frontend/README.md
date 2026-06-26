# Secure Document Recovery — Frontend

A single-page web app for recovering the password of a PDF you **own or are
authorized to access**, using a known `PREFIX + DDMMYY` pattern. It is a thin,
polished client over the Phase 2 FastAPI backend — no auth, no database, no
state library, just one focused recovery screen.

## Tech stack

- Next.js (App Router) + TypeScript
- Tailwind CSS + shadcn/ui
- React Hook Form (form state & validation)
- Axios (API layer)
- Lucide React (icons)

> Note: `create-next-app` installs the current release line (Next.js 16 /
> React 19 / Tailwind v4). The App Router code here is identical to Next.js 15;
> no version-specific APIs are used.

## Prerequisites

The FastAPI backend must be running and reachable at `http://localhost:8000`:

```bash
# from the repo root
cd backend
uvicorn app.main:app --reload
```

The frontend talks to `http://localhost:8000` by default. To point at a
different host, set `NEXT_PUBLIC_API_BASE_URL` (e.g. in `.env.local`):

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Installation

```bash
npm install
```

## Run

```bash
npm run dev
```

Then open <http://localhost:3000>.

## Usage

1. Upload a password-protected PDF (drag & drop or browse; PDF only, up to 25 MB).
2. Enter the numeric **prefix**, **start year**, and **end year**.
3. Click **Recover Password**.
4. On success, the recovered password, encoded date, attempt count, and elapsed
   time are shown — with a one-click **Copy Password** button.

## Project structure

```text
frontend/
  app/
    layout.tsx        # Root layout + metadata
    page.tsx          # Single-page recovery flow (state orchestration)
    globals.css       # Tailwind + shadcn theme tokens
  components/
    Header.tsx        # Title + subtitle
    FileUploader.tsx  # Drag & drop / browse, PDF + size validation UI
    RecoveryForm.tsx  # React Hook Form fields + client validation
    ProgressCard.tsx  # Loading state
    ResultCard.tsx    # Success result + copy action
    ErrorCard.tsx     # Not-found / validation / server errors
    ui/               # shadcn/ui primitives
  lib/
    api.ts            # Axios client: recoverPassword(), healthCheck()
  types/
    recovery.ts       # Request/response interfaces (no `any`)
```

## API integration

All network access lives in `lib/api.ts`; components never call the backend
directly.

| Method              | Endpoint        | Notes                                            |
| ------------------- | --------------- | ------------------------------------------------ |
| `healthCheck()`     | `GET /health`   | Liveness check.                                  |
| `recoverPassword()` | `POST /recover` | Multipart upload + form fields. Returns success or failure (HTTP 200); throws a friendly `Error` for validation/server failures. |

## Screenshots

_Add screenshots here._

- `docs/screenshot-form.png` — initial form
- `docs/screenshot-success.png` — recovered password

## Legal / authorized use

This tool is intended solely for recovering access to documents you own or are
explicitly authorized to access. Do not use it against files you do not have
permission to open.
