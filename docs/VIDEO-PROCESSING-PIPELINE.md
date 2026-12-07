# UniEraX Creator Engine — Video Processing Pipeline
**Tagline:** One Video. Endless Possibilities.  
**Phase:** 03 — Production-Oriented Video Processing Engine  

---

## 1. End-to-End Pipeline Lifecycle

The UniEraX Creator Engine media processing lifecycle transforms raw video uploads into scrubbable studio assets, AI-ready clips, and broadcast exports through 5 deterministic stages:

```mermaid
flowchart TD
    A["Raw Upload (Browser File Picker / Drag-and-Drop)"] --> B["Ingestion & Container Validation (Header, Magic Bytes, Max Size)"]
    B --> C["Atomic Disk Write (`storage/uploads/workspace_id/asset_id.mp4`)"]
    C --> D["Database Asset Registration (`status: uploading -> processing`)"]
    D --> E["Worker Queue: Media Probe Job"]
    E --> F["FFprobe Stream Analysis & Normalization"]
    F --> G["Poster Thumbnail Generation (640px JPEG)"]
    G --> H["720p H.264 Faststart Proxy Transcoding"]
    H --> I["Database Update (`status: ready`, duration, fps, aspect_ratio)"]
    I --> J["Studio Activation: Media Library & Creator Canvas"]
    J --> K["Downstream Operations: Trim / Reframe / Export / AI Clipping"]
```

---

## 2. Detailed Pipeline Stages

### Stage 1: Ingestion & Upload Validation
- Client selects video file (`.mp4`, `.mov`, `.webm`, `.mkv`).
- Client uploads via multipart chunked upload with XMLHttpRequest progress tracking.
- Backend verifies container header magic bytes (`ftypmp42`, `ftypisom`, `matroska`, etc.) to prevent malicious payload uploads disguised as media.
- Max file size enforced (500 MB default in development, configurable per subscription tier).
- Generates UUIDv4 asset ID and creates isolated workspace directory:
  `storage/uploads/{workspace_id}/{asset_id}.mp4`

### Stage 2: Probe & Metadata Extraction
- Asynchronous `MediaProbeJob` picked up by `apps/worker`.
- FFprobe parses audio and video streams:
  - Exact frame count and fractional framerate (`24000/1001` -> `23.976 fps`, `30000/1001` -> `29.97 fps`, `60 fps`).
  - Duration in fractional seconds.
  - Video dimensions (`width`, `height`) and calculated ratio string (`16:9`, `9:16`, `1:1`, `4:5`).
  - Video and audio codecs (`h264`, `hevc`, `vp9`, `av1`, `aac`, `opus`, `mp3`).
  - Browser playability check (direct H.264/AAC vs. requires transcoding).

### Stage 3: Visual Proxy & Poster Extraction
- Extracts keyframe at `1.0s` (or `duration / 2` if video is under 1 second) to `storage/previews/{workspace_id}/{asset_id}_thumb.jpg`.
- If native video is high-bitrate, 4K, or uses non-browser-native formats (MKV/ProRes), generates a 720p H.264 MP4 proxy with `-movflags +faststart` at `storage/previews/{workspace_id}/{asset_id}_proxy.mp4`.
- Marks `MediaAsset.status = 'ready'`.

### Stage 4: Interactive Editing Operations
- **Trimming (`POST /api/v1/media/{id}/trim`):**
  - Accepts `start_time` and `end_time`.
  - Executes frame-accurate re-encoding (`libx264`/`aac`) or stream-copy cut.
  - Registers trimmed clip as a child asset linked to the workspace.
- **Smart Reframe (`POST /api/v1/media/{id}/reframe`):**
  - Accepts target aspect ratio (`9:16`, `1:1`, `16:9`, `4:5`) and mode (`fit` with black/blur bars or `crop` center punch).
  - Emits background job with real-time SSE progress percentage.
  - Outputs platform-ready video.

### Stage 5: Final Production Export
- Accepts target resolution (`1080p`, `720p`, `4k`) and quality profile (`draft`, `standard`, `high`, `broadcast`).
- Renders final MP4 container with two-pass or optimal CRF rate control.
- Stores result in `storage/exports/{workspace_id}/{export_id}.mp4`.
- Provides secure, signed download link with `Content-Disposition: attachment`.
