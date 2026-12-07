"""
UniEraX Creator Engine — Video Metadata Extractor
Normalizes raw ffprobe JSON into strongly-typed, consistent metadata dictionary.
"""

from typing import Dict, Any, Optional
import math

BROWSER_NATIVE_VIDEO_CODECS = {"h264", "vp8", "vp9", "av1"}
BROWSER_NATIVE_AUDIO_CODECS = {"aac", "mp3", "opus", "vorbis"}

def parse_fraction(val: Optional[str]) -> Optional[float]:
    """Parse rational numbers like '30000/1001' or '24/1' into float."""
    if not val or val == "0/0":
        return None
    if "/" in val:
        num, den = val.split("/", 1)
        try:
            d = float(den)
            return float(num) / d if d != 0 else None
        except ValueError:
            return None
    try:
        return float(val)
    except ValueError:
        return None

def compute_aspect_ratio_label(width: int, height: int) -> str:
    """Determine common aspect ratio label (16:9, 9:16, 1:1, 4:5, 21:9) or ratio."""
    if not width or not height or height <= 0:
        return "unknown"

    ratio = width / height
    tolerance = 0.05

    if math.isclose(ratio, 16 / 9, rel_tol=tolerance):
        return "16:9"
    elif math.isclose(ratio, 9 / 16, rel_tol=tolerance):
        return "9:16"
    elif math.isclose(ratio, 1.0, rel_tol=tolerance):
        return "1:1"
    elif math.isclose(ratio, 4 / 5, rel_tol=tolerance):
        return "4:5"
    elif math.isclose(ratio, 21 / 9, rel_tol=tolerance):
        return "21:9"
    elif math.isclose(ratio, 4 / 3, rel_tol=tolerance):
        return "4:3"

    # Fallback to GCD reduction
    gcd = math.gcd(width, height)
    if gcd > 1:
        return f"{width // gcd}:{height // gcd}"
    return f"{round(ratio, 2)}:1"

def extract_metadata(probe_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract structured metadata from ffprobe output.
    Returns normalized dictionary with resolution, codecs, fps, and browser compatibility.
    """
    format_info = probe_data.get("format", {})
    streams = probe_data.get("streams", [])

    video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if not video_stream:
        raise ValueError("Media file does not contain a valid video stream")

    width = int(video_stream.get("width") or 0)
    height = int(video_stream.get("height") or 0)

    # Duration: format duration or stream duration
    duration_str = format_info.get("duration") or video_stream.get("duration") or "0"
    try:
        duration_seconds = round(float(duration_str), 3)
    except ValueError:
        duration_seconds = 0.0

    # FPS calculation
    fps = parse_fraction(video_stream.get("r_frame_rate")) or parse_fraction(video_stream.get("avg_frame_rate")) or 30.0
    fps = round(fps, 2)

    video_codec = (video_stream.get("codec_name") or "unknown").lower()
    audio_codec = (audio_stream.get("codec_name") or "none").lower() if audio_stream else "none"

    audio_channels = int(audio_stream.get("channels") or 0) if audio_stream else 0
    sample_rate = int(audio_stream.get("sample_rate") or 0) if audio_stream else 0

    file_size_bytes = int(format_info.get("size") or 0)
    bit_rate = int(format_info.get("bit_rate") or 0)

    aspect_ratio = compute_aspect_ratio_label(width, height)

    # Creation time from metadata tags
    tags = format_info.get("tags", {})
    creation_time = tags.get("creation_time") or tags.get("date")

    # Browser compatibility evaluation
    is_video_native = video_codec in BROWSER_NATIVE_VIDEO_CODECS
    is_audio_native = audio_codec in BROWSER_NATIVE_AUDIO_CODECS or audio_codec == "none"
    format_name = format_info.get("format_name", "").lower()
    is_container_native = "mp4" in format_name or "webm" in format_name

    if is_video_native and is_audio_native and is_container_native:
        compatibility_status = "native_browser"
    else:
        compatibility_status = "needs_transcode"

    return {
        "width": width,
        "height": height,
        "duration_seconds": duration_seconds,
        "fps": fps,
        "aspect_ratio": aspect_ratio,
        "video_codec": video_codec,
        "audio_codec": audio_codec,
        "audio_channels": audio_channels,
        "sample_rate": sample_rate,
        "file_size_bytes": file_size_bytes,
        "bit_rate": bit_rate,
        "format_name": format_name,
        "creation_time": creation_time,
        "compatibility_status": compatibility_status,
        "has_audio": audio_stream is not None,
        "is_browser_playable": compatibility_status == "native_browser"
    }
