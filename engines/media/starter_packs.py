"""
Creator Engine — Optional Content-Addressed Starter Packs (`engines.media.starter_packs`)
Generates original clean-room sample video fixtures (via FFmpeg) and synthesized WAV audio stems/SFX
with deterministic SHA-256 checksums, known durations, and explicit license provenance.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import wave
import zipfile
from pathlib import Path
from typing import Any, Dict, List


STARTER_PACKS: Dict[str, Dict[str, Any]] = {
    "pack_aether_video_fixtures": {
        "pack_id": "pack_aether_video_fixtures",
        "name": "Aether Robotics Motion & Video Fixtures",
        "description": "Original clean-room procedural MP4 video clips with known durations for timeline & clipping QA.",
        "license": "CC0 / UniEraX Clean-Room Original",
        "items": [
            {
                "item_id": "vid_aether_cobot_loop",
                "title": "Aether Cobot Calibration Loop (2s)",
                "kind": "video",
                "mime_type": "video/mp4",
                "file_name": "aether_cobot_loop_2s.mp4",
                "duration_seconds": 2.0,
                "width": 640,
                "height": 360,
                "license": "CC0 / UniEraX Clean-Room Original",
                "ffmpeg_source": "testsrc2=size=640x360:rate=24:duration=2",
            },
            {
                "item_id": "vid_editorial_horizon",
                "title": "Editorial Horizon Color Sweep (2s)",
                "kind": "video",
                "mime_type": "video/mp4",
                "file_name": "editorial_horizon_2s.mp4",
                "duration_seconds": 2.0,
                "width": 640,
                "height": 360,
                "license": "CC0 / UniEraX Clean-Room Original",
                "ffmpeg_source": "smptebars=size=640x360:rate=24:duration=2",
            },
        ],
    },
    "pack_studio_audio_stems": {
        "pack_id": "pack_studio_audio_stems",
        "name": "Nordkapp & Studio Audio Stems + SFX",
        "description": "Original 44.1 kHz stereo WAV stems and UI chimes synthesized deterministically.",
        "license": "CC0 / UniEraX Clean-Room Original",
        "items": [
            {
                "item_id": "sfx_cobot_chime",
                "title": "Aether Cobot Ready Chime (1.5s)",
                "kind": "audio",
                "mime_type": "audio/wav",
                "file_name": "aether_cobot_chime_1_5s.wav",
                "duration_seconds": 1.5,
                "license": "CC0 / UniEraX Clean-Room Original",
                "freq_hz": 528.0,
            },
            {
                "item_id": "stem_nordkapp_pulse",
                "title": "Nordkapp Ambient Pulse Bed (2.0s)",
                "kind": "audio",
                "mime_type": "audio/wav",
                "file_name": "nordkapp_ambient_pulse_2s.wav",
                "duration_seconds": 2.0,
                "license": "CC0 / UniEraX Clean-Room Original",
                "freq_hz": 220.0,
            },
        ],
    },
}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_wav(path: Path, duration_sec: float, freq_hz: float) -> None:
    sample_rate = 44100
    n_frames = int(sample_rate * duration_sec)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_frames):
            t = i / sample_rate
            env = min(1.0, i / 2000.0) * min(1.0, (n_frames - i) / 2000.0)
            val = int(12000 * env * (0.7 * math.sin(2 * math.pi * freq_hz * t) + 0.3 * math.sin(2 * math.pi * (freq_hz * 1.5) * t)))
            frames.extend(struct.pack("<hh", val, val))
        wf.writeframes(bytes(frames))


def _write_mp4(path: Path, ffmpeg_source: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        ffmpeg_source,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if res.returncode != 0 or not path.is_file():
        raise RuntimeError(f"FFmpeg starter pack fixture generation failed: {res.stderr[-300:]}")


def _pack_dir(pack_id: str, cache_root: Path) -> Path:
    if pack_id not in STARTER_PACKS:
        raise KeyError(f"Unknown starter pack '{pack_id}'")
    return cache_root / "starter_packs" / pack_id


def _manifest_path(pack_id: str, cache_root: Path) -> Path:
    return _pack_dir(pack_id, cache_root) / "pack_manifest.json"


def install_starter_pack(pack_id: str, cache_root: Path) -> Dict[str, Any]:
    pack = STARTER_PACKS[pack_id]
    pdir = _pack_dir(pack_id, cache_root)
    pdir.mkdir(parents=True, exist_ok=True)
    installed_items: List[Dict[str, Any]] = []
    total_bytes = 0
    for item in pack["items"]:
        target = pdir / item["file_name"]
        if not target.is_file():
            if item["kind"] == "video":
                _write_mp4(target, item["ffmpeg_source"])
            else:
                _write_wav(target, item["duration_seconds"], item["freq_hz"])
        size = target.stat().st_size
        digest = _sha256_file(target)
        total_bytes += size
        installed_items.append(
            {
                "item_id": item["item_id"],
                "title": item["title"],
                "kind": item["kind"],
                "mime_type": item["mime_type"],
                "file_name": item["file_name"],
                "duration_seconds": item["duration_seconds"],
                "license": item["license"],
                "file_size_bytes": size,
                "sha256": digest,
            }
        )
    manifest = {
        "pack_id": pack["pack_id"],
        "name": pack["name"],
        "description": pack["description"],
        "license": pack["license"],
        "disk_bytes": total_bytes,
        "items": installed_items,
    }
    _manifest_path(pack_id, cache_root).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {**manifest, "installed": True, "verified": True}


def verify_starter_pack(pack_id: str, cache_root: Path) -> Dict[str, Any]:
    pdir = _pack_dir(pack_id, cache_root)
    mpath = _manifest_path(pack_id, cache_root)
    if not mpath.is_file():
        return {"pack_id": pack_id, "installed": False, "verified": False, "errors": ["Pack not installed"]}
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    errors: List[str] = []
    for item in manifest.get("items", []):
        fpath = pdir / item["file_name"]
        if not fpath.is_file():
            errors.append(f"Missing file: {item['file_name']}")
        elif _sha256_file(fpath) != item["sha256"]:
            errors.append(f"Checksum mismatch: {item['file_name']}")
    return {**manifest, "installed": True, "verified": len(errors) == 0, "errors": errors}


def remove_starter_pack(pack_id: str, cache_root: Path) -> Dict[str, Any]:
    pdir = _pack_dir(pack_id, cache_root)
    if pdir.exists():
        shutil.rmtree(pdir)
    return {"pack_id": pack_id, "installed": False, "removed": True}


def list_starter_packs(cache_root: Path) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for pack_id, pack in STARTER_PACKS.items():
        mpath = _manifest_path(pack_id, cache_root)
        if mpath.is_file():
            ver = verify_starter_pack(pack_id, cache_root)
            out.append(ver)
        else:
            out.append(
                {
                    "pack_id": pack["pack_id"],
                    "name": pack["name"],
                    "description": pack["description"],
                    "license": pack["license"],
                    "installed": False,
                    "verified": False,
                    "disk_bytes": 0,
                    "items": [
                        {
                            "item_id": i["item_id"],
                            "title": i["title"],
                            "kind": i["kind"],
                            "mime_type": i["mime_type"],
                            "file_name": i["file_name"],
                            "duration_seconds": i["duration_seconds"],
                            "license": i["license"],
                        }
                        for i in pack["items"]
                    ],
                }
            )
    return out


def get_pack_item_file(pack_id: str, item_id: str, cache_root: Path) -> tuple[Dict[str, Any], Path]:
    if not _manifest_path(pack_id, cache_root).is_file():
        install_starter_pack(pack_id, cache_root)
    pack = STARTER_PACKS[pack_id]
    pdir = _pack_dir(pack_id, cache_root)
    for item in pack["items"]:
        if item["item_id"] == item_id:
            return item, pdir / item["file_name"]
    raise KeyError(f"Item '{item_id}' not found in pack '{pack_id}'")


def export_starter_pack_zip(pack_id: str, cache_root: Path, out_zip_path: Path) -> Path:
    manifest = install_starter_pack(pack_id, cache_root)
    pdir = _pack_dir(pack_id, cache_root)
    out_zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("pack_manifest.json", json.dumps(manifest, indent=2))
        for item in manifest["items"]:
            zf.write(pdir / item["file_name"], arcname=item["file_name"])
    return out_zip_path
