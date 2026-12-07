"""
UniEraX Creator Engine — Configurable Media Runtime & Codec Policy Tests (Week 1 Day 4)
"""

import asyncio
import inspect
import os
import shutil
import subprocess
import uuid

import pytest

from engines.rendering.exports.exporter import render_final_export
from engines.rendering.probe.prober import probe_media_file
from engines.rendering.utils import ffmpeg_base
from engines.rendering.utils.ffmpeg_base import (
    CodecUnavailableError,
    MediaLicensePolicyError,
    MediaRuntimeConfig,
    MediaRuntimeError,
    detect_media_runtime_capabilities,
    get_ffmpeg_binary,
    get_ffprobe_binary,
    resolve_codec_profile,
)


def test_no_hardcoded_btbn_gpl_binary_lookup():
    source = inspect.getsource(ffmpeg_base)
    assert "BtbN.FFmpeg.GPL" not in source
    assert "WinGet" not in source


def test_explicit_missing_binary_paths_fail_closed(monkeypatch):
    monkeypatch.setenv("FFMPEG_PATH", os.path.join(os.getcwd(), "nonexistent_ffmpeg_bin_12345.exe"))
    with pytest.raises(MediaRuntimeError):
        get_ffmpeg_binary()

    monkeypatch.delenv("FFMPEG_PATH", raising=False)
    monkeypatch.setenv("FFPROBE_PATH", os.path.join(os.getcwd(), "nonexistent_ffprobe_bin_12345.exe"))
    with pytest.raises(MediaRuntimeError):
        get_ffprobe_binary()


def test_detect_runtime_capabilities_and_lgpl_policy():
    caps = detect_media_runtime_capabilities(MediaRuntimeConfig())
    assert caps.ffmpeg_version
    assert os.path.isfile(caps.ffmpeg_path)
    assert "libopenh264" in caps.video_encoders or "libvpx-vp9" in caps.video_encoders
    summary = caps.to_summary()
    assert summary["available"] is True
    assert "gpl_enabled" in summary

    if not caps.lgpl_compatible:
        with pytest.raises(MediaLicensePolicyError):
            detect_media_runtime_capabilities(MediaRuntimeConfig(require_lgpl=True))


def test_codec_profile_policy_and_unavailable_codec_errors():
    caps = detect_media_runtime_capabilities(MediaRuntimeConfig())

    with pytest.raises(CodecUnavailableError):
        resolve_codec_profile(
            "out.mp4",
            video_codec="nonexistent_video_codec_xyz",
            capabilities=caps,
        )

    with pytest.raises(CodecUnavailableError):
        resolve_codec_profile(
            "out.mp4",
            audio_codec="nonexistent_audio_codec_xyz",
            capabilities=caps,
        )

    if "libx264" in caps.video_encoders:
        with pytest.raises(MediaLicensePolicyError):
            resolve_codec_profile(
                "out.mp4",
                video_codec="libx264",
                config=MediaRuntimeConfig(allow_gpl_codecs=False),
                capabilities=caps,
            )

        gpl_profile = resolve_codec_profile(
            "out.mp4",
            video_codec="libx264",
            config=MediaRuntimeConfig(allow_gpl_codecs=True),
            capabilities=caps,
        )
        assert gpl_profile.video_codec == "libx264"

    webm_profile = resolve_codec_profile(
        "clip.webm",
        config=MediaRuntimeConfig(allow_gpl_codecs=False),
        capabilities=caps,
    )
    assert webm_profile.container == "webm"
    assert webm_profile.video_codec in ("libvpx-vp9", "libvpx", "libsvtav1", "libaom-av1")
    assert webm_profile.audio_codec in ("libopus", "libvorbis", "opus", "vorbis")
    assert "+faststart" not in webm_profile.output_args


def test_royalty_free_webm_export_execution(tmp_path):
    ffmpeg = get_ffmpeg_binary()
    src_video = str(tmp_path / f"src_{uuid.uuid4().hex[:6]}.mp4")
    out_webm = str(tmp_path / "export_royalty_free.webm")

    gen_cmd = [
        ffmpeg,
        "-y",
        "-f",
        "lavfi",
        "-i",
        "testsrc=duration=1.5:size=640x360:rate=24",
        "-f",
        "lavfi",
        "-i",
        "sine=frequency=440:duration=1.5",
        "-c:v",
        "libopenh264",
        "-b:v",
        "800k",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        src_video,
    ]
    res = subprocess.run(gen_cmd, capture_output=True, text=True)
    assert res.returncode == 0, res.stderr

    result = asyncio.run(
        render_final_export(
            input_path=src_video,
            output_path=out_webm,
            resolution="720p",
            quality="draft",
            video_codec="libvpx-vp9",
            audio_codec="libopus",
        )
    )
    assert result["container"] == "webm"
    assert result["video_codec"] == "libvpx-vp9"
    assert result["audio_codec"] == "libopus"
    assert os.path.isfile(out_webm) and os.path.getsize(out_webm) > 0

    probed = asyncio.run(probe_media_file(out_webm))
    codecs = {s.get("codec_name") for s in probed.get("streams", [])}
    assert "vp9" in codecs
    assert "opus" in codecs
