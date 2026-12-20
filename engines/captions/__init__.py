"""Brand-aware SRT / ASS kinetic caption generation & FFmpeg burn-in engine."""

from engines.captions.ass_generator import (
    CAPTION_PRESETS,
    burn_captions_video,
    escape_ffmpeg_filter_path,
    parse_srt_to_segments,
    segments_to_ass,
    segments_to_srt,
    slice_segments_window,
    write_caption_files,
)

__all__ = [
    "CAPTION_PRESETS",
    "burn_captions_video",
    "escape_ffmpeg_filter_path",
    "parse_srt_to_segments",
    "segments_to_ass",
    "segments_to_srt",
    "slice_segments_window",
    "write_caption_files",
]
