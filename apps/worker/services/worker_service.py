"""
UniEraX Creator Engine — Background Worker Orchestration Service
Polls and processes video rendering tasks with strict concurrency control, recovery, and SSE broadcasting.
"""

import os
import sys
import json
import time
import uuid
import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Set, Optional, Callable, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, update

from app.core.database import AsyncSessionLocal
from app.models.ai import ProcessingJob, JobAttempt
from apps.worker.jobs.job_types import JobType, JobStatus
from apps.worker.handlers.media_probe_handler import MediaProbeHandler
from apps.worker.handlers.thumbnail_handler import ThumbnailHandler
from apps.worker.handlers.trim_handler import TrimHandler
from apps.worker.handlers.reframe_handler import ReframeHandler
from apps.worker.handlers.export_handler import ExportHandler
from apps.worker.handlers.ai_clipping_handler import AIClippingHandler
from engines.rendering.utils.ffmpeg_base import (
    FFmpegExecutionError,
    cleanup_stale_temp_files,
    terminate_all_active_processes,
)
from engines.security.guards import redact_secrets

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
        self._job_controls: Dict[str, Tuple[asyncio.Task, asyncio.Event]] = {}
        self._progress_tasks: Set[asyncio.Task] = set()
        self._listeners: Dict[str, List[asyncio.Queue]] = {} # job_id -> list of SSE queues
        self._last_sweep_at: float = 0.0

    def subscribe_to_job(self, job_id: str) -> asyncio.Queue:
        """Register an SSE subscriber for real-time progress events."""
        q = asyncio.Queue(maxsize=128)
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
        """Deliver progress event to all connected listeners without leaking full queues."""
        if job_id in self._listeners:
            for q in self._listeners[job_id]:
                try:
                    q.put_nowait(event_data)
                except asyncio.QueueFull:
                    try:
                        q.get_nowait()
                        q.put_nowait(event_data)
                    except Exception:
                        pass

    async def cancel_job(self, job_id: str) -> bool:
        """Cooperate cancellation of a running job task and kill active FFmpeg child processes."""
        ctrl = self._job_controls.get(job_id)
        if not ctrl:
            return False
        task, cancel_ev = ctrl
        cancel_ev.set()
        if not task.done():
            task.cancel()
        await terminate_all_active_processes()
        return True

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
        """Execute a single job with concurrency throttling, bounded retry, JobAttempt tracking, and cancellation."""
        async with self.semaphore:
            self._active_jobs.add(job_id)
            cancel_ev = asyncio.Event()
            cur_task = asyncio.current_task()
            if cur_task is not None:
                self._job_controls[job_id] = (cur_task, cancel_ev)

            start_time = datetime.now(timezone.utc)
            max_attempts = 2

            try:
                async with AsyncSessionLocal() as db:
                    stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
                    job = (await db.execute(stmt)).scalars().first()
                    if not job or job.status == JobStatus.CANCELLED:
                        return

                    handler = HANDLERS.get(job.job_type)
                    if not handler:
                        job.status = JobStatus.FAILED
                        job.error_message = f"Unsupported job type: {job.job_type}"
                        job.completed_at = datetime.now(timezone.utc)
                        await db.commit()
                        return

                    job.status = JobStatus.PROCESSING
                    job.started_at = start_time
                    job.progress_percentage = 0
                    job.current_stage = "Starting execution"
                    await db.commit()

                    payload = {}
                    if job.payload_json:
                        try:
                            payload = json.loads(job.payload_json)
                        except Exception:
                            pass

                    last_db_write = 0.0
                    last_pct = -1

                    def progress_cb(pct: int, stage: str):
                        nonlocal last_db_write, last_pct
                        now_m = time.monotonic()
                        clamped = max(0, min(100, int(pct)))
                        self.broadcast_progress(job_id, {
                            "job_id": job_id,
                            "status": JobStatus.PROCESSING,
                            "progress_percentage": clamped,
                            "current_stage": stage,
                        })
                        if (now_m - last_db_write) >= 0.5 or abs(clamped - last_pct) >= 5 or clamped in (0, 100):
                            last_db_write = now_m
                            last_pct = clamped
                            t = asyncio.create_task(self._update_progress_in_db(job_id, clamped, stage))
                            self._progress_tasks.add(t)
                            t.add_done_callback(self._progress_tasks.discard)

                    last_exc: Optional[Exception] = None
                    for attempt_no in range(1, max_attempts + 1):
                        if cancel_ev.is_set():
                            raise asyncio.CancelledError("Job cancelled by operator.")
                        att_t0 = time.monotonic()
                        job.attempt_count = attempt_no
                        await db.commit()
                        try:
                            result = await handler.execute(job, payload, db, progress_callback=progress_cb)
                            # Verify job was not cancelled externally while running
                            await db.refresh(job)
                            if job.status == JobStatus.CANCELLED or cancel_ev.is_set():
                                raise asyncio.CancelledError("Job cancelled while finishing.")

                            db.add(JobAttempt(
                                id=str(uuid.uuid4()),
                                job_id=job_id,
                                attempt_number=attempt_no,
                                error_details=None,
                                duration_seconds=round(time.monotonic() - att_t0, 3),
                            ))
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
                                "result": result,
                            })
                            return
                        except asyncio.CancelledError:
                            raise
                        except Exception as exc:
                            last_exc = exc
                            safe_err = redact_secrets(f"{type(exc).__name__}: {str(exc)[:300]}")
                            db.add(JobAttempt(
                                id=str(uuid.uuid4()),
                                job_id=job_id,
                                attempt_number=attempt_no,
                                error_details=safe_err,
                                duration_seconds=round(time.monotonic() - att_t0, 3),
                            ))
                            await db.commit()
                            transient = isinstance(exc, (FFmpegExecutionError, asyncio.TimeoutError, TimeoutError, OSError))
                            if transient and attempt_no < max_attempts and not cancel_ev.is_set():
                                logger.warning("Transient failure in job %s attempt %d; retrying once: %s", job_id, attempt_no, safe_err)
                                await asyncio.sleep(0.5)
                                continue
                            raise

            except asyncio.CancelledError:
                await terminate_all_active_processes()
                async with AsyncSessionLocal() as db:
                    await db.execute(
                        update(ProcessingJob)
                        .where(ProcessingJob.id == job_id, ProcessingJob.status != JobStatus.COMPLETED)
                        .values(
                            status=JobStatus.CANCELLED,
                            current_stage="Cancelled by user",
                            completed_at=datetime.now(timezone.utc),
                        )
                    )
                    await db.commit()
                self.broadcast_progress(job_id, {
                    "job_id": job_id,
                    "status": JobStatus.CANCELLED,
                    "progress_percentage": 0,
                    "current_stage": "Cancelled by user",
                })
            except Exception as e:
                logger.error("Error executing job %s: %s", job_id, e, exc_info=True)
                safe_msg = f"{type(e).__name__}: Job processing failed. Check server logs for job {job_id}."
                async with AsyncSessionLocal() as db:
                    stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
                    job = (await db.execute(stmt)).scalars().first()
                    if job and job.status != JobStatus.CANCELLED:
                        job.status = JobStatus.FAILED
                        job.error_message = safe_msg
                        job.completed_at = datetime.now(timezone.utc)
                        await db.commit()

                self.broadcast_progress(job_id, {
                    "job_id": job_id,
                    "status": JobStatus.FAILED,
                    "progress_percentage": 0,
                    "current_stage": "Failed",
                    "error": safe_msg,
                })
            finally:
                self._job_controls.pop(job_id, None)
                self._active_jobs.discard(job_id)

    async def _update_progress_in_db(self, job_id: str, pct: int, stage: str):
        """Update job progress in DB cleanly without clobbering cancelled/completed rows."""
        try:
            async with AsyncSessionLocal() as db:
                await db.execute(
                    update(ProcessingJob)
                    .where(
                        ProcessingJob.id == job_id,
                        ProcessingJob.status.in_([JobStatus.PROCESSING, JobStatus.WAITING, JobStatus.QUEUED]),
                    )
                    .values(progress_percentage=pct, current_stage=stage[:128])
                )
                await db.commit()
        except Exception as e:
            logger.debug("Minor error saving progress heartbeat: %s", e)

    async def _poll_loop(self):
        """Continuous polling loop to discover queued jobs and periodically sweep temp files."""
        logger.info("Background Worker polling loop active (concurrency: %s)", self.max_concurrency)
        while self.running:
            try:
                now_m = time.monotonic()
                if (now_m - self._last_sweep_at) > 600.0:
                    self._last_sweep_at = now_m
                    cleanup_stale_temp_files()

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
            cleanup_stale_temp_files()
            self._poll_task = asyncio.create_task(self._poll_loop())

    async def stop(self):
        """Stop the background worker service gracefully and terminate active subprocesses."""
        self.running = False
        if self._poll_task:
            self._poll_task.cancel()
            try:
                await self._poll_task
            except asyncio.CancelledError:
                pass
        for jid in list(self._job_controls.keys()):
            await self.cancel_job(jid)
        for pt in list(self._progress_tasks):
            if not pt.done():
                pt.cancel()
        await terminate_all_active_processes()
        cleanup_stale_temp_files()

# Global singleton worker instance (throttled for 8 GB RAM hardware)
worker_service = BackgroundWorkerService(max_concurrency=1)
