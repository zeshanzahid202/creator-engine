# UniEraX Creator Engine — AI Engine Integration Specifications
**Architectural Blueprint for Phase 03 Workers**

## 1. Asynchronous Job Processing Model

To maintain a responsive UI with sub-50ms API response times, all AI compute operations are decoupled from HTTP request cycles using the `processing_jobs` table as an asynchronous queue.

```mermaid
sequenceDiagram
    autonumber
    actor Creator as Creator
    participant API as FastAPI Backend (/api/v1)
    participant DB as Postgres / SQLite Database
    participant Worker as Background Worker (apps/worker)
    participant Engine as Local AI Engine (engines/*)

    Creator->>API: POST /api/v1/jobs/ (job_type="transcription")
    API->>DB: INSERT INTO processing_jobs (status="queued", priority=10)
    DB-->>API: job_id
    API-->>Creator: 201 Created { job_id, status: "queued" }

    loop Worker Polling Loop
        Worker->>DB: SELECT * FROM processing_jobs WHERE status="queued" ORDER BY priority DESC LIMIT 1 FOR UPDATE
        DB-->>Worker: job record
    end

    Worker->>DB: UPDATE processing_jobs SET status="processing", started_at=NOW()
    Worker->>Engine: Execute Task (Faster-Whisper / PySceneDetect / MediaPipe)
    loop Progress Heartbeat
        Engine->>Worker: Progress 25%... 50%... 75%
        Worker->>DB: UPDATE processing_jobs SET progress_percent=X
    end
    Engine-->>Worker: Completed Result Payloads
    Worker->>DB: INSERT INTO transcripts / detected_scenes / clips
    Worker->>DB: UPDATE processing_jobs SET status="completed", progress_percent=100, completed_at=NOW()
```

---

## 2. Engine Specifications & Entry Points

### 1. `engines/transcription` — Speech-to-Text Pipeline
- **Engine Library:** `faster-whisper`
- **Default Model:** `base.en` / `tiny.en` quantized to `int8` for maximum CPU performance on 8GB RAM machines without requiring NVIDIA CUDA.
- **Input Contract:**
  ```json
  {
    "media_asset_id": "UUID",
    "audio_path": "storage/uploads/audio.wav",
    "language": "en",
    "beam_size": 5,
    "vad_filter": true
  }
  ```
- **Output Contract:**
  Populates `transcripts` table and word-level chunks into `transcript_segments` with start/end millisecond timestamps and confidence scores.

### 2. `engines/clipping` — PySceneDetect & Saliency Scoring
- **Engine Library:** `PySceneDetect` (ContentDetector) + Audio Saliency
- **Purpose:** Identifies visual cuts, camera angle changes, and speech energy peaks to score candidate viral segments (30s - 90s).
- **Output Contract:** Populates `clip_candidates` with hook summaries, transcript excerpts, and confidence ratings.

### 3. `engines/reframing` — MediaPipe Face & Object Tracking
- **Engine Library:** Google MediaPipe (FaceMesh / Pose Detection)
- **Purpose:** Converts 16:9 landscape video into dynamic 9:16 vertical video by tracking active speakers, calculating smoothed focal centers, and avoiding jump cuts.
- **Output Contract:** Generates keyframe pan coordinates interpolated at 30/60 fps for the rendering engine.

### 4. `engines/captions` — Animated Caption Studio
- **Engine Library:** Kinetic ASS / WebVTT compiler
- **Presets:** `hormozi_bold`, `beast_kinetic`, `clean_minimal`, `neon_pulse`
- **Output Contract:** Generates multi-style caption tracks synchronized to word-level timestamps.

### 5. `engines/rendering` — FFmpeg Composition Pipeline
- **Engine Library:** Native FFmpeg with hardware acceleration (`h264_qsv`, `h264_nvenc`, or fallback `libx264`)
- **Purpose:** Assembles video tracks, reframe pan transformations, caption overlays, color LUTs, and audio normalizations into final MP4 deliverables.
- **Output Contract:** Saves final video in `storage/exports/` and registers record in `exports` table.

---

## 3. Worker Fault Tolerance & Retry Logic

1. **Attempt Logging:** Every execution attempt is logged in `job_attempts` with error traces, duration, and hardware telemetry.
2. **Exponential Backoff:** If an AI engine throws an Out-Of-Memory (OOM) or timeout error, the worker retries up to 3 times before setting the job state to `failed`.
3. **Graceful Degradation:** If optional components like Ollama are offline, the engine falls back to heuristic rule-based clipping without crashing.
