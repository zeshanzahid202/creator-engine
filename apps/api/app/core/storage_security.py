"""Safe filesystem path containment, filename sanitization, and media header verification."""

import os
import re
from pathlib import Path
from typing import Optional

_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]+")
_EXEC_PREFIXES = (
    b"MZ",        # PE/EXE/DLL
    b"\x7fELF",   # ELF binary
    b"#!",        # Shell script
    b"<?php",     # PHP
    b"<html",     # HTML
    b"<script",   # Script
    b"<svg",      # SVG
)


def sanitize_filename(filename: Optional[str], default: str = "media_file") -> str:
    base = os.path.basename((filename or "").replace("\\", "/")).strip()
    cleaned = _SAFE_FILENAME_RE.sub("_", base).lstrip(".")
    if not cleaned:
        return default
    return cleaned[:120]


def resolve_safe_storage_path(base_dir: str, target_path: str) -> str:
    """Resolve target_path safely and guarantee containment strictly inside base_dir."""
    if not target_path or "\x00" in target_path:
        raise ValueError("Invalid storage path.")

    real_base = os.path.realpath(base_dir)
    normalized = target_path.replace("\\", "/")

    # Reject raw traversal segments immediately
    if ".." in Path(normalized).parts:
        raise ValueError("Path traversal detected.")

    if os.path.isabs(target_path):
        candidate = os.path.realpath(target_path)
    else:
        rel = normalized.lstrip("/")
        base_name = os.path.basename(real_base).replace("\\", "/")
        if rel.startswith(f"storage/") and base_name == "storage":
            candidate = os.path.realpath(os.path.join(os.path.dirname(real_base), rel))
        elif rel.startswith(f"{base_name}/"):
            candidate = os.path.realpath(os.path.join(os.path.dirname(real_base), rel))
        else:
            candidate = os.path.realpath(target_path)
            if not (candidate == real_base or candidate.startswith(real_base + os.sep)):
                candidate = os.path.realpath(os.path.join(real_base, rel))

    if not (candidate == real_base or candidate.startswith(real_base + os.sep)):
        raise ValueError("Path escapes authorized storage root.")
    return candidate


def validate_video_magic_bytes(header: bytes, ext: str) -> bool:
    """Validate initial file bytes against container magic numbers and block executable payloads."""
    if not header or len(header) < 12:
        return False

    lower_head = header[:64].lstrip().lower()
    if any(header.startswith(sig) or lower_head.startswith(sig.lower()) for sig in _EXEC_PREFIXES):
        return False

    ext_l = ext.lower()
    if ext_l in (".mp4", ".mov", ".m4v"):
        return (
            header[4:8] == b"ftyp"
            or b"ftyp" in header[:32]
            or b"moov" in header[:64]
            or b"mdat" in header[:64]
            or b"wide" in header[:16]
        )
    if ext_l in (".webm", ".mkv"):
        return header.startswith(b"\x1a\x45\xdf\xa3")
    if ext_l == ".avi":
        return header[:4] == b"RIFF" and header[8:12] == b"AVI "
    return False
