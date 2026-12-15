#!/usr/bin/env bash
# Creator Engine v1.0.0-RC.1 — Linux / macOS Localhost Startup Script
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

DATA_DIR="${CREATOR_ENGINE_DATA_DIR:-/tmp/creator_engine_local_runtime}"
API_PORT="${API_PORT:-8000}"
STUDIO_PORT="${STUDIO_PORT:-3002}"

mkdir -p "$DATA_DIR"/{uploads,previews,exports,temporary}

export PYTHONPATH="$REPO_ROOT:$REPO_ROOT/apps/api"
export ALEMBIC_DATABASE_URL="sqlite:///$DATA_DIR/creator_engine.db"
export DATABASE_URL="sqlite+aiosqlite:///$DATA_DIR/creator_engine.db"
export SECRET_KEY="${SECRET_KEY:-$(python3 -c 'import secrets; print(secrets.token_hex(64))')}"
export MEDIA_STORAGE_ROOT="$DATA_DIR"
export STORAGE_UPLOADS="$DATA_DIR/uploads"
export STORAGE_PREVIEWS="$DATA_DIR/previews"
export STORAGE_EXPORTS="$DATA_DIR/exports"
export STORAGE_TEMPORARY="$DATA_DIR/temporary"
export ALLOWED_ORIGINS="http://127.0.0.1:${STUDIO_PORT},http://localhost:${STUDIO_PORT},http://127.0.0.1:3001,http://localhost:3001"

echo "[1/3] Applying Alembic migrations (0001..0003) on isolated runtime DB..."
python3 -m alembic -c database/alembic/alembic.ini upgrade head

if [[ ! -f "apps/studio/dist/index.html" ]]; then
  echo "[2/3] Building Clean-Room Unified Studio bundle..."
  npm run build:studio
fi

echo "[3/3] Starting API (http://127.0.0.1:${API_PORT}) and Studio (http://127.0.0.1:${STUDIO_PORT})..."
python3 -m uvicorn app.main:app --host 127.0.0.1 --port "$API_PORT" &
API_PID=$!
trap 'kill "$API_PID" 2>/dev/null || true' EXIT

npm --prefix apps/studio run preview -- --host 127.0.0.1 --port "$STUDIO_PORT" --strictPort
