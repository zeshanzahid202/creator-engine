import os
import json
import uuid
from typing import Dict, Any, Callable, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.config.settings import settings
from app.core.storage_security import resolve_safe_storage_path
from app.models.ai import ProcessingJob, Transcript, TranscriptSegment, DetectedScene, ClipCandidate
from app.models.projects import MediaAsset
from apps.worker.handlers.base_handler import BaseJobHandler
from engines.orchestration.ai_pipeline import AIPipelineOrchestrator

class AIClippingHandler(BaseJobHandler):
    """
    Worker handler for end-to-end AI Clipping Pipeline.
    Orchestrates transcription, scenes, silence, highlight scoring, and preview rendering.
    Persists all intermediate and final records into the database.
    """
    async def execute(
        self,
        job: ProcessingJob,
        payload: Dict[str, Any],
        db: AsyncSession,
        progress_callback: Optional[Callable[[int, str], None]] = None
    ) -> Dict[str, Any]:
        asset_id = payload.get("media_asset_id") or job.media_asset_id
        workspace_id = payload.get("workspace_id") or job.workspace_id
        project_id = payload.get("project_id") or job.project_id
        language = payload.get("language")
        max_clips = int(payload.get("max_clips", 5))
        target_platform = payload.get("target_platform", "tiktok")

        stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
        asset = (await db.execute(stmt)).scalars().first()
        if not asset:
            raise ValueError(f"MediaAsset {asset_id} not found")
        if asset.workspace_id != job.workspace_id:
            raise PermissionError("Cross-tenant media access rejected for AI clipping job.")

        workspace_id = asset.workspace_id
        project_id = asset.project_id
        input_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)

        orchestrator = AIPipelineOrchestrator(whisper_model="base")

        async def on_pipeline_progress(stage: str, pct: int, msg: str):
            if progress_callback:
                progress_callback(pct, f"{stage}: {msg}")

        pipeline_result = await orchestrator.run(
            video_path=input_path,
            media_duration=asset.duration_seconds or 60.0,
            workspace_id=workspace_id,
            media_asset_id=asset.id,
            project_id=project_id,
            language=language,
            max_clips=max_clips,
            target_platform=target_platform,
            render_previews=True,
            on_progress=on_pipeline_progress
        )

        transcript_data = pipeline_result["transcript"]
        scenes_data = pipeline_result["scenes"]
        candidates_data = pipeline_result["candidates"]

        # 1. Clean existing records for this media asset to prevent duplicate runs
        await db.execute(delete(Transcript).where(Transcript.media_asset_id == asset.id))
        await db.execute(delete(DetectedScene).where(DetectedScene.media_asset_id == asset.id))
        await db.execute(delete(ClipCandidate).where(ClipCandidate.media_asset_id == asset.id))

        # 2. Persist Transcript
        transcript_record = Transcript(
            id=str(uuid.uuid4()),
            project_id=project_id,
            media_asset_id=asset.id,
            workspace_id=workspace_id,
            language=transcript_data.get("language", "en"),
            model_size=transcript_data.get("model_size", "base"),
            word_count=transcript_data.get("word_count", 0),
            full_text=transcript_data.get("full_text", ""),
            status="completed",
            processing_time_seconds=1.5
        )
        db.add(transcript_record)
        await db.flush()

        # 3. Persist Transcript Segments
        for seg in transcript_data.get("segments", []):
            db.add(TranscriptSegment(
                id=str(uuid.uuid4()),
                transcript_id=transcript_record.id,
                start_time=seg["start"],
                end_time=seg["end"],
                text=seg["text"],
                confidence=seg.get("confidence", 0.95),
                words_json=json.dumps(seg.get("words", [])),
                is_user_edited=False
            ))

        # 4. Persist Detected Scenes
        for scn in scenes_data:
            db.add(DetectedScene(
                id=str(uuid.uuid4()),
                project_id=project_id,
                media_asset_id=asset.id,
                scene_index=scn.get("scene_index", 0),
                start_frame=scn.get("start_frame", 0),
                end_frame=scn.get("end_frame", 0),
                start_time=scn.get("start_time", 0.0),
                end_time=scn.get("end_time", 0.0),
                cut_type=scn.get("cut_type", "cut")
            ))

        # 5. Persist Clip Candidates
        created_candidate_records = []
        for cand in candidates_data:
            candidate_rec = ClipCandidate(
                id=str(uuid.uuid4()),
                project_id=project_id,
                media_asset_id=asset.id,
                workspace_id=workspace_id,
                title=cand.get("title", "Highlight Clip"),
                viral_score=cand.get("viral_score", 85),
                start_time=cand["start_time"],
                end_time=cand["end_time"],
                hook_text=cand.get("hook_text", ""),
                topic_summary=cand.get("topic_summary", ""),
                reasoning=cand.get("reasoning", ""),
                suggested_hashtags=json.dumps(cand.get("suggested_hashtags", [])),
                status="pending_review",
                preview_path=cand.get("preview_path"),
                preview_job_id=job.id
            )
            db.add(candidate_rec)
            created_candidate_records.append({
                "id": candidate_rec.id,
                "title": candidate_rec.title,
                "start_time": candidate_rec.start_time,
                "end_time": candidate_rec.end_time,
                "viral_score": candidate_rec.viral_score,
                "hook_text": candidate_rec.hook_text,
                "reasoning": candidate_rec.reasoning,
                "preview_path": candidate_rec.preview_path
            })

        await db.commit()

        return {
            "transcript_id": transcript_record.id,
            "total_words": transcript_record.word_count,
            "scenes_detected": len(scenes_data),
            "candidates_count": len(created_candidate_records),
            "candidates": created_candidate_records
        }
