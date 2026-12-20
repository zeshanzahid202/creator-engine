"""
Creator Engine — Clean-Room Internal Release Candidate Packager (`scripts/build_release_rc.py`)

Builds `dist_rc/creator-engine-v1.0.0-RC.1.zip` (excluded from Git via `dist_rc/`)
strictly from clean-room tracked/distributable files while excluding:
- Quarantined Hatch-origin code (`apps/brand-studio/`)
- Protected/local databases (`*.db`, `*.db-shm`, `*.db-wal`, `*.sqlite*`)
- Credentials/env files (`.env`, `.env.*` except `.env.example`)
- Backups, node_modules, dist/caches, storage runtime media, logs
Also writes `RELEASE_MANIFEST_v1.0.0-RC.1.json` with verified SHA-256 checksums.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parents[1]

EXCLUDED_PREFIXES = (
    "apps/brand-studio/",
    "_quarantine/",
    "_backups/",
    "dist_rc/",
    "storage/",
    "research/",
    "AUDIT_OUTPUT/",
    ".git/",
    "node_modules/",
    # Internal-Only M&A pricing, negotiation, CRM & buyer-pipeline folders (never in eval archive)
    "acquisition/14-",
    "acquisition/15-",
    "acquisition/18-",
    "acquisition/19-",
    "acquisition/27-",
    "acquisition/28-",
    "acquisition/29-",
    "acquisition/30-",
    "acquisition/31-",
    "acquisition/33-",
    "acquisition/34-",
    "acquisition/35-",
    "acquisition/36-",
    "acquisition/37-",
    "acquisition/38-",
    "acquisition/39-",
    "acquisition/40-",
    "acquisition/41-",
    "acquisition/42-",
    "acquisition/43-",
    "acquisition/44-",
    "acquisition/45-",
    "acquisition/46-",
    "acquisition/47-",
    "acquisition/48-",
    "acquisition/49-",
    "acquisition/51-",
    "acquisition/52-",
    "acquisition/53-",
    "acquisition/54-",
    "acquisition/56-",
    "acquisition/57-",
    "acquisition/58-",
)

EXCLUDED_PARTS = {
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    ".venv",
    "venv",
}

EXCLUDED_EXTS = {".db", ".db-shm", ".db-wal", ".sqlite", ".sqlite3", ".pyc", ".pyo", ".log", ".key", ".pem", ".p12"}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _is_excluded(rel_posix: str, path_obj: Path) -> bool:
    if any(rel_posix.startswith(pfx) for pfx in EXCLUDED_PREFIXES):
        return True
    if any(part in EXCLUDED_PARTS for part in path_obj.parts):
        return True
    name = path_obj.name
    if (name == ".env" or name.startswith(".env.")) and name != ".env.example":
        return True
    if any(rel_posix.endswith(ext) for ext in EXCLUDED_EXTS):
        return True
    return False


def build_release_sbom(version: str = "v1.0.0-RC.1", out_path: Path | None = None) -> Dict[str, object]:
    """Assemble clean-room CycloneDX 1.5 SBOM excluding isolated apps/brand-studio packages."""
    import uuid as _uuid

    merged_components: List[Dict[str, object]] = []
    for fname in ("SBOM_PYTHON.cdx.json", "SBOM_NODE.cdx.json", "SBOM_MEDIA_RUNTIME.cdx.json"):
        p = REPO_ROOT / fname
        if not p.is_file():
            continue
        doc = json.loads(p.read_text(encoding="utf-8"))
        for comp in doc.get("components", []):
            props = {str(pr.get("name", "")): str(pr.get("value", "")) for pr in comp.get("properties", [])}
            bom_ref = str(comp.get("bom-ref", ""))
            lock_scope = props.get("creator-engine:lockfile-scope", "")
            hatch_iso = props.get("creator-engine:hatch-boundary-isolated", "")
            if (
                hatch_iso == "true"
                or "brand-studio" in lock_scope
                or "brand-studio" in bom_ref
                or "@hatch/" in bom_ref
            ):
                continue
            merged_components.append(comp)

    sbom_doc = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{_uuid.uuid5(_uuid.NAMESPACE_DNS, f'creator-engine-{version}')}",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "component": {
                "type": "application",
                "bom-ref": f"creator-engine-{version}",
                "name": "creator-engine-clean-room",
                "version": version,
            },
        },
        "components": merged_components,
    }
    target = out_path or (REPO_ROOT / f"SBOM_RELEASE_{version.split('-')[-1].replace('.', '')}.cdx.json")
    target.write_text(json.dumps(sbom_doc, indent=2), encoding="utf-8")
    return {"sbom_path": str(target), "component_count": len(merged_components), "sha256": _sha256(target)}


def build_release_candidate(
    version: str = "v1.0.0-RC.1",
    out_dir: str | None = None,
    manifest_out: str | None = None,
) -> Dict[str, object]:
    rc_dir = Path(out_dir).resolve() if out_dir else (REPO_ROOT / "dist_rc")
    rc_dir.mkdir(parents=True, exist_ok=True)
    zip_path = rc_dir / f"creator-engine-{version}.zip"

    # Use git ls-files so only intentional source/config/doc artifacts are considered
    ls_proc = subprocess.run(
        ["git", "ls-files"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    tracked_files = [line.strip() for line in ls_proc.stdout.splitlines() if line.strip()]
    head_sha = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    included: List[Dict[str, object]] = []
    excluded_count = 0

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in sorted(tracked_files):
            rel_posix = rel.replace("\\", "/")
            full = REPO_ROOT / rel
            if not full.is_file():
                continue
            if _is_excluded(rel_posix, Path(rel_posix)):
                excluded_count += 1
                continue
            zf.write(full, arcname=rel_posix)
            included.append({"path": rel_posix, "size_bytes": full.stat().st_size, "sha256": _sha256(full)})

    with zipfile.ZipFile(zip_path, "r") as check_zf:
        bad = check_zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Release archive verification failed on '{bad}'")
        names = check_zf.namelist()
        leaks = [n for n in names if _is_excluded(n, Path(n))]
        if leaks:
            raise RuntimeError(f"Forbidden files leaked into release archive: {leaks}")

    archive_sha256 = _sha256(zip_path)
    manifest = {
        "product": "Creator Engine",
        "version": version,
        "classification": "INTERNAL EVALUATION ONLY (CB-01..05 OPEN — NOT FOR EXTERNAL DISTRIBUTION)",
        "git_head": head_sha,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "archive_file": zip_path.name,
        "archive_size_bytes": zip_path.stat().st_size,
        "archive_sha256": archive_sha256,
        "included_file_count": len(included),
        "excluded_tracked_count": excluded_count,
        "excluded_rules": list(EXCLUDED_PREFIXES) + sorted(EXCLUDED_EXTS),
        "sbom_checksums": {
            sbom: _sha256(REPO_ROOT / sbom)
            for sbom in ("SBOM_PYTHON.cdx.json", "SBOM_NODE.cdx.json", "SBOM_MEDIA_RUNTIME.cdx.json")
            if (REPO_ROOT / sbom).is_file()
        },
        "files": included,
    }
    manifest_path = Path(manifest_out).resolve() if manifest_out else (REPO_ROOT / f"RELEASE_MANIFEST_{version}.json")
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {
        "version": version,
        "archive_path": str(zip_path),
        "archive_sha256": archive_sha256,
        "archive_size_bytes": zip_path.stat().st_size,
        "included_file_count": len(included),
        "excluded_tracked_count": excluded_count,
        "manifest_path": str(manifest_path),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build Creator Engine clean-room RC archive & manifest")
    parser.add_argument("--version", default="v1.0.0-RC.2")
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--manifest-out", default=None)
    args = parser.parse_args()
    sbom_meta = build_release_sbom(version=args.version)
    rc_meta = build_release_candidate(version=args.version, out_dir=args.out_dir, manifest_out=args.manifest_out)
    print(json.dumps({"sbom": sbom_meta, "release": rc_meta}, indent=2))
