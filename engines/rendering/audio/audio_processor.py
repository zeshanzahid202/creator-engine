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
    normalize: bool = False,
) -> Dict[str, Any]:
    """Apply trimming, gain adjustment, high-pass noise filter, and optional loudness normalization to WAV."""
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input audio not found: {input_path}")
    if trim_start < 0:
        raise ValueError("trim_start must be >= 0")
    if trim_end is not None and trim_end <= trim_start:
        raise ValueError("trim_end must be greater than trim_start")
    if not (-30.0 <= gain_db <= 24.0):
        raise ValueError("gain_db must be within [-30, 24]")

    os.makedirs(os.path.dirname(os.path.abspath(output_wav_path)), exist_ok=True)
    ffmpeg_bin = get_ffmpeg_binary()

    filters: List[str] = []
    if highpass_hz and highpass_hz > 0:
        filters.append(f"highpass=f={min(1000, max(20, int(highpass_hz)))}")
    if abs(gain_db) > 0.05:
        filters.append(f"volume={gain_db:.2f}dB")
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
