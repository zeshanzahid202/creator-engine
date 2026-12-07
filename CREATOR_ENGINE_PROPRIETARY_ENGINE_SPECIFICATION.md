# CREATOR ENGINE — PROPRIETARY TECHNOLOGY & ENGINE SPECIFICATION

**Document Version:** 1.0  
**Date:** December 7, 2026  
**Status:** Planning Only — Pending Founder Approval  
**Note on Claims:** *None of the proprietary algorithms below exist in finished, benchmarked form today; this document specifies the exact engineering design and measurable acceptance criteria required to build them at PKR 0.*

---

## 1. Strategic Engineering Thesis

Established competitors fall into two poles: consumer tools (Canva, CapCut) that lack embeddable APIs and strict brand locking, and enterprise suites (Celtra, Storyteq, Adobe Firefly Services) priced at \$25k–\$100k+/yr with heavy cloud/API lock-in.

Creator Engine's acquirable moat rests on **six tightly coupled proprietary subsystems** that run **deterministically without paid GPU/LLM APIs** (while optionally accepting local/BYOK AI) and package cleanly as a **white-label SDK + self-hosted engine**.

---

## 2. Technology 1: Universal Creative Scene Graph (`SceneGraph v1.0`)

### 2.1 Purpose
Unifies Brand Studio's 2D `Scene` (`apps/brand-studio/client/src/scene.ts:5-30`) and Video OS's unimplemented `Timeline` (`apps/api/app/models/editing.py:8-55`) into a single portable, deterministic JSON Intermediate Representation (IR).

### 2.2 Canonical Schema Specification
```json
{
  "schemaVersion": "1.0.0",
  "id": "scn_uuid",
  "kind": "graphic | video_composition",
  "brandVersionId": "bv_uuid",
  "canvas": {
    "width": 1080,
    "height": 1080,
    "aspectRatio": "1:1",
    "fps": 30,
    "durationMs": 0,
    "background": { "type": "solid | gradient", "value": "$dna.color.bg" },
    "safeZonePreset": "square_clean | ig_story | tiktok_reels | yt_shorts | landscape_web"
  },
  "layers": [
    {
      "id": "lyr_headline",
      "type": "text | rect | ellipse | image | logo_slot | video_clip | caption_track",
      "role": "background_media | hero_media | brand_logo | kicker | headline | subtext | cta_container | cta_text | disclaimer | decorative",
      "priority": 1,
      "geometry": { "x": 80, "y": 240, "width": 920, "height": 220, "rotation": 0, "zIndex": 2 },
      "constraints": {
        "pinX": "left | center | right | stretch",
        "pinY": "top | middle | bottom | stretch",
        "marginPx": { "top": 40, "right": 64, "bottom": 40, "left": 64 },
        "minFontSize": 28,
        "maxFontSize": 96,
        "maxLines": 3,
        "preserveAspect": true,
        "lockBrandToken": true
      },
      "style": {
        "fill": "$dna.color.text_primary",
        "fontFamily": "$dna.font.heading",
        "fontSize": 72,
        "fontWeight": "800",
        "lineHeight": 1.18,
        "align": "left"
      },
      "content": {
        "text": "Launch faster with verified brand automation",
        "assetId": null,
        "mediaStartMs": 0,
        "mediaEndMs": 15000,
        "cameraTrackId": null
      }
    }
  ],
  "provenance": {
    "sourceTemplateId": "tpl_bold_announcement",
    "contentHash": "sha256_hex",
    "qualityGateScore": 96
  }
}
```

### 2.3 Key Advancements Over Existing `scene.ts`
- Replaces flat `x, y, width, height` with semantic `role`, `priority`, and `constraints` so the Reflow Solver knows what can shrink, wrap, or reposition vs. what must remain locked (`brand_logo`, `disclaimer`).
- Standardizes `$dna.*` tokens (`$dna.color.primary`, `$dna.color.accent`, `$dna.color.bg`, `$dna.color.surface`, `$dna.color.text_primary`, `$dna.color.text_inverse`, `$dna.font.heading`, `$dna.font.body`), eliminating the palette token mismatch between `actions.ts:234-249` and `scene.ts:40-55`.

---

## 3. Technology 2: Machine-Readable Brand DNA Engine (`BrandDNA v1.0`)

### 3.1 Schema & Rules
Extends `brand_versions` (`apps/brand-studio/server/src/schema.ts:34-46`) into an executable rule set:
- **Color System:** Named semantic roles (`primary`, `secondary`, `accent`, `background`, `surface`, `text_primary`, `text_inverse`) validated as 6-digit hex, plus pre-computed relative luminance pairs so text layers auto-select `text_primary` or `text_inverse` to maintain WCAG contrast.
- **Typography Hierarchy:** `heading` (`family`, `weights[]`, `tracking`), `body` (`family`, `weights[]`), `caption` (`family`, `highlight_color`), with offline Google Fonts / local TTF font-metric lookup for deterministic server-side wrapping.
- **Logo Governance:** `logo_asset_id`, `min_width_px` (e.g., `96px`), `clear_space_ratio` (e.g., `0.25 * logo_height` protected bounding padding), `allowed_corner` (`top-left | top-right | bottom-left | bottom-right`).
- **Lexical & Voice Rules:** `tone` (`authoritative | energetic | minimal | conversational`), `max_headline_words`, `cta_style`, `restricted_words[]` (case-insensitive whole-word + stem matching), and `required_disclaimers[]`.
- **Platform Safe Zones:** Hardcoded pixel inset profiles (`tiktok_reels`: top 150px, bottom 420px, right 140px; `ig_story`: top 220px, bottom 280px; `yt_shorts`: bottom 380px, right 140px; `square_clean`: 64px uniform).

---

## 4. Technology 3: Intelligent Cross-Format Layout & Video Reflow Engine

### 4.1 2D Spatial Cross-Format Reflow Algorithm (`@creator-engine/scene-reflow`)
**Fixes Current Defect:** Current `scene.ts:113-114` scales `sx = targetW/scene.width` and `sy = targetH/scene.height` independently, stretching/squashing proportions when converting `1080x1080` -> `1080x1920` or `1920x1080`.

**Deterministic 5-Stage Constraint Solver Pipeline:**
1. **Stage 1 — Safe-Zone & Region Partitioning:** Compute active drawable bounding box `SafeRect` inside target `(W, H)` minus `safeZonePreset` insets. Determine orientation regime (`portrait: H/W > 1.2`, `square: 0.85 <= H/W <= 1.2`, `landscape: W/H > 1.2`).
2. **Stage 2 — Macro-Layout Archetype Selection:**
   - If `hero_media` exists: choose **Split Vertical** (`media` top 48% / `copy` bottom 52%) for portrait (`9:16`, `4:5`), **Split Horizontal** (`copy` left 54% / `media` right 46%) for landscape (`16:9`, `1.91:1`), or **Overlay Scrim** if background media covers 100% canvas.
   - If copy-only: apply vertical stack inside `SafeRect` anchored by `brand_logo` -> `kicker` -> `headline` -> `subtext` -> `cta_container` -> `disclaimer`.
3. **Stage 3 — Aspect-Preserving Media & Logo Placement:**
   - Scale `hero_media` using uniform cover/contain math (never distorting aspect ratio).
   - Place `brand_logo` respecting `min_width_px` and `clear_space_ratio` padding.
4. **Stage 4 — Iterative Font-Fit & Line-Wrap Solver:**
   - Binary-search `fontSize` within `[minFontSize, maxFontSize]` using deterministic Canvas/metric `wrapText` until line count `<= maxLines` and text height fits allocated vertical slot.
5. **Stage 5 — Collision Resolution & Auto-Contrast Repair:**
   - Sweep sorted vertical stack; enforce minimum `gap >= 24px` between sequential text/CTA blocks; shift lower blocks downward or compress `subtext` font size within bounds.
   - Compute WCAG 2.1 contrast ratio against underlying solid/scrim pixel luminance; if `< 4.5:1` (or `< 3.0:1` large text), automatically swap text to `$dna.color.text_inverse` or inject a semi-opaque brand-tinted backdrop scrim (`rgba(bg, 0.82)`).

### 4.2 Active-Subject Video Reflow Algorithm (`engines/reframing/`)
**Fixes Current Defect:** Current `engines/rendering/reframing/converter.py` only performs static `scale+pad` or centered `crop`, with zero OpenCV/MediaPipe tracking.

**CPU-Efficient Local-First Pipeline (Runs on Intel UHD 620 / CPU at PKR 0):**
1. **Shot Boundary Extraction:** Run `PySceneDetect` (`ContentDetector`, already verified installed) to partition video into discrete shots `[t_start, t_end]`.
2. **Adaptive Sampled Face/Saliency Tracking (`opencv-python` 5.1.0):**
   - Sample every `N=5` frames (`6 fps` on `30fps` source — 5x faster than per-frame inference on CPU).
   - Run OpenCV DNN / Haar / YuNet face detector (lightweight CPU model bundled permissively); if multiple faces, score active speaker via lip/motion delta or largest central bounding box; if zero faces, compute frame-edge/gradient saliency centroid.
3. **Shot-Aware EMA Camera Path Smoothing:**
   - Reset Kalman/EMA state at every `PySceneDetect` cut boundary (prevents panning across hard cuts).
   - Apply Exponential Moving Average (`alpha = 0.15`) + deadband hysteresis (`|dx| < 4%` frame width holds camera steady to eliminate micro-jitter).
4. **Dynamic FFmpeg Crop Synthesis:**
   - Emit piecewise-linear FFmpeg `crop=w=crop_w:h=crop_h:x='...'` expression (or sendcmd file for long videos) + `scale=1080:1920` -> renders smooth vertical 9:16 MP4 without loading uncompressed raw frames into Python memory.

### 4.3 Word-Level Kinetic Caption Engine (`engines/captions/`)
- Converts `faster-whisper` word timestamps (`{word, start, end}`) into **Advanced SubStation Alpha (`.ass`)** subtitle scripts styled with Brand DNA (`Fontname`, `PrimaryColour` / `SecondaryColour` karaoke highlight `\kf`, `MarginV` aligned above TikTok/Reels bottom safe zone `>=420px` on 1080x1920), burned in cleanly via FFmpeg `-vf "ass=..."`.

---

## 5. Technology 4: Integrated One-Click Campaign Factory (`engines/brand_factory/`)

### 5.1 Execution DAG & State Machine
```text
[CampaignBrief + BrandDNA vN + Optional MasterVideo]
   │
   ├──> 1. Plan Resolver (Deterministic Channel->Format Matrix + Copy/CTA Rules + Optional Local/BYOK LLM)
   │        └─ Persists Campaign + Deliverables + v1 Revisions (status="draft", SHA-256 hashed)
   │
   ├──> 2. Cross-Format Reflow Pass (SceneGraph v1.0 solved per deliverable preset)
   │        └─ Optionally extracts & reframes top-K Whisper+PySceneDetect video clips + ASS captions
   │
   ├──> 3. Automated Quality Gate Pass (scores every deliverable 0..100, flags errors/warnings)
   │
   ├──> 4. Batch Headless Render Job (Worker Pool: Playwright Chromium PNG + FFmpeg MP4)
   │        ├─ Idempotent Cache Key = SHA256(scene_graph_json + brand_version_id + preset)
   │        └─ Per-Deliverable Isolation: 1 failed deliverable does NOT abort sibling renders; retryable
   │
   └──> 5. Provenance Campaign Package ZIP
            └─ manifest.json (hashes, brandVersionId, qualityScores) + captions.csv + calendar.csv + PNGs + MP4s
```

### 5.2 AI Tier Contract (Zero Mandatory Paid APIs)
- **Tier 0 (`mode: "deterministic"` — Default at PKR 0):** 100% rule/constraint-based layout solver + structured copy slot engine (respecting `offer`, `audience`, `tone`, `cta`, `language` template packs, and `restricted_words`). **Never labeled as generative AI.**
- **Tier 1 (`mode: "local_ai"`):** `faster-whisper` (`tiny.en` INT8, pre-cached) for video transcription; optional `Ollama` (`OLLAMA_MODEL` env) for copy/hook rewrites and semantic clip scoring (fixing `generator.py:73-89` so LLM rejections are actually respected!).
- **Tier 2 (`mode: "byok_cloud"`):** Clean `IntelligenceProvider` interface for buyer/user-supplied OpenAI/Anthropic/Gemini keys with structured JSON schema enforcement and automatic Tier 0 fallback on timeout.

---

## 6. Technology 5: Automated Creative Quality Gate (`QualityGate v1.0`)

Every design, copy, and video revision is evaluated deterministically before review submission or export:

| Check ID | Category | Deterministic Rule | Severity |
| :--- | :--- | :--- | :---: |
| `QG-01` | **Collision** | Pairwise bounding-box IoU `> 0.0` between any two non-decorative foreground layers (`headline`, `subtext`, `cta`, `brand_logo`, `disclaimer`) | **BLOCKING** |
| `QG-02` | **Canvas Bounds** | Layer bounding box extends outside `[0, width] x [0, height]` | **BLOCKING** |
| `QG-03` | **Safe Zone** | Critical text/CTA/logo layer intrudes into platform UI exclusion zones (`tiktok_reels`, `ig_story`, `yt_shorts`) | **WARNING / BLOCKING (strict mode)** |
| `QG-04` | **Text Overflow** | Rendered line count `> maxLines` or text box height exceeds container | **BLOCKING** |
| `QG-05` | **WCAG 2.1 Contrast** | Contrast ratio `< 3.0:1` (large text `>=24px bold / 30px`) or `< 4.5:1` (body text) against background/scrim | **BLOCKING (<3.0) / WARNING (<4.5)** |
| `QG-06` | **Brand DNA Compliance** | Off-palette hex fill (when `lockBrandToken=true`), unapproved font family, restricted word match, or logo width `< min_width_px` / violated clear space | **BLOCKING (restricted words) / WARNING** |
| `QG-07` | **Binary Integrity** | PNG 8-byte signature + IHDR `width x height` match + SHA-256 verification; MP4 FFprobe codec (`h264`/`aac`), exact target dimensions, non-zero duration, audio sync | **BLOCKING** |

---

## 7. Technology 6: Headless SDK, REST APIs & MCP Integration

### 7.1 TypeScript SDK (`@creator-engine/sdk`)
```typescript
import { CreatorEngineClient } from "@creator-engine/sdk";

const ce = new CreatorEngineClient({ baseUrl: "https://ce.buyer.internal", apiKey: process.env.CE_API_KEY });

const brand = await ce.brands.createVersion(brandKitId, { palette, fonts, restrictedWords, logoAssetId });
const campaign = await ce.campaigns.createFromBrief({ brandVersionId: brand.id, objective, offer, audience, channels: ["instagram", "linkedin", "tiktok"], sourceMediaAssetId });
const reflowed = await ce.scenes.reflow(masterScene, ["1080x1080", "1080x1350", "1080x1920", "1920x1080"]);
const gate = await ce.quality.validate(reflowed.scenes[0], brand.id);
const batch = await ce.renders.batchExport(campaign.id, { formats: ["png", "mp4"], includeZip: true });
```

### 7.2 Embeddable Editor Component (`<CreatorSceneEditor />`)
- Loads `/embed/editor?sessionToken=...` inside an `<iframe>` or React wrapper; communicates via typed `postMessage` events (`ce:ready`, `ce:sceneChanged`, `ce:qualityReport`, `ce:renderComplete`) so an acquiring DAM/CRM integrates interactive editing in <1 day.

### 7.3 Core REST v1 Endpoints & MCP Tools
- **REST (`/api/v1`):** `POST /auth/{register,login,refresh,logout}`, `POST /brands/{id}/versions`, `POST /campaigns/factory`, `POST /scenes/reflow`, `POST /quality/validate`, `POST /media/upload`, `POST /clipping/analyze`, `POST /renders/batch`, `GET /exports/{id}/package.zip`, `POST /reviews/{token}/decide`, `POST /webhooks`.
- **Webhook Security:** Outbound events (`render.completed`, `campaign.exported`, `review.decided`) signed with `X-CE-Signature: t=...,v1=HMAC-SHA256(...)`.
- **MCP Server (`apps/mcp-server`):** Exposes tools `list_brand_kits`, `generate_campaign_from_brief`, `reflow_scene_formats`, `validate_creative_quality`, `render_campaign_package` over stdio/HTTP for agentic buyers.

---

## 8. Reproducible Benchmark Suite (`tests/benchmarks/`)

All proprietary claims must be proven on a deterministic, version-controlled corpus runnable locally at PKR 0:

| Benchmark | Test Corpus | Measured Metric | Target Pass Threshold | Comparison Baseline |
| :--- | :--- | :--- | :---: | :--- |
| **BM-1: Cross-Format Reflow** | 200 synthetic Brand+Copy+Media scenes x 5 presets (`1,000` outputs) | Zero-collision & zero-overflow rate (`QG-01..04`) | **`>= 98.0%` pass** | Naive proportional `sx/sy` scaling (`scene.ts` baseline) |
| **BM-2: Brand & WCAG Gate** | 100 adversarial violations (low contrast, restricted terms, off-palette, safe-zone intrusion) | Detection recall & false-positive rate | **`100%` recall, `<2%` false positives** | Manual review / current `validateRevision` |
| **BM-3: Active Video Reframe** | 10 multi-shot speaking videos (640p–1080p, 15–60s) | Subject face containment ratio + CPU speed factor | **`>= 90%` frames subject inside 9:16 crop**, `< 1.0x` real-time CPU | Current static center crop (`converter.py`) |
| **BM-4: Headless Batch & Cost** | 10-deliverable campaign (8 PNGs + 2 reframed 15s MP4s w/ captions) | End-to-end wall time on 4C/8GB CPU + external API spend | **`< 60s` total**, **`$0.00` cloud render cost** | Bannerbear/Shotstack metered API cost |
