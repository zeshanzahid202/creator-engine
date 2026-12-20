"""
Creator Engine — Clean-Room Original Stock Media & Audio Stems (`engines.media.stock_library`)
Provides 100% original procedural raster backdrops (PNG), vector badges (SVG), and synthesized
44.1 kHz stereo audio stems/SFX (WAV) with zero external network calls or copyright encumbrances.
"""

from __future__ import annotations

import math
import os
import struct
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional

import cv2
import numpy as np

STOCK_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "stk_cobalt_mesh",
        "title": "Electric Cobalt Mesh Backdrop",
        "kind": "image",
        "category": "Backdrops",
        "mime_type": "image/png",
        "file_name": "stock_cobalt_mesh.png",
        "width": 1280,
        "height": 720,
        "aspect_ratio": "16:9",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["cobalt", "gradient", "hero", "tech"],
    },
    {
        "id": "stk_midnight_topo",
        "title": "Midnight Ink Contour Grid",
        "kind": "image",
        "category": "Textures",
        "mime_type": "image/png",
        "file_name": "stock_midnight_topo.png",
        "width": 1080,
        "height": 1080,
        "aspect_ratio": "1:1",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["dark", "minimal", "contour", "square"],
    },
    {
        "id": "stk_arctic_grid",
        "title": "Arctic Studio Architectural Grid",
        "kind": "image",
        "category": "Backdrops",
        "mime_type": "image/png",
        "file_name": "stock_arctic_grid.png",
        "width": 1080,
        "height": 1080,
        "aspect_ratio": "1:1",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["light", "clean", "architectural", "editorial"],
    },
    {
        "id": "stk_copper_satin",
        "title": "Copper & Obsidian Editorial Horizon",
        "kind": "image",
        "category": "Backdrops",
        "mime_type": "image/png",
        "file_name": "stock_copper_satin.png",
        "width": 1080,
        "height": 1350,
        "aspect_ratio": "4:5",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["warm", "poster", "portrait", "editorial"],
    },
    {
        "id": "stk_badge_verified",
        "title": "Cobalt Verified Release Seal",
        "kind": "svg",
        "category": "Vector Badges",
        "mime_type": "image/svg+xml",
        "file_name": "stock_verified_seal.svg",
        "width": 400,
        "height": 140,
        "aspect_ratio": "custom",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["badge", "vector", "verified"],
    },
    {
        "id": "stk_badge_frame",
        "title": "Glacier Viewport Accent Frame",
        "kind": "svg",
        "category": "Vector Frames",
        "mime_type": "image/svg+xml",
        "file_name": "stock_viewport_frame.svg",
        "width": 1080,
        "height": 1080,
        "aspect_ratio": "1:1",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["frame", "grid", "vector"],
    },
    {
        "id": "stk_badge_divider",
        "title": "Precision Baseline Ruler",
        "kind": "svg",
        "category": "Vector UI",
        "mime_type": "image/svg+xml",
        "file_name": "stock_baseline_ruler.svg",
        "width": 960,
        "height": 80,
        "aspect_ratio": "custom",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["divider", "ui", "ruler"],
    },
    {
        "id": "stk_audio_ambient",
        "title": "Warm Analog Pad Bed (3.0s)",
        "kind": "audio",
        "category": "Music Stems",
        "mime_type": "audio/wav",
        "file_name": "stock_warm_ambient_pad.wav",
        "duration_seconds": 3.0,
        "sample_rate": 44100,
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["ambient", "bed", "music", "calm"],
    },
    {
        "id": "stk_audio_chime",
        "title": "Brand Launch Harmonic Chime (1.2s)",
        "kind": "audio",
        "category": "SFX",
        "mime_type": "audio/wav",
        "file_name": "stock_brand_chime.wav",
        "duration_seconds": 1.2,
        "sample_rate": 44100,
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["chime", "sfx", "logo", "intro"],
    },
    {
        "id": "stk_audio_riser",
        "title": "Sub-Bass Transition Riser (2.0s)",
        "kind": "audio",
        "category": "SFX",
        "mime_type": "audio/wav",
        "file_name": "stock_transition_riser.wav",
        "duration_seconds": 2.0,
        "sample_rate": 44100,
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["riser", "transition", "whoosh", "video"],
    },
    {
        "id": "stk_ivory_editorial_plate",
        "title": "Atelier Ivory Editorial Grid Plate",
        "kind": "image",
        "category": "Backdrops",
        "mime_type": "image/png",
        "file_name": "stock_atelier_ivory_plate.png",
        "width": 1280,
        "height": 720,
        "aspect_ratio": "16:9",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["ivory", "editorial", "warm", "landscape"],
    },
    {
        "id": "stk_botanical_sage_grain",
        "title": "Botanical Sage Mineral Texture",
        "kind": "image",
        "category": "Textures",
        "mime_type": "image/png",
        "file_name": "stock_botanical_sage.png",
        "width": 1080,
        "height": 1080,
        "aspect_ratio": "1:1",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["sage", "organic", "texture", "minimal"],
    },
    {
        "id": "stk_badge_safezone",
        "title": "Editorial Crosshair Safe-Zone Guide",
        "kind": "svg",
        "category": "Illustrations",
        "mime_type": "image/svg+xml",
        "file_name": "stock_crosshair_guide.svg",
        "width": 800,
        "height": 800,
        "aspect_ratio": "1:1",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["illustration", "crosshair", "shape", "guide"],
    },
    {
        "id": "stk_badge_monogram",
        "title": "Creator Engine Monogram Mark",
        "kind": "svg",
        "category": "Icons",
        "mime_type": "image/svg+xml",
        "file_name": "stock_creator_monogram.svg",
        "width": 256,
        "height": 256,
        "aspect_ratio": "1:1",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["icon", "logo", "monogram", "svg"],
    },
    {
        "id": "stk_sticker_spark",
        "title": "Atelier Spark Burst Sticker",
        "kind": "svg",
        "category": "Stickers",
        "mime_type": "image/svg+xml",
        "file_name": "stock_sticker_spark.svg",
        "width": 256,
        "height": 256,
        "aspect_ratio": "1:1",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["sticker", "spark", "accent", "vector"],
    },
    {
        "id": "stk_mockup_phone",
        "title": "Minimalist Mobile Device Mockup",
        "kind": "svg",
        "category": "Mockups",
        "mime_type": "image/svg+xml",
        "file_name": "stock_mockup_phone.svg",
        "width": 540,
        "height": 960,
        "aspect_ratio": "9:16",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["mockup", "phone", "frame", "device"],
    },
    {
        "id": "stk_shape_wave",
        "title": "Organic Section Wave Divider",
        "kind": "svg",
        "category": "Shapes",
        "mime_type": "image/svg+xml",
        "file_name": "stock_shape_wave.svg",
        "width": 1200,
        "height": 240,
        "aspect_ratio": "custom",
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["shape", "wave", "pattern", "divider"],
    },
    {
        "id": "stk_audio_click",
        "title": "UI Focus Soft Click (0.3s)",
        "kind": "audio",
        "category": "SFX",
        "mime_type": "audio/wav",
        "file_name": "stock_ui_click.wav",
        "duration_seconds": 0.35,
        "sample_rate": 44100,
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["sfx", "click", "ui", "clean"],
    },
    {
        "id": "stk_audio_lofi_pulse",
        "title": "Warm Rhodes Pulse Loop (4.0s)",
        "kind": "audio",
        "category": "Music Stems",
        "mime_type": "audio/wav",
        "file_name": "stock_rhodes_pulse.wav",
        "duration_seconds": 4.0,
        "sample_rate": 44100,
        "license": "Original Clean-Room CC0 (UniEraX)",
        "tags": ["music", "warm", "loop", "ambient"],
    },
]

_STOCK_BY_ID: Dict[str, Dict[str, Any]] = {item["id"]: item for item in STOCK_CATALOG}


def list_stock_items(kind: Optional[str] = None, query: Optional[str] = None) -> List[Dict[str, Any]]:
    """Return filtered clean-room stock catalog metadata."""
    k = (kind or "all").strip().lower()
    q = (query or "").strip().lower()
    out: List[Dict[str, Any]] = []
    for item in STOCK_CATALOG:
        if k != "all" and item["kind"] != k:
            continue
        if q:
            hay = " ".join([item["title"], item["category"], " ".join(item.get("tags", []))]).lower()
            if q not in hay:
                continue
        out.append({
            **item,
            "preview_url": f"/api/v1/stock/{item['id']}/preview",
        })
    return out


def get_stock_item(stock_id: str) -> Dict[str, Any]:
    if stock_id not in _STOCK_BY_ID:
        raise KeyError(f"Unknown stock item '{stock_id}'")
    return dict(_STOCK_BY_ID[stock_id])


def _render_stock_png(stock_id: str, out_path: Path) -> bytes:
    item = _STOCK_BY_ID[stock_id]
    w = int(item["width"])
    h = int(item["height"])

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = xx / max(1.0, float(w - 1))
    ny = yy / max(1.0, float(h - 1))

    if stock_id == "stk_cobalt_mesh":
        # Midnight Ink (#0B1220) -> Electric Cobalt (#0057FF) -> Glacier Cyan (#00C8E8) corner glow
        r = 11.0 + 18.0 * np.exp(-((nx - 0.82) ** 2 + (ny - 0.18) ** 2) * 5.0)
        g = 18.0 + 78.0 * (1.0 - ny) * nx + 140.0 * np.exp(-((nx - 0.84) ** 2 + (ny - 0.16) ** 2) * 7.0)
        b = 32.0 + 210.0 * np.exp(-((nx - 0.25) ** 2 + (ny - 0.28) ** 2) * 2.8) + 175.0 * np.exp(-((nx - 0.82) ** 2 + (ny - 0.18) ** 2) * 6.0)
        bgr = np.dstack([np.clip(b, 0, 255), np.clip(g, 0, 255), np.clip(r, 0, 255)]).astype(np.uint8)
        for gx in range(0, w, 64):
            cv2.line(bgr, (gx, 0), (gx, h), (48, 36, 22), 1)
        for gy in range(0, h, 64):
            cv2.line(bgr, (0, gy), (w, gy), (48, 36, 22), 1)
    elif stock_id == "stk_midnight_topo":
        # Deep Midnight Ink with deterministic wave contour rings
        wave_field = np.sin(nx * 9.0 + ny * 4.5) + np.cos(ny * 10.0 - nx * 3.5)
        contour = np.exp(-((np.abs(np.mod(wave_field + 2.0, 0.55) - 0.275)) * 28.0))
        b = 32.0 + 185.0 * contour * (0.45 + 0.55 * nx)
        g = 18.0 + 95.0 * contour
        r = 11.0 + 22.0 * contour
        bgr = np.dstack([np.clip(b, 0, 255), np.clip(g, 0, 255), np.clip(r, 0, 255)]).astype(np.uint8)
    elif stock_id == "stk_arctic_grid":
        # Arctic White (#F7F9FC) with subtle cobalt/slate grid & soft corner accent
        glow = np.exp(-((nx - 0.85) ** 2 + (ny - 0.15) ** 2) * 4.0)
        r = 247.0 - 38.0 * glow
        g = 249.0 - 18.0 * glow
        b = 252.0 - 2.0 * glow
        bgr = np.dstack([np.clip(b, 0, 255), np.clip(g, 0, 255), np.clip(r, 0, 255)]).astype(np.uint8)
        for gx in range(0, w, 72):
            cv2.line(bgr, (gx, 0), (gx, h), (235, 226, 218), 1)
        for gy in range(0, h, 72):
            cv2.line(bgr, (0, gy), (w, gy), (235, 226, 218), 1)
    elif stock_id == "stk_atelier_ivory_plate":
        # Warm editorial ivory (#FAF8F4) with subtle cobalt hairline & warm stone shadow
        warmth = np.exp(-((nx - 0.78) ** 2 + (ny - 0.25) ** 2) * 3.2)
        r = 250.0 - 16.0 * warmth
        g = 248.0 - 20.0 * warmth
        b = 244.0 - 6.0 * warmth
        bgr = np.dstack([np.clip(b, 0, 255), np.clip(g, 0, 255), np.clip(r, 0, 255)]).astype(np.uint8)
        for gx in range(0, w, 80):
            cv2.line(bgr, (gx, 0), (gx, h), (223, 217, 205), 1)
        for gy in range(0, h, 80):
            cv2.line(bgr, (0, gy), (w, gy), (223, 217, 205), 1)
    elif stock_id == "stk_botanical_sage_grain":
        # Quiet mineral sage backdrop (#DDE4DD -> #C4D0C4)
        ripple = 0.5 + 0.5 * np.sin(nx * 5.0 + ny * 3.5)
        r = 204.0 + 18.0 * ripple
        g = 216.0 + 16.0 * ripple
        b = 206.0 + 14.0 * ripple
        bgr = np.dstack([np.clip(b, 0, 255), np.clip(g, 0, 255), np.clip(r, 0, 255)]).astype(np.uint8)
    else:
        # stk_copper_satin: Deep Graphite -> Editorial Cobalt/Amber warm horizon
        band = np.exp(-((ny - 0.42 + 0.08 * np.sin(nx * 4.0)) ** 2) * 14.0)
        r = 18.0 + 175.0 * band * (0.4 + 0.6 * (1.0 - nx))
        g = 24.0 + 92.0 * band
        b = 38.0 + 48.0 * band + 115.0 * (1.0 - band) * np.exp(-((nx - 0.25) ** 2 + (ny - 0.8) ** 2) * 4.0)
        bgr = np.dstack([np.clip(b, 0, 255), np.clip(g, 0, 255), np.clip(r, 0, 255)]).astype(np.uint8)

    ok, encoded = cv2.imencode(".png", bgr)
    if not ok:
        raise RuntimeError(f"Failed encoding PNG stock asset '{stock_id}'")
    raw = encoded.tobytes()
    out_path.write_bytes(raw)
    return raw


def _render_stock_svg(stock_id: str, out_path: Path) -> bytes:
    if stock_id == "stk_badge_verified":
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="140" viewBox="0 0 400 140">'
            '<rect x="6" y="10" width="388" height="120" rx="22" fill="#0B1220" stroke="#0057FF" stroke-width="4"/>'
            '<circle cx="64" cy="70" r="28" fill="#0057FF"/>'
            '<path d="M52 70l9 9 17-19" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
            '<text x="112" y="64" fill="#F7F9FC" font-family="system-ui, sans-serif" font-size="22" font-weight="800">BRAND GOVERNED</text>'
            '<text x="112" y="94" fill="#00C8E8" font-family="monospace" font-size="14" font-weight="700">VERIFIED ASSET · RC3</text>'
            "</svg>"
        )
    elif stock_id == "stk_badge_frame":
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080">'
            '<rect x="36" y="36" width="1008" height="1008" rx="32" fill="none" stroke="#0057FF" stroke-width="4" stroke-opacity="0.75"/>'
            '<path d="M36 120V68c0-18 14-32 32-32h52M960 36h52c18 0 32 14 32 32v52M1044 960v52c0 18-14 32-32 32h-52M120 1044H68c-18 0-32-14-32-32v-52" '
            'fill="none" stroke="#00C8E8" stroke-width="8" stroke-linecap="round"/>'
            "</svg>"
        )
    elif stock_id == "stk_badge_safezone":
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">'
            '<rect x="48" y="48" width="704" height="704" fill="none" stroke="#1D4ED8" stroke-width="2" stroke-dasharray="10 8"/>'
            '<circle cx="400" cy="400" r="140" fill="none" stroke="#78716C" stroke-width="1.5"/>'
            '<line x1="400" y1="20" x2="400" y2="780" stroke="#1D4ED8" stroke-opacity="0.4" stroke-width="1"/>'
            '<line x1="20" y1="400" x2="780" y2="400" stroke="#1D4ED8" stroke-opacity="0.4" stroke-width="1"/>'
            "</svg>"
        )
    elif stock_id == "stk_badge_monogram":
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
            '<rect x="16" y="16" width="224" height="224" rx="28" fill="#151412" stroke="#1D4ED8" stroke-width="6"/>'
            '<text x="128" y="162" text-anchor="middle" fill="#FAF8F4" font-family="Georgia, serif" font-size="112" font-weight="700">A</text>'
            "</svg>"
        )
    elif stock_id == "stk_sticker_spark":
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
            '<path d="M128 16L156 100L240 128L156 156L128 240L100 156L16 128L100 100Z" fill="#0057FF" stroke="#00C8E8" stroke-width="6"/>'
            '<circle cx="128" cy="128" r="22" fill="#FFFFFF"/>'
            "</svg>"
        )
    elif stock_id == "stk_mockup_phone":
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" viewBox="0 0 540 960">'
            '<rect x="24" y="24" width="492" height="912" rx="64" fill="#111827" stroke="#334155" stroke-width="8"/>'
            '<rect x="44" y="52" width="452" height="856" rx="46" fill="#0F172A"/>'
            '<rect x="195" y="68" width="150" height="24" rx="12" fill="#020617"/>'
            "</svg>"
        )
    elif stock_id == "stk_shape_wave":
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="240" viewBox="0 0 1200 240">'
            '<path d="M0 140C240 40 480 220 720 120C960 20 1100 160 1200 100V240H0Z" fill="#0057FF" fill-opacity="0.88"/>'
            "</svg>"
        )
    else:
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="80" viewBox="0 0 960 80">'
            '<line x1="20" y1="40" x2="940" y2="40" stroke="#0057FF" stroke-width="3" stroke-opacity="0.75"/>'
            '<circle cx="20" cy="40" r="8" fill="#00C8E8"/>'
            '<circle cx="480" cy="40" r="6" fill="#0057FF"/>'
            '<circle cx="940" cy="40" r="8" fill="#00C8E8"/>'
            "</svg>"
        )
    raw = svg.encode("utf-8")
    out_path.write_bytes(raw)
    return raw


def _render_stock_wav(stock_id: str, out_path: Path) -> bytes:
    item = _STOCK_BY_ID[stock_id]
    dur = float(item["duration_seconds"])
    sr = int(item["sample_rate"])
    n_samples = int(dur * sr)
    t = np.linspace(0.0, dur, n_samples, endpoint=False, dtype=np.float32)

    if stock_id == "stk_audio_ambient":
        # Lush C-major-9 synth pad (C3, G3, D4, E4) with smooth attack/decay envelope
        sig = (
            0.28 * np.sin(2.0 * math.pi * 130.81 * t)
            + 0.22 * np.sin(2.0 * math.pi * 196.00 * t)
            + 0.18 * np.sin(2.0 * math.pi * 293.66 * t)
            + 0.14 * np.sin(2.0 * math.pi * 329.63 * t)
        )
        env = np.minimum(1.0, t / 0.45) * np.minimum(1.0, (dur - t) / 0.65)
        wave_mono = np.clip(sig * env * 0.55, -0.95, 0.95)
    elif stock_id == "stk_audio_chime":
        # Crisp two-note brand chime (C5 -> G5)
        note1 = np.sin(2.0 * math.pi * 523.25 * t) * np.exp(-t * 4.5)
        t2 = np.maximum(0.0, t - 0.16)
        note2 = np.where(t >= 0.16, np.sin(2.0 * math.pi * 783.99 * t2) * np.exp(-t2 * 3.8), 0.0)
        wave_mono = np.clip((note1 * 0.45 + note2 * 0.55), -0.95, 0.95)
    elif stock_id == "stk_audio_click":
        wave_mono = np.clip(np.sin(2.0 * math.pi * 1240.0 * t) * np.exp(-t * 42.0) * 0.75, -0.95, 0.95)
    elif stock_id == "stk_audio_lofi_pulse":
        pulse = 0.5 + 0.5 * np.sin(2.0 * math.pi * 1.5 * t)
        chord = (
            0.30 * np.sin(2.0 * math.pi * 174.61 * t)
            + 0.25 * np.sin(2.0 * math.pi * 220.00 * t)
            + 0.20 * np.sin(2.0 * math.pi * 261.63 * t)
            + 0.18 * np.sin(2.0 * math.pi * 329.63 * t)
        )
        env = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (dur - t) / 0.35)
        wave_mono = np.clip(chord * (0.45 + 0.55 * pulse) * env * 0.65, -0.95, 0.95)
    else:
        # Sub-bass frequency sweep riser (55 Hz -> 220 Hz) with crescendo
        inst_freq = 55.0 + 165.0 * ((t / dur) ** 1.6)
        phase = 2.0 * math.pi * np.cumsum(inst_freq) / sr
        env = np.minimum(1.0, (t / (dur * 0.88)) ** 1.4) * np.where(t > dur - 0.15, (dur - t) / 0.15, 1.0)
        wave_mono = np.clip(np.sin(phase) * env * 0.65, -0.95, 0.95)

    pcm = (wave_mono * 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).reshape(-1)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())
    return out_path.read_bytes()


def materialize_stock_asset(stock_id: str, target_dir: Path, overwrite: bool = False) -> Path:
    """Materialize a clean-room stock asset into target_dir deterministically and return its path."""
    item = get_stock_item(stock_id)
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / item["file_name"]
    if out_path.is_file() and not overwrite and out_path.stat().st_size > 0:
        return out_path

    kind = item["kind"]
    if kind == "image":
        _render_stock_png(stock_id, out_path)
    elif kind == "svg":
        _render_stock_svg(stock_id, out_path)
    elif kind == "audio":
        _render_stock_wav(stock_id, out_path)
    else:
        raise ValueError(f"Unsupported stock kind: {kind}")
    return out_path
