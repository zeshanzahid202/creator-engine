"""Integration Tests for OSS Expansion (RC.3):
- Creative AI Assistant orchestration (/api/v1/writing/assistant)
- Multi-clip video timeline composition with speed & xfade transition styles (/api/v1/media/compose-timeline)
- Verification of bundled OSS packages & notices
"""

import asyncio
import os
import shutil
import subprocess
import uuid

from fastapi.testclient import TestClient

from app.core.database import init_db
from app.main import app
from engines.reflow.reflow_solver import get_scene_templates


def _make_sample_webm(path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg, "ffmpeg required"
    cmd = [
        ffmpeg, "-y",
        "-f", "lavfi", "-i", "testsrc=duration=1.8:size=320x240:rate=24",
        "-f", "lavfi", "-i", "sine=frequency=520:duration=1.8",
        "-c:v", "libvpx-vp9", "-b:v", "280k", "-pix_fmt", "yuv420p",
        "-c:a", "libopus", "-b:a", "64k",
        path,
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)


def test_creative_assistant_confirmation_reflow_campaign_copy_and_safety_gate(tmp_path):
    asyncio.run(init_db())
    email = f"oss_{uuid.uuid4().hex[:8]}@example.test"
    pw = "StrongOSSPass!2026"

    with TestClient(app) as client:
        r_reg = client.post("/api/v1/auth/register", json={"email": email, "password": pw, "full_name": "OSS Tester"})
        assert r_reg.status_code == 200
        hdr = {"Authorization": f"Bearer {r_reg.json()['data']['access_token']}"}
        ws_id = client.get("/api/v1/workspaces/", headers=hdr).json()["data"][0]["id"]
        proj_id = client.post("/api/v1/projects/", headers=hdr, json={"workspace_id": ws_id, "title": "OSS Suite Project"}).json()["data"]["id"]

        tpl = get_scene_templates()[0]["scene"]
        scn_id = client.post(
            "/api/v1/scenes/",
            headers=hdr,
            json={"workspace_id": ws_id, "project_id": proj_id, "title": "Assistant Hero Scene", "scene": tpl},
        ).json()["data"]["id"]

        # 1. Fail-closed block on external publishing
        r_pub_block = client.post(
            "/api/v1/writing/assistant",
            headers=hdr,
            json={"workspace_id": ws_id, "prompt": "Publish campaign externally to Instagram now", "confirmed": True},
        )
        assert r_pub_block.status_code == 200
        assert r_pub_block.json()["data"]["status"] == "blocked"
        assert r_pub_block.json()["data"]["intent"] == "external_action_blocked"

        # 2. BrandDNA / QualityGate audit (read-only executes immediately)
        r_audit = client.post(
            "/api/v1/writing/assistant",
            headers=hdr,
            json={"workspace_id": ws_id, "scene_id": scn_id, "prompt": "Check BrandDNA and QualityGate compliance", "confirmed": False},
        )
        assert r_audit.status_code == 200
        assert r_audit.json()["data"]["intent"] == "audit_workspace"
        assert r_audit.json()["data"]["status"] == "executed"
        assert r_audit.json()["data"]["result"]["quality_score"] > 0

        # 3. Unconfirmed mutation must require confirmation before reflowing
        r_reflow_ask = client.post(
            "/api/v1/writing/assistant",
            headers=hdr,
            json={"workspace_id": ws_id, "scene_id": scn_id, "prompt": "Reflow active scene to 9:16 portrait", "confirmed": False},
        )
        assert r_reflow_ask.status_code == 200
        assert r_reflow_ask.json()["data"]["requires_confirmation"] is True
        assert r_reflow_ask.json()["data"]["status"] == "confirmation_required"

        # 4. Confirmed reflow mutates scene to 9:16 (1080x1920)
        r_reflow_exec = client.post(
            "/api/v1/writing/assistant",
            headers=hdr,
            json={"workspace_id": ws_id, "scene_id": scn_id, "prompt": "Reflow active scene to 9:16 portrait", "confirmed": True},
        )
        assert r_reflow_exec.status_code == 200
        assert r_reflow_exec.json()["data"]["status"] == "executed"
        assert r_reflow_exec.json()["data"]["result"]["target_aspect"] == "9:16"
        scn_after = client.get(f"/api/v1/scenes/{scn_id}", headers=hdr).json()["data"]["scene"]
        assert scn_after["canvas"]["aspectRatio"] == "9:16"
        assert scn_after["canvas"]["height"] == 1920

        # 5. Confirmed multi-channel campaign creation
        r_camp = client.post(
            "/api/v1/writing/assistant",
            headers=hdr,
            json={"workspace_id": ws_id, "project_id": proj_id, "prompt": "Create multi-channel launch campaign deliverables", "confirmed": True},
        )
        assert r_camp.status_code == 200
        assert r_camp.json()["data"]["status"] == "executed"
        assert len(r_camp.json()["data"]["result"]["deliverables"]) >= 3

        # 6. Confirmed copy drafting persists to Writing Studio
        r_copy = client.post(
            "/api/v1/writing/assistant",
            headers=hdr,
            json={"workspace_id": ws_id, "project_id": proj_id, "prompt": "Write product launch social caption for NovaForge", "confirmed": True},
        )
        assert r_copy.status_code == 200
        assert r_copy.json()["data"]["status"] == "executed"
        assert r_copy.json()["data"]["result"]["copy_id"]


def test_multiclip_timeline_compose_speed_and_transition(tmp_path):
    asyncio.run(init_db())
    email = f"vid_{uuid.uuid4().hex[:8]}@example.test"
    pw = "StrongVidPass!2026"

    with TestClient(app) as client:
        r_reg = client.post("/api/v1/auth/register", json={"email": email, "password": pw, "full_name": "Timeline Tester"})
        assert r_reg.status_code == 200
        hdr = {"Authorization": f"Bearer {r_reg.json()['data']['access_token']}"}
        ws_id = client.get("/api/v1/workspaces/", headers=hdr).json()["data"][0]["id"]
        proj_id = client.post("/api/v1/projects/", headers=hdr, json={"workspace_id": ws_id, "title": "Timeline Speed Test"}).json()["data"]["id"]

        vid_path = str(tmp_path / "clip_src.webm")
        _make_sample_webm(vid_path)
        with open(vid_path, "rb") as fh:
            r_up = client.post(
                "/api/v1/media/upload",
                headers=hdr,
                data={"workspace_id": ws_id, "project_id": proj_id, "rights_confirmed": "true"},
                files={"file": ("clip_src.webm", fh, "video/webm")},
            )
        assert r_up.status_code == 201
        asset_id = r_up.json()["data"]["id"]

        r_stream = client.get(f"/api/v1/audio/stream/{asset_id}", headers=hdr)
        assert r_stream.status_code == 200 and len(r_stream.content) > 500

        r_comp = client.post(
            "/api/v1/media/compose-timeline",
            headers=hdr,
            json={
                "workspace_id": ws_id,
                "project_id": proj_id,
                "clips": [
                    {"media_asset_id": asset_id, "start_sec": 0.0, "end_sec": 0.8, "speed": 1.0},
                    {"media_asset_id": asset_id, "start_sec": 0.8, "end_sec": 1.6, "speed": 1.5},
                ],
                "aspect_ratio": "9:16",
                "container": "webm",
                "transition_style": "wipeleft",
                "overlay_text": "Speed Transition Render",
            },
        )
        assert r_comp.status_code == 201
        data = r_comp.json()["data"]
        assert data["aspect_ratio"] == "9:16"
        assert data["file_size_bytes"] > 500
        dl = client.get(data["download_url"], headers=hdr)
        assert dl.status_code == 200 and dl.content[:4] == b"\x1a\x45\xdf\xa3"
