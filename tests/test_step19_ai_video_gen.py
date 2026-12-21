"""
Step 19 Verification — AI Media Generation Studio & Persistent Provider Jobs
Tests honest fail-closed provider inventory, 503 rejection when unconfigured,
and mocked provider lifecycle (submit -> list -> cancel -> status == cancelled).
"""

import asyncio
import uuid

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.intelligence import video_gen_registry


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step19_aivideo.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "SECRET_KEY", "step19-ai-video-gen-test-secret-key-001")
    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine}


def test_step19_provider_honesty_and_mocked_job_lifecycle(isolated_env, monkeypatch):
    asyncio.run(_run_step19(isolated_env, monkeypatch))


async def _run_step19(isolated_env, monkeypatch):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver", timeout=30.0) as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step19_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "AI Producer"},
        )
        assert reg.status_code in (200, 201), reg.text
        headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
        ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

        # 1. Provider status is honest and lists catalog
        st_res = await client.get("/api/v1/video-gen/providers/status", headers=headers)
        assert st_res.status_code == 200, st_res.text
        providers = {p["id"]: p for p in st_res.json()["data"]["providers"]}
        assert "comfyui_local" in providers and "gemini_veo" in providers and "runway_api" in providers

        # 2. Unconfigured cloud provider fails closed (503) instead of faking output
        fail_res = await client.post(
            "/api/v1/video-gen/jobs",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "provider": "runway_api",
                "mode": "text_to_video",
                "prompt": "Sunset over architectural courtyard",
            },
        )
        assert fail_res.status_code == 503

        # 3. Mocked provider lifecycle: submit -> list -> cancel -> cancelled
        async def _mock_submit(**kwargs):
            jid = f"vg_mock_{uuid.uuid4().hex[:8]}"
            rec = {
                "job_id": jid,
                "workspace_id": kwargs["workspace_id"],
                "provider": kwargs["provider"],
                "mode": kwargs["mode"],
                "prompt": kwargs["prompt"],
                "status": "queued",
            }
            video_gen_registry._VIDEO_GEN_JOBS[jid] = rec
            return rec

        monkeypatch.setattr("app.api.v1.endpoints.video_gen.submit_video_generation_job", _mock_submit)

        sub_res = await client.post(
            "/api/v1/video-gen/jobs",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "provider": "comfyui_local",
                "mode": "text_to_video",
                "prompt": "Minimalist studio lighting sweep",
                "aspect_ratio": "16:9",
                "duration_seconds": 5,
            },
        )
        assert sub_res.status_code == 202, sub_res.text
        job_id = sub_res.json()["data"]["job_id"]

        list_res = await client.get(f"/api/v1/video-gen/jobs?workspace_id={ws_id}", headers=headers)
        assert list_res.status_code == 200
        assert any(j["job_id"] == job_id and j["status"] == "queued" for j in list_res.json()["data"])

        can_res = await client.post(f"/api/v1/video-gen/jobs/{job_id}/cancel?workspace_id={ws_id}", headers=headers)
        assert can_res.status_code == 200, can_res.text
        assert can_res.json()["data"]["status"] == "cancelled"
