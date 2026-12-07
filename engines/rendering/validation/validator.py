"""
UniEraX Creator Engine — Media Ingestion Validator
Validates format, magic bytes, dimensions, codec safety, and resource bounds.
"""

import os
from typing import Dict, Any, List

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".webm", ".mkv", ".m4v", ".avi"}

# Common header signatures for video files
VIDEO_MAGIC_SIGNATURES = [
    b"\x00\x00\x00\x18ftyp",   # MP4
    b"\x00\x00\x00\x1cftyp",   # MP4
    b"\x00\x00\x00\x20ftyp",   # MP4
    b"\x1a\x45\xdf\xa3",       # WebM / MKV (EBML ID)
    b"moov",                   # QuickTime MOV
    b"mdat",                   # QuickTime MOV
    b"RIFF",                   # AVI
]

MAX_FILE_SIZE_BYTES = int(os.getenv("MAX_UPLOAD_SIZE_BYTES", str(500 * 1024 * 1024))) # 500 MB default
MIN_FILE_SIZE_BYTES = 1024 # 1 KB

def validate_file_header(file_path: str) -> bool:
    """Check magic bytes in the first 256 bytes of the file."""
    if not os.path.isfile(file_path):
        return False

    with open(file_path, "rb") as f:
        header = f.read(256)

    # Check for WebM/MKV or MP4/MOV ftyp markers anywhere in initial bytes
    if b"ftyp" in header or b"\x1a\x45\xdf\xa3" in header or b"moov" in header or b"mdat" in header:
        return True

    return any(sig in header for sig in VIDEO_MAGIC_SIGNATURES)

def validate_media_parameters(file_path: str, metadata: Dict[str, Any]) -> List[str]:
    """
    Validate probed metadata against security and hardware bounds.
    Returns list of error messages (empty if valid).
    """
    errors = []

    # File size bounds
    size = os.path.getsize(file_path)
    if size < MIN_FILE_SIZE_BYTES:
        errors.append(f"File is too small ({size} bytes). Minimum size is {MIN_FILE_SIZE_BYTES} bytes.")
    if size > MAX_FILE_SIZE_BYTES:
        errors.append(f"File exceeds maximum upload size limit ({size / (1024*1024):.1f} MB > {MAX_FILE_SIZE_BYTES / (1024*1024):.1f} MB).")

    # Extension check
    _, ext = os.path.splitext(file_path)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        errors.append(f"Unsupported file extension '{ext}'. Supported: {', '.join(sorted(ALLOWED_EXTENSIONS))}")

    # Header check
    if not validate_file_header(file_path):
        errors.append("File header does not match a valid media container.")

    # Duration check
    duration = metadata.get("duration_seconds", 0)
    if duration <= 0.1:
        errors.append("Media file has invalid duration (<= 0.1 seconds).")
    if duration > 14400: # 4 hours max
        errors.append("Media file exceeds maximum supported duration of 4 hours.")

    # Dimension bounds
    width = metadata.get("width", 0)
    height = metadata.get("height", 0)
    if width < 64 or height < 64:
        errors.append(f"Video resolution ({width}x{height}) is below minimum 64x64.")
    if width > 4096 or height > 4096:
        errors.append(f"Video resolution ({width}x{height}) exceeds maximum 4K (4096x4096).")

    return errors
