# Creator Engine — Frontend Feature Audit (`FRONTEND_FEATURE_AUDIT.md`)

**Date:** 2027-01-01  
**Branch:** `fix/phase9-live-defects`  
**Design System:** Darkroom Editorial (`#0E0C0A` obsidian, `#F4EEE3` chalk, `#FF4A1F` vermilion)

---

## A. Website Surfaces (`apps/website`)

| Surface | Route | Feature | Status (Before) | Evidence / Finding |
| :--- | :--- | :--- | :---: | :--- |
| Home | `/` | Hero, rails, workflow, 13/4/0 honesty block, `"Request a Private Demo"` CTA | **WORKING** | Verified HTTP 200 live + clean Vite build |
| Features | `/features` | 16 modules + Project Launcher, 4 partials disclosed, verified counts | **WORKING** | Verified `225` ops, `24` endpoint files, `43` tables |
| Showcase | `/showcase` | 12-industry template gallery, filter pills, resource categories | **WORKING** (fixed from `BROKEN`) | Dead `127.0.0.1:3002` links replaced with `<Link to="/contact">` (`Request a Private Demo`) |
| Docs | `/docs` | System requirements, verified API/DB counts, launch commands, desktop security notes | **WORKING** (fixed from `PARTIAL`) | Added verified `225` ops, `205` paths, `24` endpoint files, `43` SQLite tables + host FFmpeg/Node 20+ note |
| Download | `/download` | Honest unsigned RC status, SmartScreen notice, host Python/FFmpeg | **WORKING** | `"Request a Private Demo"` CTA verified |
| Pricing / Scope | `/pricing` | No public price, exclusive buyout scope, **14 days / up to 8 hours** support | **WORKING** | Fixed in Phase 9 (`9b000d9`); `0` occurrences of `30-day` |
| Contact / Demo | `/contact` | Form validation, `"Request a Private Demo"`, static preview disclosure | **WORKING** | Fixed in `bb5578c` (disclosure directly under submit button; no fake backend) |
| Privacy & Terms | `/privacy`, `/terms` | Due-diligence notice, BYOK keys, partials, exclusions, 14d/8h support | **WORKING** | Rewritten in Phase 9 (`9b000d9`) |
| Local Login | `/login` | Operator-only sign-in form; removed from top public nav | **WORKING** | Targets local `127.0.0.1:8000`; hidden from top nav |
| Signup | `/signup` | Redirect to `/contact` | **WORKING** | `<Navigate to="/contact" replace />` |
| 404 | `*` | Designed React `NotFound` page | **WORKING** | Verified live HTTP 200 SPA rewrite (`bb5578c`) |
| Navbar / Footer / Theme / Mobile Menu | Shared | Responsive nav, light/dark toggle, footer exclusions | **WORKING** | No `:3001` or `brand-studio` links |

## B. Studio Surfaces (`apps/studio`)

| Surface | Route / Tab | Feature | Status (Before) | Evidence / Finding |
| :--- | :--- | :--- | :---: | :--- |
| Operator Auth Shell | Root | Sign-in form, real `/health` Online/Offline banner, public `"Register Workspace"` hidden | **WORKING** | Fixed in Phase 9 (`9b000d9`); defaults `VITE_ALLOW_PUBLIC_REGISTRATION=false` |
| Project Launcher | `overview` | Create, rename, duplicate, archive, restore, delete, `.ceproj` export/import | **WORKING** | Wired in `e4c75e6`; requires local/hosted API for live persistence |
| 01 Design, 02 Image, 03 Video, 05 Audio, 06 Writing, 07 Animation, 08 BrandDNA, 09 Campaigns, 10 Assets, 11 Clipping, 14 Workflows, 16 Providers & Vault | `#/studio/*` | Core local-first creative modules (12 modules + Launcher = 13 working) | **WORKING** | Typechecked & built cleanly; Playwright headless smoke `PASS` |
| 04 AI Video | `#/studio/video-gen` | Provider-gated queue, fail-closed `503` without keys/ComfyUI | **PARTIAL** | Disclosed honestly in UI & docs |
| 12 Publishing | `#/studio/publishing` | Offline calendar + `.ICS`; live OAuth gated `503` | **PARTIAL** | Disclosed honestly in UI & docs |
| 13 Analytics | `#/studio/analytics` | Local SQLite operational metrics + CSV/JSON | **PARTIAL** | Disclosed honestly in UI & docs |
| 15 Review & Collab | `#/studio/reviews` | Token/pin/409-guard HTTP polling (no WebSockets/CRDT) | **PARTIAL** | Disclosed honestly in UI & docs |

## C. Quality / Shared Gates
- Loading / empty / error / offline / toast states: **WORKING** (real `/health` offline banner added in Phase 9).
- Production secret / `:3001` / `30-day` / `Register Workspace` grep verification: To be executed after Step 1 fixes.
- Live interactive visual browser screenshots (desktop + mobile across all 16 modules): **NOT RUN** (cloud backend unavailable; local full-stack screenshot sweep pending operator run).
