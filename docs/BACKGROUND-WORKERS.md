# UniEraX Creator Engine — Background Worker Engine
**Tagline:** One Video. Endless Possibilities.  
**Phase:** 03 — Production-Oriented Video Processing Engine  

---

## 1. Architectural Strategy on Windows

Traditional distributed Celery/Redis setups on Windows native environments frequently encounter critical stability blockers:
- Celery's prefork execution pool depends on POSIX `fork()`, which is unsupported on Windows and leads to memory corruptions or silent stalls.
- External Redis or Valkey daemons introduce unnecessary operational friction for single-machine creator setups and local developers.

To guarantee 100% rock-solid local execution on Windows 11 while remaining seamless to scale to Redis/Celery in containerized production, UniEraX Creator Engine implements a **Database-Backed Asynchronous Worker Service** (`apps/worker/services/worker_service.py`).

---

## 2. Worker Core Features

1. **Transactional Database Queue:**  
   Jobs are queued in the `processing_jobs` table with statuses: `queued`, `running`, `completed`, `failed`, `cancelled`.
2. **Atomic Job Claiming:**  
   The worker polls for pending jobs and claims them in a transaction with optimistic locking (`attempts = attempts + 1`, `started_at = NOW()`), preventing race conditions.
3. **Concurrency Limiting via Semaphores:**  
   Uses an `asyncio.Semaphore(2)` concurrency governor. On typical local workstations (e.g., 4-core / 8GB RAM), limiting concurrent FFmpeg tasks to 1-2 processes prevents memory exhaustion and CPU thermal throttling.
4. **Crash Recovery & Orphan Detection:**  
   Upon startup, the worker scans for stale jobs stranded in `running` state from previous system halts and resets them to `queued` (or `failed` if max retries exceeded).
5. **Real-Time SSE Event Broadcasting:**  
   The worker service maintains an in-memory subscription registry for job progress. Whenever FFmpeg parses a percentage milestone, it publishes an event to connected Server-Sent Events (SSE) subscribers at `GET /api/v1/jobs/{id}/stream`.

---

## 3. Worker Handlers

```text
apps/worker/
├── jobs/
│   └── job_types.py          # JobType enum: PROBE, THUMBNAIL, PROXY, TRIM, REFRAME, EXPORT
├── handlers/
│   ├── base_handler.py       # Abstract handler contract with progress callbacks & DB logging
│   ├── media_probe_handler.py# Probes container & extracts normalized metadata
│   ├── thumbnail_handler.py  # Generates poster frames & scrub previews
│   ├── trim_handler.py       # Executes frame-accurate video cuts
│   ├── reframe_handler.py    # Converts aspect ratios (9:16, 1:1, 16:9, 4:5)
│   └── export_handler.py     # Renders final multi-track production MP4s
├── services/
│   └── worker_service.py     # Polling loop, concurrency semaphore, SSE broadcaster
└── main.py                   # Standalone CLI entrypoint (`python -m apps.worker.main`)
```

---

## 4. Dual Operational Modes

1. **Embedded In-Process Mode (Default Development):**  
   The worker starts automatically inside the FastAPI application lifecycle (`lifespan` in `apps/api/app/main.py`). No separate terminal or process is required.
2. **Standalone Process Mode (Production / Dedicated Worker):**  
   The worker can run independently:
   ```bash
   python -m apps.worker.main --concurrency 2 --poll-interval 1.0
   ```
