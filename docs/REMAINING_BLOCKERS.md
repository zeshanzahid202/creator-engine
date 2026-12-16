# Creator Engine — Final Remaining Blockers (`docs/REMAINING_BLOCKERS.md`)

**Audit Date:** **2026-12-16 (`Creator Engine v1.0.0-RC.2`)**  
**Resolved Since `v1.0.0-RC.1`:**
- Completed **Image Studio** (OpenCV/WEBP/GrabCut/SceneGraph bridge), **Smart Clipping Studio UI/Batch**, **Animation Studio MVP** (keyframes + WebM render), **Creator Analytics** (real SQL + CSV), **ProviderRegistry v1.2.0** (session settings, probe, brief/voice, SSE stream), and **Modular AI Video / Publishing Calendar** fail-closed hubs.
- Resolved PyJWT 48B `InsecureKeyLengthWarning` & `ResourceWarning` (`0` pytest warnings), added headless Chrome Playwright E2E smoke test inside pytest, fixed `step={0.01}` Clipping bug, `IndexSizeError` SVG animation wrap bug, and nested `.ce-card` CSS grid overflows (`0` live console errors).
- Created [`docker/Dockerfile.lgpl-ffmpeg`](../docker/Dockerfile.lgpl-ffmpeg), [`scripts/audit_third_party_notices.py`](../scripts/audit_third_party_notices.py) (catching & disclosing `PyAV` `libx264`/`libx265` DLLs), `/api/v1/health/media-license`, and [`docs/FOUNDER_IP_ASSIGNMENT_DEED_DRAFT.md`](FOUNDER_IP_ASSIGNMENT_DEED_DRAFT.md).

---

## Prioritized Active Blockers Before Commercial Distribution or Acquisition Closing

| ID | Priority | Exact Unresolved Blocker | Evidence / Component | Commercial / Technical Impact | Exact Owner / Buyer Action Required |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **`CB-05`** | **`P0`** | **Unexecuted Founder IP Assignment Deed & Entity Authority** | [`FOUNDER_IP_ASSIGNMENT_DEED_DRAFT.md`](FOUNDER_IP_ASSIGNMENT_DEED_DRAFT.md) is **UNSIGNED DRAFT** (`aa68e00..HEAD`) | Blocks legal ownership conveyance to institutional buyers | Founder + IP counsel must execute Deed, attach identity/entity authority docs, & sign APA Schedule B exclusions (`UniEraX`, `Business OS`, `OneCity`, `Q-SAFE`, `AIX-500`). |
| **`CB-01 / CB-02`** | **`P0`** | **Live Linux CI Verification of LGPL FFmpeg Container & Codec Patent Advice** | [`docker/Dockerfile.lgpl-ffmpeg`](../docker/Dockerfile.lgpl-ffmpeg) ready (`--disable-gpl --disable-nonfree`); dev host runs GPLv3 `ffmpeg` (`excluded`) | Host binary cannot ship; buyer container CI needed; H.264/HEVC/AAC require patent check | Run Docker build in buyer CI (`MEDIA_REQUIRE_LGPL=true`), verify WebM `VP9/Opus`, & obtain counsel sign-off on codec patents. |
| **`CB-03`** | **`P0`** | **Counsel Review of Bundled Python Native Media DLLs** | [`SBOM_MEDIA_RUNTIME.cdx.json`](../SBOM_MEDIA_RUNTIME.cdx.json) flags `av` wheel `libx264`/`libx265` GPL DLLs + `cv2` LGPL DLL + `ctranslate2` vendor DLLs | Prevents unintentional GPL taint in frozen images | Keep unused `av` & optional `faster-whisper`/`ctranslate2` out of minimal deliverable images; preserve `THIRD_PARTY_NOTICES.md`. |
| **`GAP-05`** | **`P1`** | **Unconfigured Outbound Email DNS (`SPF/DKIM/DMARC`), Physical Address & CA Tax/FX** | `0` messages sent | Blocks cold Wave-1 email outreach & Pakistani wire FX clearance | Set up sending domain DNS, postal address, & chartered accountant guidance (`Section 154A` vs capital IP + `SBP Form R`). |
| **`GAP-04`** | **`P1`** | **Pre-Revenue Validation (`$0 ARR`, Offline AI Models/OAuth Unconnected)** | `FINAL_COMMERCIAL_READINESS.md` | Depresses valuation multiples (`$35K–$140K` range vs revenue multiples) | Optionally close `2–5` pilot accounts or configure live buyer `GEMINI_API_KEY` / Ollama / OAuth creds during buyer DD. |
| **`GAP-06`** | **`P1`** | **Single-Node SQLite & Synchronous API Render Ceiling** | Verified single-node `8 GB` local runtime | Limits concurrent multi-tenant SaaS scale | Point buyer Postgres `DATABASE_URL`, S3 storage adapter, & Celery/Redis worker queue (`2–4` wks buyer eng). |
| **`SEC-01..05`** | **`P2`** | **Multi-Pod Hardening (`>=64B` Key Enforcement, Redis Rate Limiter, Explicit CORS Headers)** | `settings.py` enforces `>=32B`; `app/main.py` CORS headers | Minor production SaaS hardening | Enforce `>=64B` prod key check, switch rate limiter to Redis, & add `Content-Disposition: attachment` on SVG renders. |
