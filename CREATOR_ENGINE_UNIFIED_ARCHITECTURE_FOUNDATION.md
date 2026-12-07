# CREATOR ENGINE — UNIFIED ARCHITECTURE FOUNDATION

**Date:** December 8, 2026  
**Scope:** Week 1, Day 4 — Target Monorepo Workspace Structure & Clean-Room Module Boundaries  
**Status:** Scaffolded, typechecked, and built cleanly on branch `dev/acquisition-mvp`

---

## 1. Strategic Structural Principle

To eliminate the historical silo between the FastAPI Video/AI Engine (`apps/api`, `apps/worker`, `apps/dashboard`, `engines/rendering`) and the isolated Hatch-origin Brand Studio (`apps/brand-studio`), Day 4 establishes a **clean-room unified workspace architecture** without deleting legacy apps or copying Hatch source files.

---

## 2. Clean-Room Packages & Applications

### Frontend & Contract Packages (`packages/`)
| Workspace Package | Path | Responsibility |
| :--- | :--- | :--- |
| **`@creator-engine/shared-contracts`** | [`packages/shared-contracts/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/shared-contracts/src/index.ts) | Platform safe zones (`PLATFORM_SAFE_ZONES`), aspect ratio presets (`PRESET_DIMENSIONS`), and white-label brand config contracts (`DEFAULT_WHITE_LABEL_CONFIG`). |
| **`@creator-engine/scene-engine`** | [`packages/scene-engine/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/scene-engine/src/index.ts) | Canonical `SceneGraph v1.0` TypeScript schema, strict deterministic constraint/timeline/DAG validation, and synthetic fixtures. |
| **`@creator-engine/brand-engine`** | [`packages/brand-engine/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/brand-engine/src/index.ts) | Canonical `BrandDNA v1.0` TypeScript schema, separation of deterministic enforceable rules vs subjective AI guidance, WCAG luminance & lexical evaluators. |
| **`@creator-engine/sdk`** | [`packages/sdk/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/sdk/src/index.ts) | Clean-room headless REST client SDK (`CreatorEngineClient`) decoupling integrations from `@hatch/space-sdk`. |

### Unified Studio Shell (`apps/studio/`)
- Clean-room React 18 + Vite 6 + TypeScript frontend workspace consuming `@creator-engine/shared-contracts`, `@creator-engine/scene-engine`, `@creator-engine/brand-engine`, and `@creator-engine/sdk`.
- **Zero dependency on `apps/brand-studio/` or `@hatch/space-sdk`**.
- **Zero external stock photography or Google Fonts CDN phone-home.**

### Python Engine Domain Boundaries (`engines/`)
| Python Package | Path | Responsibility |
| :--- | :--- | :--- |
| **`engines.shared_contracts`** | [`engines/shared_contracts/__init__.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/shared_contracts/__init__.py) | Safe zone & preset parity constants for backend/engine enforcement. |
| **`engines.media`** | [`engines/media/__init__.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/media/__init__.py) | Architectural facade over [`engines/rendering/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/rendering/__init__.py) exposing configurable runtime & codec capabilities cleanly without breaking legacy paths. |
| **`engines.reflow`** | [`engines/reflow/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/reflow/__init__.py) | Python `SceneGraph v1.0` Pydantic v2 schema + strict validator parity (`scene_graph.py`). |
| **`engines.quality`** | [`engines/quality/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/quality/__init__.py) | Python `BrandDNA v1.0` Pydantic v2 schema + deterministic rule evaluation (`brand_dna.py`). |
| **`engines.campaign`** | [`engines/campaign/__init__.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/campaign/__init__.py) | Clean interface boundary for Day 5+ Campaign Factory orchestration DAGs. |

---

## 3. Legacy Preservation & Clean Isolation Rules

- `apps/dashboard/`, `apps/website/`, `apps/api/`, and `apps/worker/` remain completely operational (`npm run build:website`, `npm run build:dashboard`, FastAPI/Worker tests passing).
- `apps/brand-studio/` remains isolated solely for legacy test/baseline reference until formally deprecated and replaced in `apps/studio/` on Week 2+.
