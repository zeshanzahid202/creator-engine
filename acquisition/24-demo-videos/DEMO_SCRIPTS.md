# Creator Engine — Product Demonstration Video Scripts (`Versions A, B & C`)

**Target Product:** Creator Engine `v1.0.0-RC.1` (Isolated Synthetic Sandbox)  
**Compliance Note:** Only verified product capabilities, real screen captures, and authentic exported artifacts (`SVG`, `PNG`, `PDF`, `WAV`, `WebM`, `ZIP`) appear in these scripts. No fabricated customer traction or unbuilt features are depicted.

---

## Version A — Executive Overview (`75 Seconds`, Automated Visual Reel + Live Voice/Caption Track)
*Note: `CREATOR_ENGINE_EXECUTIVE_OVERVIEW.webm` in this directory compiles authentic `1440x900` captured sandbox screenshots and branded title slides at `1920x1080` via FFmpeg so executives can inspect real UI screens immediately without external voice-over purchases.*

| Timecode | Visual Frame / Screen Capture | Voiceover / On-Screen Caption Script |
| :--- | :--- | :--- |
| `0:00 – 0:08` | Title Slide (`Creator Engine` mark `#7650D7` / `#49D5DF`) | **"Creator Engine: Independently transferable, brand-governed creative automation infrastructure."** |
| `0:08 – 0:16` | Problem Callout + `01_studio_overview.png` | **"Marketing teams struggle with fragmented tools and off-brand AI outputs. Creator Engine unifies brand governance, layout reflow, and campaign delivery in one clean-room codebase."** |
| `0:16 – 0:27` | `02_studio_brand_dna.png` (`Aurora Cloud Labs` BrandDNA) | **"Machine-readable BrandDNA enforces WCAG contrast, approved palettes, typography rules, safe zones, and lexical guardrails before anything exports."** |
| `0:27 – 0:39` | `04_studio_design_scenegraph.png` (`SceneGraph v1.0` + `QualityGate`) | **"A shared Python and TypeScript SceneGraph powers interactive canvas editing, schema-validated JSON restore, and deterministic 4-ratio reflow across 1:1, 9:16, 16:9, and 4:5."** |
| `0:39 – 0:51` | `06_studio_workflows_dag.png` & `07_studio_batch_csv.png` | **"A persistent 7-step Workflow DAG and CSV Batch Engine turn one brief or catalog into brand-compliant variations with isolated item retries and SHA-256 ZIP packages."** |
| `0:51 – 1:03` | `08_studio_assets_audio_video.png` (Waveform + Video Composer) | **"Built-in media pipelines generate verified SVG 1.1, PNG, PDF 1.4, WAV fades/mixes, and multi-track VP9/Opus WebM compositions."** |
| `1:03 – 1:15` | Closing Slide (`v1.0.0-RC.1` Clean-Room IP Scope) | **"Zero parent-company entanglement. CycloneDX 1.5 verified BOM. Ready for Stage-2 private buyer demonstration."** |

---

## Version B — Complete Product Demonstration (`5 Minutes` Live Interactive Sandbox Script)

### Shot 1 (`0:00 – 0:45`): Isolated Sandbox Login & Workspace Overview
- **Screen:** `http://127.0.0.1:3015` -> Login `demo-buyer@example.com` -> `Workspace Overview` (`01_studio_overview.png`).
- **Action:** Point out `API Status: healthy`, `SceneGraph 1.0.0 · BrandDNA 1.0.0`, Light/Dark theme toggle, and `Ctrl+K` Command Palette. Highlight multi-tenant Argon2id + RBAC workspace selector.

### Shot 2 (`0:45 – 1:35`): BrandDNA Configuration & Governance
- **Screen:** Click `BrandDNA Studio` (`02_studio_brand_dna.png`).
- **Action:** Select `Aurora Cloud Labs`, show deterministic palette rules, typography sizes, safe-zone presets, and restricted words (`["guarantee", "miracle", "magic"]`). Show computed WCAG contrast ratio (`16.61:1` live check) and versioned BrandDNA persistence.

### Shot 3 (`1:35 – 2:35`): Design Studio, SceneGraph Reflow & QualityGate Auto-Fix
- **Screen:** Click `Design Studio` (`04_studio_design_scenegraph.png`).
- **Action:** Add/select text layer -> test an intentional violation -> run `QualityGate` -> inspect actionable violation explanation (`QG-01..06`) -> click `Auto-Fix QG` -> switch aspect ratios (`1:1` -> `9:16` -> `16:9`), save revision (`Save Revision`), export `PNG`, `SVG`, and `PDF`, and demonstrate `JSON Backup` + `Restore JSON`.

### Shot 4 (`2:35 – 3:35`): Writing Studio & One-Click Campaign Factory
- **Screen:** Click `Writing Studio` (`03_studio_writing.png`) -> `Campaign Factory` (`05_studio_campaign_factory.png`).
- **Action:** Show AI provider status badge (`deterministic` offline ready, plus `Ollama` / `BYOK` / `Gemini` paths). Submit campaign brief -> generate channel copy + reflowed SceneGraphs -> download bulk campaign `.zip` and open `manifest.json`.

### Shot 5 (`3:35 – 4:25`): 7-Step Workflow DAG & CSV Batch Automation
- **Screen:** Click `Workflow DAG` (`06_studio_workflows_dag.png`) -> `Batch Automation` (`07_studio_batch_csv.png`).
- **Action:** Trigger 7-step production DAG (`brief_validation -> rendering_and_package`), show step timestamps & retry control. Upload `sample_batch.csv` (`3` rows), run batch render, and inspect downloadable batch ZIP pack.

### Shot 6 (`4:25 – 5:00`): Audio Waveform, Multi-Track Video & Approval Review
- **Screen:** Click `Assets, Audio & Video` (`08_studio_assets_audio_video.png`) -> `Review & Approvals` (`09_studio_reviews.png`).
- **Action:** Inspect generated WAV waveform bars, select video + optional image overlay + audio track -> compose multi-track WebM video -> show persisted review comment workflow.

---

## Version C — Technical Acquisition Walkthrough (`12 Minutes` Architecture & Handover Recording Script)

1. **`0:00 – 2:00` Repository Boundaries & Clean-Room Hygiene:** Show root tree (`apps/studio`, `apps/api`, `apps/worker`, `engines/`, `packages/`, `database/alembic/`), `RELEASE_MANIFEST_v1.0.0-RC.1.json` (`335` clean-room files, `36` excluded including `apps/brand-studio/`), and `git grep -i "@hatch"` returning zero clean-room hits.
2. **`2:00 – 4:30` Shared `SceneGraph` & `BrandDNA` Engines:** Side-by-side compare `engines/reflow/scene_graph.py` & `packages/scene-engine/src/index.ts`, run `node tests/test_ts_contracts.mjs`, walk through `engines/quality/quality_gate.py` (`QG-01..06` & auto-fix).
3. **`4:30 – 7:00` Production DAG, Batch Engine & Rendering Lifecycle:** Walk through `workflow_engine.py` topological execution, `batch_engine.py`, `creative_renderer.py` (`7.01 MB` traced peak memory), `video_composer.py` FFmpeg filtergraph (`overlay`, `drawtext`, `amix`/audio mux), and `get_ffmpeg_binary()` (`FFMPEG_PATH` / `MEDIA_REQUIRE_LGPL`).
4. **`7:00 – 9:30` Security, Multi-Tenant DB & AI Provider Registry:** Review `app/core/auth.py` (Argon2id + HS256/512 + `RevokedToken`), `get_user_workspace_role`, `resolve_safe_storage_path()`, `provider_registry.py`, and Alembic `0001..0003` (`39` tables).
5. **`9:30 – 12:00` Testing, Clean-Install & Commercial Blockers:** Show `pytest --ignore=_backups -v` (`48 passed, 1 skipped`), `tests/test_day7_release_candidate.py` Scenarios A–D + 10-run soak, `SBOM_RELEASE_RC1.cdx.json`, transparent walk-through of `CB-01..CB-05`, and `BUYER_HANDOVER_GUIDE.md`.
