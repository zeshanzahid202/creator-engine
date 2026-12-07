# CREATOR ENGINE — DEPENDENCY SECURITY REMEDIATION REPORT

**Date:** December 8, 2026  
**Scope:** Week 1, Day 4 — Reconciling Day 2 vs Day 3 Dependency Vulnerability Discrepancy & Safely Patching React Router Advisories  
**Status:** Reconciled & Remediated (`0` open npm audit vulnerabilities across root and `apps/brand-studio`)

---

## 1. Root Cause of the Day 2 vs Day 3 Discrepancy

Earlier documentation showed an apparent contradiction regarding Node dependencies:
- **Day 2 `npm audit` output (`react-router-dom@6.28.1` / `6.30.6`):** Reported **`2 vulnerabilities (1 high, 1 moderate)`** tied to `react-router@6.30.6` (`GHSA-x8j4-g9rr-8j87` High; `GHSA-wrjc-x8rr-h8h6`, `GHSA-337j-9hxr-rhxg`, `GHSA-7m2v-44vx-v55w` Moderate).
- **Day 3 `CREATOR_ENGINE_UPDATED_VULNERABILITY_REGISTER.md`:** Labeled row `LOW-01` as severity `"Low"` (inherited from the heuristic label in `CREATOR_ENGINE_SECURITY_REMEDIATION_PLAN.md §3`) while still noting `(1 High, 1 Moderate in npm audit)` inside its text description.

**Audit Reconciliation:**
- **`GHSA-x8j4-g9rr-8j87` (High, CWE-400 / CWE-1333):** Polynomial-time ReDoS in `matchPath` / `matchRoutes` trailing-slash handling (`react-router 6.0.0 - 7.18.2`) **WAS active** in the client bundle for `apps/website` and `apps/dashboard`.
- **`GHSA-wrjc-x8rr-h8h6` (Moderate, CVE-2025-68470 bypass) & `GHSA-7m2v-44vx-v55w` (Moderate):** Open redirect normalization bypasses (`<Link>`, `useNavigate`, `redirect()`).
- **`GHSA-337j-9hxr-rhxg` (Moderate):** Arbitrary constructor injection via SSR `deserializeErrors()` — **non-reachable** in `apps/website` / `apps/dashboard` because both apps use client-side SPA `BrowserRouter` without SSR hydration.

Because `react-router@6.30.6` was already the terminal 6.x release on npm (`fixAvailable` pointed to `7.18.7`), Day 3 mislabeled the open tracking row as `Low` instead of `High / Moderate`.

---

## 2. Remediation Action & Compatibility Verification

Instead of running `npm audit fix --force`, static compatibility across all router imports in `apps/website` and `apps/dashboard` was verified first:
- All callsites use only core compatibility exports (`BrowserRouter`, `Routes`, `Route`, `Link`, `useLocation`, `useNavigate`).
- Peer dependency check (`npm view react-router-dom@7.18.7 peerDependencies`) confirmed React 18 compatibility (`"react": ">=18"`, `"react-dom": ">=18"`).
- Upgraded `react-router-dom` cleanly in workspaces (`apps/website` and `apps/dashboard`) to `^7.18.7` (resolved `react-router-dom@7.18.7` deduped).

---

## 3. Post-Patch Audit & Build Results

| Check | Result Before Patch | Result After Patch (`7.18.7`) |
| :--- | :--- | :--- |
| Root `npm audit` | `1 high, 1 moderate` (2 total) | **`0` vulnerabilities** (`200` audited packages) |
| `apps/brand-studio` `npm audit` | `0` vulnerabilities | **`0` vulnerabilities** |
| `npm run build:website` | Passed (`6.30.6`) | **Passed** (`vite v6.4.6`, `15.23s`) |
| `npm run build:dashboard` | Passed (`6.30.6`) | **Passed** (`vite v6.4.6`, `20.82s`) |
| `node scripts/test-runner.js` | `93 Passed, 0 Failed` | **`93 Passed, 0 Failed`** |
