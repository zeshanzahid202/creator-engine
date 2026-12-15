# Creator Engine — Release Readiness Report (`docs/RELEASE_READINESS_REPORT.md`)

**Target Version:** `Creator Engine v1.0.0-RC.1`  
**Classification:** **Internal Release Candidate** *(Conditional — NOT yet approved for external commercial distribution until legal/licensing blockers in `docs/COMMERCIAL_BLOCKERS.md` are resolved)*  
**Git Branch:** `dev/acquisition-mvp`

---

## 1. Release Candidate Artifact Verification

| Artifact | Path | Verified Size / Count | SHA-256 Checksum |
| :--- | :--- | :---: | :--- |
| **Clean-Room Source & Docs Archive** *(untracked in `dist_rc/`)* | `dist_rc/creator-engine-v1.0.0-RC.1.zip` | `335` tracked clean-room files (`36` excluded) | Recorded dynamically in `RELEASE_MANIFEST_v1.0.0-RC.1.json` |
| **Clean-Room Release BOM (`CycloneDX 1.5`)** | `SBOM_RELEASE_RC1.cdx.json` | `358` components (`0` `@hatch`/brand-studio) | Recorded in `RELEASE_MANIFEST_v1.0.0-RC.1.json` (`sbom_checksums`) |
| **Release Manifest** | `RELEASE_MANIFEST_v1.0.0-RC.1.json` | Full per-file SHA-256 inventory | Verified via `scripts/build_release_rc.py` |

## 2. Exclusion Verification (Zero Leakage)
`scripts/build_release_rc.py` enforces programmatic exclusion and re-opens the ZIP archive via `zipfile.testzip()` to prove zero inclusion of:
- `apps/brand-studio/` (Hatch-origin quarantined module)
- `*.db`, `*.db-shm`, `*.db-wal`, `*.sqlite*` (protected development databases)
- `.env` and secret/key material (`*.key`, `*.pem`, `*.p12`)
- `_backups/`, `storage/`, `research/`, `AUDIT_OUTPUT/`, `node_modules/`, `dist/`, `__pycache__/`, `.git/`

## 3. Clean-Install Verification Summary
Extracting `dist_rc/creator-engine-v1.0.0-RC.1.zip` into an empty temporary folder (`%TEMP%\ce_clean_install_rc1`) passed end-to-end (`task-1905`):
- `npm ci --prefer-offline` -> `216` packages, `0` vulnerabilities
- `npm run typecheck:studio` -> `RC=0`
- `npm run build:studio` -> `4.78s`, `4` lazy chunks, `RC=0`
- `python scripts/create_acquisition_demo.py` -> Alembic `0001..0003` (`39` tables), SVG/PNG/PDF, Workflow DAG, `3/3` Batch, WAV, WebM -> `CLEAN_INSTALL_VERIFIED=TRUE`

## 4. Why Classified as "Internal Release Candidate" (Not "Distributable RC")
Engineering, security tests, clean-install builds, Scenarios A–D, and stability soak tests all pass cleanly. However, commercial redistribution remains gated on:
1. Replacing host `BtbN.FFmpeg.GPL` runtime binary (`CB-01`) with an LGPLv2.1+ runtime.
2. Clearing MPEG-LA/OpenH264 codec obligations (`CB-02`) and native Python DLL redistribution wheels (`CB-03`).
3. Confirming Hatch quarantine scope (`CB-04`) and executing signed founder IP Assignment Deeds (`CB-05`).
