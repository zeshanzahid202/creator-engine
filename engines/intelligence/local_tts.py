"""
UniEraX Creator Engine — Local Offline Windows Speech Synthesis (SAPI5)
Provides real PKR 0 offline voiceover WAV generation using Windows installed
System.Speech voices without external cloud credentials or synthetic beeps.
Fails closed on non-Windows environments or missing voices.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import tempfile
import wave
from typing import Any, Dict, List, Optional


def _find_powershell() -> Optional[str]:
    if os.name != "nt":
        return None
    for candidate in ("powershell.exe", "pwsh.exe"):
        found = shutil.which(candidate)
        if found:
            return found
    default_ps = os.path.join(
        os.environ.get("SystemRoot", r"C:\Windows"),
        "System32",
        "WindowsPowerShell",
        "v1.0",
        "powershell.exe",
    )
    return default_ps if os.path.isfile(default_ps) else None


async def list_local_tts_voices() -> List[Dict[str, Any]]:
    """Inspect locally installed Windows SAPI5 voices; returns empty list cleanly if unavailable."""
    ps_bin = _find_powershell()
    if not ps_bin:
        return []

    ps_script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.GetInstalledVoices() | Where-Object { $_.Enabled } | "
        "ForEach-Object { [PSCustomObject]@{ name=$_.VoiceInfo.Name; culture=$_.VoiceInfo.Culture.Name; gender=$_.VoiceInfo.Gender.ToString() } } | "
        "ConvertTo-Json -Compress"
    )
    proc = await asyncio.create_subprocess_exec(
        ps_bin,
        "-NoProfile",
        "-NonInteractive",
        "-InputFormat",
        "None",
        "-Command",
        ps_script,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout_b, _ = await asyncio.wait_for(proc.communicate(), timeout=45.0)
    if proc.returncode != 0:
        return []
    raw = stdout_b.decode("utf-8", errors="replace").strip()
    if not raw:
        return []
    parsed = json.loads(raw)
    if isinstance(parsed, dict):
        parsed = [parsed]
    if not isinstance(parsed, list):
        return []
    return [
        {
            "name": str(v.get("name") or ""),
            "culture": str(v.get("culture") or ""),
            "gender": str(v.get("gender") or ""),
            "engine": "windows_sapi",
        }
        for v in parsed
        if v.get("name")
    ]


async def synthesize_local_tts_wav(
    text: str,
    output_wav_path: str,
    voice_name: Optional[str] = None,
    rate: int = 0,
    volume: int = 100,
) -> Dict[str, Any]:
    """
    Synthesize text into a validated PCM WAV file using local Windows System.Speech.
    Reads text from a temporary UTF-8 file so no shell quoting or injection is possible.
    """
    clean_text = (text or "").strip()
    if not clean_text:
        raise ValueError("Voiceover text cannot be empty.")

    ps_bin = _find_powershell()
    if not ps_bin:
        raise RuntimeError(
            "Offline Windows SAPI TTS requires Windows PowerShell System.Speech (unavailable on this OS)."
        )

    requested_voice = (voice_name or "").strip()
    clamped_rate = max(-10, min(10, int(rate)))
    clamped_volume = max(1, min(100, int(volume)))

    os.makedirs(os.path.dirname(os.path.abspath(output_wav_path)), exist_ok=True)
    fd_txt, txt_path = tempfile.mkstemp(prefix="ce_tts_text_", suffix=".txt")
    fd_ps, ps_path = tempfile.mkstemp(prefix="ce_tts_run_", suffix=".ps1")

    try:
        with os.fdopen(fd_txt, "w", encoding="utf-8") as f_txt:
            f_txt.write(clean_text)

        ps_body = """
param(
  [string]$TextFile,
  [string]$OutWav,
  [string]$VoiceName,
  [int]$Rate,
  [int]$Volume
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
  $installed = @($synth.GetInstalledVoices() | Where-Object { $_.Enabled } | ForEach-Object { $_.VoiceInfo.Name })
  if ($installed.Count -eq 0) { throw 'No enabled Windows SAPI voices installed.' }
  $chosen = $installed[0]
  if ($VoiceName) {
    $matched = $installed | Where-Object { $_.ToLower() -eq $VoiceName.ToLower() } | Select-Object -First 1
    if (-not $matched) { throw "Requested voice '$VoiceName' not installed. Available: $($installed -join ', ')" }
    $chosen = $matched
  }
  $synth.SelectVoice($chosen)
  $synth.Rate = $Rate
  $synth.Volume = $Volume
  $text = [System.IO.File]::ReadAllText($TextFile, [System.Text.Encoding]::UTF8)
  $synth.SetOutputToWaveFile($OutWav)
  $synth.Speak($text)
  $synth.SetOutputToNull()
  [Console]::Out.WriteLine($chosen)
} finally {
  $synth.Dispose()
}
"""
        with os.fdopen(fd_ps, "w", encoding="utf-8") as f_ps:
            f_ps.write(ps_body)

        proc = await asyncio.create_subprocess_exec(
            ps_bin,
            "-NoProfile",
            "-NonInteractive",
            "-InputFormat",
            "None",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            ps_path,
            "-TextFile",
            txt_path,
            "-OutWav",
            os.path.abspath(output_wav_path),
            "-VoiceName",
            requested_voice,
            "-Rate",
            str(clamped_rate),
            "-Volume",
            str(clamped_volume),
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=60.0)
        if proc.returncode != 0:
            err_msg = stderr_b.decode("utf-8", errors="replace").strip()
            if "not installed" in err_msg.lower():
                raise ValueError(err_msg)
            raise RuntimeError(f"Local TTS synthesis failed: {err_msg or f'exit {proc.returncode}'}")
        selected_voice = stdout_b.decode("utf-8", errors="replace").strip().splitlines()[-1] if stdout_b.strip() else (requested_voice or "System.Speech Default")

        if not os.path.isfile(output_wav_path) or os.path.getsize(output_wav_path) < 128:
            raise RuntimeError("Local TTS produced an empty WAV file.")

        with wave.open(output_wav_path, "rb") as wf:
            n_frames = wf.getnframes()
            framerate = wf.getframerate()
            n_channels = wf.getnchannels()
            if n_frames <= 0 or framerate <= 0:
                raise RuntimeError("Local TTS WAV header contains zero audio frames.")
            duration_seconds = round(float(n_frames) / float(framerate), 3)

        return {
            "output_path": output_wav_path,
            "voice_name": selected_voice,
            "rate": clamped_rate,
            "volume": clamped_volume,
            "duration_seconds": duration_seconds,
            "sample_rate": framerate,
            "channels": n_channels,
            "file_size_bytes": os.path.getsize(output_wav_path),
            "engine": "windows_sapi",
        }
    finally:
        for tmp in (txt_path, ps_path):
            if os.path.isfile(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
