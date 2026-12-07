# UniEraX Creator Engine — FFmpeg & FFprobe Architecture
**Tagline:** One Video. Endless Possibilities.  
**Phase:** 03 — Production-Oriented Video Processing Engine  
**OS Target:** Windows 11 Pro 64-bit / Cross-Platform  

---

## 1. Executive Overview

The UniEraX Creator Engine rendering subsystem (`engines/rendering`) is an industrial-grade, local-first media manipulation pipeline built directly atop **FFmpeg** and **FFprobe** binaries. It provides non-destructive, frame-accurate video processing for the entire UniEraX studio ecosystem, including:
- **Media Library** (Ingestion, probe, poster generation, proxy generation)
- **Creator Canvas Video Editor** (Live scrubbing, timeline cuts, format adaptation)
- **AI Clipping Studio** (Candidate segment extraction, smart highlight isolation)
- **Smart Reframe Engine** (Multi-platform aspect ratio conversion: 9:16, 1:1, 16:9, 4:5)
- **Export Center** (Broadcast-ready MP4 rendering with user-selectable quality presets)

---

## 2. Core Security & Subprocess Execution Protocol

All FFmpeg and FFprobe executions are isolated inside `engines/rendering/utils/ffmpeg_base.py`. To eliminate command-injection risks, the following strict architectural rules are enforced:

1. **Strict Argument Arrays (No `shell=True`):**  
   All arguments are passed as explicit lists of strings (`list[str]`) directly to `asyncio.create_subprocess_exec`. No shell interpreters (`cmd.exe` or `powershell.exe`) are ever invoked.
2. **Path Sanitization & Absolute Normalization:**  
   Input and output paths are resolved via `os.path.abspath` and validated against allowed workspace boundaries to prevent directory traversal (`../`).
3. **Execution Timeouts:**  
   Every subprocess is guarded by an asynchronous timeout (default 300s, configurable up to 1800s for 4K exports). If an execution exceeds its deadline, the process group is terminated cleanly to prevent orphaned background instances.
4. **Non-Blocking I/O & Stream Capture:**  
   Standard output (`stdout`) and standard error (`stderr`) are piped asynchronously, preventing process deadlocks caused by filled OS pipe buffers.

---

## 3. Subsystem Architecture & Responsibilities

```text
engines/rendering/
├── __init__.py               # Centralized facade exposing high-level async APIs
├── probe/
│   └── prober.py             # FFprobe JSON stream analysis & validation
├── metadata/
│   └── extractor.py          # Media stream normalization & aspect ratio calculation
├── validation/
│   └── validator.py          # Container magic byte verification & file integrity checks
├── thumbnails/
│   └── generator.py          # Keyframe poster extraction & scrub frame sequences
├── transcoding/
│   └── transcoder.py         # 720p H.264/AAC faststart browser proxy generator
├── trimming/
│   └── trimmer.py            # Stream-copy fast cutting & frame-accurate re-encoding
├── reframing/
│   └── converter.py          # Aspect ratio conversion (9:16, 1:1, 16:9, 4:5) with fit/crop
├── exports/
│   └── exporter.py           # Production MP4 export renderer with quality profiles
├── progress/
│   └── parser.py             # Real-time `-progress pipe:1` parser (percentage, fps, speed)
├── previews/
│   └── preview_service.py    # Preview generation orchestration facade
└── utils/
    └── ffmpeg_base.py        # Async subprocess supervisor with timeout & error handling
```

---

## 4. Key FFmpeg Command Recipes

### 4.1 FFprobe Metadata Extraction
```bash
ffprobe -v quiet -print_format json -show_format -show_streams -show_error "input.mp4"
```
- Extracts container duration, bitrates, format tags, video stream dimensions (`width`, `height`), frame rates (`r_frame_rate`), pixel formats (`pix_fmt`), and audio channel configurations.

### 4.2 Poster Thumbnail Generation
```bash
ffmpeg -y -ss 00:00:01.000 -i "input.mp4" -vframes 1 -vf "scale=640:-1" -q:v 2 "thumbnail.jpg"
```
- Performs input-side fast seeking (`-ss` before `-i`) to seek directly to keyframe timestamps with near-zero decode latency.
- Scales width to 640px while preserving native aspect ratio (`-1`), clamped to high JPEG quality (`-q:v 2`).

### 4.3 Browser Faststart Proxy Transcoding
```bash
ffmpeg -y -i "input.mp4" -vf "scale='min(1280,iw)':-2:flags=lanczos" \
  -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -ar 48000 \
  -movflags +faststart "proxy_720p.mp4"
```
- **Lanczos Scaling:** Downscales to max 1280 width with even-dimension constraint (`-2`), preventing H.264 macroblock misalignment.
- **`+faststart` Atom Relocation:** Moves the `moov` atom header to the beginning of the MP4 container, enabling instant browser seeking and HTTP 206 Partial Content streaming without downloading the entire video.

### 4.4 Frame-Accurate Lossless Trimming
```bash
ffmpeg -y -ss 00:00:10.500 -to 00:00:25.000 -i "input.mp4" \
  -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart "clip_trimmed.mp4"
```
- Decodes around cut boundaries to achieve exact millisecond-accurate cuts, preventing frozen frames or audio-video desync typical of stream-copy cuts across non-keyframes.

### 4.5 Aspect Ratio Reframing (9:16 TikTok / Reels / Shorts)
- **Fit Mode (Letterbox/Pillarbox Padding):**
  ```bash
  ffmpeg -y -i "input.mp4" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black" \
    -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p \
    -c:a copy -movflags +faststart "output_9_16_fit.mp4"
  ```
- **Crop Mode (Center Fill):**
  ```bash
  ffmpeg -y -i "input.mp4" -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
    -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p \
    -c:a copy -movflags +faststart "output_9_16_crop.mp4"
  ```

---

## 5. Real-Time Progress Telemetry

During long-running render jobs, FFmpeg is instructed with `-progress pipe:1 -nostats`. The stdout stream is consumed by `engines/rendering/progress/parser.py`:
- Parses `out_time_us` or `out_time_ms` into elapsed seconds.
- Computes percentage: `(elapsed / total_duration) * 100`.
- Extracts current encoding `fps` and `speed` multiplier (e.g., `2.4x`).
- Emits structured progress payloads into `worker_service`, which pushes live SSE events directly to connected web clients.
