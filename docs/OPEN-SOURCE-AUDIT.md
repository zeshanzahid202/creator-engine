# UniEraX Creator Engine — Open-Source Technical Audit & Architecture Evaluation

**Version:** 1.0.0  
**Phase:** 01 — Project Initialization & Architecture Baseline  
**Date:** November 2026  
**Auditor:** UniEraX Core Engineering Team  

---

## 1. Executive Summary

This audit evaluates candidate open-source projects for integration into **UniEraX Creator Engine**, an original AI-powered content creation operating system. Each repository was evaluated against six non-negotiable criteria:
1. **Commercial Licensing Compatibility** (Permissive licenses: MIT, Apache 2.0, BSD preferred; Copyleft GPL evaluated with strict boundary isolation).
2. **Local AI Execution & Hardware Budget** (Targeting local execution on standard 8GB RAM, integrated GPU / CPU without mandatory paid cloud APIs).
3. **Architectural Cohesion** (Avoiding redundant competing modules; selecting one primary architecture for each engine).
4. **Maintenance & Security Posture** (Dependency vulnerabilities, malicious script avoidance, CVE exposure).
5. **Operating System Compatibility** (Windows 11 and Linux cross-platform capability).
6. **Integration Strategy** (Official packaged dependencies via npm/pip vs. sandboxed research repository clones).

---

## 2. Evaluation Matrix

| Category | Repository | License | Commercial Safe? | Local CPU/8GB Fit? | Integration Method | Selected Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **AI Clipping** | `artbyjazi/autoclip` | MIT | Yes | Moderate | Research Reference | Secondary Reference |
| **AI Clipping** | `mehbul/chopify` | MIT | Yes | High | Research Reference | UI/Workflow Reference |
| **AI Clipping** | `ClipsAI/clipsai` | Apache 2.0 | Yes | High | Primary Engine Reference | **Primary Clipping Engine** |
| **AI Processing** | `SYSTRAN/faster-whisper` | MIT | Yes | Extremely High (INT8) | PyPI Package (`faster-whisper`) | **Primary Transcription Engine** |
| **AI Processing** | `ollama/ollama` | MIT | Yes | Optional / Adaptive | Local HTTP Client (`11434`) | Optional Local LLM Provider |
| **AI Processing** | `m-bain/whisperX` | BSD-2-Clause | Yes | Moderate | Research Reference / PyPI | Timestamp Alignment Algorithms |
| **AI Processing** | `Breakthrough/PySceneDetect` | BSD-3-Clause | Yes | High | PyPI Package (`scenedetect`) | **Shot & Scene Cut Detection** |
| **AI Processing** | `google-ai-edge/mediapipe` | Apache 2.0 | Yes | Extremely High (CPU) | PyPI Package (`mediapipe`) | **Active Face & Subject Tracking** |
| **AI Processing** | `opencv/opencv` | Apache 2.0 | Yes | High | PyPI Package (`opencv-python`) | Frame Transformation & Safe-zones |
| **Video Editing** | `FFmpeg/FFmpeg` | LGPL 2.1+ / GPL | Yes (with LGPL flags) | High | Binary on PATH / Subprocess | **Core Media Transcoding & Muxing** |
| **Video Editing** | `elahlabs/elah` | MIT | Yes | High | Reference | Web Video Editor Primitives |
| **Video Editing** | `xzdarcy/react-timeline-editor` | MIT | Yes | High | npm Package / Canvas Hybrid | **Timeline Engine Foundation** |
| **Video Editing** | `katspaugh/wavesurfer.js` | BSD-3-Clause | Yes | High | npm Package (`wavesurfer.js`) | **Audio Waveform Visualizer** |
| **Video Editing** | `Zulko/moviepy` | MIT | Yes | High | PyPI Package (`moviepy`) | Python Render Pipeline Helper |
| **Thumbnail & Image** | `fabricjs/fabric.js` | MIT | Yes | High | npm Package (`fabric`) | **Interactive Canvas Editor** |
| **Thumbnail & Image** | `danielgatis/rembg` | MIT | Yes | High (CPU ONNX) | PyPI Package (`rembg`) | Background Removal Engine |
| **Thumbnail & Image** | `xinntao/Real-ESRGAN` | BSD-3-Clause | Yes | Low on 8GB RAM | PyPI Package (Optional) | Phase 02 Upscaling Lab |
| **Thumbnail & Image** | `comfyanonymous/ComfyUI` | GPL-3.0 | Caution (GPL) | High Resource | Standalone Service Only | Do Not Merge (External API Only) |
| **Frontend & UI** | `shadcn-ui/ui` | MIT | Yes | High | Component Pattern | Design System Primitives |
| **Frontend & UI** | `motiondivision/motion` | MIT | Yes | High | npm Package (`framer-motion`) | Micro-interactions & Transitions |
| **Frontend & UI** | `lucide-icons/lucide` | ISC | Yes | High | npm Package (`lucide-react`) | Iconography System |
| **Frontend & UI** | `recharts/recharts` | MIT | Yes | High | npm Package (`recharts`) | Analytics & Metrics Data Visuals |
| **Frontend & UI** | `xyflow/xyflow` | MIT | Yes | High | Reference / Custom Canvas | Automation Workflow Builder |
| **Frontend & UI** | `fullcalendar` | MIT | Yes | High | Reference / Native Grid | Content Planner Calendar |

---

## 3. Deep Architectural Decisions

### 3.1 AI Clipping Architecture: Selected `ClipsAI` + `Faster-Whisper` + `PySceneDetect`
- **Why ClipsAI over competitors:** `ClipsAI` provides clean Python modules separating audio transcription, silence detection, text tiling (segmentation), and crop detection. Unlike projects hardcoding OpenAI proprietary cloud keys, ClipsAI uses standard models that can be swapped for local `faster-whisper` and local tokenizers.
- **Why Faster-Whisper:** Standard OpenAI Whisper consumes heavy VRAM and CPU cycles. `faster-whisper` uses CTranslate2 INT8 quantization, running comfortably within 1–2 GB of system RAM on our tested Intel Core i5/i7 machine with UHD 620 graphics.

### 3.2 Smart Reframe & Subject Tracking: `MediaPipe` + `PySceneDetect`
- `PySceneDetect` flags shot transitions to prevent erratic pan-and-scan camera jitter during cuts.
- Within each shot, `MediaPipe` Face Mesh/Pose tracks the active speaker's center of mass, calculating a smooth virtual camera window (9:16 vertical crop) with exponential moving average damping.

### 3.3 Creator Canvas Video Editor: `Canvas` + `WaveSurfer.js` + Multi-track Timeline Architecture
- The video preview canvas utilizes hardware-accelerated HTML5 `<video>` and 2D canvas overlay for transform gizmos, crop handles, and title safe zones (Instagram/TikTok 9:16 UI overlays).
- The timeline employs a virtualized multi-track model supporting independent video, audio, text, and caption tracks with playhead scrubbing, split, trim, lock, and zoom controls.

### 3.4 Thumbnail Studio: `Fabric.js`
- Fabric.js provides an object-oriented canvas layer engine allowing text effects, shadows, image overlays, sticker placement, badges, and instant export to JPEG/PNG at 1080x1920 or 1920x1080 resolution.

---

## 4. Security & Compliance Protocol
- **Zero Remote Code Execution:** External repositories are not cloned with build hooks enabled. No untrusted scripts are allowed to run during build.
- **Copyleft Isolation:** `ComfyUI` (GPL-3.0) is prohibited from direct in-process linking. All UniEraX proprietary source code remains strictly under proprietary commercial terms.
- **Private Data Storage:** All user uploads, audio wav files, and intermediate frames remain in local private directories (`storage/uploads`, `storage/previews`) and are never dispatched to third-party endpoints.
