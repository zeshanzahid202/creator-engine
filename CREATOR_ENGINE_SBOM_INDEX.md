# CREATOR ENGINE — CYCLONEDX SBOM INDEX

**Date:** December 8, 2026  
**Format:** CycloneDX JSON (`specVersion: "1.5"`)  
**Schema Validation:** Validated structurally on Day 4 (`bomFormat`, `specVersion`, `urn:uuid` `serialNumber`, `version`, `metadata`, non-empty `components` with `type`, `bom-ref`, `name`, `version`, `licenses`). Regenerated after Day 4 TypeScript workspace devDependency and clean-room `@creator-engine/*` additions.

---

## 1. Final Day 4 SBOM Artifacts

| File | Ecosystem / Scope | Component Count | SHA-256 Checksum | Link |
| :--- | :--- | :---: | :--- | :--- |
| **`SBOM_PYTHON.cdx.json`** | Active Python environment (`81` distributions, manifest gap & unused package tagging) | **81** | `5C8F7476B54B3C955F50F26E35F269AF4A43222E4811B430787FDF476DF9796D` | [SBOM_PYTHON.cdx.json](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_PYTHON.cdx.json) |
| **`SBOM_NODE.cdx.json`** | Root monorepo workspaces (`265`) + isolated `apps/brand-studio` (`346`, tagged isolated) | **611** | `70A099C22CED28CC896BC549701969764EA83216D19DEFEE8214A1AEB6B18D5C` | [SBOM_NODE.cdx.json](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_NODE.cdx.json) |
| **`SBOM_MEDIA_RUNTIME.cdx.json`** | FFmpeg/FFprobe host runtime posture, codecs, `cv2`/`PyAV`/`CTranslate2` native DLLs & `.pyd`s | **12** | `EDCD836956250CABFC3AB64BA3B366CFDC441EB37FC8D15D678D1D394A33860F` | [SBOM_MEDIA_RUNTIME.cdx.json](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_MEDIA_RUNTIME.cdx.json) |

---

## 2. Companion Documents

- **Notices:** [`THIRD_PARTY_NOTICES.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/THIRD_PARTY_NOTICES.md)
- **IP Boundaries:** [`CREATOR_ENGINE_IP_BOUNDARY_REGISTER.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/CREATOR_ENGINE_IP_BOUNDARY_REGISTER.md)
- **Commercial License Risks:** [`CREATOR_ENGINE_COMMERCIAL_LICENSE_RISK_REGISTER.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/CREATOR_ENGINE_COMMERCIAL_LICENSE_RISK_REGISTER.md)
