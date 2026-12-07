# UniEraX Creator Engine — Feature Inventory

## 1. Video & AI Studio OS (`apps/dashboard/`, `apps/api/`, `apps/worker/`, `engines/`)
- **AI Clipping Studio (`ClippingStudio.jsx`):** Transcript-driven moment detection, viral score ranking, candidate clipping (`engines/clipping/`).
- **Creator Canvas Video Editor (`VideoEditor.jsx`):** Multi-track video/audio/caption timeline, trimming, reframing, export modal.
- **Animated Caption Studio (`CaptionStudio.jsx`):** Word-level timing and styled captions (`engines/transcription/`).
- **Smart Reframe Studio (`SmartReframeStudio.jsx`):** 16:9 to 9:16 / 1:1 / 4:5 conversions (`engines/rendering/reframing/`).
- **Color Grading & Enhancement Lab (`ColorGradingStudio.jsx`, `EnhancementLab.jsx`):** Canvas LUT/color adjustments & FFmpeg export pipeline (`engines/rendering/`).
- **AI Writing & Thumbnail Studios (`AIWritingStudio.jsx`, `ThumbnailStudio.jsx`):** Hooks/scripts/titles + thumbnail layout canvas.
- **Content Planner, Multi-Publishing, Media Library & Agency Suite:** Workspace isolation, project CRUD, media probe & upload (`apps/api/`).

## 2. Brand Studio (`apps/brand-studio/`, recovered from ZIP)
- **Versioned Brand Kits:** Palette, typography, tone, restricted words, logo asset binding (`brand_kits`, `brand_versions`).
- **Campaigns, Briefs & Rule-Based Planner:** Structured deliverables schedule (`campaigns`, `deliverables`).
- **2D Canvas Design Studio (`DesignStudio.tsx`):** JSON scene editor with presets (`1080x1080`, `1080x1350`, `1080x1920`, `1920x1080`), offscreen browser PNG export, server-side PNG IHDR dimension & SHA-256 verification.
- **Writing Studio (`WritingStudio.tsx`):** Immutable text revision versioning with content hashes.
- **External Review Links & Campaign ZIP Export (`Panels.tsx`, `zip.ts`):** Expiring token review links + `captions.csv`, `calendar.csv`, `manifest.json`, and rendered PNG bundle export.

## 3. Marketing Website (`apps/website/`)
- 11-page product website (Home, Features, Clipping, Editor, Creator/Agency Solutions, Pricing, About, Contact, Auth, Legal).
