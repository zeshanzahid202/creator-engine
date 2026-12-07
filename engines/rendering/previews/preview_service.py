"""
UniEraX Creator Engine — Previews Pipeline Facade
Coordinates thumbnail extraction, scrub preview sprites, and faststart proxies.
"""

import os
from typing import Dict, Any, Optional, Callable
from engines.rendering.thumbnails.generator import extract_thumbnail, generate_preview_sprites
from engines.rendering.transcoding.transcoder import generate_playback_proxy

async def process_media_previews(
    source_path: str,
    asset_id: str,
    workspace_id: str,
    duration_seconds: float,
    storage_root: str = "./storage",
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None
) -> Dict[str, Any]:
    """
    Generate primary thumbnail, scrub sprites, and playback proxy for an ingested media asset.
    Stores files in organized workspace paths.
    """
    previews_dir = os.path.join(storage_root, "previews", workspace_id, asset_id)
    os.makedirs(previews_dir, exist_ok=True)

    thumb_path = os.path.join(previews_dir, "thumb_default.jpg")
    proxy_path = os.path.join(previews_dir, "proxy_720p.mp4")

    # 1. Primary poster thumbnail (1.0s or 10% of duration)
    thumb_time = min(1.0, duration_seconds * 0.1) if duration_seconds > 0 else 0.5
    await extract_thumbnail(
        input_path=source_path,
        output_path=thumb_path,
        timestamp_seconds=thumb_time,
        width=640
    )

    # 2. Scrub sprites (3 preview frames for hover previews)
    sprites = await generate_preview_sprites(
        input_path=source_path,
        output_dir=os.path.join(previews_dir, "sprites"),
        duration_seconds=duration_seconds,
        num_frames=3,
        width=320
    )

    # 3. Playback proxy
    await generate_playback_proxy(
        input_path=source_path,
        output_path=proxy_path,
        max_height=720,
        progress_callback=progress_callback
    )

    return {
        "thumbnail_path": thumb_path,
        "proxy_path": proxy_path,
        "sprites": sprites
    }
