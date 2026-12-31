# Creator Engine — Exclusive Buyout Transfer Checklist (`TRANSFER_CHECKLIST.md`)

**Status:** Phase 6 — Engineering checklist (**NOT legal advice**)  
**Transaction Model:** Exclusive one-buyer buyout; Creator Engine leaves UniEraX permanently.

---

## 1. IP & Asset Existence Matrix (Evidence-Based)

| Item | Status | Evidence / Closing Action |
| :--- | :---: | :--- |
| Source code (`apps/studio`, `apps/website`, `apps/api`, `apps/worker`, `apps/desktop`, `packages/*`, `engines/*`, `database/*`) | **EXISTS** | Verified in git (`chore/phase6-packaging-licensing-transfer`) |
| Technical & sale docs (`docs/sale/*`, `README.md`, `INSTALLATION.md`, `DEPLOYMENT.md`, `THIRD_PARTY_NOTICES.md`, SBOMs) | **EXISTS** | Verified in git |
| Darkroom Editorial design tokens & UI (`apps/studio`, `apps/website`) | **EXISTS** | Committed in `eb6e338`, `171f026`, `0260063` |
| Dedicated Creator Engine domain name | **UNKNOWN** | Not recorded in repo; founder to confirm |
| Dedicated Creator Engine trademark registration | **UNKNOWN** | Not recorded in repo; founder to confirm |
| Dedicated Creator Engine social / store / developer accounts | **DOES NOT EXIST** | No OAuth/store accounts provisioned in repo |
| Code-signing certificate (Windows EV/OV, Apple Developer ID) | **DOES NOT EXIST** | Desktop RC is **unsigned**; buyer must supply own certificate |
| Production cloud hosting / SaaS database / email SMTP account | **DOES NOT EXIST** | Local-first only; contact form is static preview |
| Seller AI/OAuth provider API keys | **EXCLUDED** | Zero seller keys ship; buyer uses own BYOK keys |
| UniEraX brand, domains, and other UniEraX products | **EXCLUDED** | Never transfers with Creator Engine |
| `apps/brand-studio/` (`@hatch/space-sdk`) | **EXCLUDED** | Quarantined; excluded from deal & desktop package |
| `apps/dashboard/` (`:3001`) | **ARCHIVE-SOURCE-ONLY** | Withheld unless explicitly listed in sale agreement |

---

## 2. Signing & Packaging Decisions (Founder / Buyer Required)

| Decision | Options | Recommendation |
| :--- | :--- | :--- |
| **Desktop installer signing** | (a) Seller signs before transfer · (b) Buyer signs after transfer with buyer cert · (c) Handover as unsigned source + build scripts | **(b) or (c)** — avoids seller cert tying product identity to UniEraX |
| **FFmpeg redistribution** | (a) Ship host-installed external FFmpeg requirement · (b) Build/ship audited LGPLv2.1+ FFmpeg (`docker/Dockerfile.lgpl-ffmpeg` pattern) | **(a)** for immediate source buyout; **(b)** before public commercial installer release |
| **Source delivery format** | (a) Clean snapshot archive of included paths · (b) Full git bundle with history | **(a)** clean snapshot archive (eliminates `brand-studio` & UniEraX history leakage) |
| **Legacy `apps/dashboard/` archive** | (a) Withhold · (b) Transfer as separate read-only appendix | **(a)** withhold unless buyer explicitly requests historical reference |
| **Final `appId` & npm scope** | Buyer picks neutral identifier (e.g. `@creator-engine/*`, `com.<buyer>.creatorengine`) | Execute atomic rename immediately after sale using `LICENCE_AND_IP_INVENTORY.md` map |
| **Support / transition terms** | Documentation walkthrough, defect-fix window, response SLA | **NOT APPROVED** in repo — negotiate separately in sale agreement |

---

## 3. Pre-Closing Blockers & Legal Review Needed

1. **Legal counsel review:** Third-party licence review of Python native wheels (`ctranslate2` vendor DLLs, `opencv-python` LGPLv2.1 DLLs), FFmpeg LGPL/patent posture, and IP assignment agreement drafting.
2. **Phase 7 Demo Readiness Gate (Carryover NOT RUN):**
   - Desktop + mobile browser visual check of updated website & Studio entry screens (contrast, overflow, `"Request a Private Demo"` CTA).
   - Interactive Project Launcher smoke test (create, rename, duplicate, archive, restore, delete, export, import + invalid bundle rejection).
3. **Final release rebuild:** Rebuild `apps/desktop` installer from the final committed SHA after buyer-neutral `appId` rename and signing (existing `RC.3` exe predates Phases 3–6).
4. **Seller non-use / non-resale clause:** Include standard exclusive-buyout IP assignment and non-resale obligations in final purchase agreement.
