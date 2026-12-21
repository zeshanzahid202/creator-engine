# STEP 25 — Publishing Planner, Authorized Platform Integrations & Analytics

**Date:** 2026-12-21  
**Branch:** `dev/acquisition-mvp`  
**Status:** `REVIEW REQUIRED`

## 1. Summary of Changes

1. **Offline Publishing Checklist & OAuth Guardrails ([publishing.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/api/app/api/v1/endpoints/publishing.py)):**
   - Added `GET /api/v1/publishing/posts/{post_id}/checklist?tz=...` exporting an offline manual publishing checklist (Markdown + platform specs, timezone, required OAuth scopes, and OAuth blocker status).
   - Verified all 5 social platform connectors (`youtube`, `instagram`, `facebook`, `linkedin`, `tiktok`) report honest unconfigured OAuth status and fail closed (`503`) on live publish without configured credentials/consent.

2. **Publishing & Analytics Studio UI ([AnalyticsAndPublishingPanel.tsx](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/studio/src/components/AnalyticsAndPublishingPanel.tsx)):**
   - **AnalyticsStudioPanel:** Clearly separated **Workspace-Local Operational Facts (SQLite DB)** (with timezone selector and last-synced timestamp) from **Permissioned External Social Insights (`Not Connected — OAuth Authorization Required`)**, plus **Export JSON** alongside **Export CSV**.
   - **PublishingStudioPanel:** Added `QUEUE` / `DAY` / `WEEK` / `MONTH` calendar view switcher, timezone selector, **Hashtags**, **Approval State** (`draft`, `pending_approval`, `approved`), **Manual Checklist** export per post, and an explicit **Confirm Live Publish** consent gate.

3. **Verification Suite ([test_step25_publishing_analytics.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/tests/test_step25_publishing_analytics.py)):**
   - Verified honest unconfigured OAuth state across all 5 social connectors, calendar CRUD, `.ICS` export, timezone-aware manual checklist export, fail-closed `503` on unconfigured live publish, and real SQLite DB analytics reconciliation + CSV export.

## 2. Verification Results

| Check | Command | Result |
|---|---|---|
| Step 25 Pytest Suite | `python -m pytest tests/test_step25_publishing_analytics.py -v --tb=short` | **1 passed in 49.06s** |
| Studio TypeScript Check | `npm run typecheck:studio` | **0 errors** |
| TS Contract Verification | `node tests/test_ts_contracts.mjs` | **Passed** |
| Studio Production Build | `npm run build:studio` | **Built in 18.11s** |
| Live Playwright Edge QA | Isolated API (`8205`) + UI (`3205`), `msedge` headless | **Passed** (`CONSOLE_ERRORS: 0`, `PAGE_ERRORS: 0`, `BAD_RESPONSES: 0`) |

## 3. External Blockers & Evidence

- **External Blockers:** Live external social publishing and external social insights for YouTube, Instagram, Facebook, LinkedIn, and TikTok require configured platform OAuth app credentials (`YOUTUBE_CLIENT_ID`, `META_APP_ID`, `LINKEDIN_CLIENT_ID`, `TIKTOK_CLIENT_KEY`) and user-authorized test accounts.
- [audit_evidence/step-25/step25-publishing-analytics.png](audit_evidence/step-25/step25-publishing-analytics.png)
- [audit_evidence/step-25/README.md](audit_evidence/step-25/README.md)
- [tests/test_step25_publishing_analytics.py](tests/test_step25_publishing_analytics.py)
