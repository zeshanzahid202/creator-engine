# Stock & Creative Resources Inventory Audit

**Audit Date:** 2026-12-20  
**Scope:** Exact inventory of all bundled, locally cached/downloaded, original clean-room, and remotely searchable creative resources, plus licensing & attribution records.

---

## 1. Exact Inventory Summary Table

| Resource Type | Exact Count | Source / Origin | Materialization & Storage | License & Attribution |
| :--- | ---: | :--- | :--- | :--- |
| **Images (Raster Backdrops & Textures)** | **6** | Original Clean-Room Procedural (OpenCV/NumPy in `stock_library.py`) | Synthesized on demand into `storage/temporary/_stock_cache/` (6 PNGs present) | `Original Clean-Room CC0 (UniEraX)` — Attribution-free |
| **Backgrounds (Creative Elements)** | **5** | Original Clean-Room Procedural (`creative_elements.py`) | Generated on demand as SVG + PNG | `CC0-1.0` (Creator Engine Atelier) |
| **Textures & Patterns** | **5** (+2 in Stock) | Original Clean-Room Procedural (`creative_elements.py`) | Generated on demand as SVG + PNG | `CC0-1.0` |
| **Gradients** | **5** | Original Clean-Room Procedural (`creative_elements.py`) | Generated on demand as SVG + PNG | `CC0-1.0` |
| **Illustrations & Shapes** | **6** (+2 in Stock) | Original Clean-Room Procedural (`creative_elements.py`) | Generated on demand as SVG + PNG | `CC0-1.0` |
| **Icons & Vectors** | **6** (+1 in Stock) + **Lucide/Iconify** | `creative_elements.py` (6) + `stock_library.py` (1) + `@iconify-json/lucide` | Bundled npm package (`@iconify-json/lucide`) + remote Iconify API | `CC0-1.0` (Elements) / `ISC` (Lucide) |
| **Lines, Frames, Stickers, Decorative, Type Comps** | **26** (5+5+5+5+6) | Original Clean-Room Procedural (`creative_elements.py`) | Generated on demand as SVG + PNG (plus 1 SVG frame, 1 badge, 1 ruler in `stock_library.py`) | `CC0-1.0` |
| **Videos (Stock)** | **0** local | None bundled locally (remote only via Pixabay/Pexels when enabled) | N/A (`storage/uploads` has 1 test `.mp4`, `storage/previews` has 2 test `.mp4`) | Pixabay/Pexels API terms (Pixabay unconfigured, Pexels disabled) |
| **Fonts (TypeVault)** | **65** cataloged (**0** downloaded) | `engines/media/typevault.py` (Google Fonts OFL/Apache/UFL catalog) | `storage/typevault/` currently has `preferences.json` and `fonts/ofl/inter/OFL.txt` (0 `.ttf`/`.woff2` files downloaded) | `OFL-1.1` / `Apache-2.0` / `UFL` (preserved per family) |
| **Font Pairings & Editorial Type Layouts** | **12** pairings + **6** layouts | Original Clean-Room (`typevault.py`) | In-code JSON/dict definitions | Proprietary / Clean-Room |
| **Templates (SceneGraph v1.0)** | **26** | Original Clean-Room (`engines/reflow/template_catalog.py`) | In-code SceneGraph v1.0 specs (UI dropdown shows 33 including variants) | Proprietary Clean-Room (UniEraX) |
| **Music Stems & Voiceover Beds** | **4** (`audio_library`) + **2** (`stock_library`) = **6** | Original Clean-Room Synthesized 44.1 kHz Stereo PCM WAV | Synthesized on demand via NumPy `wave` | `CC0-1.0` / `Original Clean-Room CC0 (UniEraX)` |
| **Sound Effects (SFX)** | **4** (`audio_library`) + **3** (`stock_library`) = **7** | Original Clean-Room Synthesized 44.1 kHz Stereo PCM WAV | Synthesized on demand via NumPy `wave` | `CC0-1.0` |
| **Audio Transition Sweeps** | **3** (`audio_library`) | Original Clean-Room Synthesized 44.1 kHz Stereo PCM WAV | Synthesized on demand via NumPy `wave` | `CC0-1.0` |
| **Animations (Motion Presets)** | **9** | Original Clean-Room (`engines/rendering/animation_exporter.py`) | Keyframe track generators (`hero_entrance`, `kinetic_headline`, etc.) + dotLottie player | Clean-Room + `@lottiefiles/dotlottie-react` |
| **Video Transitions** | **26** | FFmpeg `xfade` catalog (`engines/rendering/video_composer.py`) | Crossfade (4), Slide (6), Zoom (4), Wipe (8), Blur (1), Color (3) | FFmpeg GPLv3 runtime (local host) |
| **Filters & Color LUTs** | **6** Image filters + **6** Video LUTs (+`none`) | `image_studio.py` (`grayscale`, `sepia`, `sharpen`, `blur`, `vintage`, `brand_tint`) + `video_composer.py` (`CINEMATIC_COLOR_PRESETS`: 6 grades + `none`) | OpenCV / FFmpeg filter expressions | Clean-Room |
| **Audio & Video Presets** | **6** Audio DSP + **5** Speed Ramps + **6** Camera Motions + **4** Blur Modes | `audio_library.py` & `video_composer.py` | In-code DSP & FFmpeg parameter presets | Clean-Room |
| **Sample Projects / Brand Kits** | **12** Industry Brand Kits (`IndustryEcosystemData.tsx`) + Demo script (`create_acquisition_demo.py`) | Original Clean-Room | In-code TS specs + isolated demo builder script | Clean-Room |

---

## 2. Asset Source Breakdown & Licensing Verification
- **Bundled Static Media Files:** Minimal (the platform deliberately avoids shipping large binary media packs in Git; instead, `stock_library.py`, `creative_elements.py`, and `audio_library.py` **deterministically synthesize** PNG, SVG, and 44.1 kHz stereo WAV files on demand).
- **Locally Cached Files (`storage/temporary/_stock_cache/`):** 11 cached files observed (`6` PNGs + `5` SVGs).
- **Remotely Searchable Assets:**
  - **Ready (Keyless):** Openverse (images & audio with commercial filter & attribution tracking), Iconify (vector icons), dotLottie (motion), Google Fonts / TypeVault (65 families).
  - **Key-Gated (Not Configured):** Unsplash (images, attribution + download tracking required), Pixabay (images & videos, 24h cache required).
  - **Disabled by Policy:** Pexels (`default_disabled: true`).
- **License & Attribution Integrity:**
  - `THIRD_PARTY_NOTICES.md` and CycloneDX SBOMs (`SBOM_NODE.cdx.json`, `SBOM_PYTHON.cdx.json`, `SBOM_MEDIA_RUNTIME.cdx.json`, `SBOM_RELEASE_RC4.cdx.json`) exist in the repository root.
  - `apps/api/app/api/v1/endpoints/library.py` exposes license manifest endpoints.
  - **Test Drift Warning:** `tests/test_stock_and_presets.py` asserts `len(STOCK_CATALOG) == 14`, whereas `STOCK_CATALOG` currently contains **19** items (causing 2 pytest failures).
