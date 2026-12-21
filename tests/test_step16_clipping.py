"""
Step 16 Verification — Clipping, Transcript & Intelligent Reframe
Tests honest offline Whisper readiness (never fakes transcripts), PySceneDetect
scene inspection, DB-backed TranscriptSegment edit/reopen persistence,
>=3 approved ClipCandidate batch export across 9:16/1:1/16:9 with active reframe
and burned captions, and ffprobe verification of every extracted clip in the ZIP.
"""

import asyncio
import io
import json
import subprocess
import uuid
import zipfile

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from app.models.ai import ClipCandidate, Transcript, TranscriptSegment
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary, get_ffprobe_binary


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step16_clipping.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(tmp_path))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step16-clipping-test-secret-key-001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine, "session_factory": session_factory, "tmp_path": tmp_path}


def _gen_multiscene_webm(ffmpeg_bin: str, out_path: str):
    # 5.0s WebM with video + audio
    cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24:duration=5.0",
        "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=5.0",
        "-c:v", "libvpx", "-b:v", "400k",
        "-c:a", "libvorbis", "-shortest",
        out_path,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr


def test_step16_clipping_transcript_and_batch_reframe(isolated_env):
    asyncio.run(_run_step16(isolated_env))


async def _run_step16(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    ffmpeg_bin = get_ffmpeg_binary()
    ffprobe_bin = get_ffprobe_binary()
    tmp = isolated_env["tmp_path"]
    src_webm = str(tmp / "long_talk.webm")
    _gen_multiscene_webm(ffmpeg_bin, src_webm)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver", timeout=120.0) as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step16_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "Clipper"},
        )
        assert reg.status_code in (200, 201), reg.text
        headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
        ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

        with open(src_webm, "rb") as fh:
            up = await client.post(
                "/api/v1/media/upload",
                headers=headers,
                data={"workspace_id": ws_id, "rights_confirmed": "true"},
                files={"file": ("long_talk.webm", fh.read(), "video/webm")},
            )
        assert up.status_code == 201, up.text
        asset_id = up.json()["data"]["id"]

        # 1. Inspect scenes & honest offline transcription readiness
        insp = await client.post(
            "/api/v1/clipping/inspect-scenes",
            headers=headers,
            json={"media_asset_id": asset_id, "run_transcription": True},
        )
        assert insp.status_code == 200, insp.text
        insp_data = insp.json()
        assert insp_data["duration_seconds"] >= 4.5
        assert len(insp_data["scenes"]) >= 1
        assert insp_data["transcript_status"] in ("ready", "unavailable_offline")

        # 2. Seed DB Transcript + Segments + >=3 ClipCandidates, edit segment & reopen
        async with isolated_env["session_factory"]() as db:
            trans_id = str(uuid.uuid4())
            seg_id = str(uuid.uuid4())
            db.add(Transcript(id=trans_id, media_asset_id=asset_id, language="en", full_text="Initial speech line"))
            db.add(TranscriptSegment(id=seg_id, transcript_id=trans_id, start_time=0.0, end_time=2.0, text="Initial speech line"))
            cand_ids = [str(uuid.uuid4()) for _ in range(3)]
            for idx, cid in enumerate(cand_ids):
                db.add(
                    ClipCandidate(
                        id=cid,
                        media_asset_id=asset_id,
                        workspace_id=ws_id,
                        title=f"Candidate {idx + 1}",
                        start_time=float(idx),
                        end_time=float(idx) + 1.5,
                        hook_text=f"Hook {idx + 1}",
                        topic_summary="Scene boundary highlight",
                        reasoning="Deterministic scene & duration score",
                        viral_score=80.0 - idx * 5.0,
                        status="pending",
                    )
                )
            await db.commit()

        # Edit segment and reopen via GET
        upd_seg = await client.put(
            f"/api/v1/clipping/transcript/segments/{seg_id}",
            headers=headers,
            json={"text": "Edited Step 16 Transcript Segment"},
        )
        assert upd_seg.status_code == 200, upd_seg.text

        reopen_tr = await client.get(f"/api/v1/clipping/transcript/{asset_id}", headers=headers)
        assert reopen_tr.status_code == 200, reopen_tr.text
        assert reopen_tr.json()["segments"][0]["text"] == "Edited Step 16 Transcript Segment"

        # Approve >= 3 candidates
        for cid in cand_ids:
            app_res = await client.post(f"/api/v1/clipping/candidates/{cid}/approve", headers=headers)
            assert app_res.status_code == 200, app_res.text

        # 3. Batch-export 3 reframed clips (9:16, 1:1, 16:9) with burned captions & SRT/ASS
        srt = (
            "1\n00:00:00,000 --> 00:00:01,500\nEdited Step 16 Transcript Segment\n\n"
            "2\n00:00:01,500 --> 00:00:03,500\nActive Smart Reframe Clip\n"
        )
        batch_res = await client.post(
            "/api/v1/clipping/batch-export",
            headers=headers,
            json={
                "media_asset_id": asset_id,
                "captions_srt": srt,
                "reframe_mode": "active",
                "burn_captions": True,
                "caption_preset": "viral_karaoke",
                "clips": [
                    {"title": "Hook Vertical", "start_sec": 0.0, "end_sec": 1.5, "aspect_ratio": "9:16", "overlay_text": "Hook 1"},
                    {"title": "Hook Square", "start_sec": 1.0, "end_sec": 2.5, "aspect_ratio": "1:1", "overlay_text": "Hook 2"},
                    {"title": "Hook Wide", "start_sec": 2.0, "end_sec": 3.5, "aspect_ratio": "16:9", "overlay_text": "Hook 3"},
                ],
            },
        )
        assert batch_res.status_code == 201, batch_res.text
        bdata = batch_res.json()
        assert bdata["clips_count"] == 3

        dl_zip = await client.get(bdata["download_url"], headers=headers)
        assert dl_zip.status_code == 200
        assert dl_zip.content[:4] == b"PK\x03\x04"

        expected_dims = {"9x16": (720, 1280), "1x1": (720, 720), "16x9": (1280, 720)}
        with zipfile.ZipFile(io.BytesIO(dl_zip.content), "r") as zf:
            names = zf.namelist()
            assert "captions.srt" in names and "captions.ass" in names
            webm_names = [n for n in names if n.endswith(".webm")]
            assert len(webm_names) == 3
            for wname in webm_names:
                extracted = str(tmp / wname)
                with open(extracted, "wb") as out_f:
                    out_f.write(zf.read(wname))
                probe = subprocess.run(
                    [ffprobe_bin, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", extracted],
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                assert probe.returncode == 0
                pjson = json.loads(probe.stdout)
                v = [s for s in pjson["streams"] if s["codec_type"] == "video"][0]
                assert float(pjson["format"]["duration"]) >= 1.0
                for tag, (ew, eh) in expected_dims.items():
                    if tag in wname:
                        assert int(v["width"]) == ew and int(v["height"]) == eh
