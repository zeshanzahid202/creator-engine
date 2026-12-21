# ATELIER Design System (`docs/design/ATELIER_DESIGN_SYSTEM.md`)

**Step:** 05 — ATELIER Design System, Components & Visual Approval  
**Date:** 2026-12-21  
**Token Source:** [`apps/studio/src/styles.css`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/studio/src/styles.css) & [`apps/studio/src/atelier2/atelier2.css`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/studio/src/atelier2/atelier2.css)  
**Interactive Preview Route:** `?atelier2` (separated from production routes in `apps/studio/src/main.tsx`)

---

## 1. Color Tokens & WCAG AA Contrast Verification

| Token | Light Editorial | Dark Precision | Contrast vs Surface | Semantic Role |
| :--- | :--- | :--- | :--- | :--- |
| `--ce-bg` | `#FAF8F4` | `#111110` | — | Primary canvas / page background |
| `--ce-surface` | `#FFFFFF` | `#191816` | — | Panels, cards, sidebars |
| `--ce-elevated` | `#EFECE4` | `#23221E` | — | Raised containers, image/SVG backdrops |
| `--ce-text` | `#151412` | `#F4F1EB` | **> 14:1** (AAA) | Primary readable ink |
| `--ce-muted` | `#6A655E` | `#A6A095` | **> 4.8:1** (AA) | Secondary labels, metadata |
| `--ce-accent` | `#1D4ED8` | `#2563EB` | **> 4.5:1** (AA with white ink) | Primary action cobalt |
| `--ce-ok` | `#10B981` | `#10B981` | Paired with text/icon | Connected / Verified / Passed |
| `--ce-warn` | `#F59E0B` | `#F59E0B` | Paired with text/icon | Rate limited / Warning |
| `--ce-danger` | `#EF4444` | `#EF4444` | Paired with text/icon | Error / Disabled / Destructive |

---

## 2. Typography, Spacing, Radii & Motion

- **Typography:** Display serif for editorial headings; `Inter` (`system-ui` fallback) for UI controls (`12–14px` controls, `24–32px` studio titles, `40–80px` fluid site display); `JetBrains Mono` (`Consolas` fallback) for timecodes, hashes, and telemetry.
- **Spacing Scale:** `4px / 8px / 12px / 16px / 24px / 32px / 48px / 64px`.
- **Corner Radii:** `6–12px` in editing studios; `12–20px` in editorial galleries; `1px` slim neutral strokes (`--ce-border`).
- **Motion & Accessibility:**
  - Microinteractions: `100–180ms` ease; panel/drawer transitions: `180–240ms`; site reveals: `250–400ms` (opacity/transform only).
  - Respects OS `prefers-reduced-motion` and Studio `data-reduced-motion="true"`.
  - Focus rings preserved on all interactive controls; no color-only status indicators.

---

## 3. Three ATELIER Variations & Recommended Direction

1. **Variation A — ATELIER Editorial (`?atelier2&prototypes=atelier-editorial`):** Warm ivory `#FAF8F4` default, generous breathing room, serif display hierarchy. Best for **Public Website & Onboarding**.
2. **Variation B — ATELIER Expression (`?atelier2&prototypes=atelier-expression`):** Gallery-first showcase cards with 6 original house styles (*Maison, Forma, Orbit, Chapter, Botanica, Horizon*). Best for **Project Launcher & Asset Library**.
3. **Variation C — ATELIER Precision (`?atelier2&prototypes=atelier-precision`):** Compact `#111110` / `#191816` graphite surfaces, dense inspectors, mono timecodes. Best for **Editing Studios** (Design, Image, Video, Audio, Clipping, Animation).

### Preferred Recommendation: **ATELIER Hybrid (Editorial + Expression + Precision)**
- **If approved:** Keep `Editorial` for public site/onboarding, `Expression` for Launcher & Asset Library, and `Precision` for all editing studios (already wired via `data-atelier-surface` in `App.tsx`).
- **If rejected by founder:** Adjust surface contrast/warmth or lock a single dark/light polarity across all routes before Step 06–07 without changing component contracts.
