"""
UniEraX Creator Engine — Thumbnail Handler
"""

import os
from typing import Dict, Any, Callable, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.ai import ProcessingJob
from app.models.projects import MediaAsset
from apps.worker.handlers.base_handler import BaseJobHandler
from engines.rendering.thumbnails.generator import extract_thumbnail, generate_preview_sprites

class ThumbnailHandler(BaseJobHandler):
    async def execute(
        self,
        job: ProcessingJob,
        payload: Dict[str, Any],
        db: AsyncSession,
        progress_callback: Optional[Callable[[int, str], None]] = None
    ) -> Dict[str, Any]:
        if progress_callback:
            progress_callback(10, "Initializing thumbnail extraction")

        asset_id = payload.get("media_asset_id") or job.media_asset_id
        timestamp = float(payload.get("timestamp_seconds", 1.0))
        width = int(payload.get("width", 640))

        stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
        asset = (await db.execute(stmt)).scalars().first()
        if not asset:
            raise ValueError(f"MediaAsset {asset_id} not found")

        previews_dir = os.path.join("storage", "previews", asset.workspace_id, asset.id)
        os.makedirs(previews_dir, exist_ok=True)
        thumb_name = f"thumb_{int(timestamp * 1000)}ms.jpg"
        out_path = os.path.join(previews_dir, thumb_name)

        if progress_callback:
            progress_callback(50, f"Extracting frame at {timestamp}s")

        await extract_thumbnail(
            input_path=asset.file_path,
            output_path=out_path,
            timestamp_seconds=timestamp,
            width=width
        )

        # If requested as primary thumbnail, update asset
        if payload.get("set_primary", True):
            asset.thumbnail_path = out_path.replace("\\", "/")
            await db.commit()

        if progress_callback:
            progress_callback(100, "Thumbnail extracted successfully")

        return {
            "media_asset_id": asset.id,
            "timestamp_seconds": timestamp,
            "thumbnail_path": out_path.replace("\\", "/")
        }
