# Competitor Feature Parity Matrix

**Audit Date:** 2026-12-20  
**Compared Tools:** Canva, Adobe Photoshop, Adobe Illustrator, Figma, CapCut, Adobe Premiere Pro, DaVinci Resolve, Adobe After Effects, Descript, Runway, OpusClip, and Audacity.

---

## 1. Cross-Platform Feature Parity Matrix

| Capability Domain | Creator Engine Status | Canva | Photoshop | Illustrator | Figma | CapCut | Premiere / Resolve | After Effects | Descript | Runway | OpusClip | Audacity |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Multi-Format Design & Reflow** | **Strong** (`SceneGraph v1.0`, 8 presets, 26 templates) | Yes | Partial | Partial | Auto-Layout | — | — | — | — | — | — | — |
| **Brand Governance (WCAG + Lexicon)** | **Differentiator** (`BrandDNA v1.0`, deterministic QualityGate) | Brand Kit | — | — | Variables | — | — | — | — | — | — | — |
| **2D Interactive Canvas** | **Partial** (`KonvaSceneStage`, 3 TS errors) | Yes | Yes | Yes | Yes | — | — | — | — | — | — | — |
| **Vector Pen/Boolean/Path Editing** | **Basic** (SVG import & raster trace; no Bezier pen UI) | Basic | Basic | Full | Full | — | — | Masks | — | — | — | — |
| **Raster Photo Editing & Retouch** | **Basic** (OpenCV crop/tone/6 filters/2x upscale/heuristic matte) | Basic | Full | — | Basic | — | — | — | — | — | — | — |
| **Multi-Clip Video Timeline & Transitions** | **Broken** (UI + 26 xfade defined, FFmpeg compose fails `2880417800`) | Basic | — | — | — | Full | Full | Comp | Text-based | Basic | — | — |
| **Color Grading / LUTs** | **Basic/Broken in compose** (6 LUT presets defined) | Filters | Full | — | — | Filters | Full (Lumetri/Nodes) | Full | — | Basic | — | — |
| **2D Keyframe Motion & WebM Export** | **Working** (9 presets, easing, WebM VP9) | Basic | — | — | Smart Animate | Keyframes | Keyframes | Full | — | — | — | — |
| **AI Video Generation** | **Externally Blocked** (ComfyUI/Veo/Runway registry unconfigured) | Magic Media | Gen Fill | Gen Vector | — | AI Gen | Gen Extend | — | — | Full | — | — |
| **AI Highlight Clipping & Reframe** | **Partial** (Faster-Whisper + PySceneDetect work; batch export broken) | — | — | — | — | Auto Reframe | Auto Reframe | — | Clips | — | Full | — |
| **Audio Waveform & DSP Mastering** | **Working** (WaveSurfer regions, 6 DSP presets, WAV mix) | Basic | — | — | — | Basic | Essential Sound | Basic | Studio Sound | — | — | Full |
| **Text-Based Audio/Video Editing** | **Partial** (Transcript segment edit exists; not timeline-rippled) | — | — | — | — | Captions | Text-Based Edit | — | Full | — | Captions | — |
| **Batch CSV & Workflow DAG Automation** | **Differentiator** (DAG engine + CSV batch + 11-stage Campaign Factory) | Bulk Create | Actions | Actions | Plugins | — | — | Scripting | — | — | — | Macros |
| **Local-First Offline & Encrypted BYOK** | **Differentiator** (Fernet vault, 13 providers, SQLite, Electron) | Cloud | Local/Cloud | Local/Cloud | Cloud | Local/Cloud | Local | Local | Cloud | Cloud | Cloud | Local |

---

## 2. Original Competitive Differentiators vs Missing Functionality

### Creator Engine's Original Differentiators
1. **Deterministic BrandDNA v1.0 + QualityGate:** Automated enforcement of WCAG 2.1 contrast (`4.5:1` / `3.0:1`), safe zones across 15 platform presets, logo clear space, and lexical rules with one-click auto-fix.
2. **Unified SceneGraph v1.0 (Python ↔ TS Parity):** Single JSON schema powering interactive Konva editing, algorithmic multi-format reflow, SVG/PNG/JPEG/PDF/ZIP export, and WebM keyframe animation.
3. **11-Stage Campaign Factory + Workflow DAG + CSV Batch:** End-to-end campaign orchestration from brief → copy → multi-format scenes → ZIP package.
4. **Zero-Lock-In 13-Provider Ecosystem:** Fernet-encrypted local vault with live model discovery, verified free-tier filtering (OpenRouter `prompt=0 & completion=0`), and offline-first fallbacks.

### Critical Missing Functionality vs Leaders
- **Vs. Canva / Figma:** Real-time multiplayer CRDT collaboration, Bezier vector pen/boolean UI, non-destructive photo layer masks, and rich pre-downloaded stock photo/video libraries (currently 0 local stock videos).
- **Vs. Premiere / CapCut / DaVinci:** Working multi-clip NLE timeline rendering, timeline persistence in DB, hardware-accelerated scrubbing, audio-reactive keyframes, and neural background matting.
- **Vs. OpusClip / Descript:** Working batch clip export, speaker diarization, and ripple-edit transcript-to-video cutting.
