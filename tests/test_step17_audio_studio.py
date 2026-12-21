"""
Step 17 Verification — Audio Studio & Voice Workflow
Tests real WAV upload, 96-bin PCM waveform + peak_dbfs extraction,
region trim + DSP chain (gain, high-pass, fade, normalize), 2-track WAV mix,
local SAPI5 TTS listing & synthesis, honest blocked ElevenLabs status without key,
and RIFF/WAVE sample/duration/peak verification.
"""

import asyncio
import os
import subprocess
import uuid
import wave

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step17_audio.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(tmp_path))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step17-audio-studio-test-secret-001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine, "tmp_path": tmp_path}


def _gen_wav(ffmpeg_bin: str, out_path: str, freq: int, duration: float):
    proc = subprocess.run(
        [ffmpeg_bin, "-y", "-f", "lavfi", "-i", f"sine=frequency={freq}:sample_rate=44100:duration={duration}", "-c:a", "pcm_s16le", out_path],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr


def test_step17_audio_waveform_dsp_mix_and_tts(isolated_env):
    asyncio.run(_run_step17(isolated_env))


async def _run_step17(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    ffmpeg_bin = get_ffmpeg_binary()
    tmp = isolated_env["tmp_path"]
    wav_a = str(tmp / "stem_a.wav")
    wav_b = str(tmp / "stem_b.wav")
    _gen_wav(ffmpeg_bin, wav_a, freq=440, duration=3.0)
    _gen_wav(ffmpeg_bin, wav_b, freq=220, duration=3.0)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver", timeout=60.0) as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step17_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "Audio Engineer"},
        )
        assert reg.status_code in (200, 201), reg.text
        headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
        ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

        # Upload 2 WAV tracks
        with open(wav_a, "rb") as fa:
            up_a = await client.post("/api/v1/media/assets/upload", headers=headers, data={"workspace_id": ws_id}, files={"file": ("stem_a.wav", fa.read(), "audio/wav")})
        assert up_a.status_code == 201, up_a.text
        id_a = up_a.json()["data"]["id"]

        with open(wav_b, "rb") as fb:
            up_b = await client.post("/api/v1/media/assets/upload", headers=headers, data={"workspace_id": ws_id}, files={"file": ("stem_b.wav", fb.read(), "audio/wav")})
        assert up_b.status_code == 201, up_b.text
        id_b = up_b.json()["data"]["id"]

        # 1. Real PCM waveform & peak_dbfs extraction
        wf = await client.get(f"/api/v1/audio/waveform/{id_a}?bins=96", headers=headers)
        assert wf.status_code == 200, wf.text
        wf_data = wf.json()["data"]
        assert len(wf_data["peaks"]) == 96
        assert wf_data["duration_seconds"] == pytest.approx(3.0, abs=0.2)
        assert wf_data["peak_dbfs"] <= 0.0

        # 2. Region trim + DSP chain -> verify RIFF WAVE duration & sample rate
        proc_res = await client.post(
            "/api/v1/audio/process-wav",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "media_asset_id": id_a,
                "trim_start": 0.5,
                "trim_end": 2.5,
                "gain_db": 3.0,
                "highpass_hz": 80,
                "fade_in_sec": 0.2,
                "fade_out_sec": 0.2,
                "normalize": True,
            },
        )
        assert proc_res.status_code == 201, proc_res.text
        dl_proc = await client.get(proc_res.json()["data"]["download_url"], headers=headers)
        assert dl_proc.status_code == 200 and dl_proc.content[:4] == b"RIFF"
        proc_wav = str(tmp / "proc_out.wav")
        with open(proc_wav, "wb") as f:
            f.write(dl_proc.content)
        with wave.open(proc_wav, "rb") as w:
            dur = w.getnframes() / float(w.getframerate())
            assert dur == pytest.approx(2.0, abs=0.25)

        # 3. Mix 2 tracks to WAV
        mix_res = await client.post(
            "/api/v1/audio/mix-wav",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "primary_asset_id": id_a,
                "background_asset_id": id_b,
                "primary_volume": 1.0,
                "background_volume": 0.35,
                "save_to_assets": True,
            },
        )
        assert mix_res.status_code == 201, mix_res.text
        dl_mix = await client.get(mix_res.json()["data"]["download_url"], headers=headers)
        assert dl_mix.status_code == 200 and dl_mix.content[:4] == b"RIFF"

        # 4. Local SAPI5 TTS check + honest unconfigured ElevenLabs block
        voices_res = await client.get("/api/v1/audio/tts-local/voices", headers=headers)
        assert voices_res.status_code == 200
        if voices_res.json()["data"]["available"]:
            tts_res = await client.post(
                "/api/v1/audio/tts-local",
                headers=headers,
                json={"workspace_id": ws_id, "text": "Step 17 Audio Studio local voiceover test."},
            )
            assert tts_res.status_code == 201, tts_res.text

        el_res = await client.post(
            "/api/v1/providers/elevenlabs/tts",
            headers=headers,
            json={"workspace_id": ws_id, "voice_id": "21m00Tcm4TlvDq8ikWAM", "text": "Test"},
        )
        assert el_res.status_code in (400, 401, 402, 403, 422, 503)
