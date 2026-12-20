# Performance & Security Audit Report

**Audit Date:** 2026-12-20  
**Sources:** Live execution of `tests/benchmarks/run_benchmarks.py`, Playwright startup probe, Vite build outputs, and static/runtime security inspection.

---

## 1. Measured Performance Benchmarks

### 1.1 Backend Startup, Database & Rendering (`tests/benchmarks/run_benchmarks.py`)
| Metric | Measured Value | Notes |
| :--- | ---: | :--- |
| **Cold API Import (`app.main`)** | **15,708.69 ms** (15.71 s) | Heavy Python imports (FastAPI, SQLAlchemy, OpenCV, NumPy) |
| **Live Uvicorn API Startup** | **11.20 s** | Measured until `GET /api/v1/health` returned 200 OK |
| **SQLite Schema DDL** | **1,963.94 ms** | Isolated SQLite schema initialization |
| **SQLite Insert (200 rows)** | **71.14 ms** | ~0.36 ms/row |
| **SQLite Select (100 scenes)** | **11.33 ms** | Indexed workspace query |
| **SceneGraph Reflow (400 ops)** | **1,307.53 ms** (**3.27 ms/op**) | Deterministic Python reflow solver |
| **QualityGate (100 ops)** | **176.54 ms** (**1.77 ms/op**) | 9 deterministic BrandDNA checks |
| **Render SVG** | **54.85 ms** (1,784 B) | Clean-room vector serializer |
| **Render PNG** | **286.41 ms** (43,728 B) | Rasterizer |
| **Render PDF** | **129.92 ms** (66,331 B) | Vector/raster PDF compiler |
| **Export ZIP Package** | **80.11 ms** (86,407 B) | Multi-format bundle |
| **Render Peak Traced Memory** | **10.64 MB** | `tracemalloc` peak during creative rendering |
| **Audio WAV Processing** | **274.95 ms** (282,318 B) | `process_audio_wav` DSP chain |

### 1.2 Frontend Bundle Sizes & Build Times
| Application | Build Time | JS Chunks | Largest JS Chunk | Total JS | Total CSS |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `apps/studio` | 38.38 s | 35 | `733.84 kB` (`iconify-lucide-data`, >500 kB Vite warning) | `2,157.24 kB` | `29.98 kB` |
| `apps/dashboard` | 27.36 s | 25 | `405.74 kB` (`ContentPlanner`) | `830.14 kB` | `51.78 kB` |
| `apps/website` | 18.55 s | 1 | `284.40 kB` | `284.40 kB` | `32.32 kB` |
| **Windows NSIS Installer** | Prebuilt | 1 `.exe` | `103,346,844 B` (~98.56 MB) | — | — |

---

## 2. Security & Licensing Audit

### 2.1 Authentication, Authorization & Rate Limiting
- **JWT Auth (`apps/api/app/core/auth.py`):** PyJWT-backed bearer tokens; `settings.validate_auth_config()` runs on startup.
- **Multi-Tenant RBAC:** Workspace membership & role checks (`owner`, `admin`, `editor`) enforced across endpoints (`get_user_workspace_role`), plus `active_request_registry` ownership checks for AI request cancellation.
- **Rate Limiting (`apps/api/app/core/rate_limit.py`):** Bounded sliding-window in-memory limiter (`max_keys=10,000` to prevent OOM on 8 GB hosts) with separate buckets (`auth: 40/60s`, `providers_live: 45/60s`, `external_assets: 45/60s`, `upload_import: 60/60s`, `heavy_render: 60/60s`, `default: 600/60s`).

### 2.2 Credential Vault & Secret Hygiene
- **Encrypted Vault (`engines/intelligence/vault.py`):** Stores provider API keys in `storage/providers/vault.enc` encrypted with **Fernet (AES-128-CBC + HMAC-SHA256)**.
- **Secret Redaction:** `redact_secrets()` applied in validation exception handlers (`apps/api/app/main.py`) and `mask_secret()` ensures raw keys are never returned to the frontend or logged.
- **Finding:** Vault `.vault.key` is stored alongside `vault.enc` on disk unless `PROVIDER_VAULT_KEY` env var is supplied (standard local-first tradeoff; acceptable for desktop, should use OS keychain in future).

### 2.3 File Handling, SSRF & Database Integrity
- **Path Traversal & Windows Hardening (`apps/api/app/core/storage_security.py`):** `resolve_safe_storage_path()` blocks `..` traversal, null bytes, Windows Alternate Data Streams (`:`), and Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1-9`, `LPT1-9`), and enforces `os.path.commonpath()` containment.
- **Upload Magic-Byte Validation:** `validate_video_magic_bytes()` and `validate_image_magic_bytes()` reject executable headers (`MZ`, `\x7fELF`, `#!`, `<?php`, `<html`, `<script`, `<svg` for raster endpoints).
- **SSRF & SVG Sanitization (`engines/security/guards.py`):** `validate_public_http_url()` and `sanitize_svg_bytes()` guard external fetches and SVG imports.

### 2.4 Electron Desktop Security & Licensing Risks
- **Electron (`apps/desktop/src/main.cjs`):** Hardened with `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`, isolated `userData` SQLite DB (`creator_desktop.db`), and `requestSingleInstanceLock()`.
- **Critical License Risk (GPLv3 FFmpeg):** The host FFmpeg binary (`ffmpeg-N-128227-g4811625b5f-win64-gpl`) is built with `--enable-gpl --enable-version3`, which conflicts with `README.md` / `DEPLOYMENT.md` LGPL FFmpeg distribution policy.
- **Quarantined Module:** `apps/brand-studio` (Hatch-origin) remains in the repository tree (`5,626` LOC) though marked quarantined and excluded from release builds.
