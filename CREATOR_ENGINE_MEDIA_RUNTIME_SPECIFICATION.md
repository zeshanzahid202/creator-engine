# CREATOR ENGINE — MEDIA RUNTIME SPECIFICATION

**Date:** December 8, 2026  
**Scope:** Week 1, Day 4 — Configurable Media Runtime, License-Aware Codec Selection, and Safe Subprocess Execution  
**Status:** Implemented and verified against synthetic media suites

---

## 1. Objective

Remove any hardcoded dependency on user-local GPL FFmpeg packages (`BtbN.FFmpeg.GPL` WinGet paths and unconditional `libx264` assumptions), centralize binary discovery and capability inspection, enforce explicit license and codec failure boundaries, and support royalty-free web codecs alongside configurable H.264/AAC adapters.

---

## 2. Configuration Environment Variables

| Environment Variable | Default | Purpose |
| :--- | :--- | :--- |
| `FFMPEG_PATH` | `""` (auto-discover `PATH` / standard system dirs) | Explicit path to `ffmpeg` executable. Fails closed (`MediaRuntimeError`) if set to a missing path. |
| `FFPROBE_PATH` | `""` (auto-discover `PATH` / standard system dirs) | Explicit path to `ffprobe` executable. Fails closed (`MediaRuntimeError`) if set to a missing path. |
| `MEDIA_VIDEO_CODEC` / `VIDEO_CODEC` | `"auto"` | Explicit encoder override (`libvpx-vp9`, `libvpx`, `libsvtav1`, `libopenh264`, `libx264`, etc.) or `"auto"`. |
| `MEDIA_AUDIO_CODEC` / `AUDIO_CODEC` | `"auto"` | Explicit audio encoder override (`libopus`, `libvorbis`, `aac`, etc.) or `"auto"`. |
| `MEDIA_ALLOW_GPL_CODECS` | `"false"` | Guards GPL video encoders (`libx264`, `libx264rgb`, `libx265`, `libxvid`, `libxavs2`). |
| `MEDIA_REQUIRE_LGPL` | `"false"` | When `"true"`, rejects any FFmpeg runtime binary built with `--enable-gpl` or `--enable-nonfree`. |

---

## 3. Host Verification vs Commercial Distribution Requirements

Verified empirically against host FFmpeg runtime:
- **Host Version:** `N-128227-g4811625b5f-20261031`
- **Host Build Flags Observed:** Includes `--enable-gpl`, `--enable-version3`, `--enable-libx264`, `--enable-libx265`, `--enable-libopenh264`, `--enable-libvpx`, `--enable-libsvtav1`, `--enable-libopus`, `--enable-libvorbis` (and `--disable-whisper`).
- **Host License Posture (`detect_media_runtime_capabilities`):** `gpl_v3` (`gpl_enabled=True`, `version3_enabled=True`, `nonfree_enabled=False`, `lgpl_compatible=False`).
- **Royalty-Free Codecs Verified Working on Host:** `libvpx-vp9` + `libopus` in `.webm` container (tested end-to-end via `render_final_export`), plus non-GPL `libopenh264` + `aac` in `.mp4`.

> [!IMPORTANT]
> **Commercial Distribution Requirement:** The development workstation host FFmpeg binary is compiled with `--enable-gpl --enable-version3`. Even when invoking non-GPL codecs (`libvpx-vp9`, `libopus`, `libopenh264`), distributing or bundling a GPL-compiled binary triggers GPL compliance duties. Before commercial distribution or acquirer packaging, replace the runtime binary with an `--disable-gpl` / `--disable-nonfree` LGPL-compatible build (or execute FFmpeg purely as an external customer-supplied runtime with `MEDIA_REQUIRE_LGPL=true` enforced in managed cloud images).

---

## 4. Architecture & Guardrails

Implemented in [`engines/rendering/utils/ffmpeg_base.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/rendering/utils/ffmpeg_base.py) and wired across all encoding adapters (`exporter.py`, `converter.py`, `transcoder.py`, `trimmer.py`), settings (`apps/api/app/config/settings.py`), and `GET /api/v1/health`:

1. **No Hardcoded User Paths:** All `BtbN.FFmpeg.GPL` WinGet path lookups were removed.
2. **Fail-Closed Codec & Policy Errors:**
   - Missing binary path -> `MediaRuntimeError`
   - Unavailable or container-incompatible explicit codec -> `CodecUnavailableError`
   - Disallowed GPL encoder (`libx264` while `MEDIA_ALLOW_GPL_CODECS=false`) or GPL binary under `MEDIA_REQUIRE_LGPL=true` -> `MediaLicensePolicyError`
3. **Auto Codec Selection (`resolve_codec_profile`):**
   - `.webm`: `libvpx-vp9` -> `libvpx` -> `libsvtav1` -> `libaom-av1` + `libopus` -> `libvorbis`
   - `.mp4` / `.mov`: `libopenh264` -> `h264_mf` -> `libsvtav1` (only allows `libx264` when `MEDIA_ALLOW_GPL_CODECS=true`) + `aac` -> `libopus`
4. **No Shell Execution:** All subprocess execution remains strict argument-array execution (`shell=False`) with timeout termination.
