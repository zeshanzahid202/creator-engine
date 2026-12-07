# CREATOR ENGINE — CYCLONEDX SBOM INDEX

**Date:** December 8, 2026  
**Format:** CycloneDX JSON (`specVersion: "1.5"`)  
**Schema Validation:** Validated structurally on Day 4 (`bomFormat`, `specVersion`, `urn:uuid` `serialNumber`, `version`, `metadata`, non-empty `components` with `type`, `bom-ref`, `name`, `version`, `licenses`).

---

## 1. Generated SBOM Artifacts

| File | Ecosystem / Scope | Component Count | SHA-256 Checksum | Link |
| :--- | :--- | :---: | :--- | :--- |
| **`SBOM_PYTHON.cdx.json`** | Active Python environment (`81` distributions, manifest gap & unused package tagging) | **81** | `D742A033BE4D17801DA1DC40F22541730373372A50182C3F89C2104B9773F666` | [SBOM_PYTHON.cdx.json](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_PYTHON.cdx.json) |
| **`SBOM_NODE.cdx.json`** | Root monorepo workspaces (`251`) + isolated `apps/brand-studio` (`346`, tagged isolated) | **597** | `E8ACC0B1B166F9882A4712CED30A671BB742D8889257FF9D15265C8DF785A0A2` | [SBOM_NODE.cdx.json](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_NODE.cdx.json) |
| **`SBOM_MEDIA_RUNTIME.cdx.json`** | FFmpeg/FFprobe host runtime posture, codecs, `cv2`/`PyAV`/`CTranslate2` native DLLs & `.pyd`s | **12** | `B25214754DD44C7266F648B91AE25EA7DB93470564EC6DAA581A6312FD371E57` | [SBOM_MEDIA_RUNTIME.cdx.json](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_MEDIA_RUNTIME.cdx.json) |

---

## 2. Companion Documents

- **Notices:** [`THIRD_PARTY_NOTICES.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/THIRD_PARTY_NOTICES.md)
- **IP Boundaries:** [`CREATOR_ENGINE_IP_BOUNDARY_REGISTER.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/CREATOR_ENGINE_IP_BOUNDARY_REGISTER.md)
- **Commercial License Risks:** [`CREATOR_ENGINE_COMMERCIAL_LICENSE_RISK_REGISTER.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/CREATOR_ENGINE_COMMERCIAL_LICENSE_RISK_REGISTER.md)
