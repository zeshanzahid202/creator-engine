# Creator Engine — Buyer Demo Checklist (`DEMO_CHECKLIST.md`)

**Status:** Phase 7 — Operator Execution Checklist

## Day Before
- [ ] Confirm clean git status on `chore/phase7-buyer-demo-readiness` (no private `.env` or personal files open).
- [ ] Verify operator credentials exist in the isolated demo SQLite DB (`scripts/create_operator.py`).
- [ ] Run `npm run build` and `npm test` (confirm Website + Studio bundles are current).
- [ ] Confirm fallback screenshots exist (`audit_evidence/website-visual/*.png`).
- [ ] Close personal browser profiles, email, Slack/WhatsApp notifications, and unrelated terminal histories.

## 1 Hour Before
- [ ] Start included services only: `npm run dev:full` (Website `:3000`, Studio `:3002`, FastAPI `:8000`). Confirm `:3001` (legacy dashboard) is **NOT** running.
- [ ] Verify `http://127.0.0.1:8000/api/v1/health` returns `200 OK` (`healthy`).
- [ ] Verify Website (`:3000`) shows `"Request a Private Demo"` CTA and loads cleanly on desktop & mobile viewport.
- [ ] Verify Studio (`:3002`) loads Project Launcher and can open a fictional demo project.
- [ ] Plug in charger, check internet stability (demo core works offline), set Do Not Disturb ON.
- [ ] Prepare a second clean browser profile / window showing only demo tabs.

## Live Demo (10 min — follow `BUYER_DEMO_SCRIPT.md`)
- [ ] `0:00–1:00` Positioning + UniEraX exclusion stated clearly.
- [ ] `1:00–2:00` Website perimeter + `"Request a Private Demo"` CTA (no checkout/pricing/signup).
- [ ] `2:00–5:00` Studio Project Launcher → core working modules → `.ceproj` export.
- [ ] `5:00–7:00` FastAPI `/docs` health + verified counts (`225` ops, `24` endpoint files, `43` tables).
- [ ] `7:00–8:30` Honest status: 13 working / 4 partial, GPLv3 host FFmpeg not bundled, unsigned desktop RC.
- [ ] `8:30–10:00` Clean snapshot handover & legal/technical diligence next step.

## Fallback Plan (If Live Step Fails)
- If `:3000` or `:3002` fails to render → switch to local static screenshots in `audit_evidence/website-visual/` and state the exact local error honestly.
- If FFmpeg render times out → explain host FFmpeg dependency and show pre-verified timeline metadata/config without faking a live render.
- If recording a fallback video locally: use Windows Game Bar (`Win+G`) or OBS at 1080p following `BUYER_DEMO_SCRIPT.md` (*note: no video file has been recorded or verified inside this repo*).

## After Demo
- [ ] Record buyer questions not covered in `DEMO_QA.md`.
- [ ] Stop demo services (`Ctrl+C` or kill processes on `:3000`, `:3002`, `:8000`).
- [ ] Do not send seller `.env`, local SQLite DBs, or `apps/brand-studio/`.
