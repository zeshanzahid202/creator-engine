"""
UniEraX Creator Engine — Media Probe & Preview Generation Handler
Probes uploaded media, extracts metadata, validates container, and generates initial previews.
"""

import os
import json
import logging
from typing import Dict, Any, Callable, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config.settings import settings
from app.core.storage_security import resolve_safe_storage_path
from app.models.ai import ProcessingJob
from app.models.projects import MediaAsset
from apps.worker.handlers.base_handler import BaseJobHandler
from engines.rendering.probe.prober import probe_media_file
from engines.rendering.metadata.extractor import extract_metadata
from engines.rendering.validation.validator import validate_media_parameters
from engines.rendering.thumbnails.generator import extract_thumbnail
from engines.rendering.transcoding.transcoder import generate_playback_proxy

logger = logging.getLogger("unierax.worker.probe")

class MediaProbeHandler(BaseJobHandler):
    async def execute(
        self,
        job: ProcessingJob,
        payload: Dict[str, Any],
        db: AsyncSession,
        progress_callback: Optional[Callable[[int, str], None]] = None
    ) -> Dict[str, Any]:
        if progress_callback:
            progress_callback(10, "Probing container and streams")

        asset_id = payload.get("media_asset_id") or job.media_asset_id
        if not asset_id:
            raise ValueError("media_asset_id is required for MEDIA_PROBE")

        stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
        asset = (await db.execute(stmt)).scalars().first()
        if not asset:
            raise ValueError(f"MediaAsset {asset_id} not found in database")
        if asset.workspace_id != job.workspace_id:
            raise PermissionError("Cross-tenant media access rejected for worker job.")

        file_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
        if not os.path.isfile(file_path):
            raise FileNotFoundError("Source media file is unavailable.")

        # 1. Probe & Extract Metadata
        probe_data = await probe_media_file(file_path)
        meta = extract_metadata(probe_data)

        # 2. Validate bounds
        errors = validate_media_parameters(file_path, meta)
        if errors:
            raise ValueError(f"Media validation failed: {'; '.join(errors)}")

        if progress_callback:
            progress_callback(40, "Metadata validated. Extracting poster thumbnail...")

        # 3. Generate Primary Poster Thumbnail
        previews_dir = resolve_safe_storage_path(
            settings.STORAGE_PREVIEWS,
            os.path.join(asset.workspace_id, asset.id),
        )
        os.makedirs(previews_dir, exist_ok=True)
        thumb_path = resolve_safe_storage_path(previews_dir, "thumb_default.jpg")

        thumb_time = min(1.0, meta["duration_seconds"] * 0.1) if meta["duration_seconds"] > 0 else 0.5
        try:
            await extract_thumbnail(
                input_path=file_path,
                output_path=thumb_path,
                timestamp_seconds=thumb_time,
                width=640
            )
        except Exception as e:
            logger.warning("Failed to extract default thumbnail: %s", e)
            thumb_path = None

        if progress_callback:
            progress_callback(70, "Thumbnail extracted. Generating playback proxy...")

        # 4. Generate Playback Proxy if needed or for smooth seeking
        proxy_path = os.path.join(previews_dir, "proxy_720p.mp4")
        try:
            await generate_playback_proxy(
                input_path=file_path,
                output_path=proxy_path,
                max_height=720
            )
        except Exception as e:
            logger.warning("Failed to generate proxy: %s", e)
            proxy_path = None

        if progress_callback:
            progress_callback(95, "Updating asset catalog...")

        # 5. Update Database Record
        asset.width = meta["width"]
        asset.height = meta["height"]
        asset.duration_seconds = meta["duration_seconds"]
        asset.fps = meta["fps"]
        asset.aspect_ratio = meta["aspect_ratio"]
        asset.codec = meta["video_codec"]
        asset.file_size_bytes = meta["file_size_bytes"] or os.path.getsize(file_path)
        asset.status = "ready"
        if thumb_path:
            asset.thumbnail_path = thumb_path.replace("\\", "/")
        if proxy_path:
            asset.proxy_path = proxy_path.replace("\\", "/")

        await db.commit()

        if progress_callback:
            progress_callback(100, "Media ingestion and probe completed")

        return {
            "media_asset_id": asset.id,
            "metadata": meta,
            "thumbnail_path": asset.thumbnail_path,
            "proxy_path": asset.proxy_path
        }
