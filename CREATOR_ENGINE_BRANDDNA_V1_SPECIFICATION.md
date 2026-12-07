# CREATOR ENGINE — BRAND DNA v1.0 SPECIFICATION

**Date:** December 8, 2026  
**Scope:** Week 1, Day 4 — Machine-Readable Brand Governance Separating Deterministic & Advisory Rules  
**Implementations:** [`packages/brand-engine/src/index.ts`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/brand-engine/src/index.ts) (TypeScript) & [`engines/quality/brand_dna.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/quality/brand_dna.py) (Python Pydantic v2)

---

## 1. Deterministic vs Advisory Governance Separation

To avoid misleading buyers with non-deterministic claims, `BrandDNA v1.0` partitions brand governance into two explicit blocks:

| Block | `enforcementMode` | Enforced By | Example Rules |
| :--- | :---: | :--- | :--- |
| **`deterministicRules`** | `"deterministic"` | Pure mathematical & lexical validators (`0` AI required) | 6-digit hex palette tokens (`primary`, `secondary`, `accent`, `background`, `surface`, `text_primary`, `text_inverse`), WCAG 2.1 contrast (`contrastRatio >= 4.5` body / `>= 3.0` large), typography min sizes & weights, logo `minWidthPx` & `clearSpaceRatio` & `allowedCorners`, whole-word/stem `restrictedWords`, `requiredDisclaimers`, `enforcedSafeZones`. |
| **`advisoryGuidance`** | `"advisory_non_deterministic"` | Human reviewers or optional Tier 1/Tier 2 AI assist | `voiceTone`, `ctaStyle`, `creativeDirectionNotes`, `allowOptionalAiCopyRewrite`. **Explicitly marked non-deterministic.** |

---

## 2. Deterministic Primitives Implemented

- **WCAG 2.1 Luminance & Contrast Ratio:** Exact sRGB linearization and relative luminance math implemented symmetrically in TypeScript and Python.
- **Restricted Term Matcher:** Case-insensitive whole-word/stem regex boundary detection (`findRestrictedTerms` / `find_restricted_terms`).
- **Strict Validation:** Rejects non-6-hex palette values, out-of-range contrast/logo bounds, invalid safe zones, swapped enforcement modes, or wrong `schemaVersion`.
