# CREATOR ENGINE — MEDIA & WORKER SECURITY REPORT (DAY 3)

**Date:** December 7, 2026  
**Modules Hardened:** `apps/api/app/core/storage_security.py`, `media_and_jobs.py`, `clipping.py`, `apps/worker/handlers/*`, `worker_service.py`, `audio_extractor.py`, `engines/transcription/*`, `apps/brand-studio/{sdk/index.ts,server/src/server.ts,actions.ts}`

---

## 1. FastAPI Media Upload, Containment & Streaming Controls

1. **Pre-Write Magic-Byte Validation:** `POST /api/v1/media/upload` reads the initial upload chunk in memory and runs `validate_video_magic_bytes()` before creating destination directories or writing files. Executable signatures (`MZ`, `\x7fELF`, `#!`, `<?php`, `<html`, `<script`, `<svg`) and spoofed `.mp4` payloads are rejected immediately with `HTTP 400`.
2. **Upload Bounds & Linkage Authorization:** Cross-workspace `project_id` and `folder_id` form values are rejected (`HTTP 403`), filenames are stripped/sanitized via `sanitize_filename()`, and files exceeding `MAX_FILE_SIZE_BYTES` abort cleanly (`HTTP 413`) with partial temp files deleted. Added `await db.flush()` after `MediaAsset` insert so `ProcessingJob` FK insert succeeds under `PRAGMA foreign_keys = ON`.
3. **Path Traversal Protection (`resolve_safe_storage_path`):** Rejects `..` path segments, null bytes, and external absolute paths across media thumbnails, video streaming, exports (`download_export`), candidate previews (`STORAGE_PREVIEWS`), and asset deletion. `Content-Disposition` filenames are sanitized and thumbnail cache headers tightened to `private, max-age=3600`.
4. **Hardened Preview Streaming:** `GET /api/v1/clipping/candidates/{id}/preview` enforces authentication, workspace ownership, safe path containment inside `STORAGE_PREVIEWS`, and regex `bytes=(\d+)-(\d*)` `Range` validation returning `HTTP 416` for invalid ranges.

---

## 2. Brand Studio Blob Isolation

- Removed public `app.use("/blobs", express.static(blobsDir))` in `apps/brand-studio/server/src/server.ts`.
- Replaced with authenticated `GET /api/blobs/*` (and legacy `/blobs/*` routed through the same auth handler) verifying either Bearer session workspace membership or a scoped valid unexpired `?reviewToken=` restricted strictly to that review revision's rendered PNG.
- Blocked `.meta.json` sidecar reads and `..`/null-byte traversal (`HTTP 403`), fixed `createLocalBlobStore` path prefix checks to enforce `path.sep` containment (`apps/brand-studio/sdk/index.ts`), and added PNG/JPEG/WebP binary magic-byte validation on `uploadAsset` + PNG magic/512 KB cap on thumbnails.

---

## 3. Worker Security & Fake AI Fallback Elimination

1. **Worker Path & Tenant Enforcement:** Updated all worker handlers (`media_probe_handler.py`, `trim_handler.py`, `reframe_handler.py`, `export_handler.py`, `thumbnail_handler.py`, `ai_clipping_handler.py`) to verify `asset.workspace_id == job.workspace_id` (`PermissionError` on mismatch) and resolve media files exclusively from authoritative DB `asset.file_path` via `resolve_safe_storage_path()` — ignoring untrusted `payload["file_path"]`.
2. **Error Sanitization & Concurrency:** `worker_service.py` defaults `MAX_CONCURRENT_JOBS` to `1` (capped `<=2`) for 8 GB RAM hardware stability and stores sanitized error summaries without leaking full Windows host paths in `error_message` or SSE payloads.
3. **Unique Temp Audio Files:** `engines/transcription/preprocessing/audio_extractor.py` now writes WAV files to UUID-unique paths in `STORAGE_TEMPORARY`.
4. **Fake AI Transcript Removal:** `TranscriptionEngine` no longer falls back silently to `DeterministicFallbackProvider`; unavailable Whisper models raise `TranscriptionUnavailableError`, and `DeterministicFallbackProvider` refuses execution unless `explicit_demo=True` (explicitly tagging any test output with `"is_synthetic_demo": True`, `"provider": "synthetic-demo-only"`). Candidate scoring labels heuristic fallback explicitly as `"analysis_mode": "rule_based_heuristic"`.
