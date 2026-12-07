"""
UniEraX Creator Engine — Phase 03 Video Processing Engine Test Suite
Tests real video upload, probing, thumbnail generation, streaming, trimming, reframing, and exports.
"""

import os
import sys
import uuid
import shutil
import asyncio
import subprocess
from datetime import datetime, timezone

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.config.settings import settings
from app.core.auth import hash_password
from app.core.database import AsyncSessionLocal, init_db
from app.api.v1.endpoints.auth import create_jwt
from app.models.identity import Profile, Workspace, WorkspaceMember
from app.models.projects import Project, MediaAsset
from app.models.ai import ProcessingJob
from apps.worker.jobs.job_types import JobType, JobStatus
from apps.worker.services.worker_service import worker_service

def create_test_token(user_id: str, email: str, role: str = "owner") -> str:
    return create_jwt(user_id=user_id, email=email)

async def run_all_tests():
    print("============================================================")
    print("UniEraX Creator Engine — Phase 03 Video Engine Test Suite")
    print("============================================================")

    settings.validate_auth_config()
    await init_db()

    # 1. Create a 3-second synthetic test video inside isolated temporary storage
    temp_dir = os.path.join(settings.STORAGE_TEMPORARY, f"phase3_{uuid.uuid4().hex[:8]}")
    os.makedirs(temp_dir, exist_ok=True)
    sample_mp4 = os.path.join(temp_dir, "test_sample_1280x720.mp4")

    ffmpeg = shutil.which("ffmpeg")
    cmd = [
        ffmpeg, "-y",
        "-f", "lavfi", "-i", "testsrc=duration=3:size=1280x720:rate=30",
        "-f", "lavfi", "-i", "sine=frequency=1000:duration=3",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        sample_mp4
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    print(f"[PREPARE] Generated synthetic video fixture: {sample_mp4} ({os.path.getsize(sample_mp4)} bytes)")

    # 2. Setup user and workspace fixture in DB
    user_id = str(uuid.uuid4())
    ws_id = str(uuid.uuid4())
    proj_id = str(uuid.uuid4())

    async with AsyncSessionLocal() as db:
        user = Profile(
            id=user_id,
            email=f"tester_{user_id[:6]}@unierax.com",
            password_hash=hash_password("Phase3SecurePass123!"),
            is_active=True,
            full_name="Phase 3 Engineer",
            creator_type="video_editor",
            onboarding_completed=True
        )
        ws = Workspace(
            id=ws_id,
            name="Video Testing Lab",
            slug=f"video-testing-{user_id[:6]}",
            owner_id=user_id,
            plan_tier="creator_pro",
            is_personal=True
        )
        member = WorkspaceMember(
            id=str(uuid.uuid4()),
            workspace_id=ws_id,
            user_id=user_id,
            role="owner"
        )
        proj = Project(
            id=proj_id,
            workspace_id=ws_id,
            created_by_id=user_id,
            title="Video Engine Benchmark Project",
            project_type="editor",
            status="draft"
        )
        db.add_all([user, ws, member, proj])
        await db.commit()

    token = create_test_token(user_id=user_id, email=user.email, role="owner")
    headers = {"Authorization": f"Bearer {token}"}

    # Start worker service for processing jobs
    await worker_service.start()

    passed = 0
    total = 0

    def assert_test(cond, title):
        nonlocal passed, total
        total += 1
        if cond:
            print(f"[PASS] {total}. {title}")
            passed += 1
        else:
            print(f"[FAIL] {total}. {title}")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # TEST 1: Reject upload without rights confirmation
        with open(sample_mp4, "rb") as f:
            resp_no_rights = await client.post(
                "/api/v1/media/upload",
                data={"workspace_id": ws_id, "project_id": proj_id, "rights_confirmed": "false"},
                files={"file": ("sample.mp4", f, "video/mp4")},
                headers=headers
            )
        assert_test(resp_no_rights.status_code == 400, "Rejected upload when rights_confirmed is False")

        # TEST 2: Valid video upload
        with open(sample_mp4, "rb") as f:
            resp_upload = await client.post(
                "/api/v1/media/upload",
                data={"workspace_id": ws_id, "project_id": proj_id, "rights_confirmed": "true"},
                files={"file": ("sample.mp4", f, "video/mp4")},
                headers=headers
            )
        assert_test(resp_upload.status_code == 201, "Video upload accepted and queued with 201 Created")
        upload_data = resp_upload.json()["data"]
        asset_id = upload_data["id"]
        assert_test(upload_data["file_name"] == "sample.mp4", "Uploaded asset filename preserved")

        # TEST 3: Wait for worker to finish MEDIA_PROBE
        print("  ... waiting for background worker to probe media and extract thumbnail ...")
        for _ in range(20):
            await asyncio.sleep(0.5)
            check_asset = await client.get(f"/api/v1/media/{asset_id}", headers=headers)
            a_data = check_asset.json()["data"]
            if a_data["status"] == "ready":
                break

        assert_test(a_data["status"] == "ready", "Media asset status transitioned to 'ready'")
        assert_test(a_data["width"] == 1280 and a_data["height"] == 720, f"Metadata resolution extracted accurately ({a_data['width']}x{a_data['height']})")
        assert_test(a_data["aspect_ratio"] == "16:9", f"Aspect ratio extracted accurately ({a_data['aspect_ratio']})")
        assert_test(a_data["duration_seconds"] >= 2.9, f"Duration extracted accurately ({a_data['duration_seconds']}s)")
        assert_test(bool(a_data["thumbnail_path"]), "Poster thumbnail path populated")

        # TEST 4: Thumbnail retrieval endpoint
        resp_thumb = await client.get(f"/api/v1/media/{asset_id}/thumbnail", headers=headers)
        assert_test(resp_thumb.status_code == 200 and resp_thumb.headers.get("content-type") == "image/jpeg", "Served poster thumbnail with image/jpeg content type")

        # TEST 5: HTTP 206 Partial Content range stream
        range_headers = {**headers, "Range": "bytes=0-1023"}
        resp_stream = await client.get(f"/api/v1/media/{asset_id}/stream", headers=range_headers)
        assert_test(resp_stream.status_code == 206, f"Video stream returns HTTP 206 Partial Content (got {resp_stream.status_code})")
        assert_test("bytes 0-1023" in resp_stream.headers.get("content-range", ""), "Content-Range header formatted correctly for video player seeking")

        # TEST 6: Video trimming job submission
        resp_trim = await client.post(
            f"/api/v1/media/{asset_id}/trim",
            json={"start_seconds": 0.5, "end_seconds": 2.0, "accurate": True},
            headers=headers
        )
        assert_test(resp_trim.status_code == 201, "Video trim job submitted with 201 Created")
        trim_job_id = resp_trim.json()["data"]["id"]

        # TEST 7: Wait for trim job completion
        print("  ... waiting for worker to finish trim job ...")
        for _ in range(20):
            await asyncio.sleep(0.5)
            j_resp = await client.get(f"/api/v1/jobs/{trim_job_id}", headers=headers)
            j_data = j_resp.json()["data"]
            if j_data["status"] in ("completed", "failed"):
                break

        assert_test(j_data["status"] == "completed", f"Trim job completed successfully (progress={j_data['progress_percentage']}%)")
        assert_test(j_data["result"] is not None and "export_id" in j_data["result"], "Trim job generated export deliverable")

        # TEST 8: Aspect ratio conversion job submission (to 9:16 vertical)
        resp_reframe = await client.post(
            f"/api/v1/media/{asset_id}/reframe",
            json={"target_aspect": "9:16", "mode": "fit"},
            headers=headers
        )
        assert_test(resp_reframe.status_code == 201, "Aspect ratio conversion to 9:16 queued with 201 Created")
        reframe_job_id = resp_reframe.json()["data"]["id"]

        print("  ... waiting for worker to finish reframe job ...")
        for _ in range(25):
            await asyncio.sleep(0.5)
            rf_resp = await client.get(f"/api/v1/jobs/{reframe_job_id}", headers=headers)
            rf_data = rf_resp.json()["data"]
            if rf_data["status"] in ("completed", "failed"):
                break

        assert_test(rf_data["status"] == "completed", f"Reframe job completed successfully (status: {rf_data['status']})")

        # TEST 9: Final MP4 export job submission
        resp_export = await client.post(
            "/api/v1/exports/",
            json={"media_asset_id": asset_id, "resolution": "720p", "quality": "standard", "target_platform": "tiktok"},
            headers=headers
        )
        assert_test(resp_export.status_code == 201, "Final MP4 export render queued with 201 Created")
        export_job_id = resp_export.json()["data"]["id"]

        print("  ... waiting for worker to finish final export job ...")
        for _ in range(25):
            await asyncio.sleep(0.5)
            exp_job_resp = await client.get(f"/api/v1/jobs/{export_job_id}", headers=headers)
            exp_job_data = exp_job_resp.json()["data"]
            if exp_job_data["status"] in ("completed", "failed"):
                break

        assert_test(exp_job_data["status"] == "completed", "Final export render completed successfully")

        # TEST 10: Authorized export download
        list_exports_resp = await client.get(f"/api/v1/exports/?workspace_id={ws_id}", headers=headers)
        exports_list = list_exports_resp.json()["data"]
        assert_test(len(exports_list) >= 1, f"Exports catalog lists completed deliverables ({len(exports_list)} exports)")
        first_export_id = exports_list[0]["id"]

        download_resp = await client.get(f"/api/v1/exports/{first_export_id}/download", headers=headers)
        assert_test(download_resp.status_code == 200 and download_resp.headers.get("content-type") == "video/mp4", "Authorized export download serves MP4 file with attachment header")

        # TEST 11: Cross-workspace media isolation
        other_user_id = str(uuid.uuid4())
        async with AsyncSessionLocal() as db:
            db.add(Profile(
                id=other_user_id,
                email=f"outsider_{other_user_id[:6]}@other.com",
                password_hash=hash_password("OutsiderPass123!"),
                is_active=True,
                full_name="Outsider User",
            ))
            await db.commit()
        other_token = create_test_token(user_id=other_user_id, email="outsider@other.com", role="viewer")
        other_headers = {"Authorization": f"Bearer {other_token}"}
        cross_resp = await client.get(f"/api/v1/media/{asset_id}", headers=other_headers)
        assert_test(cross_resp.status_code == 403, "Cross-workspace media access rejected with HTTP 403 Forbidden")

        # TEST 12: Safe media asset deletion
        del_resp = await client.delete(f"/api/v1/media/{asset_id}", headers=headers)
        assert_test(del_resp.status_code == 200, "Media asset and files deleted successfully")
        recheck_del = await client.get(f"/api/v1/media/{asset_id}", headers=headers)
        assert_test(recheck_del.status_code == 404, "Deleted asset no longer reachable (HTTP 404 Not Found)")

    await worker_service.stop()
    shutil.rmtree(temp_dir, ignore_errors=True)

    print("============================================================")
    print(f"Results: {passed} Passed, {total - passed} Failed")
    print("============================================================")

    return passed, total


def test_phase3_video_pipeline():
    passed, total = asyncio.run(run_all_tests())
    assert passed == total and total >= 12


if __name__ == "__main__":
    passed, total = asyncio.run(run_all_tests())
    if passed != total:
        sys.exit(1)
