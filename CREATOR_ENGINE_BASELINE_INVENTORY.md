# CREATOR ENGINE — BASELINE INVENTORY (DAY 1)

**Date:** December 7, 2026  
**Project Root:** `c:\Users\muhmmad zeshan zahid\OneDrive\Desktop\03-UniEraX-Creator-Engine`  
**Git Baseline Commit (`main`):** `aa68e0023763d6d4e1c83925a7d18096e138cd2e` (`aa68e00`)  
**Development Branch:** `dev/acquisition-mvp`  
**Unrelated UniEraX Projects Check:** Verified. Workspace contains **only** Creator Engine silos (`Video & AI Studio OS` + recovered `Brand Studio`). None of UniEraX's other six commercial products or internal agents exist inside this directory tree.

---

## 1. Cross-Check of Reference Documents (Pre-Execution Findings)

Before executing Day 1, all seven baseline/planning documents (`CREATOR_ENGINE_MASTER_AUDIT_REPORT.md`, `CREATOR_ENGINE_FINAL_PRODUCT_REQUIREMENTS.md`, `CREATOR_ENGINE_TECHNICAL_ARCHITECTURE.md`, `CREATOR_ENGINE_SECURITY_REMEDIATION_PLAN.md`, `CREATOR_ENGINE_PROPRIETARY_ENGINE_SPECIFICATION.md`, `CREATOR_ENGINE_30_DAY_IMPLEMENTATION_PLAN.md`, `CREATOR_ENGINE_ACQUISITION_READINESS_CHECKLIST.md`) were cross-checked:

1. **Scope Contradiction Resolved:** `CREATOR_ENGINE_30_DAY_IMPLEMENTATION_PLAN.md` scheduled deleting dead Phase 01 duplicates (`apps/api/api/`, `apps/api/core/`, `apps/api/main.py`), fixing `requirements.txt`, and removing Unsplash URLs on Day 1. Per the Day 1 Controlled Implementation Approval, **no existing application source files, manifests, or databases were modified or deleted on Day 1**; only `.gitignore`, local `.git` initialization, safe backups, and baseline deliverables were created.
2. **FFmpeg Licensing Nuance Identified:** `CREATOR_ENGINE_SECURITY_REMEDIATION_PLAN.md` (§4.1) specifies defaulting FFmpeg to LGPL `libopenh264`. However, Day 1 inspection confirmed that `opencv-python` (`cv2`) bundles `opencv_videoio_ffmpeg510_64.dll` and `PyAV` (`av`) bundles compiled FFmpeg `.pyd` bindings—meaning replacing only the system `ffmpeg.exe` binary is **not** sufficient by itself for full commercial compliance.
3. **Missing `.gitignore` Coverage Fixed:** Original `.gitignore` lacked exclusions for `*.db`, `*.db-shm`, `*.db-wal`, `apps/brand-studio/storage/`, `*.tsbuildinfo*`, `.pytest_cache/`, `_backups/`, `AUDIT_OUTPUT/`, and `apps/*/dist/`. Updated prior to `git add -A`.
4. **Test-Runner & Pytest Assumption Hazard:** `pytest` without exclusions attempts to execute `apps/api/tests/test_api_v1.py` at import time (connecting to `localhost:8000`) and walks `_backups/` if present. Baseline verification must isolate execution directories to protect original databases.

---

## 2. Workstation Toolchain & Hardware Versions

| Tool / Component | Observed Version / State | Notes |
| :--- | :--- | :--- |
| **OS** | Windows 11 Pro (Build 26300, AMD64) | Verified via `systeminfo` |
| **CPU** | Intel(R) Core(TM) i5-8350U @ 1.70GHz (4 Cores / 8 Logical) | Measured CPU load during verification: `43%–84%` |
| **RAM** | `8,035.2 MB` Total Physical / `463.4 MB` Free during load | Severe memory constraint for concurrent tools |
| **GPU** | Intel(R) UHD Graphics 620 (Integrated, no CUDA) | CPU/INT8 execution only |
| **Disk (`C:\`)** | `55,031,341,056 B` (`51.23 GB`) free (`199,750,963,200 B` used) | Verified before backup |
| **Node.js / npm** | `v24.18.1` / `11.16.0` | Includes built-in `node:sqlite` |
| **Python** | `3.14.5` (`pip 26.1.1`) | 58 packages installed globally/user site |
| **Git** | `2.56.0.windows.2` | Configured locally for `main` + `dev/acquisition-mvp` |
| **FFmpeg / FFprobe** | `N-128227-g4811625b5f-20261031` | Built with `--enable-gpl --enable-version3` |
| **Docker / GitHub CLI / Ollama** | **Not Installed** | `where.exe docker/gh/ollama` returned empty |

---

## 3. Repository File Composition Summary

Excluding `node_modules/` (596 packages), `.git/`, `.pytest_cache/`, `__pycache__/`, and `_backups/`:
- **Total Files:** **274 files** (`6,910,837 bytes` / `6.59 MB`)
- **Application Source Code:** 174 code files (`23,369 LOC`) across `apps/`, `engines/`, `packages/`, `database/`, `scripts/`, `tests/`
- **Pre-existing Vite `dist/` Outputs:** 9 files (`1,572,938 bytes` across `apps/website/dist`, `apps/dashboard/dist`, `apps/brand-studio/client/dist`)
- **Database Files:** 5 files (`942,080 bytes` total across 2 active silos + 1 test artifact)
- **Prior Audit Logs (`AUDIT_OUTPUT/`):** 14 files
- **Documentation & Licenses:** 25 files (`README.md`, `FEATURE_INVENTORY.md`, `KNOWN_ISSUES.md`, `docs/*.md`, `DATA-PLAN.md`, `licenses/ATTRIBUTION.md`)

---

## 4. Database Inventory & SHA-256 Checksums

| File Path | Size (Bytes) | SHA-256 Checksum | Purpose / Contents |
| :--- | :---: | :--- | :--- |
| `storage/unierax.db` | 405,504 | `425747f6da5380ac1a3a943e6eeaa9d3c37a30d755a86d4c4c3196492ed25f26` | Video OS SQLite DB (26 tables; test/seed rows in 9 tables) |
| `storage/temporary/audit_isolated_test.db` | 417,792 | `11ffdd33c5a89d2e392fc8904aa5adcc98481c85b6a8f950e6a78c2d584d0f92` | Prior audit artifact DB |
| `apps/brand-studio/app.db` | 86,016 | `99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d` | Brand Studio SQLite DB (15 tables; 1 workspace, 1 member, 6 templates) |
| `apps/brand-studio/app.db-shm` | 32,768 | `fd4c9fda9cd3f9ae7c962b0ddf37232294d55580e1aa165aa06129b8549389eb` | SQLite WAL shared memory |
| `apps/brand-studio/app.db-wal` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | SQLite WAL file (empty) |

---

## 5. Key Configuration, Manifest & Source Checksums (SHA-256)

| File Path | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `package.json` | 1,590 | `e9b8f12066d40c1c0c31d4f458dafcdc91b3fff5c90d904ca3e96c749d1f25f3` |
| `.env.example` | 1,113 | `24b9c344ae3d007f5bae6c959c217ec7e9eeb48892b52c7947a9107fd7ffa69f` |
| `README.md` | 1,523 | `77c91aaa8d084b2f074e57ebe952d5706852f7c203515d7dd44fabb1d2ab4398` |
| `licenses/ATTRIBUTION.md` | 1,724 | `b7a3e01defc535b06850f5c56a2188ade0c4203bc0cb0348da7f132f8ade32e5` |
| `apps/api/requirements.txt` | 173 | `6226435c497380e7bae55d268c64d285684d107e2ee4b18ea50fc87d2fc801b6` |
| `apps/api/app/main.py` | 3,494 | `7c76e4eca3bbc36e970a95607d8d7de0876b34274808ad513095636da3483395` |
| `apps/api/app/config/settings.py` | 1,904 | `1e73190b4629422f58bbf9d7f710eb1ca17ace223394a048cb0498862b7af2d9` |
| `apps/api/app/core/auth.py` | 2,611 | `936481170a0e1e9634ef335da685376b1441aa5b9a55587aa63ee014cf1c344a` |
| `apps/api/app/core/dependencies.py` | 4,075 | `3e1f0f23ba37335ffe0335f6e91366bd08b467defe4a4ea31f7f254b6b23a983` |
| `apps/api/app/api/v1/endpoints/auth.py` | 7,817 | `400ba3755e8e0a0a16876346b1fce8848992047c586c583bc8d971682550a1a0` |
| `apps/api/app/api/v1/endpoints/media_and_jobs.py` | 29,653 | `be23eaf490f046662cc4948db549acec5cab4e598f8bb377bdad5ec139a2d330` |
| `apps/api/app/api/v1/endpoints/clipping.py` | 13,355 | `ed6ae9251baed4b5b133e7efe6bef03e4bb8190feb703b1e442d0d7e67c6b280` |
| `apps/worker/main.py` | 848 | `28930550c6712c8e302312f4ec5c4e384905147c397d66867fdda8fe7c9f9aaf` |
| `apps/worker/services/worker_service.py` | 9,465 | `51a6e566ad7f090b793cef9786ac98a65e1c248fc6b469799f45b83103725083` |
| `engines/rendering/utils/ffmpeg_base.py` | 5,214 | `c587bc9a079186db2ee140d7733f4120b10ab25fcdaac64e77b86f564451ae70` |
| `engines/rendering/reframing/converter.py` | 3,891 | `14a583e5a99e9f191b9e036b41f7036744b6705525628fa8c74623482c950f19` |
| `engines/transcription/__init__.py` | 2,238 | `bda4bcaca0f5d07812b03c9297cac154ba8b6c6263a474929ba7e5d6de036a1a` |
| `engines/transcription/providers/faster_whisper_provider.py` | 4,028 | `b97284233dde2e9d66aecef5718cadc413deb1fb5ceced6d54611766fb090fa8` |
| `engines/orchestration/ai_pipeline.py` | 5,262 | `086156bf53fb3f84e9dd8160d4eba072e261a2184aac943d7be1d74602593e70` |
| `apps/dashboard/package.json` | 426 | `e82efdf73d1d547c1717b8c57ef0f7d1b43f52a5082f54f84ddda42c110cfe39` |
| `apps/dashboard/src/App.jsx` | 3,808 | `bdb905909dc51532265ead5146535f7920af922015737513db124f2aae08c609` |
| `apps/dashboard/src/services/apiClient.js` | 3,312 | `2654dbd15e6b457028520f06366df3ef5e8958f9a9132adea5058f1a1e7483a5` |
| `apps/website/package.json` | 387 | `f794803f1061aac2b534e1016d7856c6638c40fc738ec1d4efc987346d9d777a` |
| `apps/brand-studio/package.json` | 1,240 | `5b2f520e5110a8d57afc15750964ae344b8c201c0bde6e9eca78824cbb8c0b8a` |
| `apps/brand-studio/DATA-PLAN.md` | 7,644 | `f31497113cca8d1ba405bda0e4aff17b34f11b2be0cb5ef447dc7b2c4c5982e5` |
| `apps/brand-studio/sdk/index.ts` | 3,579 | `f84af75a5e1091861acbcd1e689fa7e22ebf4164fbca156ea95742bc6c02cfcb` |
| `apps/brand-studio/server/src/server.ts` | 3,275 | `8602ab7a6b283ac85ffc57496c0820776e3c3620b725f71f90eef8da9f889e94` |
| `apps/brand-studio/server/src/schema.ts` | 6,746 | `fd1bf8955b045315543e5be3a0fab62871f64c6dd6e724348f8013de2f34c76b` |
| `apps/brand-studio/server/src/actions.ts` | 88,026 | `80d4f2b79a1d27d44a63cc9cac64117a0bf499f7d8890fe31a0920722bece948` |
| `apps/brand-studio/client/src/App.tsx` | 49,912 | `9f7a19e12cc27804923206c54014b1c68da2ac13d99eed40b107fa43165d06ac` |
| `apps/brand-studio/client/src/scene.ts` | 6,985 | `bb287d345e1cef63241e581f7f387f691158a456a05a214fcdfac4a4271c3359` |
| `apps/brand-studio/client/src/DesignStudio.tsx` | 32,149 | `d364849b2a545066f43b8a431a11d5430c4505ccd090beded82d567eecd401e4` |
| `apps/brand-studio/client/src/WritingStudio.tsx` | 13,777 | `c7f9d44aa487c0ef431390c3db630aff0ec73277773d1e51f1742dd98e7a6328` |
| `database/migrations/001_initial_schema.sql` | 16,617 | `c0fa7c497e70c005356bbf8ce314a2790d88cba27900588002316cc1604a9c23` |
| `database/migrations/002_rls_policies.sql` | 6,147 | `1a37f8d0151c41e906365aaecce2a49fcab8a15d743301d7ee1cf805c7ad7e50` |
| `database/migrations/003_video_processing.sql` | 1,143 | `d86d9801523f489ddccf05620c6b8cd1bea64a922ce74f7dcc2b5ddbef8fd57c` |
| `database/migrations/004_ai_clipping.sql` | 2,239 | `4435ad76735b99ae790d41a20e85ed7d53191013f335979cacd99bcff7aa1d64` |

*(Full 263-file manifest with per-file SHA-256 hashes is persisted in `_backups/day01_baseline_20261207/BACKUP_MANIFEST.json`.)*

---

## 6. Environment Variables (Names Only) & Reproducible Startup Investigation

### 6.1 Environment Variables Referenced
- **Root / FastAPI / Worker:** `APP_ENV`, `DEBUG`, `PROJECT_NAME`, `VERSION`, `SECRET_KEY`, `API_HOST`, `API_PORT`, `ALLOWED_ORIGINS`, `CORS_ORIGINS`, `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `MEDIA_STORAGE_ROOT`, `STORAGE_LOCAL_ROOT`, `STORAGE_UPLOADS`, `STORAGE_PREVIEWS`, `STORAGE_EXPORTS`, `STORAGE_TEMPORARY`, `RATE_LIMIT_PER_MINUTE`, `AUTH_ALLOW_LOCAL_DEV_BYPASS`, `MAX_UPLOAD_SIZE_BYTES`, `ENABLE_LOCAL_WHISPER`, `WHISPER_MODEL_SIZE`, `ENABLE_LOCAL_OLLAMA`, `OLLAMA_BASE_URL`, `ENABLE_OPENCV_TRACKING`, `MAX_CONCURRENT_JOBS`.
- **Frontends / Brand Studio:** `VITE_API_URL`, `VITE_API_ORIGIN`, `PORT`, `DATABASE_PATH`, `BLOBS_DIR`.
- **Current `.env` Status:** No `.env`, `apps/api/.env`, or `apps/brand-studio/.env` file exists on disk.

### 6.2 Dangling `@hatch/space-sdk` Junction Investigation (No Modification Performed)
- **Observed Target:** `apps/brand-studio/node_modules/@hatch/space-sdk` is a Windows NTFS Junction (`LinkType: Junction`) targeting:  
  `C:\Users\muhmmad zeshan zahid\OneDrive\Desktop\UniEraX\03-UniEraX-Creator-Engine\apps\brand-studio\sdk`
- **Why It Breaks:** The workspace folder was moved out of `Desktop\UniEraX\` to `Desktop\03-UniEraX-Creator-Engine\`, leaving the junction dangling. Both `tsc --noEmit`, `vite build`, and `tsx server/src/server.ts` fail immediately resolving `@hatch/space-sdk`.
- **Safest Planned Recovery Procedure (Deferred Until Day 2 & IP Risk Sign-Off):**
  1. Do **not** run `npm install` blindly if offline/PKR 0 constraints apply; simply remove the dangling junction directory (`rmdir` on the junction point only, keeping `apps/brand-studio/sdk/` intact).
  2. Replace `@hatch/space-sdk` imports with `@creator-engine/runtime-sdk` (or TypeScript `paths` + Vite `resolve.alias` pointing directly to `./sdk`) once Hatch origin ownership risk is formally accepted/archived by the founder.

### 6.3 Exact Isolated Local Startup Commands
- **Website (isolated port to avoid local port 3000 conflict):** `npm --prefix apps/website run dev -- --port 3010`
- **Dashboard:** `npm --prefix apps/dashboard run dev` (`:3001`)
- **API (isolated DB/storage CWD):** Set `DATABASE_URL=sqlite+aiosqlite:///./audit_api.db`, `PYTHONPATH=<repo>;<repo>\apps\api`, run from scratch CWD: `python -m uvicorn app.main:app --host 127.0.0.1 --port 8011`
- **Standalone Worker (isolated CWD):** `python -m apps.worker.main`
- **Brand Studio (currently broken at baseline due to junction):** `npm --prefix apps/brand-studio run start`
