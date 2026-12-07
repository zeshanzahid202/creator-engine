"""
UniEraX Creator Engine — Video Trimming Job Handler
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
from engines.rendering.trimming.trimmer import trim_video
from engines.rendering.progress.parser import ProgressTracker
from engines.rendering.probe.prober import probe_media_file

class TrimHandler(BaseJobHandler):
    async def execute(
        self,
        job: ProcessingJob,
        payload: Dict[str, Any],
        db: AsyncSession,
        progress_callback: Optional[Callable[[int, str], None]] = None
    ) -> Dict[str, Any]:
        asset_id = payload.get("media_asset_id") or job.media_asset_id
        start_seconds = float(payload.get("start_seconds", 0.0))
        end_seconds = float(payload.get("end_seconds", 0.0))
        accurate = bool(payload.get("accurate", True))

        stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
        asset = (await db.execute(stmt)).scalars().first()
        if not asset:
            raise ValueError(f"MediaAsset {asset_id} not found")
        if asset.workspace_id != job.workspace_id:
            raise PermissionError("Cross-tenant media access rejected for trim job.")

        input_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)

        if end_seconds <= 0 or end_seconds > (asset.duration_seconds or 99999):
            end_seconds = asset.duration_seconds

        duration = end_seconds - start_seconds
        if duration <= 0:
            raise ValueError(f"Invalid trim range: {start_seconds}s to {end_seconds}s")

        exports_dir = resolve_safe_storage_path(
            settings.STORAGE_EXPORTS,
            os.path.join(asset.workspace_id, asset.id),
        )
        os.makedirs(exports_dir, exist_ok=True)
        out_filename = f"trim_{int(start_seconds)}s_{int(end_seconds)}s_{uuid.uuid4().hex[:6]}.mp4"
        out_path = resolve_safe_storage_path(exports_dir, out_filename)

        tracker = ProgressTracker(total_duration_seconds=duration)

        def on_ffmpeg_progress(chunk: Dict[str, str]):
            summary = tracker.update_from_chunk(chunk)
            if summary and progress_callback:
                progress_callback(
                    summary["progress_percentage"],
                    f"Trimming ({summary['progress_percentage']}% at {summary.get('speed', '1x')})"
                )

        if progress_callback:
            progress_callback(5, f"Beginning trim: {start_seconds}s - {end_seconds}s")

        await trim_video(
            input_path=input_path,
            output_path=out_path,
            start_seconds=start_seconds,
            end_seconds=end_seconds,
            accurate=accurate,
            progress_callback=on_ffmpeg_progress
        )

        file_size = os.path.getsize(out_path)

        # Register in exports table
        export_record = Export(
            id=str(uuid.uuid4()),
            workspace_id=asset.workspace_id,
            project_id=job.project_id or asset.project_id,
            file_name=out_filename,
            file_path=out_path.replace("\\", "/"),
            file_size_bytes=file_size,
            target_platform="custom_trim",
            download_url=f"/api/v1/exports/{out_filename}/download"
        )
        db.add(export_record)
        await db.commit()

        if progress_callback:
            progress_callback(100, "Trimming completed successfully")

        return {
            "export_id": export_record.id,
            "output_path": export_record.file_path,
            "file_size_bytes": file_size,
            "duration_seconds": duration,
            "start_seconds": start_seconds,
            "end_seconds": end_seconds
        }
