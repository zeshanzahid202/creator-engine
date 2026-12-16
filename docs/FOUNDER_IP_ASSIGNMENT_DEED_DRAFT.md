# CREATOR ENGINE — PRELIMINARY FOUNDER IP ASSIGNMENT DEED & OWNERSHIP CHECKLIST (`CB-05`)

> **LEGAL NOTICE & STATUS: `DRAFT FOR COUNSEL REVIEW — UNSIGNED`**  
> **Creating or holding this draft does NOT resolve `CB-05`.** Ownership transfer clearance occurs **only** after competent IP/corporate counsel finalizes jurisdiction-specific terms and all authorized signatories execute the deed with verified entity authority proof.

---

## 1. Parties & Transaction Context (To Be Completed by Legal Counsel)

- **Assignor (Individual Author / Founder):** `[Legal Full Name]`, `[National ID / Passport Ref — do not store in Git]`, `[Address]`
- **Seller / Assignee Entity (if assigning into corporate vehicle prior to Buyer APA):** `[UniEraX Legal Entity Name / Registration Number / Jurisdiction]` *(or direct assignment schedule to Acquirer under Asset Purchase Agreement)*
- **Subject Technology Asset:** **Creator Engine** (`v1.0.0-RC.2`, clean-room branch `dev/acquisition-mvp`), excluding **UniEraX** parent trade name, **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, quarantined **`apps/brand-studio/` (`@hatch/space-sdk`)**, and unrelated repositories.

---

## 2. Granular Component-Level Ownership & Provenance Inventory

| Module / Directory | Authorship & Development Origin | Third-Party & AI Assistance Disclosure | Exclusion / License Boundary | Status |
| :--- | :--- | :--- | :--- | :--- |
| **`apps/studio/`** | Original Founder UI authored cleanly (`Days 5–14 + RC.2`) | Uses standard MIT `react`, `react-dom`, `lucide-react` (ISC); AI-assisted drafting reviewed/edited/verified in repo | `0` `@hatch` refs; assignable subject to signed deed | Pending Deed |
| **`packages/{shared-contracts,scene-engine,brand-engine,sdk}/`** | Original TypeScript contracts, SceneGraph/BrandDNA validators & SDK client | Standard `typescript` dev tooling | Clean-room `100%` project-authored | Pending Deed |
| **`apps/api/` & `apps/worker/`** | Original FastAPI API, RBAC auth, media containment, async jobs, publishing & analytics endpoints | Depends on external PyPI runtime libs (`fastapi`, `sqlalchemy`, `pydantic`, `PyJWT`, `cryptography`, `alembic`) per `requirements.txt` | Clean-room Python source; PyPI libs pass through under upstream OSS licenses | Pending Deed |
| **`engines/{reflow,quality,campaign,intelligence,rendering,media,clipping,scene_analysis,audio_analysis,transcription,enhancement,orchestration,shared_contracts}/`** | Original SceneGraph reflow solver, BrandDNA checker, QualityGate, Campaign Factory, Workflow/Batch engines, SVG/PDF/PNG/WebP/Audio/Animation/Timeline pipelines & ProviderRegistry adapters | Uses installed runtime wrappers (`opencv-python` Apache-2.0 + LGPL DLL, `scenedetect` BSD-3, optional `faster-whisper` MIT, external configurable FFmpeg binary); `0` proprietary code copied from third-party platforms | Underlying OSS codecs/FFmpeg (`CB-01..03`) remain third-party OSS, NOT sold as Seller IP | Pending Deed |
| **`database/alembic/` & `database/migrations/`** | Original SQL & Alembic schema revisions (`0001..0004`) | None | Schema transfers; runtime SQLite `.db` files contain test/founder data & are **EXCLUDED** | Pending Deed |
| **`apps/brand-studio/` *(QUARANTINED)*** | Hatch-origin (`@hatch/space-sdk` legacy code) | Mixed / uncertain upstream Hatch Terms of Service export title | **`CB-04` STRICTLY EXCLUDED FROM ACQUISITION & RELEASE ARCHIVES** | **Excluded** |
| **Excluded UniEraX Products** | **UniEraX Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, parent brand/domains | N/A | **NEVER INCLUDED (`Schedule B` Firewall)** | **Excluded** |

---

## 3. Exact Founder / Legal Actions Required to Clear `CB-05`

1. **Identity & Entity Proof:** Provide official business registration / sole-proprietorship / incorporation records proving legal authority to convey Creator Engine IP from `[Founder]` / `[UniEraX]`.
2. **Contributor & Contractor Audit:** Confirm in signed writing whether any contractors, freelancers, or university collaborators contributed code; attach signed Work-for-Hire / IP Assignment agreements if applicable *(currently confirmed `1` primary author in local Git history starting at `aa68e00`)*.
3. **AI-Assisted Development Disclosure:** Confirm standard copyright/assignment disclosures regarding AI-assisted coding sessions used during clean-room engineering (`2026`), verified by human architecture, tests, and commits.
4. **Domain & Brand Detachment:** Register or assign standalone domain / clean brand asset or ensure buyer invokes `DEFAULT_WHITE_LABEL_CONFIG` to detach `UniEraX` branding post-closing.
5. **Execute Deed & APA Schedule A/B/C:** Have qualified IP counsel review and execute the final assignment instrument (`PKR 0` self-drafting stops here; paid counsel review is an owner legal expense outside this sprint).
