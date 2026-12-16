#!/usr/bin/env python3
"""
Creator Engine — Day 13 Structured Internal Delivery Package Assembler
Builds gitignored `dist_rc/Creator-Engine-Acquisition/` (15-folder structure +
KNOWN_LIMITATIONS.md + RELEASE_MANIFEST.json + CHECKSUMS.sha256) and verifies
`dist_rc/Creator-Engine-Acquisition-v1.0.0-RC.1-INTERNAL-EVAL.zip`.

Strictly excludes credentials, .env, databases/WALs, node_modules, caches,
quarantined `apps/brand-studio/`, internal valuation floors, and unrelated UniEraX projects.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple


ROOT = Path(__file__).resolve().parents[1]
PKG_ROOT = ROOT / "dist_rc" / "Creator-Engine-Acquisition"
PKG_ZIP = ROOT / "dist_rc" / "Creator-Engine-Acquisition-v1.0.0-RC.1-INTERNAL-EVAL.zip"

SKIP_DIRS = {"node_modules", "__pycache__", ".pytest_cache", ".git", ".venv", "venv", "_backups"}
SKIP_EXTS = {".db", ".db-shm", ".db-wal", ".sqlite", ".sqlite3", ".pyc", ".pyo", ".log", ".key", ".pem", ".p12"}

FOLDER_MAP: List[Tuple[str, List[str]]] = [
    ("01-source-code", [
        "apps/studio", "apps/api", "apps/worker", "packages", "package.json",
        "package-lock.json", "tsconfig.base.json", ".env.example", ".gitignore",
    ]),
    ("02-production-build", [
        "apps/studio/dist",
    ]),
    ("03-architecture", [
        "docs/CREATIVE_ENGINE_ARCHITECTURE.md", "docs/ENGINE-INTEGRATION.md",
        "docs/CORE_ENGINE_IP_ASSESSMENT.md", "acquisition/01-product-overview/PRODUCT_EXECUTIVE_BRIEF.md",
        "acquisition/02-technical-architecture/ARCHITECTURE_AND_DIFFERENTIATORS.md",
    ]),
    ("04-installation", [
        "README.md", "INSTALLATION.md", "TROUBLESHOOTING.md",
        "docs/ENVIRONMENT-SETUP.md", "docs/INDEPENDENT_INSTALLATION_REPORT.md",
    ]),
    ("05-deployment", [
        "DEPLOYMENT.md", "scripts/start-local.ps1", "scripts/start-local.sh",
        "scripts/validate-env.py", "docs/OPERATING_COST_ASSESSMENT.md",
    ]),
    ("06-database", [
        "database", "docs/DATABASE-SCHEMA.md", "docs/DATABASE-ERD.md",
    ]),
    ("07-api-documentation", [
        "docs/API-REFERENCE.md", "docs/PROCESSING-API.md", "docs/WORKSPACE-PERMISSIONS.md",
    ]),
    ("08-core-engines", [
        "engines",
    ]),
    ("09-testing", [
        "tests", "scripts/test-runner.js", "docs/FINAL_TEST_REPORT.md", "docs/PERFORMANCE_BENCHMARKS.md",
    ]),
    ("10-security", [
        "docs/SECURITY_DUE_DILIGENCE.md", "docs/SECURITY_HARDENING_REPORT.md",
        "docs/SECURITY-ARCHITECTURE.md", "docs/MEDIA-SECURITY.md",
    ]),
    ("11-intellectual-property", [
        "docs/INTELLECTUAL_PROPERTY_REGISTER.md", "docs/FINAL_ACQUISITION_SCOPE.md",
        "docs/IP_ASSIGNMENT_SCHEDULE.md", "CREATOR_ENGINE_QUARANTINE_MANIFEST.md",
    ]),
    ("12-third-party-licenses", [
        "THIRD_PARTY_NOTICES.md", "docs/THIRD_PARTY_NOTICES.md", "docs/FINAL_LICENSE_DISCLOSURES.md",
        "SBOM_RELEASE_RC1.cdx.json", "SBOM_PYTHON.cdx.json", "SBOM_NODE.cdx.json", "SBOM_MEDIA_RUNTIME.cdx.json",
    ]),
    ("13-product-assets", [
        "acquisition/20-pitch-deck", "acquisition/21-executive-brief/EXECUTIVE_BRIEF.pdf",
        "acquisition/22-landing-page", "acquisition/23-product-screenshots", "acquisition/26-sales-kit",
    ]),
    ("14-demonstrations", [
        "scripts/create_acquisition_demo.py", "acquisition/24-demo-videos",
        "acquisition/25-demo-sandbox", "docs/ACQUISITION_DEMO_GUIDE.md",
        "docs/PRODUCT_DEMONSTRATION_READINESS.md",
    ]),
    ("15-handover", [
        "docs/BUYER_HANDOVER_GUIDE.md", "docs/FINAL_TECHNICAL_ACCEPTANCE.md",
        "docs/TRANSITION_SUPPORT_OPTIONS.md", "docs/OWNERSHIP_TRANSFER_CHECKLIST.md",
        "docs/VERIFIED_PRODUCT_CAPABILITIES.md", "docs/BUYER_DUE_DILIGENCE_FAQ.md",
    ]),
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _should_skip_file(p: Path) -> bool:
    if any(part in SKIP_DIRS for part in p.parts):
        return True
    name = p.name
    if (name == ".env" or name.startswith(".env.")) and name != ".env.example":
        return True
    if p.suffix.lower() in SKIP_EXTS:
        return True
    if "brand-studio" in p.as_posix().lower() or "@hatch" in p.as_posix().lower():
        return True
    return False


def _copy_entry(src: Path, dst: Path) -> None:
    if _should_skip_file(src):
        return
    if src.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    elif src.is_dir():
        for cur, dirs, files in os.walk(src):
            cur_p = Path(cur)
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and "brand-studio" not in d.lower()]
            for fn in files:
                fp = cur_p / fn
                if _should_skip_file(fp):
                    continue
                rel = fp.relative_to(src)
                out_f = dst / rel
                out_f.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(fp, out_f)


def main() -> None:
    if PKG_ROOT.exists():
        shutil.rmtree(PKG_ROOT)
    PKG_ROOT.mkdir(parents=True, exist_ok=True)

    for folder, items in FOLDER_MAP:
        f_dir = PKG_ROOT / folder
        f_dir.mkdir(parents=True, exist_ok=True)
        for rel in items:
            src = ROOT / rel
            if not src.exists():
                continue
            dst = f_dir / rel if "/" in rel else (f_dir / src.name)
            _copy_entry(src, dst)

    # KNOWN_LIMITATIONS.md
    known_md = """# Creator Engine — Known Limitations & Distribution Notices (INTERNAL EVALUATION ONLY)

**Release Baseline:** `Creator Engine v1.0.0-RC.1`
**Classification:** **INTERNAL EVALUATION ONLY — NOT FOR EXTERNAL DISTRIBUTION PRIOR TO P0 CLEARANCE**

## Disclosed Technical & Legal Boundaries
1. **Restricted Host Media Runtime (`CB-01 / CB-02`):** Zero FFmpeg binaries are bundled in this archive. Production buyer builds must supply an audited `--disable-gpl --disable-nonfree` LGPLv2.1+ FFmpeg binary (`MEDIA_REQUIRE_LGPL=true`) and review Via LA/MPEG-LA or Cisco OpenH264 terms before enabling H.264/HEVC/AAC exports instead of default royalty-free WebM (`libvpx-vp9` + `libopus`).
2. **Python Native Media Wheels (`CB-03`):** `opencv-python` (`5.1.0.95`), `av` (`19.0.2`), and optional `ctranslate2` (`4.9.0`) carry upstream third-party notices requiring legal check for frozen binary container distribution.
3. **Intellectual Property Assignment (`CB-05`):** Formal written Founder IP Assignment Deed must be executed prior to closing.
4. **Excluded Quarantined Modules (`CB-04`):** `apps/brand-studio/` (`@hatch/space-sdk`), private local DBs, internal valuation pricing, and unrelated UniEraX projects (`Business OS`, `OneCity`, `Q-SAFE`, `AIX-500`) are completely excluded.
5. **Unimplemented Scope:** Generative AI Video Diffusion (`AI Video Studio`), Keyframe Animation (`Animation Studio`), Live OAuth Social Publishing (`Publishing Studio`), real-time multi-cursor CRDT editing, and `apps/studio` UI tabs for `Smart Clipping` / pixel-brush `Image Studio`.
6. **Concurrency Scale:** Evaluated cleanly on SQLite WAL + embedded async worker; production multi-tenant SaaS scale requires PostgreSQL, Redis/Celery workers, and S3 object storage.
"""
    (PKG_ROOT / "KNOWN_LIMITATIONS.md").write_text(known_md, encoding="utf-8")

    head_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    all_files = sorted(
        p for p in PKG_ROOT.rglob("*")
        if p.is_file() and p.name not in ("RELEASE_MANIFEST.json", "CHECKSUMS.sha256")
    )

    checksum_lines = [f"# Creator Engine Acquisition Package — INTERNAL EVALUATION ONLY SHA-256 ({datetime.now(timezone.utc).date()})\n"]
    manifest_entries: List[Dict[str, object]] = []
    for p in all_files:
        rel = p.relative_to(PKG_ROOT).as_posix()
        digest = _sha256(p)
        checksum_lines.append(f"{digest}  {rel}\n")
        manifest_entries.append({"path": rel, "size_bytes": p.stat().st_size, "sha256": digest})

    manifest = {
        "product": "Creator Engine",
        "version": "v1.0.0-RC.1",
        "classification": "INTERNAL EVALUATION ONLY (DO NOT DISTRIBUTE EXTERNALLY)",
        "source_git_head": head_sha,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "folder_count": 15,
        "file_count": len(manifest_entries),
        "excluded_scopes": [
            "UniEraX parent brand/equity", "Business OS", "OneCity", "Q-SAFE", "AIX-500",
            "apps/brand-studio (@hatch quarantine)", "private .db/.wal files", ".env & credentials",
            "host GPLv3 FFmpeg binaries", "internal valuation floors & negotiation CRM",
        ],
        "files": manifest_entries,
    }
    (PKG_ROOT / "RELEASE_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    checksum_lines.append(f"{_sha256(PKG_ROOT / 'RELEASE_MANIFEST.json')}  RELEASE_MANIFEST.json\n")
    (PKG_ROOT / "CHECKSUMS.sha256").write_text("".join(checksum_lines), encoding="utf-8")

    # Package outer zip inside gitignored dist_rc/
    if PKG_ZIP.exists():
        PKG_ZIP.unlink()
    with zipfile.ZipFile(PKG_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(PKG_ROOT.rglob("*")):
            if p.is_file():
                zf.write(p, arcname=f"Creator-Engine-Acquisition/{p.relative_to(PKG_ROOT).as_posix()}")

    with zipfile.ZipFile(PKG_ZIP, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"Corrupt zip entry: {bad}"
        names = zf.namelist()
        leaks = [n for n in names if any(k in n.lower() for k in ("brand-studio", ".db", ".env.", "14-valuation", "52-valuation", "58-payment")) and not n.endswith(".env.example")]
        assert not leaks, f"Forbidden files found: {leaks}"

    print(
        json.dumps(
            {
                "package_dir": str(PKG_ROOT),
                "package_zip": str(PKG_ZIP),
                "zip_size_bytes": PKG_ZIP.stat().st_size,
                "zip_sha256": _sha256(PKG_ZIP),
                "total_packaged_files": len(names),
                "leaks": 0,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
