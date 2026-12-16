# Creator Engine — Final Intellectual Property & Ownership Register (`docs/FINAL_IP_REGISTER.md`)

**Verification Date:** 2026-12-16 (Day 14 Consolidation)  
**Cross-References:** [`INTELLECTUAL_PROPERTY_REGISTER.md`](INTELLECTUAL_PROPERTY_REGISTER.md), [`IP_ASSIGNMENT_SCHEDULE.md`](IP_ASSIGNMENT_SCHEDULE.md), [`FINAL_ACQUISITION_SCOPE.md`](FINAL_ACQUISITION_SCOPE.md), [`FINAL_LICENSE_DISCLOSURES.md`](FINAL_LICENSE_DISCLOSURES.md).  
**Transfer Scope Principle:** Exclusively authored UniEraX code transfers **subject to signing `CB-05` IP Assignment Deed**; open-source libraries transfer strictly under upstream licenses; quarantined/excluded UniEraX assets never leave UniEraX.

---

## Consolidated Ownership & Provenance Register (Section 10)

| Asset Class / Component | Exact Paths / Versions | Author / Owner | License | Transferability Decision | Restrictions / Open Legal Gates |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **1. Clean-Room Studio UI** | `apps/studio/` (`1.0.0`, `4` chunks) | UniEraX Founder *(Day 5–7)* | Proprietary *(excl. MIT deps)* | **Transferable** *(upon `CB-05`)* | Rebrandable via `DEFAULT_WHITE_LABEL_CONFIG`; `0` `@hatch` refs. |
| **2. Clean-Room TS Packages & SDK** | `packages/{shared-contracts,scene-engine,brand-engine,sdk}/` | UniEraX Founder *(Day 4–6)* | Proprietary | **Transferable** *(upon `CB-05`)* | Python/TS schema parity verified (`test_ts_contracts.mjs`). |
| **3. FastAPI Backend, Worker & DB Schemas** | `apps/api/`, `apps/worker/`, `database/alembic/versions/0001..0003` (`38` ORM tables) | UniEraX Founder | Proprietary | **Transferable** *(upon `CB-05`)* | `0` shared dependencies w/ UniEraX sister apps. |
| **4. Original Core Engines** | `engines/{reflow,quality,campaign,intelligence,rendering,...}` (`15` dirs) | UniEraX Founder | Proprietary Python code | **Transferable** *(upon `CB-05`)* | Zero patents claimed; relies on FOSS external CLI/libs (`CB-01..03`). |
| **5. Sales Assets, Screenshots, Demos & Procedural Templates** | `acquisition/{20..26}-*`, `packages/shared/sampleMedia.js`, `tpl_*` | UniEraX Founder *(Day 7–9)* | Proprietary | **Transferable** *(upon `CB-05`)* | Zero Unsplash/Google Fonts hotlinks; strip `UniEraX` branding post-close. |
| **6. Permissive Open-Source Stack** | `React`, `Vite`, `Lucide` (`ISC`), `FastAPI`, `SQLAlchemy`, `httpx`, `numpy`, `scenedetect`, `jszip` (`MIT` elected) | Upstream OSS Maintainers | MIT / ISC / BSD-3 / Apache-2.0 / MPL-2.0 | **Pass-Through OSS License** | Preserve copyright notices (`THIRD_PARTY_NOTICES.md`, `358`-comp SBOM). **Seller does NOT own OSS.** |
| **7. Native Media Python Wheels (`opencv-python 5.1.0.95`, `av 19.0.2`, `ctranslate2 4.9.0`)** | Installed via PyPI | Upstream Authors + bundled LGPL/vendor DLLs | Apache-2.0 / BSD-3 / MIT + **DLL notices/EULAs** | **Pending Legal Review (`CB-03`)** | Counsel must clear notice/relink obligations before frozen container distribution. |
| **8. Host Dev `ffmpeg` / `ffprobe` & GPL Codecs** | `N-128227` (`BtbN.FFmpeg.GPL`), `libx264`, `libx265` | FFmpeg / x264 / x265 Authors | **GPL-3.0-or-later / GPL-2.0-or-later** | **RESTRICTED — EXCLUDED** (`CB-01`) | Never bundled; buyers must supply clean `--disable-gpl --disable-nonfree` LGPLv2.1+ FFmpeg & check H.264/AAC codec patents (`CB-02`). |
| **9. Quarantined Hatch Sandbox** | `apps/brand-studio/` (`21` files, `@hatch/space-sdk`, `app.db*`) | Hatch / Unverified Mixed | Unverified Hatch ToS | **RESTRICTED — EXCLUDED** (`CB-04`) | Physically excluded from `Creator-Engine-Final` & `SBOM_RELEASE_RC1`. |
| **10. Excluded UniEraX Parent & Private Data** | **UniEraX** trademarks/entity, **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, `storage/*.db*`, `_backups/`, `.env*` | UniEraX / Private | Excluded | **NON-TRANSFERABLE (Schedule B Firewall)** | Explicitly protected in APA Schedule B & narrow non-compete carve-outs. |
