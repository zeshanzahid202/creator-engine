import os
import uuid
import asyncio
from typing import Optional
from engines.rendering.utils.ffmpeg_base import run_ffmpeg

async def extract_audio_for_transcription(
    video_path: str,
    output_wav_path: Optional[str] = None,
    timeout: int = 180
) -> str:
    """
    Extracts a 16kHz mono PCM WAV file from the video container.
    16kHz mono is the standard input format for Faster-Whisper and VAD engines.
    """
    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Source video not found: {video_path}")

    if not output_wav_path:
        temp_root = os.getenv("STORAGE_TEMPORARY", "./storage/temporary")
        os.makedirs(temp_root, exist_ok=True)
        output_wav_path = os.path.join(temp_root, f"audio_{uuid.uuid4().hex}.wav")

    os.makedirs(os.path.dirname(os.path.abspath(output_wav_path)), exist_ok=True)

    # Fast audio extraction: 16000 Hz, 1 channel (mono), pcm_s16le
    args = [
        "-y",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        output_wav_path
    ]

    result = await run_ffmpeg(args, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg audio extraction failed (code {result.returncode}): {result.stderr[-300:]}")

    if not os.path.isfile(output_wav_path) or os.path.getsize(output_wav_path) == 0:
        raise RuntimeError("Audio extraction produced an empty or missing WAV file.")

    return output_wav_path
