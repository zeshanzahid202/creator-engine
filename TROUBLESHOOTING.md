# Creator Engine — Troubleshooting Guide (`TROUBLESHOOTING.md`)

| Symptom | Likely Cause | Verified Resolution |
| :--- | :--- | :--- |
| **`AuthConfigurationError` on API startup** | `SECRET_KEY` is missing, shorter than 32 chars, or uses a known placeholder. | Generate a strong 64-byte hex key (`python -c "import secrets; print(secrets.token_hex(64))"`) and export `SECRET_KEY`. |
| **Browser shows `"Failed to fetch"` / CORS preflight error** | Origin URL (e.g., `http://127.0.0.1:3012`) is missing from `ALLOWED_ORIGINS` (or `ALLOWED_ORIGINS` was formatted as JSON instead of comma-separated). | Set comma-separated origins in `ALLOWED_ORIGINS`, e.g. `http://127.0.0.1:3002,http://localhost:3002`. |
| **`MediaLicensePolicyError: MEDIA_REQUIRE_LGPL=true rejected FFmpeg binary`** | Host FFmpeg binary was built with `--enable-gpl`. | Point `FFMPEG_PATH` / `FFPROBE_PATH` to an LGPL-compatible FFmpeg build or unset `MEDIA_REQUIRE_LGPL` during local non-distributable testing. |
| **`HTTP 503: Gemini / BYOK AI provider key is not configured`** | `mode="gemini"` or `mode="byok"` selected without server API key (`GEMINI_API_KEY` / `AI_PROVIDER_API_KEY`). | Configure the server env key cleanly or select **Deterministic Template Engine (PKR 0)** in Writing Studio. |
| **`NOT NULL constraint failed: exports.project_id` on older custom caller** | Legacy caller omitted `project_id` on direct ORM insertion. | Always go through `/api/v1/*` routes (`resolve_workspace_project_id` provisions a workspace default project safely). |
| **Playwright tests skipped or fail to launch Chromium** | Offline host lacks Playwright browser binaries (`Executable doesn't exist`). | Run `npx playwright install chromium` in an online CI environment, or run `python -m pytest --ignore=_backups -v` which exercises ASGI `httpx` tests cleanly offline. |
| **Out-of-memory / high paging on 8 GB workstations** | Parallel Vite builds or simultaneous high-concurrency encodes. | Run `build:website`, `build:dashboard`, and `build:studio` **sequentially** and keep worker concurrency at `1`. |
