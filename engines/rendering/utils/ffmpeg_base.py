"""
UniEraX Creator Engine — FFmpeg Base Subprocess Execution Service
Safe, non-shell argument-array execution with resource timeout and cancellation.
"""

import os
import shutil
import asyncio
import subprocess
import logging
from typing import List, Tuple, Optional, Callable, Dict, Any

logger = logging.getLogger("unierax.ffmpeg")

class FFmpegExecutionError(Exception):
    def __init__(self, message: str, returncode: int = -1, stderr: str = ""):
        super().__init__(message)
        self.returncode = returncode
        self.stderr = stderr


def get_ffmpeg_binary() -> str:
    """Locate the ffmpeg binary on the system."""
    binary = shutil.which("ffmpeg")
    if not binary:
        # Common Windows winget / local paths
        candidates = [
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\BtbN.FFmpeg.GPL_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-118437-g3c5d762e5b-win64-gpl\bin\ffmpeg.exe"),
            r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
            r"C:\ffmpeg\bin\ffmpeg.exe"
        ]
        for c in candidates:
            if os.path.isfile(c):
                return c
        raise RuntimeError("FFmpeg executable not found in PATH or standard installation locations.")
    return binary


def get_ffprobe_binary() -> str:
    """Locate the ffprobe binary on the system."""
    binary = shutil.which("ffprobe")
    if not binary:
        candidates = [
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\BtbN.FFmpeg.GPL_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-118437-g3c5d762e5b-win64-gpl\bin\ffprobe.exe"),
            r"C:\Program Files\ffmpeg\bin\ffprobe.exe",
            r"C:\ffmpeg\bin\ffprobe.exe"
        ]
        for c in candidates:
            if os.path.isfile(c):
                return c
        raise RuntimeError("FFprobe executable not found in PATH or standard installation locations.")
    return binary


async def run_async_command(
    cmd: List[str],
    timeout_seconds: float = 300.0,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None
) -> Tuple[int, str, str]:
    """
    Execute an FFmpeg/FFprobe command asynchronously using argument arrays (NO shell=True).
    Ensures secure execution, no shell injection, strict timeouts, and real-time stderr/stdout reading.
    """
    logger.info("Executing async FFmpeg command: %s", " ".join(cmd[:6]) + ("..." if len(cmd) > 6 else ""))

    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    stdout_chunks = []
    stderr_chunks = []

    async def read_stdout():
        while True:
            line = await process.stdout.readline()
            if not line:
                break
            decoded = line.decode("utf-8", errors="replace")
            stdout_chunks.append(decoded)
            if progress_callback and "=" in decoded:
                # Parse progress key=value pairs (from -progress pipe:1)
                k, _, v = decoded.strip().partition("=")
                progress_callback({k.strip(): v.strip()})

    async def read_stderr():
        while True:
            line = await process.stderr.readline()
            if not line:
                break
            stderr_chunks.append(line.decode("utf-8", errors="replace"))

    try:
        await asyncio.wait_for(
            asyncio.gather(read_stdout(), read_stderr(), process.wait()),
            timeout=timeout_seconds
        )
    except asyncio.TimeoutError:
        logger.error("FFmpeg process timed out after %s seconds. Terminating...", timeout_seconds)
        try:
            process.terminate()
            await asyncio.sleep(0.5)
            if process.returncode is None:
                process.kill()
        except Exception as e:
            logger.warning("Error killing timed out process: %s", e)
        raise FFmpegExecutionError(f"Process timed out after {timeout_seconds}s", returncode=-9)

    returncode = process.returncode
    stdout_str = "".join(stdout_chunks)
    stderr_str = "".join(stderr_chunks)

    if returncode != 0:
        logger.error("FFmpeg command failed with returncode %s: %s", returncode, stderr_str[-500:])
        raise FFmpegExecutionError(
            f"Command failed with exit code {returncode}",
            returncode=returncode,
            stderr=stderr_str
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
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None
) -> CommandResult:
    """Convenience runner that prepends ffmpeg binary and returns a CommandResult."""
    binary = get_ffmpeg_binary()
    cmd = [binary] + list(args)
    try:
        rc, out, err = await run_async_command(cmd, timeout_seconds=timeout, progress_callback=progress_callback)
        return CommandResult(rc, out, err)
    except FFmpegExecutionError as e:
        return CommandResult(e.returncode, "", e.stderr)
