#!/usr/bin/env python3
"""
Creator Engine — Day 14 Final Internal Delivery Package Assembler (`Section 13`)
Builds gitignored `dist_rc/Creator-Engine-Final/` with exact 15-folder layout:
  01-Application-Source/ .. 15-Technical-Handover/
  + README.md, CHANGELOG.md, KNOWN_LIMITATIONS.md, RELEASE_MANIFEST.json, CHECKSUMS.sha256
And creates `dist_rc/Creator-Engine-Final-v1.0.0-RC.1-INTERNAL-EVAL.zip` (`INTERNAL EVALUATION ONLY`).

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
PKG_ROOT = ROOT / "dist_rc" / "Creator-Engine-Final"
PKG_ZIP = ROOT / "dist_rc" / "Creator-Engine-Final-v1.1.0-RC.3-INTERNAL-EVAL.zip"

SKIP_DIRS = {"node_modules", "__pycache__", ".pytest_cache", ".git", ".venv", "venv", "_backups"}
SKIP_EXTS = {".db", ".db-shm", ".db-wal", ".sqlite", ".sqlite3", ".pyc", ".pyo", ".log", ".key", ".pem", ".p12"}

FOLDER_MAP: List[Tuple[str, List[str]]] = [
    ("01-Application-Source", [
        "apps/studio", "apps/api", "apps/worker", "packages", "package.json",
        "package-lock.json", "tsconfig.base.json", ".env.example", ".gitignore", "pytest.ini",
    ]),
    ("02-Production-Build", [
        "apps/studio/dist",
    ]),
    ("03-Core-Engines", [
        "engines",
    ]),
    ("04-Database-Schemas", [
        "database", "docs/DATABASE-SCHEMA.md", "docs/DATABASE-ERD.md",
    ]),
    ("05-API-Documentation", [
        "docs/API-REFERENCE.md", "docs/PROCESSING-API.md", "docs/WORKSPACE-PERMISSIONS.md",
    ]),
    ("06-Technical-Architecture", [
        "docs/CREATOR_ENGINE_MASTER_DOCUMENT.md", "docs/CREATIVE_ENGINE_ARCHITECTURE.md",
        "docs/ENGINE-INTEGRATION.md", "docs/CORE_ENGINE_IP_ASSESSMENT.md",
        "acquisition/01-product-overview/PRODUCT_EXECUTIVE_BRIEF.md",
        "acquisition/02-technical-architecture/ARCHITECTURE_AND_DIFFERENTIATORS.md",
    ]),
    ("07-Installation-Guide", [
        "INSTALLATION.md", "TROUBLESHOOTING.md", "docs/ENVIRONMENT-SETUP.md",
        "docs/INDEPENDENT_INSTALLATION_REPORT.md",
    ]),
    ("08-Deployment-Guide", [
        "DEPLOYMENT.md", "docker/Dockerfile.lgpl-ffmpeg", "scripts/start-local.ps1", "scripts/start-local.sh",
        "scripts/validate-env.py", "docs/OPERATING_COST_ASSESSMENT.md",
    ]),
    ("09-Testing-Evidence", [
        "tests", "scripts/test-runner.js", "docs/FINAL_TEST_REPORT.md",
        "docs/PERFORMANCE_BENCHMARKS.md", "docs/FINAL_FUNCTIONALITY_MATRIX.md",
    ]),
    ("10-Security-Documentation", [
        "docs/FINAL_SECURITY_REPORT.md", "docs/SECURITY_DUE_DILIGENCE.md",
        "docs/SECURITY_HARDENING_REPORT.md", "docs/SECURITY-ARCHITECTURE.md", "docs/MEDIA-SECURITY.md",
    ]),
    ("11-Intellectual-Property", [
        "docs/FINAL_IP_REGISTER.md", "docs/INTELLECTUAL_PROPERTY_REGISTER.md",
        "docs/FINAL_ACQUISITION_SCOPE.md", "docs/IP_ASSIGNMENT_SCHEDULE.md",
        "docs/FOUNDER_IP_ASSIGNMENT_DEED_DRAFT.md", "CREATOR_ENGINE_QUARANTINE_MANIFEST.md",
    ]),
    ("12-Licenses-and-SBOM", [
        "THIRD_PARTY_NOTICES.md", "docs/THIRD_PARTY_NOTICES.md", "docs/FINAL_LICENSE_DISCLOSURES.md",
        "docs/COMMERCIAL_LICENSE_REVIEW.md", "scripts/audit_third_party_notices.py", "SBOM_RELEASE_RC3.cdx.json",
        "SBOM_PYTHON.cdx.json", "SBOM_NODE.cdx.json", "SBOM_MEDIA_RUNTIME.cdx.json",
    ]),
    ("13-Product-Demonstration", [
        "scripts/create_acquisition_demo.py", "acquisition/24-demo-videos",
        "acquisition/25-demo-sandbox", "docs/ACQUISITION_DEMO_GUIDE.md",
        "docs/PRODUCT_DEMONSTRATION_READINESS.md",
    ]),
    ("14-Product-Assets", [
        "acquisition/20-pitch-deck", "acquisition/21-executive-brief/EXECUTIVE_BRIEF.pdf",
        "acquisition/22-landing-page", "acquisition/23-product-screenshots",
        "acquisition/26-sales-kit", "docs/BUYER_DUE_DILIGENCE_FAQ.md",
    ]),
    ("15-Technical-Handover", [
        "docs/FINAL_TECHNICAL_HANDOVER.md", "docs/KNOWLEDGE_TRANSFER_GUIDE.md",
        "docs/BUYER_HANDOVER_GUIDE.md", "docs/FINAL_TECHNICAL_ACCEPTANCE.md",
        "docs/POST_ACQUISITION_SUPPORT.md", "docs/OWNERSHIP_TRANSFER_CHECKLIST.md",
        "docs/REMAINING_BLOCKERS.md",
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
    # Remove older staging copies inside dist_rc/ so zero duplicate folders linger
    for legacy_name in ("Creator-Engine-Acquisition", "Creator-Engine-Acquisition-v1.0.0-RC.1-INTERNAL-EVAL.zip"):
        legacy = ROOT / "dist_rc" / legacy_name
        if legacy.is_dir():
            shutil.rmtree(legacy, ignore_errors=True)
        elif legacy.is_file():
            legacy.unlink(missing_ok=True)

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

    for root_doc in ("README.md", "CHANGELOG.md"):
        if (ROOT / root_doc).is_file():
            shutil.copy2(ROOT / root_doc, PKG_ROOT / root_doc)

    known_md = """# Creator Engine — Known Limitations & Distribution Notices (`INTERNAL EVALUATION ONLY`)

**Release Baseline:** `Creator Engine v1.0.0-RC.2` (`Internal Release Candidate`)
**Classification:** **INTERNAL EVALUATION ONLY — NOT FOR EXTERNAL DISTRIBUTION PRIOR TO P0 CLEARANCE**

## Disclosed Technical & Legal Boundaries
1. **Restricted Host Media Runtime (`CB-01 / CB-02`):** Zero FFmpeg binaries are bundled in this archive. Commercial deployments must supply an audited `--disable-gpl --disable-nonfree` LGPLv2.1+ FFmpeg binary (`docker/Dockerfile.lgpl-ffmpeg`, `MEDIA_REQUIRE_LGPL=true`) and obtain IP counsel clearance before enabling patent-encumbered H.264/HEVC/AAC exports over royalty-free WebM (`libvpx-vp9` + `libopus`) defaults.
2. **Python Native Media Wheels (`CB-03`):** `opencv-python` (`5.1.0.95` LGPL DLL), optional unused `av` (`19.0.2` prebuilt PyPI wheel contains `libx264-165`/`libx265` DLLs — excluded from core `requirements.txt`), and optional `ctranslate2` (`4.9.0` cuDNN/OpenMP DLLs) are documented in `SBOM_MEDIA_RUNTIME.cdx.json` and `THIRD_PARTY_NOTICES.md`.
3. **Intellectual Property Assignment (`CB-05`):** Draft assignment inventory prepared (`docs/FOUNDER_IP_ASSIGNMENT_DEED_DRAFT.md`); **formal signed counsel-reviewed Founder IP Assignment Deed is still required prior to closing**.
4. **Excluded Quarantined & Parent Assets (`CB-04` / Schedule B):** `apps/brand-studio/` (`@hatch/space-sdk`), private local DBs (`storage/*.db*`), `.env*` credentials, internal valuations, and unrelated UniEraX products (`Business OS`, `OneCity`, `Q-SAFE`, `AIX-500`) are completely excluded.
5. **Unconfigured / Unbundled External Dependencies:** Generative AI Video Diffusion (`ComfyUI/Runway/Luma/Veo`) and Live Social OAuth Publishing (`YouTube/Meta/LinkedIn/TikTok`) provide modular API/UI infrastructure and fail closed (`HTTP 503`) offline without operator credentials or local diffusion weights; offline `Faster-Whisper` transcription returns `unavailable_offline` without bundled model weights.
6. **Concurrency Scale:** Verified cleanly on single-node SQLite WAL + embedded async worker; multi-tenant cloud scale requires PostgreSQL, Redis/Celery workers, and S3 object storage.
"""
    (PKG_ROOT / "KNOWN_LIMITATIONS.md").write_text(known_md, encoding="utf-8")

    head_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    all_files = sorted(
        p for p in PKG_ROOT.rglob("*")
        if p.is_file() and p.name not in ("RELEASE_MANIFEST.json", "CHECKSUMS.sha256")
    )

    checksum_lines = [f"# Creator Engine Final Package — INTERNAL EVALUATION ONLY SHA-256 ({datetime.now(timezone.utc).date()})\n"]
    manifest_entries: List[Dict[str, object]] = []
    for p in all_files:
        rel = p.relative_to(PKG_ROOT).as_posix()
        digest = _sha256(p)
        checksum_lines.append(f"{digest}  {rel}\n")
        manifest_entries.append({"path": rel, "size_bytes": p.stat().st_size, "sha256": digest})

    manifest = {
        "product": "Creator Engine",
        "version": "v1.1.0-RC.3",
        "release_classification": "Internal Release Candidate",
        "distribution_label": "INTERNAL EVALUATION ONLY (DO NOT DISTRIBUTE EXTERNALLY)",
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

    if PKG_ZIP.exists():
        PKG_ZIP.unlink()
    with zipfile.ZipFile(PKG_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(PKG_ROOT.rglob("*")):
            if p.is_file():
                zf.write(p, arcname=f"Creator-Engine-Final/{p.relative_to(PKG_ROOT).as_posix()}")

    with zipfile.ZipFile(PKG_ZIP, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"Corrupt zip entry: {bad}"
        names = zf.namelist()
        leaks = [
            n for n in names
            if any(k in n.lower() for k in ("brand-studio", ".db", ".env.", "14-valuation", "52-valuation", "58-payment"))
            and not n.endswith(".env.example")
        ]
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
