FROM python:3.12-slim

WORKDIR /app

# Minimal system libs required by OpenCV headless/runtime & healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

COPY apps/api/requirements.txt ./apps/api/requirements.txt
RUN pip install --no-cache-dir -r apps/api/requirements.txt

COPY apps/api ./apps/api
COPY apps/worker ./apps/worker
COPY engines ./engines
COPY database ./database
COPY scripts/create_operator.py ./scripts/create_operator.py

# Writable ephemeral runtime directory (compatible with Hugging Face Spaces UID 1000)
ENV HOME=/tmp
ENV PYTHONPATH=/app:/app/apps/api
ENV MEDIA_STORAGE_ROOT=/tmp/ce_storage
ENV STORAGE_UPLOADS=/tmp/ce_storage/uploads
ENV STORAGE_PREVIEWS=/tmp/ce_storage/previews
ENV STORAGE_EXPORTS=/tmp/ce_storage/exports
ENV STORAGE_TEMPORARY=/tmp/ce_storage/temporary
ENV ALEMBIC_DATABASE_URL=sqlite:////tmp/ce_storage/creator_engine.db
ENV DATABASE_URL=sqlite+aiosqlite:////tmp/ce_storage/creator_engine.db
ENV ALLOW_PUBLIC_REGISTRATION=false
ENV PYTHONUNBUFFERED=1

EXPOSE 7860

CMD ["sh", "-c", "mkdir -p /tmp/ce_storage/uploads /tmp/ce_storage/previews /tmp/ce_storage/exports /tmp/ce_storage/temporary && python -m alembic -c database/alembic/alembic.ini upgrade head && uvicorn app.main:app --app-dir apps/api --host 0.0.0.0 --port 7860"]
