"""FastAPI application entry point.

Run with::

    uvicorn app.main:app --reload
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

# Enable CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recovery_router)
