#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
SANDBOX_ROOT="${TMPDIR:-/tmp}/creator_engine_demo_sandbox"

if [[ "${1:-}" == "--reset" ]] && [[ -d "$SANDBOX_ROOT" ]]; then
  rm -rf "$SANDBOX_ROOT"
  echo "Reset previous sandbox state at $SANDBOX_ROOT"
fi

mkdir -p "$SANDBOX_ROOT/media_storage"
python3 "$REPO_ROOT/scripts/create_acquisition_demo.py" --out-dir "$SANDBOX_ROOT" >/dev/null

export DATABASE_URL="sqlite+aiosqlite:///$SANDBOX_ROOT/creator_engine_demo.db"
export MEDIA_STORAGE_ROOT="$SANDBOX_ROOT/media_storage"
export ALLOWED_ORIGINS="http://127.0.0.1:3015"
export SECRET_KEY="demo-sandbox-ephemeral-signing-key-64bytes-minimum-for-localhost-only"
export AUTH_ISSUER="creator-engine-sandbox"
export AUTH_AUDIENCE="creator-engine-users"
export PYTHONPATH="$REPO_ROOT:$REPO_ROOT/apps/api"
export VITE_API_URL="http://127.0.0.1:8010/api/v1"

(cd "$REPO_ROOT/apps/api" && python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8010) &
API_PID=$!
trap 'kill "$API_PID" 2>/dev/null || true' EXIT

echo "Sandbox Studio UI: http://127.0.0.1:3015 | Login: demo-buyer@example.com / DemoBuyer!2026"
cd "$REPO_ROOT/apps/studio"
npx vite --host 127.0.0.1 --port 3015 --strictPort
