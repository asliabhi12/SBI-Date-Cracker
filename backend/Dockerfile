# Stage 1: Build & Install Dependencies
FROM python:3.11-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./backend/requirements.txt
COPY pdf-recovery/requirements.txt ./pdf-recovery/requirements.txt

RUN pip install --no-cache-dir --prefix=/install -r backend/requirements.txt -r pdf-recovery/requirements.txt

# Stage 2: Production Runtime
FROM python:3.11-slim

WORKDIR /app

COPY --from=builder /install /usr/local
COPY pdf-recovery ./pdf-recovery
COPY backend ./backend

WORKDIR /app/backend

ENV LOG_LEVEL=INFO
ENV MAX_UPLOAD_SIZE_MB=25
ENV UPLOAD_DIRECTORY=app/uploads
ENV ENGINE_DIR=/app/pdf-recovery

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
