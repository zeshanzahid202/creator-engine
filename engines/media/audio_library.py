"""
Creator Engine — Clean-Room Audio Resource Ecosystem & Production Presets (`engines.media.audio_library`)
Provides 13 categorized CC0-1.0 stereo 44.1kHz PCM WAV stems across Ambient, Sound Effects,
Transitions, and Voiceover Beds, plus 6 FFmpeg DSP Audio Production Mastering Presets.
"""

from __future__ import annotations

import math
import os
import wave
from pathlib import Path
from typing import Any, Dict, List

import numpy as np


AUDIO_CATEGORIES: List[Dict[str, str]] = [
    {"id": "ambient", "label": "Ambient Audio"},
    {"id": "sfx", "label": "Sound Effects"},
    {"id": "transitions", "label": "Transition Sweeps"},
    {"id": "voiceover_beds", "label": "Voiceover & Podcast Beds"},
]

_CAT_LABEL = {c["id"]: c["label"] for c in AUDIO_CATEGORIES}


AUDIO_PRODUCTION_PRESETS: List[Dict[str, Any]] = [
    {
        "id": "podcast_voiceover",
        "name": "Podcast & Voiceover Clarity",
        "description": "Tightens sub-rumble, boosts vocal presence at 3.2kHz, applies gentle leveling and -16 LUFS normalization.",
        "params": {
            "highpass_hz": 90,
            "lowpass_hz": 11500,
            "eq_warmth_db": 2.0,
            "eq_presence_db": 3.5,
            "compress": True,
            "normalize": True,
            "gain_db": 1.5,
        },
    },
    {
        "id": "cinematic_trailer",
        "name": "Cinematic Trailer Punch",
        "description": "Adds warm low-end chest body, crisp upper sheen, glue compression, and commercial master loudness.",
        "params": {
            "highpass_hz": 38,
            "lowpass_hz": 16000,
            "eq_warmth_db": 3.5,
            "eq_presence_db": 2.5,
            "compress": True,
            "normalize": True,
            "gain_db": 2.0,
        },
    },
    {
        "id": "ambient_ducking",
        "name": "Underscore Ducking Bed (-6 dB)",
        "description": "Rolls off competing vocal mid-highs and lowers gain so narration remains effortless to understand.",
        "params": {
            "highpass_hz": 110,
            "lowpass_hz": 5200,
            "eq_warmth_db": 0.5,
            "eq_presence_db": -3.0,
            "compress": True,
            "normalize": False,
            "gain_db": -6.0,
        },
    },
    {
        "id": "clean_dialogue_denoise",
        "name": "Clean Dialogue Denoise",
        "description": "Removes room hum below 115Hz and air hiss above 9.5kHz while preserving spoken consonants.",
        "params": {
            "highpass_hz": 115,
            "lowpass_hz": 9500,
            "eq_warmth_db": 1.0,
            "eq_presence_db": 2.5,
            "compress": True,
            "normalize": True,
            "gain_db": 0.5,
        },
    },
    {
        "id": "lofi_warm_vintage",
        "name": "Lo-Fi Warm Tape Filter",
        "description": "Bandwidth-limited vintage cassette curve at 3.6kHz with gentle analog warmth boost.",
        "params": {
            "highpass_hz": 140,
            "lowpass_hz": 3600,
            "eq_warmth_db": 3.0,
            "eq_presence_db": -2.5,
            "compress": True,
            "normalize": True,
            "gain_db": 0.0,
        },
    },
    {
        "id": "broadcast_loudness",
        "name": "Broadcast -16 LUFS Master",
        "description": "Transparent studio limiting and EBU/streaming loudness compliance without coloration.",
        "params": {
            "highpass_hz": 55,
            "lowpass_hz": 18000,
            "eq_warmth_db": 0.5,
            "eq_presence_db": 1.0,
            "compress": True,
            "normalize": True,
            "gain_db": 0.0,
        },
    },
]


def _aud_item(
    aid: str,
    title: str,
    category: str,
    duration_sec: float,
    bpm: Optional[int],
    tags: List[str],
    synth_kind: str,
) -> Dict[str, Any]:
    return {
        "id": aid,
        "title": title,
        "category": category,
        "category_label": _CAT_LABEL[category],
        "duration_seconds": duration_sec,
        "bpm": bpm,
        "sample_rate": 44100,
        "channels": 2,
        "mime_type": "audio/wav",
        "file_name": f"{aid}.wav",
        "synth_kind": synth_kind,
        "tags": tags,
        "license": "CC0-1.0",
        "license_name": "Creative Commons Zero 1.0 (Commercial & Attribution-Free)",
        "author": "Creator Engine Audio Lab",
        "source": "Creator Engine Built-In Audio",
        "commercial_use": True,
        "preview_url": f"/api/v1/audio/catalog/{aid}/preview",
    }


from typing import Optional  # noqa: E402

AUDIO_RESOURCE_CATALOG: List[Dict[str, Any]] = [
    # Ambient Audio (4)
    _aud_item("aud_amb_warm_pad", "Atelier Warm Harmonic Pad", "ambient", 4.0, 72, ["ambient", "warm", "pad", "luxury", "studio"], "amb_warm_pad"),
    _aud_item("aud_amb_lofi_rain", "Soft Vinyl Rain & Chords", "ambient", 4.0, 78, ["lofi", "rain", "ambient", "study", "calm"], "amb_lofi_rain"),
    _aud_item("aud_amb_tech_pulse", "Cobalt Analog Sub Pulse", "ambient", 4.0, 110, ["tech", "pulse", "minimal", "saas", "synth"], "amb_tech_pulse"),
    _aud_item("aud_amb_cinematic_air", "Cinematic Shimmer Horizon", "ambient", 4.5, 64, ["cinematic", "air", "film", "documentary"], "amb_cinematic_air"),

    # Sound Effects (4)
    _aud_item("aud_sfx_ui_chime", "Crystal Brand Confirmation Chime", "sfx", 1.2, None, ["sfx", "chime", "logo", "ui", "clean"], "sfx_ui_chime"),
    _aud_item("aud_sfx_impact_hit", "Sub Cinema Boom Impact", "sfx", 1.5, None, ["sfx", "boom", "impact", "trailer", "drop"], "sfx_impact_hit"),
    _aud_item("aud_sfx_shutter_click", "Studio Mechanical Click Snap", "sfx", 0.8, None, ["sfx", "click", "camera", "snap", "cut"], "sfx_shutter_click"),
    _aud_item("aud_sfx_notification_pop", "Warm Marimba Double Pop", "sfx", 1.0, None, ["sfx", "pop", "marimba", "caption", "sticker"], "sfx_marimba_pop"),

    # Transition Sweeps (3)
    _aud_item("aud_trn_riser_whoosh", "Silk Noise Riser Whoosh", "transitions", 1.8, None, ["transition", "whoosh", "riser", "wipe", "swipe"], "trn_riser_whoosh"),
    _aud_item("aud_trn_downlifter", "Smooth Warm Down-Sweep", "transitions", 1.6, None, ["transition", "downlifter", "outro", "fade"], "trn_downlifter"),
    _aud_item("aud_trn_glitch_snap", "Micro Stereo Motion Whip", "transitions", 1.2, None, ["transition", "whip", "slide", "zoom", "reels"], "trn_whip"),

    # Voiceover & Podcast Beds (2)
    _aud_item("aud_vo_podcast_intro", "Podcast Underscore Groove", "voiceover_beds", 5.0, 96, ["podcast", "voiceover", "underscore", "talking", "bed"], "vo_podcast_groove"),
    _aud_item("aud_vo_documentary_bed", "Restrained Cello Narrative Bed", "voiceover_beds", 5.0, 70, ["documentary", "voiceover", "cello", "narrative", "bed"], "vo_documentary_bed"),
]

_AUDIO_MAP: Dict[str, Dict[str, Any]] = {a["id"]: a for a in AUDIO_RESOURCE_CATALOG}


def list_audio_resources(category: str = "all", query: str = "") -> Dict[str, Any]:
    cat = (category or "all").strip().lower()
    qn = (query or "").strip().lower()
    items: List[Dict[str, Any]] = []
    for item in AUDIO_RESOURCE_CATALOG:
        if cat != "all" and item["category"] != cat:
            continue
        if qn:
            hay = " ".join([item["id"], item["title"], item["category_label"], " ".join(item["tags"])]).lower()
            if qn not in hay:
                continue
        items.append(item)
    return {
        "categories": AUDIO_CATEGORIES,
        "presets": AUDIO_PRODUCTION_PRESETS,
        "totalCount": len(items),
        "items": items,
    }


def get_audio_resource(audio_id: str) -> Dict[str, Any]:
    item = _AUDIO_MAP.get(audio_id)
    if not item:
        raise KeyError(f"Unknown audio resource id '{audio_id}'")
    return item


def _write_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray, sample_rate: int = 44100) -> Path:
    left_c = np.clip(left, -0.95, 0.95)
    right_c = np.clip(right, -0.95, 0.95)
    interleaved = np.empty(left_c.size * 2, dtype=np.int16)
    interleaved[0::2] = (left_c * 32767.0).astype(np.int16)
    interleaved[1::2] = (right_c * 32767.0).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(interleaved.tobytes())
    return path


def materialize_audio_resource(audio_id: str, target_dir: str | Path) -> Path:
    """Synthesize deterministic CC0 stereo 44.1kHz WAV file on disk."""
    item = get_audio_resource(audio_id)
    sr = 44100
    dur = float(item["duration_seconds"])
    n = int(round(sr * dur))
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float64)
    rng = np.random.default_rng(abs(hash(audio_id)) % (2**31))
    kind = item["synth_kind"]

    if kind == "amb_warm_pad":
        env = np.minimum(1.0, t / 0.35) * np.minimum(1.0, (dur - t) / 0.5)
        freqs = (110.0, 164.81, 220.0, 277.18, 329.63)
        l = sum((0.14 / (i + 1)) * np.sin(2 * math.pi * (f - 0.3) * t) for i, f in enumerate(freqs)) * env
        r = sum((0.14 / (i + 1)) * np.sin(2 * math.pi * (f + 0.35) * t) for i, f in enumerate(freqs)) * env
    elif kind == "amb_lofi_rain":
        noise = rng.normal(0.0, 0.05, n)
        # Moving-average gentle rain smoothing
        kernel = np.ones(18) / 18.0
        rain = np.convolve(noise, kernel, mode="same")
        chords = 0.16 * np.sin(2 * math.pi * 174.61 * t) + 0.12 * np.sin(2 * math.pi * 261.63 * t)
        env = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (dur - t) / 0.4)
        l = (rain + chords * 0.85) * env
        r = (np.roll(rain, 140) + chords * 0.95) * env
    elif kind == "amb_tech_pulse":
        beat_env = 0.35 + 0.65 * (0.5 * (1.0 - np.cos(2 * math.pi * (110.0 / 60.0) * t)))
        sub = 0.28 * np.sin(2 * math.pi * 73.42 * t)
        arp = 0.12 * np.sin(2 * math.pi * 293.66 * t) * (0.5 + 0.5 * np.sin(2 * math.pi * 3.66 * t))
        fade = np.minimum(1.0, t / 0.15) * np.minimum(1.0, (dur - t) / 0.3)
        l = (sub + arp * 0.9) * beat_env * fade
        r = (sub + arp * 1.1) * beat_env * fade
    elif kind == "amb_cinematic_air":
        env = np.minimum(1.0, t / 0.6) * np.minimum(1.0, (dur - t) / 0.8)
        mod = 1.0 + 0.004 * np.sin(2 * math.pi * 0.8 * t)
        l = (0.20 * np.sin(2 * math.pi * 130.81 * t * mod) + 0.14 * np.sin(2 * math.pi * 196.0 * t)) * env
        r = (0.20 * np.sin(2 * math.pi * 130.81 * t) + 0.14 * np.sin(2 * math.pi * 261.63 * t * mod)) * env
    elif kind == "sfx_ui_chime":
        env = np.exp(-3.4 * t) * np.minimum(1.0, t / 0.01)
        l = (0.34 * np.sin(2 * math.pi * 880.0 * t) + 0.22 * np.sin(2 * math.pi * 1318.5 * t)) * env
        r = (0.32 * np.sin(2 * math.pi * 880.0 * t) + 0.24 * np.sin(2 * math.pi * 1760.0 * t)) * env
    elif kind == "sfx_impact_hit":
        freq = 120.0 * np.exp(-3.2 * t) + 36.0
        phase = 2 * math.pi * np.cumsum(freq) / sr
        env = np.exp(-2.8 * t) * np.minimum(1.0, t / 0.008)
        click = rng.normal(0.0, 0.25, n) * np.exp(-38.0 * t)
        wave_sub = 0.62 * np.sin(phase) * env + click
        l, r = wave_sub, wave_sub * 0.96
    elif kind == "sfx_shutter_click":
        pulse1 = rng.normal(0.0, 0.5, n) * np.exp(-95.0 * t)
        t2 = np.maximum(0.0, t - 0.045)
        pulse2 = np.where(t >= 0.045, rng.normal(0.0, 0.42, n) * np.exp(-85.0 * t2), 0.0)
        tone = 0.22 * np.sin(2 * math.pi * 1850.0 * t) * np.exp(-55.0 * t)
        l = pulse1 + pulse2 + tone
        r = pulse1 * 0.92 + pulse2 + tone * 0.85
    elif kind == "sfx_marimba_pop":
        e1 = np.exp(-16.0 * t) * np.minimum(1.0, t / 0.006)
        t2 = np.maximum(0.0, t - 0.12)
        e2 = np.where(t >= 0.12, np.exp(-14.0 * t2) * np.minimum(1.0, t2 / 0.006), 0.0)
        l = 0.45 * np.sin(2 * math.pi * 523.25 * t) * e1 + 0.45 * np.sin(2 * math.pi * 783.99 * t2) * e2
        r = l * 0.94
    elif kind == "trn_riser_whoosh":
        rise = np.power(np.clip(t / dur, 0.0, 1.0), 1.8) * np.minimum(1.0, (dur - t) / 0.12)
        sweep_freq = 120.0 + 980.0 * (t / dur) ** 2
        sweep = 0.22 * np.sin(2 * math.pi * np.cumsum(sweep_freq) / sr)
        air = np.convolve(rng.normal(0.0, 0.35, n), np.ones(10) / 10.0, mode="same")
        l = (sweep + air) * rise
        r = (sweep + np.roll(air, 120)) * rise
    elif kind == "trn_downlifter":
        dec = np.minimum(1.0, t / 0.04) * np.exp(-2.1 * t)
        sweep_freq = 760.0 * np.exp(-1.6 * t) + 65.0
        sweep = 0.38 * np.sin(2 * math.pi * np.cumsum(sweep_freq) / sr)
        air = np.convolve(rng.normal(0.0, 0.18, n), np.ones(16) / 16.0, mode="same")
        l = (sweep + air) * dec
        r = (sweep * 0.95 + np.roll(air, 90)) * dec
    elif kind == "trn_whip":
        bell = np.exp(-((t - dur * 0.45) ** 2) / 0.03)
        pan = 0.5 + 0.4 * np.sin(2 * math.pi * (t / dur - 0.25))
        tone = 0.32 * np.sin(2 * math.pi * (240.0 + 620.0 * (1.0 - abs(t / dur - 0.45))) * t)
        air = rng.normal(0.0, 0.24, n)
        sig = (tone + air) * bell
        l = sig * (1.2 - pan)
        r = sig * (0.4 + pan * 0.8)
    elif kind == "vo_podcast_groove":
        beat_hz = 96.0 / 60.0
        bass_env = 0.4 + 0.6 * np.maximum(0.0, np.sin(2 * math.pi * beat_hz * t)) ** 2
        fade = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (dur - t) / 0.4)
        l = (0.16 * np.sin(2 * math.pi * 98.0 * t) * bass_env + 0.10 * np.sin(2 * math.pi * 246.94 * t)) * fade
        r = (0.16 * np.sin(2 * math.pi * 98.0 * t) * bass_env + 0.10 * np.sin(2 * math.pi * 293.66 * t)) * fade
    else:  # vo_documentary_bed
        fade = np.minimum(1.0, t / 0.5) * np.minimum(1.0, (dur - t) / 0.7)
        l = (0.15 * np.sin(2 * math.pi * 110.0 * t) + 0.09 * np.sin(2 * math.pi * 220.0 * t)) * fade
        r = (0.15 * np.sin(2 * math.pi * 164.81 * t) + 0.08 * np.sin(2 * math.pi * 329.63 * t)) * fade

    out_path = Path(target_dir) / item["file_name"]
    return _write_stereo_wav(out_path, l, r, sample_rate=sr)
