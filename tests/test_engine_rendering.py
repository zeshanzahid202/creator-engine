"""
UniEraX Creator Engine — Test Script for Video Rendering Engine
"""

import os
import sys
import uuid
import asyncio
import subprocess
import shutil

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from engines.rendering.probe.prober import probe_media_file
from engines.rendering.metadata.extractor import extract_metadata
from engines.rendering.thumbnails.generator import extract_thumbnail
from engines.rendering.transcoding.transcoder import generate_playback_proxy
from engines.rendering.trimming.trimmer import trim_video
from engines.rendering.reframing.converter import convert_aspect_ratio
from engines.rendering.exports.exporter import render_final_export

async def _run_rendering_engine():
    print("=== Testing UniEraX Rendering Engine with Synthetic Media ===")
    temp_root = os.getenv("STORAGE_TEMPORARY", "./storage/temporary")
    test_dir = os.path.join(temp_root, f"render_run_{uuid.uuid4().hex[:8]}")
    os.makedirs(test_dir, exist_ok=True)
    test_video = os.path.join(test_dir, "synthetic_test.mp4")

    # 1. Generate 3-second synthetic video with audio via ffmpeg
    ffmpeg = shutil.which("ffmpeg")
    cmd = [
        ffmpeg, "-y",
        "-f", "lavfi", "-i", "testsrc=duration=3:size=1280x720:rate=30",
        "-f", "lavfi", "-i", "sine=frequency=1000:duration=3",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        test_video
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert res.returncode == 0, f"Synthetic video generation failed: {res.stderr.decode()}"
    print(f"[PASS] 1. Created test video: {test_video} ({os.path.getsize(test_video)} bytes)")

    # 2. Probe & Extract Metadata
    probe_data = await probe_media_file(test_video)
    meta = extract_metadata(probe_data)
    assert meta["width"] == 1280
    assert meta["height"] == 720
    assert meta["duration_seconds"] >= 2.9
    assert meta["aspect_ratio"] == "16:9"
    assert meta["has_audio"] is True
    print(f"[PASS] 2. Probed metadata: {meta['width']}x{meta['height']}, {meta['fps']}fps, duration={meta['duration_seconds']}s, codec={meta['video_codec']}")

    # 3. Extract Thumbnail
    thumb_path = os.path.join(test_dir, "thumb.jpg")
    await extract_thumbnail(test_video, thumb_path, timestamp_seconds=1.0)
    assert os.path.isfile(thumb_path) and os.path.getsize(thumb_path) > 0
    print(f"[PASS] 3. Extracted thumbnail: {thumb_path} ({os.path.getsize(thumb_path)} bytes)")

    # 4. Generate Playback Proxy
    proxy_path = os.path.join(test_dir, "proxy.mp4")
    await generate_playback_proxy(test_video, proxy_path, max_height=480)
    assert os.path.isfile(proxy_path) and os.path.getsize(proxy_path) > 0
    print(f"[PASS] 4. Generated playback proxy: {proxy_path} ({os.path.getsize(proxy_path)} bytes)")

    # 5. Trim Video (1.0s to 2.5s)
    trim_path = os.path.join(test_dir, "trimmed.mp4")
    await trim_video(test_video, trim_path, start_seconds=1.0, end_seconds=2.5, accurate=True)
    assert os.path.isfile(trim_path) and os.path.getsize(trim_path) > 0
    trimmed_probe = await probe_media_file(trim_path)
    trimmed_meta = extract_metadata(trimmed_probe)
    assert 1.4 <= trimmed_meta["duration_seconds"] <= 1.6
    print(f"[PASS] 5. Trimmed video: {trim_path} (duration: {trimmed_meta['duration_seconds']}s)")

    # 6. Aspect Ratio Conversion (16:9 -> 9:16 vertical TikTok/Reels)
    reframe_path = os.path.join(test_dir, "reframe_9x16.mp4")
    await convert_aspect_ratio(test_video, reframe_path, target_aspect="9:16", mode="fit")
    assert os.path.isfile(reframe_path) and os.path.getsize(reframe_path) > 0
    reframe_probe = await probe_media_file(reframe_path)
    reframe_meta = extract_metadata(reframe_probe)
    assert reframe_meta["width"] == 1080 and reframe_meta["height"] == 1920
    assert reframe_meta["aspect_ratio"] == "9:16"
    print(f"[PASS] 6. Converted aspect ratio: {reframe_path} ({reframe_meta['width']}x{reframe_meta['height']} - {reframe_meta['aspect_ratio']})")

    # 7. Final Export
    export_path = os.path.join(test_dir, "final_export.mp4")
    exp_res = await render_final_export(test_video, export_path, resolution="720p", quality="standard")
    assert os.path.isfile(export_path) and os.path.getsize(export_path) > 0
    print(f"[PASS] 7. Rendered final export: {export_path} ({exp_res['file_size_bytes']} bytes)")

    # Cleanup test files
    shutil.rmtree(test_dir, ignore_errors=True)
    print("=== All 7 Engine Capabilities Verified Successfully ===")

def test_rendering_engine():
    asyncio.run(_run_rendering_engine())


if __name__ == "__main__":
    test_rendering_engine()
