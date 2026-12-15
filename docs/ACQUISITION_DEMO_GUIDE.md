# Creator Engine — Acquisition Demonstration & Buyer Evaluation Guide (`docs/ACQUISITION_DEMO_GUIDE.md`)

Evaluate **Creator Engine `v1.0.0-RC.1`** completely offline at **PKR 0** using zero private accounts, zero paid cloud APIs, and zero modifications to baseline repository databases.

---

## 1. Independent One-Command Artifact Demo (5-Minute Verification)

```powershell
$demoDir = Join-Path $env:TEMP "creator_engine_acq_demo"
python scripts/create_acquisition_demo.py --out-dir $demoDir
Get-Content (Join-Path $demoDir "demo_manifest.json")
```

Generates an isolated database (`0001..0003`, `39` tables), `Aurora Cloud Labs` BrandDNA, real `hero.{svg,png,pdf}` renders, a 7-step `workflow_deliverable.zip`, a `3/3` CSV `acquisition-sample-pack_bundle.zip`, a `64`-bin WAV waveform + faded master WAV, and a `9:16` composited WebM video (`demo_vertical_9x16.webm`).

---

## 2. Executive Product Walkthrough Script (5 Minutes, Live UI)

Launch via `powershell -ExecutionPolicy Bypass -File scripts/start-local.ps1` (or `bash scripts/start-local.sh`) and open `http://127.0.0.1:3002`:
1. **Authentication & Overview:** Register a fresh evaluator account -> confirm `API Status: healthy`, toggle **Light Theme / Dark Theme**, and press `Ctrl+K` to show the Studio Command Palette.
2. **BrandDNA Studio:** Create a structured brand profile showing deterministic palette hexes + live WCAG contrast score (`16.61:1`).
3. **Campaign Factory:** Select `instagram_feed`, `tiktok`, `linkedin` -> click **Generate Multi-Format Deliverables** -> show 3 reflowed QG-100/100 variants + download **Campaign ZIP**.
4. **Batch Automation (`Ctrl+K` -> Batch Automation):** Run the pre-populated 3-row CSV (`1:1`, `9:16`, `16:9`) -> download **Bulk ZIP** & individual variant PNGs.

---

## 3. Technical Due Diligence Deep-Dive (15 Minutes)

1. **Design Studio (`SceneGraph v1.0` & Recovery):** Open a generated scene, toggle `Locked`, click **Auto-Fix QG**, **Save Revision**, export **PNG / SVG / PDF**, download **JSON Backup**, and test **Restore JSON** with both valid & malformed inputs (`422` validation protection).
2. **Workflow DAG:** Trigger **Workflow DAG** execution and inspect step-by-step millisecond telemetry across all 7 DAG nodes + retry/cancel support.
3. **Media Pipeline (`Assets, Audio & Video`):** Upload PNG + WAV + MP4/WebM -> click **Analyze Waveform** to render live PCM peaks, apply **Fade-In / Fade-Out + WAV Mastering**, then compose a `9:16` WebM timeline combining video trim + text badge + image overlay + audio track.

---

## 4. Engineering Architecture Walkthrough

Inspect:
- Clean-room TypeScript SDK & Schema parity: `packages/scene-engine/src/index.ts` <-> `engines/reflow/scene_graph.py`
- Deterministic rules engine: `engines/quality/quality_gate.py` (`QG-01..QG-06` + `apply_quality_auto_fixes`)
- Clean-room Release Builder & BOM: `python scripts/build_release_rc.py` -> `SBOM_RELEASE_RC1.cdx.json` (`358` clean-room packages, `0` quarantined `@hatch` components)
- Full test suite: `python -m pytest --ignore=_backups -v` (`48 passed, 1 skipped`).
