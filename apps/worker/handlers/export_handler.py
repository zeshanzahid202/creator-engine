"""
UniEraX Creator Engine — Final MP4 Export Job Handler
"""

import os
import uuid
from typing import Dict, Any, Callable, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config.settings import settings
from app.core.storage_security import resolve_safe_storage_path
from app.models.ai import ProcessingJob
from app.models.projects import MediaAsset
from app.models.editing import Export
from apps.worker.handlers.base_handler import BaseJobHandler
from engines.rendering.exports.exporter import render_final_export
from engines.rendering.progress.parser import ProgressTracker

class ExportHandler(BaseJobHandler):
    async def execute(
        self,
        job: ProcessingJob,
        payload: Dict[str, Any],
        db: AsyncSession,
        progress_callback: Optional[Callable[[int, str], None]] = None
    ) -> Dict[str, Any]:
        asset_id = payload.get("media_asset_id") or job.media_asset_id
        resolution = payload.get("resolution", "1080p")
        quality = payload.get("quality", "standard")
        target_platform = payload.get("target_platform", "tiktok")

        stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
        asset = (await db.execute(stmt)).scalars().first()
        if not asset:
            raise ValueError(f"MediaAsset {asset_id} not found")
        if asset.workspace_id != job.workspace_id:
            raise PermissionError("Cross-tenant media access rejected for export job.")

        input_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)

        exports_dir = resolve_safe_storage_path(
            settings.STORAGE_EXPORTS,
            os.path.join(asset.workspace_id, asset.id),
        )
        os.makedirs(exports_dir, exist_ok=True)
        out_filename = f"export_{resolution}_{quality}_{uuid.uuid4().hex[:6]}.mp4"
        out_path = resolve_safe_storage_path(exports_dir, out_filename)

        tracker = ProgressTracker(total_duration_seconds=asset.duration_seconds or 10.0)

        def on_ffmpeg_progress(chunk: Dict[str, str]):
            summary = tracker.update_from_chunk(chunk)
            if summary and progress_callback:
                progress_callback(
                    summary["progress_percentage"],
                    f"Rendering {resolution} ({summary['progress_percentage']}% at {summary.get('speed', '1x')})"
                )

        if progress_callback:
            progress_callback(5, f"Starting {resolution} MP4 render (preset: {quality})")

        exp_res = await render_final_export(
            input_path=input_path,
            output_path=out_path,
            resolution=resolution,
            quality=quality,
            progress_callback=on_ffmpeg_progress
        )

        export_record = Export(
            id=str(uuid.uuid4()),
            workspace_id=asset.workspace_id,
            project_id=job.project_id or asset.project_id,
            file_name=out_filename,
            file_path=out_path.replace("\\", "/"),
            file_size_bytes=exp_res["file_size_bytes"],
            target_platform=target_platform,
            download_url=f"/api/v1/exports/{out_filename}/download"
        )
        db.add(export_record)
        await db.commit()

        if progress_callback:
            progress_callback(100, "Render completed successfully")

        return {
            "export_id": export_record.id,
            "output_path": export_record.file_path,
            "file_size_bytes": exp_res["file_size_bytes"],
            "resolution": resolution,
            "quality": quality,
            "duration_seconds": exp_res["duration_seconds"]
        }
