# Creator Engine — Visual Product Identity System (`v1.0.0-RC.1`)

**Brand Alignment:** Derived directly from `@creator-engine/shared-contracts` (`DEFAULT_WHITE_LABEL_CONFIG`) to ensure 100% consistency between the live application UI, pitch deck, executive brief, and acquisition landing page.

---

## 1. Brand Core & Positioning Lockup
- **Product Name:** Creator Engine
- **Attribution Lockup:** `A UniEraX Technology Asset` *(explicitly scoped as independently transferable white-label IP; white-label switchable via `DEFAULT_WHITE_LABEL_CONFIG`)*
- **Tagline:** `Brand-Governed Creative Automation Infrastructure`

## 2. Color System (Enterprise Dark & Light Surfaces)
| Token | Hex | Usage | Contrast Verified |
| :--- | :---: | :--- | :---: |
| **Obsidian Canvas** | `#0F1419` | Primary executive/deck background surface | High dark ground |
| **Slate Panel** | `#182029` | Cards, architecture containers, studio panels | Crisp hierarchy over `#0F1419` |
| **Ivory Ink** | `#F4F7FA` | Primary headings & high-contrast body on dark | `>15:1` contrast vs `#0F1419` |
| **Muted Steel** | `#9BA8B7` | Captions, axis metadata, engineering specs | Readable secondary hierarchy |
| **Royal Violet (Primary Accent)** | `#7650D7` | Primary interactive CTAs, active DAG nodes, `BrandDNA` badges | Matches `primaryAccentHex` (`shared-contracts`) |
| **Cyan Signal (Secondary Accent)** | `#49D5DF` | Reflow connectors, pipeline verification indicators, highlights | Matches `secondaryAccentHex` (`shared-contracts`) |
| **Editorial Paper (Light Mode)** | `#F8FAFC` / `#FFFFFF` | Print-ready briefs, accessible light mode landing view, slide alternates | Dark slate text `#111827` (`>15:1`) |
| **Verification Emerald** | `#10B981` | Passing test/gate pills (`48/48`, `PASS`, `VERIFIED`) | Honest status indication |
| **Caution Amber** | `#F59E0B` | Partial modules & open legal gate indicators (`CB-01..05`) | Honest disclosure visual cue |

## 3. Typography & Visual Grammar
- **UI & Presentation Headings:** `Inter` / `Segoe UI` (system geometric sans, crisp `-0.02em` tracking, weights `600`/`700`, zero decorative script fonts).
- **Technical Specs / IDs / Code / Metrics:** `JetBrains Mono` / `Cascadia Mono` / `Consolas` for schema versions (`SceneGraph v1.0`), QualityGate IDs (`QG-01..06`), and checksums.
- **Logo Mark (`creator-engine-mark.svg`):** Interlocking geometric rounded frame (`1:1` outer bracket + inner multi-aspect `4:5` / `16:9` node vector with central BrandDNA anchor diamond) rendered cleanly in `#7650D7` and `#49D5DF`. Avoids cliché AI sparkles or generic neon blobs.
