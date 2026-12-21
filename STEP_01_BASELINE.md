# STEP 01 — Baseline Truth, Preservation & Execution Memory

**Step:** 01 — Establish truth, preserve work, and initialize execution memory  
**Status:** `REVIEW REQUIRED` (awaiting founder `APPROVE STEP 02`)  
**Previous Approval:** N/A (initial step)  
**Date:** 2026-12-21  
**Branch / HEAD:** `dev/acquisition-mvp` @ `4e9c4bf217bde8775f6b34d4ee0a61736cfded05`  
**Expenditure:** PKR 0  

---

## 1. Repository & Environment Truth

| Item | Verified Value |
| :--- | :--- |
| **Branch / HEAD** | `dev/acquisition-mvp` @ `4e9c4bf` (clean working tree prior to Step 01 docs) |
| **Pre-Phase-01 Checkpoint** | `243309f` (tag: `checkpoint/pre-phase01-stabilization`) |
| **Python Runtime** | `Python 3.14.5` |
| **Node / npm** | `v24.18.1` / `npm 11.16.0` |
| **FFmpeg Runtime** | `N-128227-g4811625b5f-20261031` (`--enable-gpl --enable-version3`) |
| **OpenAPI Surface** | `182` paths, `201` operations across `30` tags ([`openapi_sdk_inventory.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/audit_evidence/step-01/openapi_sdk_inventory.json)) |
| **TypeScript SDK** | `138` methods on `CreatorEngineClient` (`packages/sdk/src/index.ts`) |
| **Authoritative Font Engine** | `engines/media/font_library.py` (`engines/media/typevault.py` is its store-scoped facade) |
| **Authoritative Studio Shell** | `apps/studio/src/App.tsx` (16 numbered modules + Project Launcher; `atelier2/` and `prototypes/` are unused prototype shells) |
| **Quarantined Legacy Code** | `apps/brand-studio/` and `_quarantine/` (excluded from release builds by `scripts/build_release_rc.py`) |

---

## 2. Protected Data & Secret Posture

- **Protected DB SHA-256 Checksums (verified unmodified):**
  - `storage/unierax.db`: `425747F6DA5380AC1A3A943E6EEAA9D3C37A30D755A86D4C4C3196492ED25F26`
  - `apps/brand-studio/app.db`: `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`
- **`.env.example`:** Verified template-only (`SECRET_KEY` placeholder, empty API keys, `MEDIA_ALLOW_GPL_CODECS=false`, `MEDIA_REQUIRE_LGPL=false`). No raw credentials in repo or logs.
- **Historical Keys Warning:** Any API keys previously shared in prior chat sessions must be treated as exposed and rotated by the owner before entering into the local encrypted vault.

---

## 3. Baseline Test, Build & UX Summary

| Check | Result | Notes |
| :--- | :--- | :--- |
| `python -m pytest -v --tb=short` | **82 passed, 1 skipped, 0 failed** | `test_api_v1_live` skipped (requires live server on `:8000`) |
| `npm run typecheck:studio` | **0 errors** | Studio + 4 workspace packages (`shared-contracts`, `scene-engine`, `brand-engine`, `sdk`) |
| `node scripts/test-runner.js` | **93 passed, 0 failed** | 1 `[WARN]` because `localhost:8000` was not running |
| `node tests/test_ts_contracts.mjs` | **Passed** | `SceneGraph v1.0`, `BrandDNA v1.0`, OpenReel snapping/timeline |
| `npm run build:studio` / `website` / `dashboard` | **All 3 Passed** | Verified on `4e9c4bf` |
| Live Playwright QA (Edge) | **Passed** | [`audit_evidence/phase01_screenshots/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/audit_evidence/phase01_screenshots/) — 0 HTTP 404s, 0 JS errors |
| Real Media Exports | **Passed** | [`audit_evidence/phase01_media/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/audit_evidence/phase01_media/) — `composed_timeline.webm` (`vp9`+`opus`, `720x1280`), `mastered_audio.wav` |

---

## 4. Prioritized Blockers & Gaps Carried Into Step 02+

1. **P1 — FFmpeg GPLv3 & PyAV DLLs vs Commercial Distribution:** Host FFmpeg (`N-128227`) is GPLv3 and PyAV (`av`) bundles `libx264`/`libx265` DLLs; an audited LGPL FFmpeg build and counsel review are required before commercial redistribution.
2. **P1 — Studio Independence & Persistence Gaps:** Video Studio multi-track timeline is not yet persisted in SQLite (`timelines` table); Animation Studio still couples to an existing `SceneDocument`.
3. **P2 — External Credentials & OAuth:** 7 cloud AI/media keys + ComfyUI/Veo/Runway + 5 social OAuth integrations remain unconfigured (`BLOCKED EXTERNAL`); Pexels is policy-locked.
4. **P2 — Developer Platform Gaps:** ~63 of 201 OpenAPI operations unwrapped in TS SDK; Python SDK, CLI, signed webhooks, and plugin API are `MISSING` (planned Step 27).

---

## 5. Step 01 Artifacts Created (Docs/Evidence Only)

- [`docs/MASTER_EXECUTION_TRACKER.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/MASTER_EXECUTION_TRACKER.md)
- [`docs/PRODUCT_FEATURE_MATRIX.csv`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/PRODUCT_FEATURE_MATRIX.csv)
- [`docs/architecture/DECISIONS.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/architecture/DECISIONS.md)
- [`audit_evidence/step-01/README.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/audit_evidence/step-01/README.md)
- [`audit_evidence/step-01/openapi_sdk_inventory.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/audit_evidence/step-01/openapi_sdk_inventory.json)
- [`audit_evidence/step-01/baseline_test_summary.txt`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/audit_evidence/step-01/baseline_test_summary.txt)
- [`STEP_01_BASELINE.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/STEP_01_BASELINE.md)
