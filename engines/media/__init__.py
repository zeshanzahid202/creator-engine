"""
Creator Engine — Unified Media Engine Facade (`engines.media`)
Clean architectural entrypoint over `engines.rendering` without altering legacy imports.
"""

from engines.rendering import (
    CodecProfile,
    CodecUnavailableError,
    MediaLicensePolicyError,
    MediaRuntimeCapabilities,
    MediaRuntimeConfig,
    MediaRuntimeError,
    convert_aspect_ratio,
    detect_media_runtime_capabilities,
    extract_metadata,
    extract_thumbnail,
    generate_playback_proxy,
    probe_media_file,
    render_final_export,
    resolve_codec_profile,
    trim_video,
)

__all__ = [
    "CodecProfile",
    "CodecUnavailableError",
    "MediaLicensePolicyError",
    "MediaRuntimeCapabilities",
    "MediaRuntimeConfig",
    "MediaRuntimeError",
    "convert_aspect_ratio",
    "detect_media_runtime_capabilities",
    "extract_metadata",
    "extract_thumbnail",
    "generate_playback_proxy",
    "probe_media_file",
    "render_final_export",
    "resolve_codec_profile",
    "trim_video",
]
