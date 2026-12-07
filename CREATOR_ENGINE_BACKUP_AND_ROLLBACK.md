# CREATOR ENGINE — BACKUP AND ROLLBACK SPECIFICATION (DAY 1)

**Date:** December 7, 2026  
**Original Workspace Root:** `c:\Users\muhmmad zeshan zahid\OneDrive\Desktop\03-UniEraX-Creator-Engine`

---

## 1. Pre-Backup Checks

- **Free Disk Space Verified:** `51.23 GB` (`55,031,341,056 B`) free on `C:\`.
- **Excluded Caches / Dependencies:** `node_modules/`, `.git/`, `.pytest_cache/`, `__pycache__/`, `_backups/`, `dist/`, and `*.tsbuildinfo*` were excluded to keep backups minimal and clean.
- **Original Database Safety:** Original databases (`storage/unierax.db`, `storage/temporary/audit_isolated_test.db`, `apps/brand-studio/app.db*`) were read-only copied and verified unchanged after all Day 1 tasks via SHA-256 comparison.

---

## 2. Backup Locations & Integrity Metadata

| Artifact | Location (Relative to Root) | Size | SHA-256 / Verification |
| :--- | :--- | :---: | :--- |
| **Directory Mirror** | `_backups/day01_baseline_20261207/files/` | `5,086,110 B` (`263 files`) | Every file SHA-256 recorded in `BACKUP_MANIFEST.json` |
| **Compressed Archive** | `_backups/day01_baseline_20261207/day01_baseline_20261207.zip` | `2,713,719 B` | `adbef14487eba4aedde28bd491018a7f258db02fd46f00018bc6f52ae9d9371a` |
| **Manifest** | `_backups/day01_baseline_20261207/BACKUP_MANIFEST.json` | JSON manifest | Maps all 263 relative paths, byte sizes, and SHA-256 hashes |

*(Note: `_backups/` is explicitly excluded in `.gitignore` so backups are never committed into Git.)*

---

## 3. Restore Verification Evidence

1. Executed `zipfile.ZipFile.testzip()` on `day01_baseline_20261207.zip`: **Passed (`None` corrupt entries).**
2. Extracted all **263 files** into a temporary verification directory (`_backups/_verify_restore_tmp/`).
3. Verified SHA-256 checksums of all 263 extracted files against `BACKUP_MANIFEST.json`: **0 mismatches.**
4. Executed SQLite `PRAGMA integrity_check` against restored copies of `storage/unierax.db` and `apps/brand-studio/app.db`: **Both returned `ok`.**
5. Removed `_backups/_verify_restore_tmp/` cleanly after verification.
6. Re-checked original databases after baseline testing:
   - `storage/unierax.db`: `425747f6da5380ac1a3a943e6eeaa9d3c37a30d755a86d4c4c3196492ed25f26` (**Unchanged**)
   - `storage/temporary/audit_isolated_test.db`: `11ffdd33c5a89d2e392fc8904aa5adcc98481c85b6a8f950e6a78c2d584d0f92` (**Unchanged**)
   - `apps/brand-studio/app.db`: `99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d` (**Unchanged**)

---

## 4. Rollback Procedure

### Scenario A — Rollback Code Changes Using Git (When `.git` Exists)
```powershell
git checkout main
git reset --hard aa68e0023763d6d4e1c83925a7d18096e138cd2e
git clean -fd
```

### Scenario B — Full File + Database Rollback From Day 1 Archive
1. Stop any running local API, Worker, Vite, or Brand Studio processes.
2. Restore source + original databases (`storage/unierax.db`, `apps/brand-studio/app.db`) from `_backups/day01_baseline_20261207/day01_baseline_20261207.zip` (or `_backups/day01_baseline_20261207/files/`).
3. Verify restored file checksums against `_backups/day01_baseline_20261207/BACKUP_MANIFEST.json`.
4. Run `PRAGMA integrity_check;` on both restored SQLite databases before restarting services.
