# Creator Engine — Transaction Structures & Deal Options (`acquisition/54-transaction-structures/`)

**Transfer Scope Rule (Non-Negotiable Across All Options):**  
Every deal option covers **Creator Engine (`v1.0.0-RC.1` clean-room release)** **ONLY**.  
Under NO structure may the buyer acquire **UniEraX (parent entity/brand)**, **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, private development SQLite databases (`storage/unierax.db`, `apps/brand-studio/app.db`), quarantined legacy `apps/brand-studio/` (`@hatch` provenance), credentials, or unrelated research.

---

## Option Comparison Matrix (`Option A – Option E`)

| Deal Option | Rights Transferred | Indicative Ask / Floor Band *(Post-`CB-01..05`)* | Payment Terms | Transition Support | Risk to UniEraX & IP Firewall |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Option A — As-Is Source & IP Asset Purchase** | Exclusive worldwide ownership of Creator Engine clean-room code, schemas, & docs; minimal support | **Ask `$55K–$75K`** *(Floor `$50K`)* | `100%` cash at Closing | Docs + `5 hrs` async Q&A over `7 days` | Lowest seller ongoing liability; requires clean warranties on IP provenance (`CB-05`). |
| **Option B — Core Engine IP Carve-Out *(SceneGraph + BrandDNA + DAG)*** | Exclusive IP transfer of core Python/TS engines + SDK (`engines/` + `packages/`), optionally retaining UI/future unrelated work | **Ask `$85K`** *(Range `$55K–$85K`)* | `100%` cash at Closing (or `85% / 15%` 14-day test) | `15 hrs` technical walkthrough over `14 days` | High buyer focus (especially DAMs/Media APIs like `Cloudinary`, `Frontify`); cleanly separates UI skinning. |
| **Option C — Complete Acquisition + Guided Transition *(RECOMMENDED)*** | Full exclusive IP & source ownership (`creator-engine-v1.0.0-RC.1` package, SDK, UI, tests, data room) + integration onboarding | **Ask `$125K`** *(Range `$75K–$140K`)* | `85%–100%` cash at Closing + optional `15%` 30-day CI/DB verification | `30–40 hrs` structured onboarding over `30 days` | **Optimal cash + buyer confidence.** Highest closing probability with Tier-A/C/D strategic acquirers. |
| **Option D — Non-Exclusive White-Label / OEM License *(Fallback Only)*** | Non-exclusive, perpetual or annual multi-tenant source/SDK license for buyer's internal platform; UniEraX retains IP | **`$25K–$45K`** upfront OEM fee *(or `$15K–$25K/yr`)* | `100%` annual/upfront wire before repo key release | `10–15 hrs` setup over `14 days` | Preserves UniEraX ownership, **but** fails full strategic exit objective unless used for interim non-exclusive cash before full sale; *never grant non-exclusive rights if an active Option C buyer demands exclusivity!* |
| **Option E — Hybrid Milestone Structure** | Full exclusive Option C IP transfer once Closing cash clears; final tranche contingent on objective technical acceptance | **`$75K–$95K`** closing + **`$20K–$30K`** acceptance | `75%–80%` cash Closing + `20%–25%` 30-day technical escrow | `30 days` structured CI deployment | Acceptable **ONLY** with binary objective pass/fail technical milestones (e.g., Docker/Postgres/pytest green in buyer CI), **NEVER** buyer-controlled future sales earn-outs. |

---

## Mandatory Carve-Out & Schedule B Exclusions (All 5 Options)

To protect UniEraX's official launch and remaining six products legally, every Term Sheet / LOI / APA must embed **Schedule B — Excluded Assets**:
1. The **UniEraX** parent trade name, domain, corporate entities, social handles, and trademarks (buyer must rebrand Creator Engine UI/package names within `14–30` days post-close).
2. Unrelated UniEraX commercial products & R&D: **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, and any unrelated AI agent research outside `engines/`, `apps/studio`, `apps/api`, `apps/worker`, `packages/`, and `database/alembic/` of Creator Engine.
3. Quarantined legacy directory `apps/brand-studio/` and legacy un-unified mock `apps/dashboard/`.
4. All personal/developer local databases (`storage/unierax.db`, `apps/brand-studio/app.db*`) and local backups (`_backups/`).
5. All third-party LGPL/MIT/Apache/BSD dependencies (`THIRD_PARTY_NOTICES.md`, CycloneDX SBOM) transferred solely under their respective open-source terms.
