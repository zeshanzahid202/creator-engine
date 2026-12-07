# UniEraX Creator Engine — Video Export System
**Tagline:** One Video. Endless Possibilities.  
**Phase:** 03 — Production-Oriented Video Processing Engine  

---

## 1. Overview

The Export Center inside UniEraX Creator Engine transforms multi-track timelines, trimmed clips, and AI-reframed segments into pristine, platform-optimized MP4 files suitable for YouTube, TikTok, Instagram Reels, LinkedIn, and high-definition broadcast.

---

## 2. Export Presets & Quality Profiles

The exporter (`engines/rendering/exports/exporter.py`) provides standardized profiles:

| Profile | Target Bitrate | FFmpeg Preset | CRF | Primary Target |
| :--- | :--- | :--- | :--- | :--- |
| **Draft** | 2.5 Mbps | `ultrafast` | 28 | Rapid previewing, team review |
| **Standard** | 6.0 Mbps | `fast` | 23 | TikTok, Instagram Reels, Twitter/X |
| **High** | 12.0 Mbps | `medium` | 19 | YouTube 1080p, LinkedIn Video |
| **Broadcast**| 24.0 Mbps | `slow` | 16 | 4K master archive, commercial broadcast |

### Resolution Scale Matrix

| Resolution | Aspect Ratio 16:9 | Aspect Ratio 9:16 | Aspect Ratio 1:1 | Aspect Ratio 4:5 |
| :--- | :--- | :--- | :--- | :--- |
| **720p** | 1280 x 720 | 720 x 1280 | 720 x 720 | 720 x 900 |
| **1080p** | 1920 x 1080 | 1080 x 1920 | 1080 x 1080 | 1080 x 1350 |
| **4K** | 3840 x 2160 | 2160 x 3840 | 2160 x 2160 | 2160 x 2700 |

---

## 3. Container & Audio Encoding Standards

- **Video Stream:** H.264 (`libx264`), Progressive Scan, 8-bit YUV 4:2:0 (`-pix_fmt yuv420p`), High Profile Level 4.2.
- **Audio Stream:** AAC (`aac`), Stereo 2.0, 48 kHz sampling rate, 192 kbps bitrate.
- **Container Structure:** ISO Base Media File Format (MP4), with `-movflags +faststart` ensuring the index atom precedes media data for web streaming.

---

## 4. Export Lifecycle in Frontend & API

1. **Submission:** Client calls `POST /api/v1/exports/` specifying `media_asset_id`, `resolution`, `preset`, and `aspect_ratio`.
2. **Immediate 202 Accepted:** API returns job ID and initial status `queued`.
3. **Live Progress:** Frontend opens SSE stream (`/api/v1/jobs/{id}/stream`), updating an animated progress bar in `VideoExportModal.jsx`.
4. **Download Ready:** Upon completion, the modal transitions to a success state presenting an instant "Download MP4" action linking to `GET /api/v1/exports/{id}/download`.
