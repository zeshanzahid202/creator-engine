# Creator Engine — Acquisition Readiness Gap Analysis (`docs` & Commercial Blockers)

**Assessment Date:** 2026-12-15  
**Target Transaction:** Strategic IP & Software Asset Acquisition  
**Baseline:** `Creator Engine v1.0.0-RC.1` (`dev/acquisition-mvp`, commit `f79d47f`)

---

## 1. Prioritized Gap Register (Ordered by Acquisition Impact)

| Rank | Gap / Blocker | Severity | Impact on Buyer Confidence | Valuation Impact | Resolution Effort | Required Engineering / Legal Actions | ROI Before Outreach |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| **1** | **Unverified / Unresolved FFmpeg GPLv3 Host Binary & Codec Patents (`CB-01`, `CB-02`)** | **Critical** | **Deal-Blocker** (corporate counsel blocks commercial M&A if GPL taint or unclear patent scope exists) | `-25% to -40%` (or total deal pass by Tier-A buyers) | **Low-Moderate** (1–3 days eng + legal memo) | Verify & test an audited **LGPLv2.1+ FFmpeg binary** with `MEDIA_REQUIRE_LGPL=true`, publish `VP9+Opus` WebM default policy memo, and state explicitly that H.264/AAC MP4 uses customer-supplied codecs/licensing. | **HIGHEST ROI** *(mandatory before sending DD room)* |
| **2** | **Formal Founder IP Assignment & Clean Provenance Deed (`CB-05`)** | **Critical** | **Deal-Blocker** (M&A counsel requires clean chain-of-title because Git baseline began `aa68e00`) | Prevents closing institutional APA | **Low** (legal template execution + corporate docs) | Execute formal Founder -> Transfer Entity IP Assignment Deed, contractor zero-claims declaration, and verify white-label toggle removes `UniEraX` strings cleanly. | **HIGHEST ROI** *(zero code risk, unlocks legal close)* |
| **3** | **Zero Revenue & Unvalidated External Customer Demand (`$0 ARR`)** | **High** | **High Friction** (forces asset-cost pricing instead of SaaS/ARR multiple pricing; disqualifies `Acquire.com` & Tier-D HoldCos) | Caps unvalidated offers at `$35K–$95K` instead of `$150K–$300K+` | **Medium-High** (2–6 weeks GTM pilot push) | Secure **2–5 verified design-partner/agency beta pilots** or LOIs/case studies proving customers actively generate campaigns & export assets (even `$1K–$3K MRR` transforms deal comps). | **VERY HIGH ROI** *(largest upside multiplier)* |
| **4** | **Python Wheel Native Media DLL Review (`CB-03`)** | **High** | Moderate-High (M&A security/legal SBOM review flags `av` & `opencv-python` embedded FFmpeg DLLs) | `-10%` escrowed holdback risk | **Low** (1–2 days wheel inspection) | Audit exact wheel build configs (`opencv-python-headless` vs full, `PyAV` binary LGPL vs GPL flags) or make video decode rely cleanly on CLI `FFMPEG_PATH` + NumPy/Pillow where needed. | **HIGH ROI** |
| **5** | **Quarantined Legacy `apps/brand-studio/` Presence in Repo (`CB-04`)** | **Medium-High** | Moderate (creates perception noise if buyer sees Hatch references anywhere in repository tree) | `-5% to -10%` perception friction | **Very Low** (1 hr repo branch hygiene) | Clean-room RC ZIP already excludes `apps/brand-studio/` (`36` excluded files); optionally move legacy archive to separate private archival repo prior to buyer Stage-3 Git access. | **HIGH ROI** |
| **6** | **Synchronous Batch & Video Composition Loop Scaling** | **Medium** | Moderate (SaaS buyers verify how 50 concurrent batch/video jobs queue without blocking FastAPI workers) | `-5% to -10%` buyer engineering discount | **Low-Medium** (3–5 days engineering) | Extract `POST /batch/execute` and `POST /media/compose-timeline` into async queue workers (Celery/ARQ/Redis) alongside existing `apps/worker` pattern. | **MEDIUM-HIGH ROI** |
| **7** | **Playwright Real-Browser CI Binary Missing Offline (`CB-07`)** | **Low-Medium** | Low-Moderate (CI buyers want zero-manual browser smoke tests) | Minimal | **Low** (<1 day in CI) | Document/enable GitHub Actions CI step installing Playwright Chromium + headless UI smoke spec covering `Restore JSON` upload & canvas export. | **MEDIUM ROI** |
| **8** | **Interactive Image Pixel Editing & Advanced Keyframe Animation** | **Low** | Low if accurately scoped (`FINAL_PRODUCT_AUDIT.md` marks `Image Studio` partial) | Minimal *if never overstated* | **High** (out of Day 8–10 scope) | **Do NOT build Photoshop/After Effects clones.** Keep scope disciplined on Brand-Governed Creative Automation, Batch DAG, and Reflow. | **DO NOT CHASE** |

---

## 2. Highest-ROI Pre-Outreach Sequence (Before Contacting Tier-A Buyers)
1. **Immediate (Days 9–10, PKR 0):** Swap/test audited LGPL FFmpeg (`CB-01`), audit `av`/`opencv` wheels (`CB-03`), draft Founder IP Assignment schedule (`CB-05`), and record a crisp **3-minute sanitized buyer product demo video** showing Scenarios A–D live.
2. **High-Leverage Pre-Outreach Optional Boost (Weeks 2–4):** Convert 2–3 digital agencies or SaaS peers into **documented design partners / pilot users** with signed testimonial/usage telemetry. Approaching `Frontify`, `Papirfly`, `Cloudinary`, `Abyssale`, or `Vendasta` with both clean legal title **and** pilot validation materially shifts negotiations from a `$35K–$75K` code purchase toward `$125K–$250K+` strategic tuck-in territory.
