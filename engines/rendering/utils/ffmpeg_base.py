"""
UniEraX Creator Engine — Configurable FFmpeg Runtime & Safe Subprocess Service
Safe, non-shell argument-array execution, dynamic binary discovery, build-flag inspection,
and configurable commercial/royalty-free codec selection.
"""

from __future__ import annotations

import asyncio
import logging
import os
import re
import shutil
import subprocess
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

logger = logging.getLogger("unierax.ffmpeg")

_PROC_LOCK = threading.Lock()
_ACTIVE_ASYNC_PROCS: Set[asyncio.subprocess.Process] = set()
_ACTIVE_SYNC_PROCS: Set[subprocess.Popen] = set()

JOB_HARDWARE_ADVISORIES: Dict[str, Dict[str, Any]] = {
    "AI_CLIPPING_PIPELINE": {
        "label": "AI Highlight Detection & Whisper Transcription",
        "min_ram_gb": 8,
        "recommended_cpu_cores": 4,
        "disk_headroom_mb": 1200,
        "notes": "Faster-Whisper int8 quantization runs on CPU; close heavy browsers on 8 GB systems.",
    },
    "VIDEO_COMPOSE": {
        "label": "Multi-Clip Timeline Compose & Reframe Export",
        "min_ram_gb": 6,
        "recommended_cpu_cores": 4,
        "disk_headroom_mb": 500,
        "notes": "VP9 row-mt threaded encoding capped to protect desktop responsiveness.",
    },
    "SCENE_ANIMATION": {
        "label": "Keyframe Motion WebM Export",
        "min_ram_gb": 4,
        "recommended_cpu_cores": 2,
        "disk_headroom_mb": 250,
        "notes": "Use Preview/Low quality mode for faster drafts on 8 GB laptops.",
    },
    "AI_VIDEO_SYNTHESIS": {
        "label": "External / Local ComfyUI Diffusion Video Synthesis",
        "min_ram_gb": 16,
        "recommended_cpu_cores": 8,
        "recommended_vram_gb": 8,
        "disk_headroom_mb": 8000,
        "notes": "8 GB UHD 620 systems cannot run local diffusion weights; use remote APIs or deterministic motion.",
    },
}


def get_hardware_profile() -> Dict[str, Any]:
    """Inspect current CPU/RAM hints cleanly for low-spec thread capping and UI advisories."""
    cpu_count = os.cpu_count() or 4
    total_ram_gb = 8.0
    try:
        import ctypes
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        if os.name == "nt":
            st = MEMORYSTATUSEX()
            st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
                total_ram_gb = round(st.ullTotalPhys / (1024 ** 3), 2)
    except Exception:
        pass
    default_threads = max(2, min(4, cpu_count // 2 if cpu_count >= 4 else cpu_count))
    env_threads = os.getenv("CE_FFMPEG_THREADS", "").strip()
    if env_threads.isdigit() and int(env_threads) >= 1:
        default_threads = min(cpu_count, int(env_threads))
    low_spec = os.getenv("CE_LOW_SPEC_MODE", "").strip() == "1" or total_ram_gb <= 9.0
    return {
        "cpu_logical_cores": cpu_count,
        "total_ram_gb": total_ram_gb,
        "recommended_ffmpeg_threads": default_threads,
        "low_spec_hardware": low_spec,
        "default_quality_preset": os.getenv("CE_ENCODE_QUALITY", "low" if low_spec else "balanced").strip().lower(),
        "advisories": JOB_HARDWARE_ADVISORIES,
    }


def register_sync_process(proc: subprocess.Popen) -> None:
    with _PROC_LOCK:
        _ACTIVE_SYNC_PROCS.add(proc)


def unregister_sync_process(proc: subprocess.Popen) -> None:
    with _PROC_LOCK:
        _ACTIVE_SYNC_PROCS.discard(proc)


async def terminate_all_active_processes() -> int:
    """Terminate all active FFmpeg subprocesses during cancellation or shutdown."""
    killed = 0
    with _PROC_LOCK:
        async_procs = list(_ACTIVE_ASYNC_PROCS)
        sync_procs = list(_ACTIVE_SYNC_PROCS)

    for p in async_procs:
        if p.returncode is None:
            try:
                p.terminate()
                killed += 1
            except Exception:
                pass
    for sp in sync_procs:
        if sp.poll() is None:
            try:
                sp.terminate()
                killed += 1
            except Exception:
                pass
    if killed:
        await asyncio.sleep(0.3)
        for p in async_procs:
            if p.returncode is None:
                try:
                    p.kill()
                except Exception:
                    pass
        for sp in sync_procs:
            if sp.poll() is None:
                try:
                    sp.kill()
                except Exception:
                    pass
    return killed


def cleanup_stale_temp_files(temp_root: Optional[str] = None, max_age_seconds: float = 3600.0) -> int:
    """Clean stale temporary render scratch files (`ce_*`) without touching protected databases."""
    root = temp_root or os.getenv("STORAGE_TEMPORARY", "").strip()
    if not root or not os.path.isdir(root):
        return 0
    now = time.time()
    removed = 0
    protected_names = {"audit_isolated_test.db", "unierax.db", "app.db"}
    for entry in os.scandir(root):
        if entry.name in protected_names or entry.name.endswith((".db", ".db-wal", ".db-shm", ".sqlite")):
            continue
        if not entry.name.startswith("ce_"):
            continue
        try:
            age = now - entry.stat().st_mtime
            if age >= max_age_seconds:
                if entry.is_dir(follow_symlinks=False):
                    shutil.rmtree(entry.path, ignore_errors=True)
                else:
                    os.unlink(entry.path)
                removed += 1
        except OSError:
            pass
    return removed

_GPL_VIDEO_ENCODERS = frozenset({"libx264", "libx264rgb", "libx265", "libxvid", "libxavs2"})
_WEBM_VIDEO_ENCODERS = frozenset({"libvpx-vp9", "libvpx", "libsvtav1", "libaom-av1", "vp8_vaapi", "vp9_vaapi", "vp9_qsv"})
_WEBM_AUDIO_ENCODERS = frozenset({"libopus", "libvorbis", "opus", "vorbis"})


class FFmpegExecutionError(Exception):
    def __init__(self, message: str, returncode: int = -1, stderr: str = ""):
        super().__init__(message)
        self.returncode = returncode
        self.stderr = stderr


class MediaRuntimeError(RuntimeError):
    """Raised when the configured FFmpeg/FFprobe runtime cannot be resolved or inspected."""


class CodecUnavailableError(MediaRuntimeError):
    """Raised when a requested video or audio codec is unavailable or incompatible."""


class MediaLicensePolicyError(MediaRuntimeError):
    """Raised when runtime binary build flags or codec selection violate configured license policy."""


@dataclass(frozen=True)
class MediaRuntimeConfig:
    """Runtime configuration resolved from environment variables or explicit overrides."""

    ffmpeg_path: str = ""
    ffprobe_path: str = ""
    video_codec: str = "auto"
    audio_codec: str = "auto"
    allow_gpl_codecs: bool = False
    require_lgpl: bool = False

    @classmethod
    def from_env(cls) -> "MediaRuntimeConfig":
        """Build a MediaRuntimeConfig snapshot from current process environment."""
        return cls(
            ffmpeg_path=os.getenv("FFMPEG_PATH", "").strip(),
            ffprobe_path=os.getenv("FFPROBE_PATH", "").strip(),
            video_codec=(os.getenv("MEDIA_VIDEO_CODEC") or os.getenv("VIDEO_CODEC") or "auto").strip(),
            audio_codec=(os.getenv("MEDIA_AUDIO_CODEC") or os.getenv("AUDIO_CODEC") or "auto").strip(),
            allow_gpl_codecs=os.getenv("MEDIA_ALLOW_GPL_CODECS", "false").lower() in ("true", "1", "yes"),
            require_lgpl=os.getenv("MEDIA_REQUIRE_LGPL", "false").lower() in ("true", "1", "yes"),
        )


@dataclass(frozen=True)
class MediaRuntimeCapabilities:
    """Inspected capabilities and build-flag license posture for a resolved FFmpeg runtime."""

    ffmpeg_path: str
    ffprobe_path: Optional[str]
    ffmpeg_version: str
    configuration_flags: Tuple[str, ...]
    gpl_enabled: bool
    version3_enabled: bool
    nonfree_enabled: bool
    lgpl_compatible: bool
    license_posture: str
    video_encoders: Tuple[str, ...] = field(default_factory=tuple)
    audio_encoders: Tuple[str, ...] = field(default_factory=tuple)
    video_decoders: Tuple[str, ...] = field(default_factory=tuple)
    audio_decoders: Tuple[str, ...] = field(default_factory=tuple)

    def to_summary(self) -> Dict[str, Any]:
        """Return a safe, path-redacted runtime summary suitable for diagnostics and health checks."""
        return {
            "available": True,
            "ffmpeg_version": self.ffmpeg_version,
            "license_posture": self.license_posture,
            "gpl_enabled": self.gpl_enabled,
            "version3_enabled": self.version3_enabled,
            "nonfree_enabled": self.nonfree_enabled,
            "lgpl_compatible": self.lgpl_compatible,
            "royalty_free_webm_ready": any(c in self.video_encoders for c in ("libvpx-vp9", "libvpx"))
            and any(c in self.audio_encoders for c in ("libopus", "libvorbis")),
            "openh264_ready": "libopenh264" in self.video_encoders,
            "svt_av1_ready": "libsvtav1" in self.video_encoders,
            "video_encoder_count": len(self.video_encoders),
            "audio_encoder_count": len(self.audio_encoders),
        }


@dataclass(frozen=True)
class CodecProfile:
    """Resolved container + video/audio codec argument list for an FFmpeg encode call."""

    container: str
    video_codec: str
    audio_codec: str
    output_args: Tuple[str, ...]


def _resolve_binary(tool_name: str, env_var: str, explicit_override: Optional[str] = None) -> str:
    """Resolve an FFmpeg/FFprobe executable without relying on user-local GPL package paths."""
    configured = (explicit_override if explicit_override is not None else os.getenv(env_var, "")).strip()
    if configured:
        if os.path.isfile(configured):
            return os.path.abspath(configured)
        raise MediaRuntimeError(f"{env_var} points to a missing binary: {configured}")

    discovered = shutil.which(tool_name)
    if discovered:
        return discovered

    exe_suffix = ".exe" if os.name == "nt" else ""
    candidates = [
        os.path.join(r"C:\Program Files\ffmpeg\bin", f"{tool_name}{exe_suffix}"),
        os.path.join(r"C:\ffmpeg\bin", f"{tool_name}{exe_suffix}"),
        f"/usr/local/bin/{tool_name}",
        f"/usr/bin/{tool_name}",
    ]
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate

    raise MediaRuntimeError(
        f"{tool_name} executable not found. Configure {env_var} or install {tool_name} on PATH."
    )


def get_ffmpeg_binary(explicit_path: Optional[str] = None) -> str:
    """Locate the configured ffmpeg executable."""
    return _resolve_binary("ffmpeg", "FFMPEG_PATH", explicit_override=explicit_path)


def get_ffprobe_binary(explicit_path: Optional[str] = None) -> str:
    """Locate the configured ffprobe executable."""
    return _resolve_binary("ffprobe", "FFPROBE_PATH", explicit_override=explicit_path)


def _parse_codec_table(output: str) -> Tuple[Tuple[str, ...], Tuple[str, ...]]:
    """Parse FFmpeg `-encoders` or `-decoders` output into sorted video and audio codec names."""
    video: List[str] = []
    audio: List[str] = []
    line_pattern = re.compile(r"^\s*([VASD\.FXB]{6})\s+([A-Za-z0-9_\-]+)\s+")
    for raw_line in output.splitlines():
        match = line_pattern.match(raw_line)
        if not match:
            continue
        flags, name = match.groups()
        media_kind = flags[0]
        if media_kind == "V":
            video.append(name)
        elif media_kind == "A":
            audio.append(name)
    return tuple(sorted(set(video))), tuple(sorted(set(audio)))


def _run_probe_cli(binary: str, args: List[str]) -> str:
    """Run a quick read-only FFmpeg diagnostic command without shell=True."""
    try:
        proc = subprocess.run(
            [binary, *args],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except OSError as exc:
        raise MediaRuntimeError(f"Failed executing media runtime binary: {exc}") from exc
    except subprocess.TimeoutExpired as exc:
        raise MediaRuntimeError("Timed out querying media runtime capabilities.") from exc

    if proc.returncode != 0:
        raise MediaRuntimeError(
            f"Media runtime inspection failed ({args}) with exit code {proc.returncode}: {proc.stderr.strip()}"
        )
    return proc.stdout


def detect_media_runtime_capabilities(
    config: Optional[MediaRuntimeConfig] = None,
) -> MediaRuntimeCapabilities:
    """Inspect FFmpeg version, compile-time build flags, license posture, and installed codecs."""
    cfg = config or MediaRuntimeConfig.from_env()
    ffmpeg_bin = get_ffmpeg_binary(cfg.ffmpeg_path or None)
    try:
        ffprobe_bin: Optional[str] = get_ffprobe_binary(cfg.ffprobe_path or None)
    except MediaRuntimeError:
        ffprobe_bin = None

    version_out = _run_probe_cli(ffmpeg_bin, ["-version"])
    encoders_out = _run_probe_cli(ffmpeg_bin, ["-hide_banner", "-encoders"])
    decoders_out = _run_probe_cli(ffmpeg_bin, ["-hide_banner", "-decoders"])

    lines = [line.strip() for line in version_out.splitlines() if line.strip()]
    version_line = lines[0] if lines else "unknown"
    version_match = re.match(r"ffmpeg version\s+(\S+)", version_line)
    ffmpeg_version = version_match.group(1) if version_match else version_line

    config_flags: List[str] = []
    for line in lines:
        if line.startswith("configuration:"):
            config_flags = [tok for tok in line.split(":", 1)[1].strip().split() if tok]
            break

    gpl_enabled = "--enable-gpl" in config_flags
    version3_enabled = "--enable-version3" in config_flags
    nonfree_enabled = "--enable-nonfree" in config_flags
    lgpl_compatible = not (gpl_enabled or nonfree_enabled)

    if nonfree_enabled:
        license_posture = "nonfree"
    elif gpl_enabled and version3_enabled:
        license_posture = "gpl_v3"
    elif gpl_enabled:
        license_posture = "gpl"
    else:
        license_posture = "lgpl_compatible"

    v_enc, a_enc = _parse_codec_table(encoders_out)
    v_dec, a_dec = _parse_codec_table(decoders_out)

    caps = MediaRuntimeCapabilities(
        ffmpeg_path=ffmpeg_bin,
        ffprobe_path=ffprobe_bin,
        ffmpeg_version=ffmpeg_version,
        configuration_flags=tuple(config_flags),
        gpl_enabled=gpl_enabled,
        version3_enabled=version3_enabled,
        nonfree_enabled=nonfree_enabled,
        lgpl_compatible=lgpl_compatible,
        license_posture=license_posture,
        video_encoders=v_enc,
        audio_encoders=a_enc,
        video_decoders=v_dec,
        audio_decoders=a_dec,
    )
    if cfg.require_lgpl and not caps.lgpl_compatible:
        raise MediaLicensePolicyError(
            f"MEDIA_REQUIRE_LGPL=true rejected FFmpeg binary with license posture '{caps.license_posture}'."
        )
    return caps


def _openh264_bitrate_for_crf(crf: int, override_bitrate: Optional[str]) -> str:
    if override_bitrate:
        return override_bitrate
    if crf <= 18:
        return "4500k"
    if crf <= 21:
        return "2500k"
    if crf <= 24:
        return "1500k"
    return "1000k"


def resolve_codec_profile(
    output_path: str,
    video_codec: Optional[str] = None,
    audio_codec: Optional[str] = None,
    preset: str = "medium",
    crf: int = 23,
    video_bitrate: Optional[str] = None,
    audio_bitrate: str = "192k",
    config: Optional[MediaRuntimeConfig] = None,
    capabilities: Optional[MediaRuntimeCapabilities] = None,
    quality_preset: Optional[str] = None,
    threads: Optional[int] = None,
) -> CodecProfile:
    """Resolve and validate video/audio codec arguments against runtime capabilities and license rules."""
    cfg = config or MediaRuntimeConfig.from_env()
    caps = capabilities or detect_media_runtime_capabilities(cfg)

    if cfg.require_lgpl and not caps.lgpl_compatible:
        raise MediaLicensePolicyError(
            f"MEDIA_REQUIRE_LGPL=true forbids FFmpeg binary posture '{caps.license_posture}'."
        )

    ext = os.path.splitext(output_path)[1].lower().lstrip(".")
    container = ext or "mp4"

    requested_video = (video_codec or cfg.video_codec or "auto").strip()
    requested_audio = (audio_codec or cfg.audio_codec or "auto").strip()

    if requested_video == "auto":
        if container == "webm":
            candidates = ("libvpx-vp9", "libvpx", "libsvtav1", "libaom-av1")
        else:
            candidates = ("libopenh264", "h264_mf", "libsvtav1")
            if cfg.allow_gpl_codecs:
                candidates = (*candidates, "libx264")
        chosen_video = next((c for c in candidates if c in caps.video_encoders), "")
        if not chosen_video:
            raise CodecUnavailableError(
                f"No permitted auto video codec available for container '.{container}'."
            )
    else:
        if requested_video in _GPL_VIDEO_ENCODERS and not cfg.allow_gpl_codecs:
            raise MediaLicensePolicyError(
                f"Video codec '{requested_video}' requires MEDIA_ALLOW_GPL_CODECS=true."
            )
        if requested_video not in caps.video_encoders:
            raise CodecUnavailableError(
                f"Requested video codec '{requested_video}' is unavailable in configured FFmpeg runtime."
            )
        if container == "webm" and requested_video not in _WEBM_VIDEO_ENCODERS:
            raise CodecUnavailableError(
                f"Video codec '{requested_video}' is incompatible with '.webm' output."
            )
        chosen_video = requested_video

    if requested_audio == "auto":
        if container == "webm":
            audio_candidates = ("libopus", "libvorbis", "opus", "vorbis")
        else:
            audio_candidates = ("aac", "libopus", "aac_mf")
        chosen_audio = next((c for c in audio_candidates if c in caps.audio_encoders), "")
        if not chosen_audio:
            raise CodecUnavailableError(
                f"No permitted auto audio codec available for container '.{container}'."
            )
    else:
        if requested_audio not in caps.audio_encoders:
            raise CodecUnavailableError(
                f"Requested audio codec '{requested_audio}' is unavailable in configured FFmpeg runtime."
            )
        if container == "webm" and requested_audio not in _WEBM_AUDIO_ENCODERS:
            raise CodecUnavailableError(
                f"Audio codec '{requested_audio}' is incompatible with '.webm' output."
            )
        chosen_audio = requested_audio

    hw = get_hardware_profile()
    eff_threads = max(1, min(int(threads or hw["recommended_ffmpeg_threads"]), 8))
    q_mode = (quality_preset or hw["default_quality_preset"] or "balanced").strip().lower()

    args: List[str] = ["-threads", str(eff_threads)]
    if chosen_video == "libopenh264":
        target_br = _openh264_bitrate_for_crf(crf, video_bitrate)
        args.extend(["-c:v", "libopenh264", "-b:v", target_br, "-pix_fmt", "yuv420p"])
    elif chosen_video == "libvpx-vp9":
        vp9_crf = str(min(63, max(15, crf + (12 if q_mode in ("low", "preview") else 8))))
        vp9_deadline = "realtime" if q_mode in ("low", "preview") else "good"
        vp9_cpu_used = "6" if q_mode in ("low", "preview") else ("2" if q_mode == "final" else "5")
        args.extend([
            "-c:v", "libvpx-vp9",
            "-b:v", video_bitrate or "0",
            "-crf", vp9_crf,
            "-row-mt", "1",
            "-deadline", vp9_deadline,
            "-cpu-used", vp9_cpu_used,
            "-pix_fmt", "yuv420p",
        ])
    elif chosen_video == "libvpx":
        args.extend(["-c:v", "libvpx", "-b:v", video_bitrate or "1500k", "-crf", str(crf), "-deadline", "realtime" if q_mode in ("low", "preview") else "good", "-pix_fmt", "yuv420p"])
    elif chosen_video == "libsvtav1":
        svt_crf = str(min(63, max(18, crf + 8)))
        args.extend(["-c:v", "libsvtav1", "-preset", "10" if q_mode in ("low", "preview") else "8", "-crf", svt_crf, "-pix_fmt", "yuv420p"])
    elif chosen_video in _GPL_VIDEO_ENCODERS:
        gpl_preset = "ultrafast" if q_mode in ("low", "preview") else preset
        args.extend(["-c:v", chosen_video, "-preset", gpl_preset, "-crf", str(crf), "-pix_fmt", "yuv420p"])
    else:
        args.extend(["-c:v", chosen_video, "-pix_fmt", "yuv420p"])
        if video_bitrate:
            args.extend(["-b:v", video_bitrate])

    args.extend(["-c:a", chosen_audio, "-b:a", audio_bitrate, "-ar", "48000", "-ac", "2"])

    if container in ("mp4", "m4v", "mov"):
        args.extend(["-movflags", "+faststart"])

    return CodecProfile(
        container=container,
        video_codec=chosen_video,
        audio_codec=chosen_audio,
        output_args=tuple(args),
    )


async def run_async_command(
    cmd: List[str],
    timeout_seconds: float = 300.0,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
    cancel_event: Optional[asyncio.Event] = None,
) -> Tuple[int, str, str]:
    """
    Execute an FFmpeg/FFprobe command asynchronously using argument arrays (NO shell=True).
    Supports cooperative cancellation, process registration for clean shutdown,
    no shell injection, strict timeouts, and real-time stderr/stdout reading.
    """
    if cancel_event is not None and cancel_event.is_set():
        raise asyncio.CancelledError("Command cancelled before start.")

    logger.info("Executing async FFmpeg command: %s", " ".join(cmd[:6]) + ("..." if len(cmd) > 6 else ""))

    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    with _PROC_LOCK:
        _ACTIVE_ASYNC_PROCS.add(process)

    stdout_chunks: List[str] = []
    stderr_chunks: List[str] = []

    async def read_stdout() -> None:
        while True:
            assert process.stdout is not None
            line = await process.stdout.readline()
            if not line:
                break
            decoded = line.decode("utf-8", errors="replace")
            stdout_chunks.append(decoded)
            if progress_callback and "=" in decoded:
                k, _, v = decoded.strip().partition("=")
                progress_callback({k.strip(): v.strip()})

    async def read_stderr() -> None:
        while True:
            assert process.stderr is not None
            line = await process.stderr.readline()
            if not line:
                break
            stderr_chunks.append(line.decode("utf-8", errors="replace"))

    async def _kill_proc() -> None:
        if process.returncode is None:
            try:
                process.terminate()
                await asyncio.sleep(0.35)
                if process.returncode is None:
                    process.kill()
            except Exception as exc:
                logger.warning("Error killing FFmpeg process: %s", exc)

    cancel_task: Optional[asyncio.Task] = None
    run_task = asyncio.gather(read_stdout(), read_stderr(), process.wait())
    if cancel_event is not None:
        cancel_task = asyncio.create_task(cancel_event.wait())

    try:
        if cancel_task is not None:
            done, _ = await asyncio.wait(
                [run_task, cancel_task],
                timeout=timeout_seconds,
                return_when=asyncio.FIRST_COMPLETED,
            )
            if not done:
                run_task.cancel()
                cancel_task.cancel()
                await _kill_proc()
                raise FFmpegExecutionError(f"Process timed out after {timeout_seconds}s", returncode=-9)
            if cancel_task in done and not run_task.done():
                run_task.cancel()
                await _kill_proc()
                raise asyncio.CancelledError("FFmpeg job cancelled by operator.")
            if not cancel_task.done():
                cancel_task.cancel()
            await run_task
        else:
            await asyncio.wait_for(run_task, timeout=timeout_seconds)
    except asyncio.TimeoutError:
        logger.error("FFmpeg process timed out after %s seconds. Terminating...", timeout_seconds)
        await _kill_proc()
        raise FFmpegExecutionError(f"Process timed out after {timeout_seconds}s", returncode=-9)
    except asyncio.CancelledError:
        await _kill_proc()
        raise
    finally:
        if cancel_task is not None and not cancel_task.done():
            cancel_task.cancel()
        with _PROC_LOCK:
            _ACTIVE_ASYNC_PROCS.discard(process)

    returncode = process.returncode if process.returncode is not None else -1
    stdout_str = "".join(stdout_chunks)
    stderr_str = "".join(stderr_chunks)

    if returncode != 0:
        logger.error("FFmpeg command failed with returncode %s: %s", returncode, stderr_str[-500:])
        raise FFmpegExecutionError(
            f"Command failed with exit code {returncode}",
            returncode=returncode,
            stderr=stderr_str,
        )

    return returncode, stdout_str, stderr_str


class CommandResult:
    def __init__(self, returncode: int, stdout: str, stderr: str):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


async def run_ffmpeg(
    args: List[str],
    timeout: float = 300.0,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
) -> CommandResult:
    """Convenience runner that prepends configured ffmpeg binary and returns a CommandResult."""
    binary = get_ffmpeg_binary()
    cmd = [binary] + list(args)
    try:
        rc, out, err = await run_async_command(cmd, timeout_seconds=timeout, progress_callback=progress_callback)
        return CommandResult(rc, out, err)
    except FFmpegExecutionError as exc:
        return CommandResult(exc.returncode, "", exc.stderr)


def evaluate_commercial_media_compliance(
    config: Optional[MediaRuntimeConfig] = None,
) -> Dict[str, Any]:
    """
    Evaluate real runtime binary licensing & codec patent posture (`CB-01`, `CB-02`, `CB-03`).
    Distinguishes open-source copyright flags (`--disable-gpl --disable-nonfree`) from codec patents.
    """
    import importlib.util

    cfg = config or MediaRuntimeConfig.from_env()
    try:
        caps = detect_media_runtime_capabilities(cfg)
    except MediaLicensePolicyError as exc:
        return {
            "compliant_for_commercial_redistribution": False,
            "policy_error": str(exc),
            "ffmpeg_lgpl_compatible": False,
            "royalty_free_codecs_ready": False,
            "required_flags": ["--disable-gpl", "--disable-nonfree", "--enable-shared"],
            "patent_notice": "LGPL compliance covers copyright only; H.264/HEVC/AAC require separate patent review.",
        }

    wheel_alerts: List[Dict[str, Any]] = []
    # Check bundled native media libraries honestly (e.g., PyAV wheels vs OpenCV wheels)
    for mod_name in ("cv2", "av", "ctranslate2"):
        spec = importlib.util.find_spec(mod_name)
        if not spec or not spec.origin:
            continue
        pkg_dir = os.path.dirname(spec.origin)
        sp_root = os.path.dirname(pkg_dir)
        search_dirs = [pkg_dir]
        libs_candidate = os.path.join(sp_root, f"{mod_name}.libs")
        if os.path.isdir(libs_candidate):
            search_dirs.append(libs_candidate)
        gpl_dlls: List[str] = []
        media_dlls: List[str] = []
        for sdir in search_dirs:
            for root_dir, _, files in os.walk(sdir):
                for fn in files:
                    low = fn.lower()
                    if low.endswith((".dll", ".so")) or ".so." in low:
                        media_dlls.append(fn)
                        if any(tok in low for tok in ("x264", "x265", "libxvid")):
                            gpl_dlls.append(fn)
        wheel_alerts.append({
            "package": mod_name,
            "dll_count": len(media_dlls),
            "gpl_codec_dlls_detected": sorted(set(gpl_dlls)),
            "distribution_action": (
                "Exclude optional package or rebuild wheel against LGPL FFmpeg without x264/x265"
                if gpl_dlls
                else "Ship with bundled THIRD_PARTY_NOTICES / upstream LGPL & vendor notices"
            ),
        })

    has_royalty_free_webm = any(c in caps.video_encoders for c in ("libvpx-vp9", "libvpx")) and any(
        c in caps.audio_encoders for c in ("libopus", "libvorbis")
    )
    return {
        "ffmpeg_version": caps.ffmpeg_version,
        "license_posture": caps.license_posture,
        "gpl_enabled": caps.gpl_enabled,
        "nonfree_enabled": caps.nonfree_enabled,
        "lgpl_compatible": caps.lgpl_compatible,
        "allow_gpl_codecs_setting": cfg.allow_gpl_codecs,
        "require_lgpl_setting": cfg.require_lgpl,
        "royalty_free_webm_ready": has_royalty_free_webm,
        "supported_royalty_free_video": [c for c in ("libvpx-vp9", "libvpx", "libsvtav1", "libaom-av1") if c in caps.video_encoders],
        "supported_royalty_free_audio": [c for c in ("libopus", "libvorbis", "opus", "vorbis") if c in caps.audio_encoders],
        "patent_encumbered_available": [c for c in ("libx264", "libx265", "aac", "libopenh264") if c in (*caps.video_encoders, *caps.audio_encoders)],
        "python_wheel_media_dlls": wheel_alerts,
        "compliant_for_commercial_redistribution": caps.lgpl_compatible and not cfg.allow_gpl_codecs,
        "recommended_configure_flags": ["--disable-gpl", "--disable-nonfree", "--enable-shared", "--enable-libvpx", "--enable-libopus", "--enable-libvorbis"],
        "patent_notice": "Open-source LGPL build flags do not grant patent licenses for H.264/HEVC/AAC; default deliverable exports use WebM VP9/Opus pending counsel sign-off.",
    }

