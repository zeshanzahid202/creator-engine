"""
Creator Engine — Audio Processing & Studio WAV Engine (`engines.rendering.audio.audio_processor`)
Respects centralized FFmpeg configuration (`FFMPEG_PATH` / `get_ffmpeg_binary()`) without GPL hardcoding.
Supports WAV extraction, trimming, gain control, highpass noise reduction, normalization, and mixing.
"""

from __future__ import annotations

import os
import wave
from typing import Any, Dict, List, Optional

from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary, run_async_command


def probe_wav_metadata(wav_path: str) -> Dict[str, Any]:
    """Read RIFF/WAVE header properties using Python standard library `wave`."""
    if not os.path.isfile(wav_path):
        raise FileNotFoundError(f"WAV file not found: {wav_path}")
    with wave.open(wav_path, "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        duration = round(frames / float(rate), 3) if rate else 0.0
    return {
        "format": "wav",
        "channels": channels,
        "sample_rate": rate,
        "sample_width_bytes": sampwidth,
        "duration_seconds": duration,
        "file_size_bytes": os.path.getsize(wav_path),
    }


async def extract_audio_wav(
    input_path: str,
    output_wav_path: str,
    sample_rate: int = 44100,
    channels: int = 2,
) -> Dict[str, Any]:
    """Extract PCM 16-bit WAV audio stream from a media file using configured FFmpeg."""
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input media not found: {input_path}")
    os.makedirs(os.path.dirname(os.path.abspath(output_wav_path)), exist_ok=True)
    ffmpeg_bin = get_ffmpeg_binary()
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i", input_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", str(sample_rate),
        "-ac", str(channels),
        output_wav_path,
    ]
    await run_async_command(cmd, timeout_seconds=180.0)
    return probe_wav_metadata(output_wav_path)


async def process_audio_wav(
    input_path: str,
    output_wav_path: str,
    trim_start: float = 0.0,
    trim_end: Optional[float] = None,
    gain_db: float = 0.0,
    highpass_hz: int = 0,
    lowpass_hz: int = 0,
    eq_warmth_db: float = 0.0,
    eq_presence_db: float = 0.0,
    compress: bool = False,
    normalize: bool = False,
    fade_in_sec: float = 0.0,
    fade_out_sec: float = 0.0,
) -> Dict[str, Any]:
    """Apply trimming, gain adjustment, EQ shelving/peaking, dynamics, fades, and loudness normalization to WAV."""
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input audio not found: {input_path}")
    if trim_start < 0:
        raise ValueError("trim_start must be >= 0")
    if trim_end is not None and trim_end <= trim_start:
        raise ValueError("trim_end must be greater than trim_start")
    if not (-30.0 <= gain_db <= 24.0):
        raise ValueError("gain_db must be within [-30, 24]")
    if fade_in_sec < 0 or fade_out_sec < 0:
        raise ValueError("fade durations must be >= 0")

    os.makedirs(os.path.dirname(os.path.abspath(output_wav_path)), exist_ok=True)
    ffmpeg_bin = get_ffmpeg_binary()

    filters: List[str] = []
    if highpass_hz and highpass_hz > 0:
        filters.append(f"highpass=f={min(2000, max(20, int(highpass_hz)))}")
    if lowpass_hz and lowpass_hz > 0:
        filters.append(f"lowpass=f={min(20000, max(400, int(lowpass_hz)))}")
    if abs(eq_warmth_db) > 0.05:
        g_w = max(-12.0, min(12.0, float(eq_warmth_db)))
        filters.append(f"equalizer=f=180:width_type=q:w=1.0:g={g_w:.2f}")
    if abs(eq_presence_db) > 0.05:
        g_p = max(-12.0, min(12.0, float(eq_presence_db)))
        filters.append(f"equalizer=f=3200:width_type=q:w=1.2:g={g_p:.2f}")
    if compress:
        filters.append("acompressor=threshold=-18dB:ratio=3:attack=15:release=140:makeup=2")
    if abs(gain_db) > 0.05:
        filters.append(f"volume={gain_db:.2f}dB")
    if fade_in_sec > 0.01:
        filters.append(f"afade=t=in:st=0:d={fade_in_sec:.3f}")
    if fade_out_sec > 0.01:
        src_dur = None
        if input_path.lower().endswith(".wav"):
            src_dur = probe_wav_metadata(input_path).get("duration_seconds", 0.0)
        end_mark = trim_end if trim_end is not None else src_dur
        if end_mark and end_mark > trim_start + fade_out_sec:
            clip_dur = end_mark - trim_start
            st = max(0.0, clip_dur - fade_out_sec)
            filters.append(f"afade=t=out:st={st:.3f}:d={fade_out_sec:.3f}")
    if normalize:
        filters.append("loudnorm=I=-16:TP=-1.5:LRA=11")

    cmd: List[str] = [ffmpeg_bin, "-y"]
    if trim_start > 0:
        cmd.extend(["-ss", f"{trim_start:.3f}"])
    if trim_end is not None:
        cmd.extend(["-to", f"{trim_end:.3f}"])
    cmd.extend(["-i", input_path, "-vn"])
    if filters:
        cmd.extend(["-af", ",".join(filters)])
    cmd.extend(["-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", output_wav_path])

    await run_async_command(cmd, timeout_seconds=180.0)
    return probe_wav_metadata(output_wav_path)


def extract_wav_waveform_peaks(wav_path: str, bins: int = 120) -> Dict[str, Any]:
    """Extract normalized RMS/peak waveform bins [0..1] from a WAV file using NumPy + wave."""
    import numpy as np

    if not os.path.isfile(wav_path):
        raise FileNotFoundError(f"WAV file not found: {wav_path}")
    target_bins = max(8, min(512, int(bins)))

    with wave.open(wav_path, "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        rate = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)

    if nframes == 0 or not raw:
        return {
            "duration_seconds": 0.0,
            "sample_rate": rate,
            "channels": channels,
            "bins": target_bins,
            "peaks": [0.0] * target_bins,
            "rms": [0.0] * target_bins,
            "peak_dbfs": -96.0,
        }

    dtype_map = {1: np.int8, 2: np.int16, 4: np.int32}
    np_dtype = dtype_map.get(sampwidth)
    if np_dtype is None:
        raise ValueError(f"Unsupported WAV sample width: {sampwidth} bytes")

    arr = np.frombuffer(raw, dtype=np_dtype).astype(np.float32)
    scale = float(np.iinfo(np_dtype).max)
    arr = arr / max(1.0, scale)
    if channels > 1:
        usable = (len(arr) // channels) * channels
        arr = arr[:usable].reshape(-1, channels).mean(axis=1)

    max_abs = float(np.max(np.abs(arr))) if len(arr) else 0.0
    peak_dbfs = round(20.0 * float(np.log10(max(max_abs, 1e-5))), 2)

    chunks = np.array_split(arr, target_bins)
    peaks: List[float] = []
    rms_vals: List[float] = []
    for ch in chunks:
        if len(ch) == 0:
            peaks.append(0.0)
            rms_vals.append(0.0)
        else:
            peaks.append(round(float(np.max(np.abs(ch))), 4))
            rms_vals.append(round(float(np.sqrt(np.mean(ch * ch))), 4))

    return {
        "duration_seconds": round(nframes / float(rate), 3) if rate else 0.0,
        "sample_rate": rate,
        "channels": channels,
        "bins": target_bins,
        "peaks": peaks,
        "rms": rms_vals,
        "peak_dbfs": peak_dbfs,
    }


async def mix_audio_wav(
    primary_path: str,
    secondary_path: str,
    output_wav_path: str,
    primary_volume: float = 1.0,
    secondary_volume: float = 0.25,
) -> Dict[str, Any]:
    """Mix two audio sources cleanly into a single stereo WAV output."""
    if not os.path.isfile(primary_path):
        raise FileNotFoundError(f"Primary audio not found: {primary_path}")
    if not os.path.isfile(secondary_path):
        raise FileNotFoundError(f"Secondary audio not found: {secondary_path}")
    os.makedirs(os.path.dirname(os.path.abspath(output_wav_path)), exist_ok=True)

    ffmpeg_bin = get_ffmpeg_binary()
    p_vol = max(0.0, min(3.0, float(primary_volume)))
    s_vol = max(0.0, min(3.0, float(secondary_volume)))
    filter_complex = (
        f"[0:a]volume={p_vol:.2f}[a0];"
        f"[1:a]volume={s_vol:.2f}[a1];"
        f"[a0][a1]amix=inputs=2:duration=longest:dropout_transition=2[out]"
    )
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i", primary_path,
        "-i", secondary_path,
        "-filter_complex", filter_complex,
        "-map", "[out]",
        "-acodec", "pcm_s16le",
        "-ar", "44100",
        "-ac", "2",
        output_wav_path,
    ]
    await run_async_command(cmd, timeout_seconds=180.0)
    return probe_wav_metadata(output_wav_path)
