# CREATOR ENGINE — SCENEGRAPH v1.0 SPECIFICATION

**Date:** December 8, 2026  
**Scope:** Week 1, Day 4 — Clean-Room Canonical Scene Representation & Validation Invariants  
**Implementations:** [`packages/scene-engine/src/index.ts`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/scene-engine/src/index.ts) (TypeScript) & [`engines/reflow/scene_graph.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/reflow/scene_graph.py) (Python Pydantic v2)

---

## 1. Purpose

`SceneGraph v1.0` establishes an independently authored, portable JSON intermediate representation shared between graphic compositions (`graphic`) and multi-track timeline compositions (`video_composition`) with zero dependency on `apps/brand-studio/client/src/scene.ts`.

---

## 2. Structural Contract

- **Top-Level Fields:** `schemaVersion` (`"1.0.0"`), `id`, `kind` (`graphic | video_composition`), `brandVersionId`, `canvas`, `layers[]`, `provenance`.
- **Supported Node Types:** `text`, `rect`, `ellipse`, `image`, `logo_slot`, `video_clip`, `caption_track`, `group`.
- **Canvas Safe Zones (`@creator-engine/shared-contracts` & `engines/shared_contracts`):** `square_clean`, `ig_story`, `tiktok_reels`, `yt_shorts`, `landscape_web`.
- **Token Binding:** `$dna.color.*` and `$dna.font.*` tokens bind deterministically to `BrandDNA v1.0`.

---

## 3. Enforced Deterministic Validation Invariants

Both TypeScript and Python validators reject malformed graphs fail-closed (`SceneGraphValidationError`):
1. **Unsupported `schemaVersion`** (`!== "1.0.0"`).
2. **Invalid layer node types** outside the 8 allowed types.
3. **Invalid dimensions & rates** (`canvas.width/height <= 0`, `layer.geometry.width/height <= 0`, `fps <= 0`, `durationMs < 0`, non-finite floats).
4. **Duplicate layer IDs** across `layers[]`.
5. **Malformed asset references** (path traversal `..`, backslash `\`, leading `/`, nested slashes after scheme, empty strings).
6. **Invalid transforms** (`rotation` outside `[-360, 360]`, `scaleX/scaleY <= 0`, `opacity` outside `[0, 1]`, `zIndex < 0`).
7. **Circular or non-group `parentId` references** (detected via DFS cycle walk).
8. **Invalid timeline values** (`mediaEndMs < mediaStartMs`, `clipEndMs <= clipStartMs`, negative timestamps, or `clipEndMs > canvas.durationMs` on video compositions).
