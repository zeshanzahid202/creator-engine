# Creator Engine — Confidential Buyer Executive Brief (Stage 2–3 NDA)

**Classification:** **CONFIDENTIAL — QUALIFIED BUYERS ONLY** *(Excludes internal minimum reserve & full buyer database)*  
**Product:** Creator Engine (`v1.0.0-RC.1` Clean-Room Internal Release Candidate) | **Owner:** UniEraX

## Verified Technical Metrics & Architecture Summary
- **Codebase & Isolation:** `144` core files (`24,554 LOC`), clean-room ZIP archive (`335` included, `36` excluded incl. `apps/brand-studio/`), `0` `@hatch` refs across clean-room apps/packages.
- **Security Posture:** Argon2id hashing, explicit JWT HS256/512 (`AUTH_ISSUER`/`AUTH_AUDIENCE`/`RevokedToken`), server-enforced workspace RBAC, scoped storage path resolution, magic-byte file verification, `0` npm audit vulnerabilities.
- **Performance & Soak:** Traced render peak memory `7.01 MB` (`-30.6%`), Studio initial JS `169.02 kB` (`53.67 kB` gzip), `10/10` consecutive 7-step DAG soak workflows `< 64 MB` memory delta.
- **AI & Cloud Flexibility:** Configurable provider registry (`deterministic` PKR 0 / local `Ollama` / `BYOK` / `Gemini`), zero hardcoded keys, fail-closed `503` unconfigured behavior.

## Honest Scope, Legal Readiness & Handover Options
- **Pre-Revenue & Open Legal Gates (`CB-01..CB-05`):** `$0 ARR`; host `BtbN.FFmpeg.GPL` excluded from RC distribution (swap to audited LGPLv2.1+ FFmpeg via `FFMPEG_PATH` + `MEDIA_REQUIRE_LGPL=true`); WebM VP9/Opus royalty-free codec default; Python wheel native DLL review (`av`/`opencv`); Formal Founder IP Assignment Deed executed at closing.
- **Post-Acquisition Engineering Scale Path:** Synchronous batch/video loops ready for extraction to Celery/ARQ + Redis workers; PostgreSQL `DATABASE_URL` supported via Alembic `0001..0003`.
- **Available Transaction Options:** **Option A** (Full Clean-Room Asset Transfer), **Option B** (Core Engine/SDK IP Carve-Out), or **Option C** (Asset Transfer + capped 30–60d technical integration TSA).
