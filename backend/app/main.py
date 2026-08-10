"""FastAPI application entry point.

Run with::

    uvicorn app.main:app --reload
"""

from __future__ import annotations

import time
import uuid
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.recovery import router as recovery_router
from app.config import configure_logging, settings

logger = configure_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Log effective configuration on startup."""
    logger.info("%s starting up.", settings.app_name)
    logger.info("Engine directory: %s", settings.engine_dir)
    logger.info("Upload directory: %s", settings.upload_dir)
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "A synchronous REST API that recovers passwords for PDFs you own or "
        "are authorized to access, by trying candidates of the form "
        "PREFIX + DDMMYY across a year range. Wraps the Phase 1 recovery engine."
    ),
    version="2.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def log_requests_middleware(request: Request, call_next):
    """Log structured information for every HTTP request."""
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    request.state.request_id = request_id
    start_time = time.perf_counter()

    response: Response = await call_next(request)

    duration_ms = (time.perf_counter() - start_time) * 1000

    logger.info(
        "request_id=%s method=%s path=%s status=%d duration=%.2fms",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Return consistent JSON responses for HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "detail": exc.detail},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Centralized handler for unhandled server errors, masking internal details."""
    req_id = getattr(request.state, "request_id", "unknown")
    logger.exception("Unhandled exception for request_id=%s path=%s", req_id, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "detail": "An unexpected server error occurred."},
    )


# Enable CORS for the frontend
cors_origins = [o.strip() for o in settings.allowed_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins if cors_origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(recovery_router)
