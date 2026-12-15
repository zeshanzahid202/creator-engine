# Creator Engine — Deployment & Production Hardening Guide (`DEPLOYMENT.md`)

**Release Version:** `v1.0.0-RC.1`

---

## 1. Architecture Components to Deploy

1. **API Service (`apps/api`):** FastAPI ASGI app (`uvicorn app.main:app` or Gunicorn + Uvicorn workers behind TLS reverse proxy).
2. **Background Worker (`apps/worker`):** Either embedded via `app.main` lifespan (`concurrency=1` safe default) or isolated worker runner (`python -m apps.worker.main`) sharing `DATABASE_URL` and `MEDIA_STORAGE_ROOT`.
3. **Static Frontend (`apps/studio/dist`):** Built clean-room React/Vite bundle served from CDN, Nginx, or reverse proxy. Point `VITE_API_URL` at build time to your HTTPS `/api/v1` origin.

---

## 2. Production Security & Configuration Checklist

1. **JWT Secret:** Generate `SECRET_KEY` with `>= 64` cryptographic random bytes (`HS512`/`HS256` safe); never reuse sample/placeholder secrets (startup enforces `Settings.validate_auth_config()`).
2. **CORS Allowlist:** Configure explicit HTTPS frontend origins in `ALLOWED_ORIGINS` (comma-separated).
3. **PostgreSQL & Managed Storage:** Replace local SQLite `DATABASE_URL` with PostgreSQL `postgresql+asyncpg://...` and mount durable encrypted storage under `MEDIA_STORAGE_ROOT`. Never expose `storage/` directories statically.
4. **Media Runtime License Policy:**
   - Install an audited **LGPLv2.1+** FFmpeg build on the container/server.
   - Set `MEDIA_REQUIRE_LGPL=true` and `MEDIA_ALLOW_GPL_CODECS=false`.
   - Use WebM VP9 + Opus (`libvpx-vp9` / `libopus`) by default unless commercial MPEG-LA/OpenH264 licensing has been cleared for H.264/AAC MP4 delivery.
5. **AI Provider Isolation (Zero Hardcoded Keys):**
   - Set `GEMINI_API_KEY`, `AI_PROVIDER_API_KEY`, or `OLLAMA_BASE_URL` strictly via server secret manager / environment variables.
   - Leave them blank to run strictly in **PKR 0 Deterministic Rule Engine** mode.
6. **Quarantine Rule:** Exclude `apps/brand-studio/`, `_backups/`, `*.db*`, `.env`, and `research/repositories/` from production container images and release packages (`scripts/build_release_rc.py` automates this exclusion).
