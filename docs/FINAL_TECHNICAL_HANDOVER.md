# Creator Engine — Final Engineering Handover & Buyer Infrastructure Guide (`docs/FINAL_TECHNICAL_HANDOVER.md`)

**Handover Baseline:** `Creator Engine v1.0.0-RC.1` (`dev/acquisition-mvp`, `2026-12-16`)  
**Target Audience:** Incoming Acquirer Principal Engineers, DevOps/SREs, & Security Teams  
**Consolidates:** `docs/BUYER_HANDOVER_GUIDE.md` + Day 14 Sections 14 & 21 (including full buyer-controlled infrastructure isolation instructions).

---

## 1. Repository & Clean-Room Architecture Map

```text
├── apps/
│   ├── studio/              # Clean-room React 18 / TS Unified Studio (9 active tabs, 4 lazy Vite chunks)
│   ├── api/                 # FastAPI REST backend (80 paths / 92 HTTP ops, Argon2id, RBAC, traversal safety)
│   ├── worker/              # Async media/job worker handlers (embedded in API lifespan locally)
│   ├── dashboard/ & website/# Legacy Phase-01 JSX UIs (route-split; contains deprecated static mocks)
│   └── brand-studio/        # QUARANTINED Hatch legacy (@hatch/space-sdk) — EXCLUDED from Buyer Delivery!
├── engines/                 # 15 core Python domain packages (zero HTTP coupling)
│   ├── reflow/              # SceneGraph v1.0 schema, 5-stage reflow solver, templates, SHA-256 scene hash
│   ├── quality/             # BrandDNA v1.0 validator, WCAG contrast, restricted lexicon & QualityGate fixes
│   ├── campaign/            # 7-step Workflow DAG (retry/cancel), Batch CSV/JSON engine & Campaign Factory
│   ├── intelligence/        # ProviderRegistry (deterministic, Ollama, BYOK OpenAI-compat, Gemini)
│   └── rendering/           # SVG, OpenCV PNG/JPEG, PDF 1.4, ZIP bundler, Audio WAV, FFmpeg WebM composer
├── packages/                # Clean-room TS npm workspaces (`@creator-engine/{shared-contracts,scene-engine,brand-engine,sdk}`)
├── database/                # Alembic (`database/alembic/alembic.ini`, revisions 0001..0003) + 38 ORM / 39 SQLite tables
├── tests/ & scripts/        # `48` pytest tests, benchmarks, `test_ts_contracts.mjs`, `test-runner.js`, RC builders
└── release/ & acquisition/  # Manifest, SHA-256 checksums, SBOMs (`358` comps), consolidated 21-domain Data Room
```

---

## 2. Core Data Flows & Extension Points

1. **Brand -> Scene -> Render Pipeline:** `BrandKit` / `BrandDNAVersion` stores palette, fonts, and lexical rules -> `SceneDocument` stores `$dna.*`-tokenized layers (`logo_slot`, `text`, `image`, `shape`) -> `reflow_solver.py` adapts ratios (`1:1`, `9:16`, `16:9`, `4:5`) respecting `PLATFORM_SAFE_ZONES` -> `creative_renderer.py` generates deterministic `SVG` / OpenCV `PNG`/`JPEG` / `PDF 1.4` / `ZIP`.
2. **Adding New Export Formats / Channels:** Extend `PRESET_DIMENSIONS` & `PLATFORM_SAFE_ZONES` identically in `engines/shared_contracts/` AND `packages/shared-contracts/` -> verify parity via `node tests/test_ts_contracts.mjs`.
3. **Adding New AI Providers:** Add an adapter branch inside `engines/intelligence/provider_registry.py` (`generate_structured_copy`) enforcing strict secret length checks (`_is_valid_secret`), explicit timeouts, HTTP `429` handling, and honest `AIProviderUnavailableError`.
4. **Replacing Local Storage with S3 / GCS:** Preserve the `resolve_safe_storage_path()` traversal/magic-byte contract in `apps/api/app/core/storage_security.py` and swap file persistence inside endpoints `/media`, `/scenes`, `/campaigns`, `/audio` for S3 client uploads + signed URLs.

---

## 3. Buyer-Controlled Independent Infrastructure Setup (Section 21)

When onboarding Creator Engine onto buyer infrastructure (`0` dependency on UniEraX servers/accounts/keys):
1. **Git Repositories:** Initialize fresh private origin repo from `Creator-Engine-Final/01-Application-Source/` (or clean scrubbed archive); verify `CHECKSUMS.sha256`.
2. **Hosting & Reverse Proxy:** Provision Linux container / `4–8 GB` VPS (`DigitalOcean` `$24–$48/mo` baseline or AWS ECS/K8s) behind TLS Nginx/ALB; replace localhost CORS `ALLOWED_ORIGINS` (`SEC-02` tighten methods/headers).
3. **Database & Migrations:** Provision PostgreSQL `15+`; point `ALEMBIC_DATABASE_URL` & `DATABASE_URL` (`postgresql+asyncpg://...`) -> run `python -m alembic -c database/alembic/alembic.ini upgrade head`. Configure automated daily `pg_dump` / managed snapshots.
4. **Media Runtime Dependencies (`CB-01..03`):** Install an audited `--disable-gpl --disable-nonfree` **LGPLv2.1+ FFmpeg** binary (`FFMPEG_PATH`, `FFPROBE_PATH`, `MEDIA_REQUIRE_LGPL=true`, `MEDIA_ALLOW_GPL_CODECS=false`). Keep WebM VP9/Opus defaults unless corporate counsel approves H.264/AAC licensing.
5. **Security & Secrets:** Generate fresh `SECRET_KEY` (`python -c "import secrets; print(secrets.token_hex(64))"` -> `128` hex chars `>= 64` bytes for `HS512`); wire Buyer-owned Redis sliding-window rate limiter (`SEC-03`) for multi-pod APIs; register Buyer admin via `POST /api/v1/auth/register`.
6. **Optional AI Accounts:** Configure Buyer-owned Ollama host (`OLLAMA_BASE_URL`) or BYOK/Gemini keys in secrets manager (`AWS Secrets Manager`/`Vault`), never inside `.git`.
7. **Distributed Workers (Scale Upgrade):** Extract synchronous batch/render triggers inside `campaigns.py` / `batch.py` onto Redis + Celery (`apps/worker`) when surpassing single-node concurrency.

---

## 4. Maintenance, Troubleshooting & Technical Debt Quick-Reference
- **Migration Failure ("No `script_location` key"):** Always run Alembic from repo root with **`-c database/alembic/alembic.ini`**.
- **Pytest Colliding with `dist_rc`:** Root `pytest.ini` already sets `norecursedirs = dist_rc _backups storage node_modules ...`; always run `python -m pytest` from repo root.
- **White-Label Rebranding:** Edit `DEFAULT_WHITE_LABEL_CONFIG` in `packages/shared-contracts` & regenerate `npm run build:studio` (`1.88s`) to remove `UniEraX` strings post-closing (`14–30d`).
- **Known Debt Summary:** `Smart Clipping` & `Image Brush` UI tabs missing in `apps/studio` (`GAP-08`, ~3–5 days TS work); sync batch/video loops (`GAP-06`); offline Playwright chromium install (`npx playwright install chromium` in CI, `CB-07`).
