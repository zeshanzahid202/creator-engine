# Creator Engine — Master Buyer Due Diligence Questionnaire (`docs/BUYER_DUE_DILIGENCE_FAQ.md`)

**Prepared:** 2026-12-16 (`Creator Engine v1.0.0-RC.1`)  
**Scope:** **78 evidence-backed Q&As** spanning Product (`Q1–Q13`), Technology (`Q14–Q28`), Security (`Q29–Q40`), Intellectual Property & Licensing (`Q41–Q53`), Operations & Scalability (`Q54–Q65`), and Commercial & Transaction (`Q66–Q78`). Every answer states verified repository evidence and explicit known limitations without exaggeration.

---

## Section 1: Product Capabilities & Scope (`Q1–Q13`)

1. **Q: What does Creator Engine actually do today?**  
   **A:** It is an integrated, brand-governed creative automation platform combining a machine-readable `BrandDNA v1.0` governance engine, a deterministic `SceneGraph v1.0` multi-format layout canvas, a 7-step production Workflow DAG, CSV/JSON batch asset generation, structured marketing writing, WAV audio processing, WebM video composition, and RBAC review workflows inside clean-room `apps/studio` + FastAPI `apps/api`. *(Evidence: `docs/VERIFIED_PRODUCT_CAPABILITIES.md`)*
2. **Q: Which creative studios are genuinely operational end-to-end?**  
   **A:** **9 clean-room studios** live in `apps/studio`: Design Studio, Brand Studio, Campaign Studio, Writing Studio, Asset Library, Video Studio (WebM composer/trim/reframe), Audio Studio (WAV/waveform), AI Automation Studio (Workflows & Batch), and Collaboration & Review Studio. *(Verified `2026-12-16`.)*
3. **Q: Which modules are only partially implemented?**  
   **A:** **3 modules:** `Image Studio` (OpenCV/PIL backend image ops without interactive pixel-brush UI), `Smart Clipping Studio` (RBAC-hardened `/api/v1/clipping/*` backend exists without a clean-room tab inside `apps/studio`), and `Creator Analytics` (`UsageEvent` server counts vs legacy static charts in `apps/dashboard`).
4. **Q: Which proposed modules are NOT implemented at all?**  
   **A:** **3 modules:** `AI Video Studio` (text-to-video diffusion), `Animation Studio` (keyframe motion timelines), and live OAuth `Publishing Studio` (`MultiPublishing.jsx` is a legacy mock UI without live Meta/TikTok/LinkedIn APIs).
5. **Q: Does One-Click Campaign Factory genuinely work end-to-end?**  
   **A:** **Yes for governed multi-channel marketing packs (`POST /api/v1/campaigns/` + `/export-zip`).** A single brief produces linked `CopyDocument` and multi-ratio `SceneDocument` deliverables scored by `QualityGate` and zipped cleanly (`115.5 ms` create + `852.9 ms` ZIP verified `2026-12-16`), without generative video diffusion or direct social posting.
6. **Q: Can users upload real media and process audio/video cleanly?**  
   **A:** **Yes.** `/api/v1/media/upload` validates container magic bytes, `/api/v1/audio/*` extracts/normalizes/mixes WAV and builds 64-bin waveforms (`1.5s` verified), and `/api/v1/media/{id}/reframe` + `compose-timeline` output WebM video (`13,365` B verified).
7. **Q: What distinguishes Creator Engine from Canva, Figma, or generic LLM wrappers?**  
   **A:** Creator Engine is headless-first and **BrandDNA-governed**: `$dna.*` tokens enforce deterministic hex palettes, WCAG contrast, lexical bans, and safe zones uniformly across React canvas edits, Python batch CSV runs, SVG/PNG/PDF renders, and copy reviews — with zero paid AI keys required (`deterministic_rule_engine`).
8. **Q: Does Creator Engine support white-labeling?**  
   **A:** **Yes.** `@creator-engine/shared-contracts` (`DEFAULT_WHITE_LABEL_CONFIG`) externalizes brand names, colors, and UI strings so buyers can rebrand cleanly off UniEraX within 14–30 days.
9. **Q: Does Design Studio support undo/redo and version history?**  
   **A:** **Yes.** Canvas undo/redo works client-side and backend persists immutable `SceneRevision` snapshots restorable via `POST /api/v1/scenes/{id}/restore/{version_no}`.
10. **Q: What export file formats are verified working?**  
    **A:** SVG (`1,784` B demo), PNG (`54,448` B demo), JPEG, PDF 1.4 (`79,358` B demo), WAV (16-bit PCM), WebM (`VP9/Opus`), and Campaign/Batch SHA-256 checksummed ZIP packages.
11. **Q: Does Brand Studio still rely on legacy Hatch code (`apps/brand-studio`)?**  
    **A:** **No.** Clean-room `Brand Studio` lives in `apps/studio` + `/api/v1/brands` + `engines/quality/brand_dna.py`. Quarantined `apps/brand-studio/` (`@hatch/space-sdk`) is strictly excluded from `creator-engine-v1.0.0-RC.1.zip`.
12. **Q: Is multi-user real-time co-editing (Figma cursors) supported?**  
    **A:** **No.** Collaboration uses persistent workspace RBAC roles (`owner/admin/editor/reviewer/viewer`), `SceneRevision` versions, and structured `ReviewRequest`/`ReviewComment` approval workflows.
13. **Q: Why is there a second UI inside `apps/dashboard/`?**  
    **A:** Legacy Phase-01 interface (`apps/dashboard`, `58` files w/ `apps/website`) retains early mocked screens separated from the unified clean-room product `apps/studio/`.

---

## Section 2: Technology & Architecture (`Q14–Q28`)

14. **Q: What languages and frameworks power Creator Engine?**  
    **A:** Python `3.14.5` (`FastAPI 0.163.1`, `SQLAlchemy 2.1.9`, `Alembic 1.20.1`, `Pydantic 2.14.3`, `OpenCV 5.1.0`, `NumPy 2.5.5`, `httpx 0.28.1`) backend + React `18.3.1` / TypeScript `5.9.3` / Vite `6.x` frontend monorepo (`apps/studio` + `packages/*`).
15. **Q: How big is the actual clean-room codebase?**  
    **A:** **`148` files / `24,740 LOC`** (`19,485` Python, `3,679` TS/TSX, `628` SQL, plus JS/CSS/HTML/scripts), verified excluding dependencies and caches. *(Evidence: `docs/SOURCE_CODE_AUDIT.md`)*
16. **Q: How many REST API endpoints exist?**  
    **A:** **`80` unique OpenAPI paths / `92` HTTP operations** across `14` endpoint modules under `/api/v1/*` plus `/`, `/health`, and `/ready`.
17. **Q: How is frontend-backend schema consistency guaranteed?**  
    **A:** Both Python (`engines/reflow/scene_graph.py`, `engines/quality/brand_dna.py`) and TypeScript (`@creator-engine/scene-engine`, `@creator-engine/brand-engine`) implement identical JSON schemas validated continuously by `node tests/test_ts_contracts.mjs`.
18. **Q: How does SceneGraph reflow avoid clipped text or overlapping logos?**  
    **A:** `reflow_solver.py` executes a 5-stage deterministic solver respecting anchor pins (`pinX`, `pinY`), `preserveAspect`, `zIndex`, and per-platform `PLATFORM_SAFE_ZONES` across `1:1`, `9:16`, `16:9`, and `4:5`.
19. **Q: How are scenes rendered to PNG, SVG, and PDF without a headless Chromium browser?**  
    **A:** `engines/rendering/creative_renderer.py` serializes SceneGraph directly to XML-escaped SVG, rasterizes PNG/JPEG deterministically via NumPy/OpenCV matrices (`7.01 MB` traced RAM peak), and emits pure-Python PDF 1.4 documents.
20. **Q: Which AI providers are integrated and how are offline failures handled?**  
    **A:** `engines/intelligence/provider_registry.py` supports 4 modes: offline `deterministic` rules, local `Ollama` (`127.0.0.1:11434`), `BYOK` OpenAI-compatible, and Google `Gemini`. If a requested LLM is offline, `AIProviderUnavailableError` raises transparently unless `allow_deterministic_fallback=True`.
21. **Q: Does AI Writing work with `$0` API spend?**  
    **A:** **Yes** — via `deterministic_rule_engine` (measured `58.9 ms` response `2026-12-16`) or buyer-hosted local Ollama.
22. **Q: How does Workflow DAG fault recovery work?**  
    **A:** Each step in `WORKFLOW_DAG_STEPS` writes state into `WorkflowRun.steps_json`. `POST /api/v1/workflows/{id}/retry` resumes cleanly from the failed step without discarding prior outputs.
23. **Q: What database schema and migrations are used?**  
    **A:** **`38` SQLAlchemy ORM tables** (`39` runtime SQLite tables including `alembic_version`), managed via Alembic versions `0001_unified_core_baseline -> 0002_creative_production -> 0003_workflow_batch_automation`.
24. **Q: Does Creator Engine support PostgreSQL in addition to SQLite?**  
    **A:** **Yes.** SQLAlchemy async engine (`app/core/database.py`) and Alembic support PostgreSQL URLs; production SaaS scaling requires PostgreSQL over single-file SQLite.
25. **Q: How does the TypeScript SDK (`@creator-engine/sdk`) integrate into buyer apps?**  
    **A:** Buyers import `CreatorEngineClient` with `{ baseUrl, tokenProvider }` to drive Auth, Brands, Scenes, Reflow, Campaigns, Workflows, Batch, Audio, and Reviews over typed REST contracts.
26. **Q: What automated tests verify the system today?**  
    **A:** `48 passed, 1 skipped` pytest (API security, migrations, creative pipeline, DAG/batch, audio/video, `10/10` memory soak), `93/93` JS runner checks, `test_ts_contracts.mjs`, `5/5` strict `tsc` checks, and `scripts/create_acquisition_demo.py`.
27. **Q: What is the 1 skipped test in pytest?**  
    **A:** Headless Playwright browser smoke (`CB-07`), skipped cleanly when offline Chromium binary isn't installed (`npx playwright install chromium` enables it in buyer CI).
28. **Q: Can rendering or batch generation scale to thousands of jobs/hour immediately?**  
    **A:** **No (honest limit).** Current execution runs inside FastAPI async worker/handler tasks (`apps/worker` is embedded in lifespan for zero-broker startup). High-volume production requires wiring `apps/worker` to Redis/Celery (`2–4` weeks buyer effort).

---

## Section 3: Security & Tenant Isolation (`Q29–Q40`)

29. **Q: How are user passwords stored?**  
    **A:** RFC-9106 **Argon2id** (`m=65536`, `t=2`, `p=2`, 16-byte CSPRNG random salt, constant-time verify) inside `apps/api/app/core/auth.py`.
30. **Q: How do JWT tokens and logout revocation work?**  
    **A:** Signed with explicit `HS256`/`HS512` algorithm constraints (`verify_signature=True`), strict `exp` checks, and database-persisted `RevokedToken` (`jti`) checks on logout/validation.
31. **Q: Was the legacy `local_dev_bypass` authentication vulnerability fully removed?**  
    **A:** **Yes (Day 3).** Removed completely and regression-tested inside `tests/test_security_matrix.py`.
32. **Q: How is multi-tenant workspace isolation enforced?**  
    **A:** Every workspace-scoped route calls server-side `get_user_workspace_role(workspace_id, user, db)`, blocking cross-tenant IDOR reads/mutations across `/projects`, `/media`, `/clipping/*`, `/brands`, `/scenes`, `/campaigns`, `/workflows`, `/batch`, and `/reviews`.
33. **Q: Are all `/clipping/*` endpoints secured against IDOR?**  
    **A:** **Yes.** `_resolve_candidate_context` verifies `workspace_id` ownership before segment/candidate preview or edits.
34. **Q: How are file upload attacks and path traversal mitigated?**  
    **A:** `app/core/storage_security.py` rejects `..` / NUL bytes via `os.path.realpath()` containment (`resolve_safe_storage_path`), sanitizes filenames, verifies media container magic bytes, and explicitly blocks `MZ`, ELF, PHP, HTML, `<script>`, and `<svg>` uploads.
35. **Q: Can AI provider secrets leak via logs or API defaults?**  
    **A:** `_is_valid_secret()` rejects placeholder keys, zero secrets exist in Git history (`0` hits verified `2026-12-16`), and global exception handlers omit sensitive payloads.
36. **Q: How are FFmpeg subprocesses protected from command injection?**  
    **A:** Executed strictly as async argument lists (`create_subprocess_exec`) — never string-concatenated shells — on validated storage paths inside bounded timeouts.
37. **Q: Are there known npm dependency vulnerabilities?**  
    **A:** **No (`0` total)** per live `npm audit --json` on `2026-12-16`.
38. **Q: What security findings remain open for buyer hardening?**  
    **A:** 5 Low/Medium engineering items in `docs/SECURITY_DUE_DILIGENCE.md`: `SEC-01` (48-byte test key warning vs 64-byte prod requirement), `SEC-02` (`CORSMiddleware` `*` method/header wildcards), `SEC-03` (in-process vs Redis rate limiting), `SEC-04` (CSP isolation for rendered SVG downloads), `SEC-05` (sync batch concurrency limits).
39. **Q: Has Creator Engine passed an external third-party penetration test?**  
    **A:** **No.** Verified via internal automated security matrix (`tests/test_security_matrix.py`), static review, and `npm audit`; buyer commissioning enterprise deployment should budget standard app-sec pen-testing.
40. **Q: Do any protected personal/dev databases get shipped in release packages?**  
    **A:** **No.** `scripts/build_release_rc.py` excludes `storage/`, `*.db*`, `.env`, and `_backups/`. Clean checkout verified `has_unierax_db: False`.

---

## Section 4: Intellectual Property & Commercial Licensing (`Q41–Q53`)

41. **Q: Who owns Creator Engine's source code?**  
    **A:** Authored clean-room by the UniEraX founder across commits `aa68e00..HEAD`, **pending execution of formal written IP Assignment Deed (`CB-05`)** into the transferring entity prior to closing.
42. **Q: Are any proprietary Hatch (`@hatch/space-sdk`) files inside the acquisition release?**  
    **A:** **Zero.** `apps/brand-studio/` (`21` files) is quarantined and physically stripped from `creator-engine-v1.0.0-RC.1.zip` (`has_brand_studio: False`) and `SBOM_RELEASE_RC1.cdx.json`.
43. **Q: Does Creator Engine hold any granted patents?**  
    **A:** **No.** Value lies cleanly in copyrightable source code, schemas, test infrastructure, and documented clean-room engineering — zero unproven patent claims are made.
44. **Q: Does Creator Engine share code dependencies with other UniEraX products (`Business OS`, `OneCity`, `Q-SAFE`, `AIX-500`)?**  
    **A:** **Zero shared code dependencies.** Creator Engine operates completely standalone.
45. **Q: What is the exact licensing status of FFmpeg (`CB-01`)?**  
    **A:** Local workstation dev binary is WinGet `BtbN.FFmpeg.GPL` (`N-128227`, `GPL-3.0-or-later`). **It is NOT shipped in the release ZIP.** Buyer production builds must supply an audited `--disable-gpl --disable-nonfree` **LGPLv2.1+** FFmpeg build and run with `MEDIA_REQUIRE_LGPL=true` & `MEDIA_ALLOW_GPL_CODECS=false`.
46. **Q: How are H.264 / HEVC / AAC codec patent risks (`CB-02`) handled?**  
    **A:** Creator Engine defaults video pipelines to royalty-free **WebM (`libvpx-vp9` + `libopus`)** (`demo_vertical_9x16.webm`). Enabling H.264/AAC MP4 commercially requires buyer IP counsel review of Via LA/MPEG-LA or Cisco OpenH264 dynamic download terms.
47. **Q: What licenses govern Python media wheels (`opencv-python`, `PyAV`, `faster-whisper`)?**  
    **A:** Base API packages are MIT/BSD-3/Apache-2.0. However, `opencv-python` bundles `opencv_videoio_ffmpeg*.dll` (`LGPL/GPL` notices), `av` bundles LGPLv2.1+ libav codecs (`libvpx/libopus`), and `ctranslate2` (`faster-whisper`) carries optional vendor DLLs (`cudnn64_9.dll`/`libiomp5md.dll`) flagged in `CB-03` for container distribution counsel review.
48. **Q: What license governs `jszip` in legacy dependencies?**  
    **A:** Dual `(MIT OR GPL-3.0-or-later)` — Creator Engine formally elects **MIT** (`THIRD_PARTY_NOTICES.md`, `CB-06`).
49. **Q: Are there third-party stock images or webfont licensing traps?**  
    **A:** **No.** Unsplash hotlinks and external Google Fonts stylesheets were removed on Day 4 (`system-ui` + local procedural SVG previews).
50. **Q: How comprehensive is the Software Bill of Materials (SBOM)?**  
    **A:** CycloneDX 1.5 across `358` release components (`SBOM_RELEASE_RC1.cdx.json`), backed by `81` Python distributions, `611` Node entries, `12` media runtime entries, and `docs/THIRD_PARTY_NOTICES.md`.
51. **Q: Were any broken or outdated packages listed in `licenses/ATTRIBUTION.md` removed?**  
    **A:** **Yes.** `MediaPipe`, `WaveSurfer.js`, `Motion`, and `Fabric.js` (uninstalled phantom names from legacy templates) were audited out of verified notices on Day 4/12.
52. **Q: Can UniEraX transfer perpetual exclusive rights to Creator Engine while keeping UniEraX alive?**  
    **A:** **Yes — explicitly via Schedule A vs Schedule B exclusions** (`docs/ACQUISITION_ASSET_INVENTORY.md`), separating Creator Engine code/IP cleanly from the UniEraX parent brand and six unrelated products.
53. **Q: Why does a buyer still need legal sign-off even after switching to LGPL FFmpeg?**  
    **A:** Switching GPL->LGPL removes copyleft source disclosure triggers on proprietary app code, **but** LGPL notice/relink duties for bundled wheel DLLs (`CB-03`) and codec patent licensing (`CB-02`) remain legal questions requiring qualified IP counsel.

---

## Section 5: Operations, Installation & Performance (`Q54–Q65`)

54. **Q: Has clean installation from the packaged archive actually been tested?**  
    **A:** **Yes (Day 12, `2026-12-16`).** Extracted clean `7,018,430` B ZIP (`437` files) to isolated temp dir, ran `alembic upgrade head` (`39` tables in `5,492.6 ms`), booted `uvicorn` (`8,570.1 ms`), ran Campaigns/Batch/Writing, restarted server, and recovered persisted objects in **`30.33s` total**.
55. **Q: What installation defect did Day 12 audit uncover and fix?**  
    **A:** `apps/api/requirements.txt` omitted `httpx`, `numpy`, and `opencv-python` imported by `engines/`. Added cleanly on Day 12 so blank virtualenv installs succeed smoothly.
56. **Q: What hardware is required to run Creator Engine?**  
    **A:** Runs smoothly on modest CPU hardware (verified on Intel i5-8350U `8 GB` RAM with `7.01 MB` traced render memory peak). Cloud baseline uses `4–8 GB` RAM VPS (`$24–$48/mo` DigitalOcean baseline).
57. **Q: How fast does core scene reflow and image rendering run?**  
    **A:** `400` reflow ops across 4 aspect ratios took `630.55 ms` (`1.576 ms/op`); `1080x1080` SVG `31.86 ms`, PNG `263.71 ms`, PDF `68.93 ms`, ZIP `55.74 ms`, QualityGate `100` audits `90.75 ms`. *(Measured `2026-12-16`.)*
58. **Q: How fast are end-to-end API calls under isolated SQLite?**  
    **A:** Campaign creation `115.5 ms`, Campaign ZIP export `852.9 ms`, 3-row CSV Batch `620.0 ms`, Deterministic Writing `58.9 ms`, Project reload after restart `63.1 ms`.
59. **Q: Has memory leak stability been tested?**  
    **A:** **Yes.** `test_consecutive_10_workflow_stability_and_memory` executes 10 consecutive 7-step DAG + ZIP runs with `< 64.0 MB` peak RAM delta.
60. **Q: How are backups and recovery handled?**  
    **A:** SQLite WAL / file snapshots locally; cloud deploys map standard Postgres `pg_dump` / automated managed snapshots (`~20%–30%` VPS tier cost) + S3 bucket versioning for media uploads.
61. **Q: Where are Alembic migration files located?**  
    **A:** `database/alembic/alembic.ini` and `database/alembic/versions/0001..0003` (evaluators pass `-c database/alembic/alembic.ini`).
62. **Q: Can Creator Engine run completely air-gapped / behind corporate firewalls?**  
    **A:** **Yes** — using `deterministic` writing mode, local SQLite/PostgreSQL, local Ollama (optional), system fonts, and local filesystem/MinIO storage (`0` external SaaS calls required).
63. **Q: What happens if a rendering job fails mid-workflow?**  
    **A:** Subprocess stderr/exception is caught cleanly, `WorkflowRun` preserves failed step context, and `/workflows/{id}/retry` resumes without corrupting prior state.
64. **Q: Does local startup require external Redis or Docker?**  
    **A:** **No** for single-node evaluation/SMB deploys (embedded `worker_service` inside FastAPI lifespan). Redis/Celery + Postgres + S3 are recommended for multi-node enterprise concurrency.
65. **Q: How are environment variables managed?**  
    **A:** `.env.example` documents safe non-secret defaults (`SECRET_KEY`, `DATABASE_URL`, `FFMPEG_PATH`, `MEDIA_REQUIRE_LGPL`, `OLLAMA_BASE_URL`, optional `AI_PROVIDER_API_KEY`).

---

## Section 6: Commercial, Valuation & Transaction Mechanics (`Q66–Q78`)

66. **Q: Does Creator Engine currently have paying customers or revenue?**  
    **A:** **No (`$0` MRR, `0` customers, `0` external users).** Positioned explicitly as a pre-revenue **build-to-sell clean-room engineering & IP acquisition**.
67. **Q: Have any prospective buyers been contacted or submitted offers yet?**  
    **A:** **No (`0` outbound sends, `0` replies, `0` offers).** `124` international buyers (`109` Qualified, `9` Rejected) are prepared offline pending `CB-01/CB-03/CB-05`, domain DNS setup, and owner sign-off.
68. **Q: Why is UniEraX selling Creator Engine outright rather than raising VC funding?**  
    **A:** Strategic build-to-sell liquidity: acquisition proceeds fund UniEraX's official launch, development of its remaining six unrelated products, and founder capital reserve while handing Creator Engine's creative IP cleanly to an established distribution platform.
69. **Q: How was the valuation derived without revenue?**  
    **A:** Blended **Engineering Replacement Cost** (`1,320–1,690 hrs` = `$79.2K–$160.55K` mid-market) + **Time-to-Market Arbitrage** (4–6 months dev saved for DAM/MarTech buyers) discounted ~41%–62% for `$0 ARR`: Conservative `$35K–$65K`, Base Strategic **`$75K–$140K`**, Ask **`$125K` (`Option C`)**, Carve-out **`$85K` (`Option B`)**, Reserve Floor **`$50K`**.
70. **Q: What is included in Option C vs Option B vs Option A?**  
    **A:** `Option A` ($55K–$75K): bare code/IP + minimal Q&A (`7d`); `Option B` ($85K): Core Engines + SDK IP carve-out (`14d`); `Option C` ($125K ask): Complete Clean-Room Suite + Docs + Data Room + `30d` capped onboarding (`30–40 hrs`).
71. **Q: Would you accept a non-exclusive license (`Option D`)?**  
    **A:** Only as a fallback (`$25K–$45K`) if no exclusive acquirer aligns cleanly; **never** granted in parallel if an `Option C` buyer requires exclusivity.
72. **Q: Would you accept a revenue earn-out structure?**  
    **A:** No multi-year buyer-sales earn-outs (`$0` expected value without operational control). Acceptable hybrid (`Option E`): `80%` cash at Closing + `20%` held in escrow strictly for objective 30-day technical acceptance (`Docker/Postgres/pytest pass`).
73. **Q: Can prospective buyers inspect source code before signing an LOI?**  
    **A:** Level 1 (Public Brief/Deck/Video) -> Level 2 (Guided Localhost Screenshare after MNDA) -> Level 3 (Time-limited `7–10 day` watermarked archive under signed MNDA + corporate registry verification + aligned pricing band) -> Level 4 (Closing handover on escrow settlement).
74. **Q: How is buyer legitimacy verified before sharing confidential technical packs?**  
    **A:** Corporate email domain verification, SPF/DKIM header checks, leadership tenure match, national corporate registry check (SEC/Companies House/Zefix/KVK), OFAC/sanctions check, and Proof of Funds pre-LOI.
75. **Q: What closing payment rails work for a Pakistan-based seller and international buyer?**  
    **A:** Direct Corporate **SWIFT Bank Wire** (exceeding `$25K` requires buyer/bank pre-clearance of **SBP Form "R"** + APA + Invoice -> **e-PRC**) or mutually appointed **International M&A Counsel Trust/Escrow**. **`Escrow.com` restricts direct Pakistan bank payouts**, and **Wise Business** does not support direct Pakistan resident receiving accounts unless a verified foreign entity (e.g., US/UK/UAE Corp) exists.
76. **Q: Are there Pakistan tax clearances to verify before closing?**  
    **A:** Yes: Seller's Pakistani Chartered Accountant must verify active **PSEB** + **FBR ATL** compliance and confirm in writing whether lump-sum exclusive IP disposal under an APA falls under **Section 154A (`0.25%`/`1%`)** IT export final tax or **capital-gains (`Section 37/22`)** rules.
77. **Q: What post-closing transition support does the founder provide?**  
    **A:** Capped remote architecture onboarding, CI setup (`LGPL FFmpeg` verification), database schema walkthrough, and token rotation (`15–40 hours` over `14–30 days`, defined in TSA).
78. **Q: What non-compete terms apply after closing?**  
    **A:** Reasonable `12–24` month restriction limited strictly to standalone **BrandDNA/SceneGraph Creative Automation suites competing with Creator Engine**, expressly excluding **UniEraX**, **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, and unrelated six products.
