# Creator Engine — Final QA & Release Sign-Off (`FINAL_QA_SIGNOFF.md`)

**Date:** 2027-01-01  
**Branch:** `chore/phase8-final-qa-signoff`  
**Base SHA:** `6319b675b9c9774151a70ee5b6b79106d309d0c6` (`chore/phase7-buyer-demo-readiness`)  
**Environment:** Windows 10/11 x64 · Node `v24.18.1` · Python `3.14.5` · `pytest 9.2.0` · FFmpeg host binary `N-128227-g4811625b5f-20261031` (`GPLv3`, **not bundled**)  
**Ports at Sign-Off:** FastAPI `:8000` listening (pre-existing); `:3000`, `:3001`, `:3002` stopped.

---

## 1. Dual Verdicts (Separate)

| Verdict Target | Result | Basis |
| :--- | :---: | :--- |
| **A. Private Buyer Technical Preview** | **CONDITIONAL GO** | Targeted pytest suites (`25/25` across Phase 5 security, Playwright smoke, Step 28 hardening/IDOR, Vault/SSRF, Part 02/Phase 3/Phase 4), `npm run typecheck`, `npm test` (`87/87`), `npm audit` (`0` vulns), and handover dry-run (`807` included / `83` excluded / `0` leaks) **PASS**. Operator must still run **2× live timed rehearsals**, **fresh post-Phase-7 screenshots**, and **manual Launcher CRUD clicks** before inviting a live buyer. |
| **B. Exclusive-Buyout Closing / Transfer** | **NO-GO** | Blocked on external/non-engineering gates: legal counsel review of FFmpeg LGPL posture & native Python wheels (`ctranslate2`, `opencv-python`), unsigned Windows desktop RC (`v1.1.0-RC.3` predates Phases 3–8), buyer/founder decisions on pricing, support terms, signing cert, `appId`/scope rename, and formal IP assignment sign-off. |

---

## 2. Gate-by-Gate Evidence Table

| Gate / Check | Command / Evidence | Result | Notes |
| :--- | :--- | :---: | :--- |
| Playwright Studio E2E smoke | `pytest tests/test_playwright_studio_e2e.py -v` | **PASS** | `1 passed in 16.60s` (disproved Phase 7 hang hypothesis) |
| Part 02 / Phase 3 / Phase 4 pipelines | `pytest tests/test_part02_providers_api.py tests/test_phase3_api.py tests/test_phase4_ai.py -v` | **PASS** | `3 passed in 54.75s` |
| Step 28 hardening + Vault / SSRF / IDOR | `pytest tests/test_step28_hardening_gate.py tests/test_providers_typevault_external.py -v` | **PASS** | `14 passed in 13.21s` (`401`/`403` IDOR, traversal, Fernet, SSRF guard, secret redaction) |
| Phase 5 security hardening suite | `pytest tests/test_phase5_security_hardening.py -v` (Phase 6 commit `d28491c`) | **PASS** | `7 passed in 8.08s` (`ALLOW_PUBLIC_REGISTRATION=False` default verified) |
| Full `115`-test `pytest` suite | Full single-process run | **NOT COMPLETED** | Prior single run stalled ~17m55s; targeted subsets above all passed cleanly. Run with `pytest-timeout` in CI |
| TypeScript typecheck | `npm run typecheck` | **PASS** | `EXIT_TC=0` (`studio`, `shared-contracts`, `scene-engine`, `brand-engine`, `sdk`) |
| Monorepo verification runner | `npm test` (`node scripts/test-runner.js`) | **PASS** | `87 Passed, 0 Failed`, `EXIT_TEST=0` |
| npm dependency audit | `npm audit --audit-level=high --json` (Phase 6) | **PASS** | `0` vulnerabilities across `299` deps |
| Python `pip-audit` | `python -m pip_audit --version` (Phase 6) | **NOT RUN** | `No module named pip_audit` |
| Handover archive dry-run | `git ls-files` perimeter filter | **PASS** | `890` total → **`807` included**, `83` excluded/archived, **`0` forbidden leaks** |
| Clean-copy temp-dir rebuild & desktop rebuild | Manual runbook in `HANDOVER_MANIFEST.md` | **NOT RUN** | Pre-existing `RC.3` exe must **not** be demoed as current |
| 2× live rehearsals, fresh screenshots, Launcher CRUD | `BUYER_DEMO_SCRIPT.md` + `DEMO_CHECKLIST.md` | **NOT RUN** | Required manually before buyer preview call |

---

## 3. Demo Startup, Reset, Shutdown & Fallback Pack

```powershell
# Start canonical included demo surfaces (Website :3000, Studio :3002, API :8000)
npm run dev:full

# Provision local operator (public self-registration is disabled by default)
python scripts/create_operator.py --email demo@local.test --name "Demo Operator"

# Health check
curl http://127.0.0.1:8000/api/v1/health

# Stop all services: Ctrl+C in npm run dev:full terminal
```

- **Demo materials & fallback pack:** `docs/sale/BUYER_DEMO_SCRIPT.md`, `BUYER_ONE_PAGER.md`, `DEMO_QA.md`, `DEMO_CHECKLIST.md`, `audit_evidence/website-visual/*.png` (pre-Phase-4 fallback only; recapture fresh post-Phase-8 screenshots before call).

---

## 4. Known Limitations to Disclose Out Loud

1. Four partial modules (**AI Video**, **Publishing**, **Analytics**, **Review & Collab**).
2. Host **FFmpeg is GPLv3** — **not** bundled; buyer/commercial release requires host-supplied or audited LGPLv2.1+ FFmpeg.
3. Windows desktop RC (`v1.1.0-RC.3`) is **unsigned**, requires host Python & FFmpeg, and predates Phases 3–8.
4. Browser JWT tokens live in `localStorage` (`60`-min expiry; cookie/keychain migration recommended for public multi-user SaaS).
5. Static contact form has no email backend wired.
6. **UniEraX** and all other UniEraX products are permanently excluded from the deal.

---

## 5. Rollback / Recovery Note
To return to Phase 7 state if any Phase 8 doc/change needs reverting:
```bash
git checkout chore/phase7-buyer-demo-readiness
```

---

## 6. Phase 9 Live Deployment Findings & Status (2027-01-01)

- **Website:** `https://creator-engine-pi.vercel.app/` (currently returns `200` on `/`, `404` on deep links until latest `apps/website/vercel.json` + Phase 9 fixes are pushed/redeployed).
- **Studio:** `https://creator-engine-studio.vercel.app/` (currently returns `200`; Phase 9 removes public **"Register Workspace"** toggle and adds real `${API_BASE}/health` Online/Offline status banner).
- **Backend API (`apps/api`):** **BLOCKED** for zero-card cloud hosting — Railway, Render (requested `$1` verification card even on Free), and Hugging Face Docker Spaces (`PRO` paid plan) all blocked cardless deployment. Vercel Serverless is unsuitable for persistent SQLite + uploads + FFmpeg worker. Full backend runs locally via `npm run dev:full`.
- **Founder-approved terms:** Support = **14 days from handover, up to 8 hours total** (handover questions & defects in included perimeter only); **NO public price** on website (internal target/ask kept strictly private outside public website).

---

## 7. Sign-Off (Leave Blank — Do Not Auto-Sign)

- **Founder (Zeshan Zahid):** ___________________________ Date: ____________
- **Buyer Technical Reviewer:** __________________________ Date: ____________
- **Legal / IP Counsel:** ________________________________ Date: ____________
