"""
UniEraX Creator Engine — Background Worker Orchestration Service
Polls and processes video rendering tasks with strict concurrency control, recovery, and SSE broadcasting.
"""

import os
import sys
import json
import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Set, Optional, Callable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc

from app.core.database import AsyncSessionLocal
from app.models.ai import ProcessingJob, JobAttempt
from apps.worker.jobs.job_types import JobType, JobStatus
from apps.worker.handlers.media_probe_handler import MediaProbeHandler
from apps.worker.handlers.thumbnail_handler import ThumbnailHandler
from apps.worker.handlers.trim_handler import TrimHandler
from apps.worker.handlers.reframe_handler import ReframeHandler
from apps.worker.handlers.export_handler import ExportHandler
from apps.worker.handlers.ai_clipping_handler import AIClippingHandler

logger = logging.getLogger("unierax.worker")

HANDLERS = {
    JobType.MEDIA_PROBE: MediaProbeHandler(),
    JobType.THUMBNAIL_GENERATION: ThumbnailHandler(),
    JobType.VIDEO_TRIM: TrimHandler(),
    JobType.ASPECT_RATIO_CONVERSION: ReframeHandler(),
    JobType.FINAL_EXPORT: ExportHandler(),
    JobType.AI_CLIPPING_PIPELINE: AIClippingHandler(),
    "AI_CLIPPING_PIPELINE": AIClippingHandler()
}

class BackgroundWorkerService:
    def __init__(self, max_concurrency: int = 1):
        env_conc = int(os.getenv("MAX_CONCURRENT_JOBS", str(max_concurrency)))
        self.max_concurrency = max(1, min(env_conc, 2))
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.running = False
        self._poll_task: Optional[asyncio.Task] = None
        self._active_jobs: Set[str] = set()
        self._listeners: Dict[str, List[asyncio.Queue]] = {} # job_id -> list of SSE queues

    def subscribe_to_job(self, job_id: str) -> asyncio.Queue:
        """Register an SSE subscriber for real-time progress events."""
        q = asyncio.Queue()
        if job_id not in self._listeners:
            self._listeners[job_id] = []
        self._listeners[job_id].append(q)
        return q

    def unsubscribe_from_job(self, job_id: str, q: asyncio.Queue):
        """Unregister an SSE subscriber."""
        if job_id in self._listeners:
            try:
                self._listeners[job_id].remove(q)
                if not self._listeners[job_id]:
                    del self._listeners[job_id]
            except ValueError:
                pass

    def broadcast_progress(self, job_id: str, event_data: Dict[str, Any]):
        """Deliver progress event to all connected listeners."""
        if job_id in self._listeners:
            for q in self._listeners[job_id]:
                try:
                    q.put_nowait(event_data)
                except asyncio.QueueFull:
                    pass

    async def recover_stalled_jobs(self):
        """Recover any jobs stuck in 'processing' state from an unexpected server shutdown."""
        async with AsyncSessionLocal() as db:
            stmt = select(ProcessingJob).where(ProcessingJob.status.in_(["processing", "running"]))
            stalled = (await db.execute(stmt)).scalars().all()
            for job in stalled:
                logger.warning("Recovering stalled job %s (was '%s')", job.id, job.status)
                job.status = JobStatus.FAILED
                job.error_message = "Worker terminated unexpectedly during processing. Please retry."
                job.completed_at = datetime.now(timezone.utc)
            if stalled:
                await db.commit()

    async def process_single_job(self, job_id: str):
        """Execute a single job with concurrency throttling."""
        async with self.semaphore:
            self._active_jobs.add(job_id)
            start_time = datetime.now(timezone.utc)

            async with AsyncSessionLocal() as db:
                stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
                job = (await db.execute(stmt)).scalars().first()
                if not job or job.status == JobStatus.CANCELLED:
                    self._active_jobs.discard(job_id)
                    return

                handler = HANDLERS.get(job.job_type)
                if not handler:
                    job.status = JobStatus.FAILED
                    job.error_message = f"Unsupported job type: {job.job_type}"
                    job.completed_at = datetime.now(timezone.utc)
                    await db.commit()
                    self._active_jobs.discard(job_id)
                    return

                # Mark as processing
                job.status = JobStatus.PROCESSING
                job.started_at = start_time
                job.progress_percentage = 0
                job.current_stage = "Starting execution"
                await db.commit()

                # Parse payload
                payload = {}
                if job.payload_json:
                    try:
                        payload = json.loads(job.payload_json)
                    except Exception:
                        pass

                def progress_cb(pct: int, stage: str):
                    asyncio.create_task(self._update_progress_in_db(job_id, pct, stage))

                try:
                    result = await handler.execute(job, payload, db, progress_callback=progress_cb)
                    job.status = JobStatus.COMPLETED
                    job.progress_percentage = 100
                    job.current_stage = "Finished"
                    job.completed_at = datetime.now(timezone.utc)
                    job.result_json = json.dumps(result)
                    await db.commit()

                    self.broadcast_progress(job_id, {
                        "job_id": job_id,
                        "status": JobStatus.COMPLETED,
                        "progress_percentage": 100,
                        "current_stage": "Finished",
                        "result": result
                    })

                except Exception as e:
                    logger.error("Error executing job %s: %s", job_id, e, exc_info=True)
                    safe_msg = f"{type(e).__name__}: Job processing failed. Check server logs for job {job_id}."
                    job.status = JobStatus.FAILED
                    job.error_message = safe_msg
                    job.completed_at = datetime.now(timezone.utc)
                    await db.commit()

                    self.broadcast_progress(job_id, {
                        "job_id": job_id,
                        "status": JobStatus.FAILED,
                        "progress_percentage": job.progress_percentage,
                        "current_stage": "Failed",
                        "error": safe_msg
                    })

                finally:
                    self._active_jobs.discard(job_id)

    async def _update_progress_in_db(self, job_id: str, pct: int, stage: str):
        """Update job progress in DB and broadcast to SSE."""
        self.broadcast_progress(job_id, {
            "job_id": job_id,
            "status": JobStatus.PROCESSING,
            "progress_percentage": pct,
            "current_stage": stage
        })
        try:
            async with AsyncSessionLocal() as db:
                stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
                j = (await db.execute(stmt)).scalars().first()
                if j:
                    j.progress_percentage = pct
                    j.current_stage = stage
                    await db.commit()
        except Exception as e:
            logger.debug("Minor error saving progress heartbeat: %s", e)

    async def _poll_loop(self):
        """Continuous polling loop to discover queued jobs."""
        logger.info("Background Worker polling loop active (concurrency: %s)", self.max_concurrency)
        while self.running:
            try:
                # Find queued jobs that are not already active
                if len(self._active_jobs) < self.max_concurrency:
                    async with AsyncSessionLocal() as db:
                        stmt = select(ProcessingJob.id).where(
                            and_(
                                ProcessingJob.status.in_([JobStatus.WAITING, JobStatus.QUEUED]),
                                ProcessingJob.id.notin_(list(self._active_jobs) if self._active_jobs else [""])
                            )
                        ).order_by(ProcessingJob.created_at.asc()).limit(self.max_concurrency - len(self._active_jobs))

                        pending_ids = (await db.execute(stmt)).scalars().all()

                    for j_id in pending_ids:
                        if j_id not in self._active_jobs:
                            asyncio.create_task(self.process_single_job(j_id))

            except Exception as e:
                logger.error("Error in worker polling loop: %s", e)

            await asyncio.sleep(1.0)

    async def start(self):
        """Start the background worker service."""
        if not self.running:
            self.running = True
            await self.recover_stalled_jobs()
            self._poll_task = asyncio.create_task(self._poll_loop())

    async def stop(self):
        """Stop the background worker service."""
        self.running = False
        if self._poll_task:
            self._poll_task.cancel()
            try:
                await self._poll_task
            except asyncio.CancelledError:
                pass

# Global singleton worker instance (throttled for 8 GB RAM hardware)
worker_service = BackgroundWorkerService(max_concurrency=1)
