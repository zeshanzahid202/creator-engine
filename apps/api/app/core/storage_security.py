"""Safe filesystem path containment, filename sanitization, and media header verification."""

import hashlib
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


_WINDOWS_RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def resolve_safe_storage_path(base_dir: str, target_path: str) -> str:
    """Resolve target_path safely and guarantee containment strictly inside base_dir."""
    if not target_path or "\x00" in target_path:
        raise ValueError("Invalid storage path.")

    # Block Windows Alternate Data Streams (e.g. file.txt:stream) while permitting valid drive prefix C:\
    check_ads = target_path[2:] if len(target_path) >= 2 and target_path[1] == ":" else target_path
    if ":" in check_ads:
        raise ValueError("Invalid alternate stream syntax in storage path.")

    real_base = os.path.realpath(base_dir)
    normalized = target_path.replace("\\", "/")

    # Reject raw traversal segments or reserved Windows device names immediately
    parts = Path(normalized).parts
    if ".." in parts:
        raise ValueError("Path traversal detected.")
    for part in parts:
        stem = part.split(".", 1)[0].strip().upper()
        if stem in _WINDOWS_RESERVED_NAMES:
            raise ValueError(f"Reserved filesystem device name rejected: '{part}'.")

    if os.path.isabs(target_path):
        candidate = os.path.realpath(target_path)
    else:
        rel = normalized.lstrip("/")
        base_name = os.path.basename(real_base).replace("\\", "/")
        if rel.startswith("storage/") and base_name == "storage":
            candidate = os.path.realpath(os.path.join(os.path.dirname(real_base), rel))
        elif rel.startswith(f"{base_name}/"):
            candidate = os.path.realpath(os.path.join(os.path.dirname(real_base), rel))
        else:
            candidate = os.path.realpath(os.path.join(real_base, rel))

    # Enforce strict case-normalized containment via commonpath (Windows-safe against Foo vs fooBar prefixes)
    try:
        common = os.path.commonpath([os.path.normcase(real_base), os.path.normcase(candidate)])
    except ValueError as exc:
        raise ValueError("Path escapes authorized storage root.") from exc

    if common != os.path.normcase(real_base):
        raise ValueError("Path escapes authorized storage root.")
    return candidate


def to_relative_storage_path(full_path: str, storage_root: str) -> str:
    """Compute a normalized relative path inside canonical realpath(storage_root) without Windows 8.3 mismatch."""
    real_root = os.path.realpath(storage_root)
    real_target = os.path.realpath(full_path)
    if not (real_target == real_root or real_target.startswith(real_root + os.sep)):
        raise ValueError("Target file escapes canonical storage root.")
    return os.path.relpath(real_target, real_root).replace("\\", "/")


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


def validate_image_magic_bytes(header: bytes, ext: str) -> bool:
    """Validate safe raster image formats (PNG, JPEG, WEBP) while blocking SVG/HTML/executables."""
    if not header or len(header) < 8:
        return False
    lower_head = header[:64].lstrip().lower()
    if any(header.startswith(sig) or lower_head.startswith(sig.lower()) for sig in _EXEC_PREFIXES):
        return False

    ext_l = ext.lower()
    if ext_l == ".png":
        return header.startswith(b"\x89PNG\r\n\x1a\n")
    if ext_l in (".jpg", ".jpeg"):
        return header.startswith(b"\xff\xd8\xff")
    if ext_l == ".webp":
        return header[:4] == b"RIFF" and header[8:12] == b"WEBP"
    return False


def validate_audio_magic_bytes(header: bytes, ext: str) -> bool:
    """Validate audio container signatures (WAV, MP3, OGG, M4A/AAC) while blocking executables."""
    if not header or len(header) < 4:
        return False
    lower_head = header[:64].lstrip().lower()
    if any(header.startswith(sig) or lower_head.startswith(sig.lower()) for sig in _EXEC_PREFIXES):
        return False

    ext_l = ext.lower()
    if ext_l == ".wav":
        return len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WAVE"
    if ext_l == ".mp3":
        return header.startswith(b"ID3") or (header[0] == 0xFF and (header[1] & 0xE0) == 0xE0)
    if ext_l == ".ogg":
        return header.startswith(b"OggS")
    if ext_l in (".m4a", ".aac"):
        return (b"ftyp" in header[:32]) or (header[0] == 0xFF and (header[1] & 0xF0) == 0xF0)
    return False


def compute_file_sha256(file_path: str) -> str:
    """Compute SHA-256 hex digest using bounded 64 KiB streaming reads."""
    h = hashlib.sha256()
    with open(file_path, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()
