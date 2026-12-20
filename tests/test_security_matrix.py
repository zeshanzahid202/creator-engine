"""Comprehensive Day 3 Security, Authentication, Tenant Isolation & Brand Studio Verification Suite."""

import asyncio
import base64
import hashlib
import hmac
import json
import os
import shutil
import sqlite3
import struct
import subprocess
import time
import urllib.error
import urllib.request
import uuid
import zlib

import httpx
import jwt
import pytest

from app.config.settings import settings
from app.core.auth import check_permission, hash_password, verify_jwt_token, verify_password
from app.core.database import AsyncSessionLocal, init_db
from app.core.storage_security import resolve_safe_storage_path
from app.main import app
from app.models.ai import ClipCandidate, ProcessingJob, Transcript, TranscriptSegment
from app.models.business import Notification
from app.models.editing import Export
from app.models.identity import Profile, Workspace, WorkspaceMember
from app.models.projects import MediaAsset, Project
from apps.worker.handlers.media_probe_handler import MediaProbeHandler
from engines.transcription import TranscriptionEngine, TranscriptionUnavailableError
from engines.transcription.providers.fallback_provider import DeterministicFallbackProvider


def _make_synthetic_mp4(dest: str) -> bytes:
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg, "ffmpeg must be available on PATH"
    cmd = [
        ffmpeg, "-y",
        "-f", "lavfi", "-i", "testsrc=duration=2:size=640x360:rate=24",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "96k",
        dest,
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    with open(dest, "rb") as f:
        return f.read()


def _make_png(width: int, height: int, rgb=(30, 64, 175)) -> bytes:
    raw_row = b"\x00" + bytes(rgb) * width
    compressed = zlib.compress(raw_row * height, level=1)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )


def _sign_hs256(payload: dict, secret: str, alg: str = "HS256") -> str:
    def b64url(b: bytes) -> str:
        return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")

    h = b64url(json.dumps({"alg": alg, "typ": "JWT"}, separators=(",", ":")).encode())
    p = b64url(json.dumps(payload, separators=(",", ":")).encode())
    if alg == "none":
        return f"{h}.{p}."
    sig = hmac.new(secret.encode(), f"{h}.{p}".encode(), hashlib.sha256).digest()
    return f"{h}.{p}.{b64url(sig)}"


def test_auth_and_jwt_security_matrix(monkeypatch):
    async def _run():
        await init_db()
        email = f"auth_sec_{uuid.uuid4().hex[:8]}@example.test"
        pw = "StrongSecPass!2026"

        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            # 1. Missing credentials rejected
            for ep in ("/api/v1/auth/me", "/api/v1/workspaces/", "/api/v1/notifications/"):
                r = await client.get(ep)
                assert r.status_code == 401, f"{ep} allowed unauthenticated access ({r.status_code})"

            # 2. Register with Argon2id password hashing
            r_reg = await client.post("/api/v1/auth/register", json={
                "email": email,
                "password": pw,
                "full_name": "Auth Security Tester",
            })
            assert r_reg.status_code == 200
            token = r_reg.json()["data"]["access_token"]
            user_id = r_reg.json()["data"]["user_id"]

            # Verify stored hash is Argon2id
            async with AsyncSessionLocal() as db:
                from sqlalchemy import select
                prof = (await db.execute(select(Profile).where(Profile.id == user_id))).scalar_one()
                assert prof.password_hash and prof.password_hash.startswith("$argon2id$")
                assert verify_password(pw, prof.password_hash) is True

            # 3. Correct credentials succeed
            r_ok = await client.post("/api/v1/auth/login", json={"email": email, "password": pw})
            assert r_ok.status_code == 200
            live_token = r_ok.json()["data"]["access_token"]

            r_me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {live_token}"})
            assert r_me.status_code == 200 and r_me.json()["data"]["id"] == user_id

            # 4. Incorrect password rejected & unknown email creates 0 users
            r_bad_pw = await client.post("/api/v1/auth/login", json={"email": email, "password": "WrongPassword!999"})
            assert r_bad_pw.status_code == 401

            ghost_email = f"ghost_{uuid.uuid4().hex[:8]}@example.test"
            r_ghost = await client.post("/api/v1/auth/login", json={"email": ghost_email, "password": pw})
            assert r_ghost.status_code == 401
            async with AsyncSessionLocal() as db:
                from sqlalchemy import select
                assert (await db.execute(select(Profile).where(Profile.email == ghost_email))).scalar_one_or_none() is None

            # 5. Legacy passwordless account cannot log in without password reset
            legacy_email = f"legacy_{uuid.uuid4().hex[:8]}@example.test"
            async with AsyncSessionLocal() as db:
                db.add(Profile(id=str(uuid.uuid4()), email=legacy_email, password_hash=None, is_active=True))
                await db.commit()
            assert (await client.post("/api/v1/auth/login", json={"email": legacy_email, "password": pw})).status_code == 401

            # 6. Forged, unsigned, expired, unexpected alg, invalid signature JWTs rejected
            now = int(time.time())
            claims = {
                "sub": user_id, "email": email, "jti": str(uuid.uuid4()),
                "exp": now + 600, "iat": now, "iss": settings.AUTH_ISSUER, "aud": settings.AUTH_AUDIENCE,
            }
            forged = jwt.encode(claims, "wrong-secret-key-0123456789abcdef012345", algorithm="HS256")
            unsigned = _sign_hs256(claims, settings.SECRET_KEY, alg="none")
            expired = jwt.encode({**claims, "exp": now - 60}, settings.SECRET_KEY, algorithm="HS256")
            wrong_alg = jwt.encode(claims, settings.SECRET_KEY, algorithm="HS512")
            tampered_sig = live_token[:-4] + ("aaaa" if not live_token.endswith("aaaa") else "bbbb")

            for bad_tok in (forged, unsigned, expired, wrong_alg, tampered_sig):
                r_bad = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {bad_tok}"})
                assert r_bad.status_code == 401

            # 7. Token revocation via /logout
            r_logout = await client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {live_token}"})
            assert r_logout.status_code == 200
            r_revoked = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {live_token}"})
            assert r_revoked.status_code == 401

            # 8. Auth rate limiting (429)
            monkeypatch.setattr(settings, "AUTH_RATE_LIMIT_PER_MINUTE", 2)
            rl_email = f"rl_{uuid.uuid4().hex[:8]}@example.test"
            await client.post("/api/v1/auth/login", json={"email": rl_email, "password": "x"})
            await client.post("/api/v1/auth/login", json={"email": rl_email, "password": "x"})
            r_429 = await client.post("/api/v1/auth/login", json={"email": rl_email, "password": "x"})
            assert r_429.status_code == 429

            # 9. Missing/weak secret fails closed
            monkeypatch.setenv("SECRET_KEY", "0123456789abcdef0123456789abcdef")
            monkeypatch.setattr(settings, "SECRET_KEY", "0123456789abcdef0123456789abcdef")
            with pytest.raises(RuntimeError):
                settings.validate_auth_config()
            r_misconf = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
            assert r_misconf.status_code == 500

    asyncio.run(_run())


def test_tenant_isolation_clipping_media_projects_notifications_and_rbac(monkeypatch):
    async def _run():
        await init_db()
        sample_mp4_path = os.path.join(settings.STORAGE_TEMPORARY, f"sec_sample_{uuid.uuid4().hex[:6]}.mp4")
        sample_bytes = _make_synthetic_mp4(sample_mp4_path)

        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            # Register Tenant A (Owner), Tenant A Viewer, Tenant B (Owner)
            a_email = f"tenanta_{uuid.uuid4().hex[:6]}@example.test"
            v_email = f"viewera_{uuid.uuid4().hex[:6]}@example.test"
            b_email = f"tenantb_{uuid.uuid4().hex[:6]}@example.test"
            pw = "TenantSecurePass!2026"

            ra = await client.post("/api/v1/auth/register", json={"email": a_email, "password": pw})
            rv = await client.post("/api/v1/auth/register", json={"email": v_email, "password": pw})
            rb = await client.post("/api/v1/auth/register", json={"email": b_email, "password": pw})
            assert ra.status_code == 200 and rv.status_code == 200 and rb.status_code == 200

            tok_a, uid_a = ra.json()["data"]["access_token"], ra.json()["data"]["user_id"]
            tok_v, uid_v = rv.json()["data"]["access_token"], rv.json()["data"]["user_id"]
            tok_b, uid_b = rb.json()["data"]["access_token"], rb.json()["data"]["user_id"]
            hdr_a = {"Authorization": f"Bearer {tok_a}"}
            hdr_v = {"Authorization": f"Bearer {tok_v}"}
            hdr_b = {"Authorization": f"Bearer {tok_b}"}

            # Privilege escalation checks
            assert check_permission("co-owner-spoof", "workspace:delete") is False
            r_ws_a = await client.post("/api/v1/workspaces/", json={"name": "WS A", "plan_tier": "agency"}, headers=hdr_a)
            assert r_ws_a.status_code == 201 and r_ws_a.json()["data"]["plan_tier"] == "free"
            ws_a = r_ws_a.json()["data"]["id"]

            r_ws_b = await client.post("/api/v1/workspaces/", json={"name": "WS B"}, headers=hdr_b)
            assert r_ws_b.status_code == 201
            ws_b = r_ws_b.json()["data"]["id"]

            # Block assigning 'owner' via member endpoint & add viewer cleanly
            assert (await client.post(f"/api/v1/workspaces/{ws_a}/members", json={"email": v_email, "role": "owner"}, headers=hdr_a)).status_code == 422
            assert (await client.post(f"/api/v1/workspaces/{ws_a}/members", json={"email": v_email, "role": "viewer"}, headers=hdr_a)).status_code == 200

            # Viewer cannot create projects or upload media
            assert (await client.post("/api/v1/projects/", json={"workspace_id": ws_a, "title": "Nope"}, headers=hdr_v)).status_code == 403

            # Owner A & B create projects
            r_pa = await client.post("/api/v1/projects/", json={"workspace_id": ws_a, "title": "Proj A"}, headers=hdr_a)
            r_pb = await client.post("/api/v1/projects/", json={"workspace_id": ws_b, "title": "Proj B"}, headers=hdr_b)
            assert r_pa.status_code == 201 and r_pb.status_code == 201
            proj_a, proj_b = r_pa.json()["data"]["id"], r_pb.json()["data"]["id"]
            assert r_pa.json()["data"]["thumbnail_url"] is None  # Unsplash URL purged

            # Tenant A cannot read/modify/delete Tenant B workspace or project
            assert (await client.get(f"/api/v1/workspaces/{ws_b}", headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/workspaces/{ws_b}/members", headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/projects/{proj_b}", headers=hdr_a)).status_code == 403
            assert (await client.patch(f"/api/v1/projects/{proj_b}", json={"title": "Hijacked"}, headers=hdr_a)).status_code == 403
            assert (await client.delete(f"/api/v1/projects/{proj_b}", headers=hdr_a)).status_code == 403

            # Unsupported disguised EXE upload rejected before disk write
            r_exe = await client.post(
                "/api/v1/media/upload",
                data={"workspace_id": ws_b, "project_id": proj_b, "rights_confirmed": "true"},
                files={"file": ("malware.mp4", b"MZ\x90\x00" + b"X" * 100, "video/mp4")},
                headers=hdr_b,
            )
            assert r_exe.status_code == 400

            # Cross-workspace project linkage rejected
            r_cross_link = await client.post(
                "/api/v1/media/upload",
                data={"workspace_id": ws_b, "project_id": proj_a, "rights_confirmed": "true"},
                files={"file": ("sample.mp4", sample_bytes, "video/mp4")},
                headers=hdr_b,
            )
            assert r_cross_link.status_code == 403

            # Oversized upload rejected
            import app.api.v1.endpoints.media_and_jobs as mj
            monkeypatch.setattr(mj, "MAX_FILE_SIZE_BYTES", 512)
            r_big = await client.post(
                "/api/v1/media/upload",
                data={"workspace_id": ws_b, "project_id": proj_b, "rights_confirmed": "true"},
                files={"file": ("big.mp4", sample_bytes, "video/mp4")},
                headers=hdr_b,
            )
            assert r_big.status_code == 413
            monkeypatch.setattr(mj, "MAX_FILE_SIZE_BYTES", 500 * 1024 * 1024)

            # Valid upload by Tenant B
            r_up = await client.post(
                "/api/v1/media/upload",
                data={"workspace_id": ws_b, "project_id": proj_b, "rights_confirmed": "true"},
                files={"file": ("../../evil_name.mp4", sample_bytes, "video/mp4")},
                headers=hdr_b,
            )
            assert r_up.status_code == 201
            asset_b = r_up.json()["data"]["id"]
            assert r_up.json()["data"]["file_name"] == "evil_name.mp4"

            # Seed thumbnail, export, transcript, segment, clipping candidate, and notifications for Tenant B
            prev_dir_b = os.path.join(settings.STORAGE_PREVIEWS, ws_b, asset_b)
            os.makedirs(prev_dir_b, exist_ok=True)
            thumb_b = os.path.join(prev_dir_b, "thumb.jpg")
            preview_b = os.path.join(prev_dir_b, "clip1.mp4")
            with open(thumb_b, "wb") as f:
                f.write(b"\xff\xd8\xff\xe0" + b"\x00" * 64)
            with open(preview_b, "wb") as f:
                f.write(sample_bytes)

            exp_dir_b = os.path.join(settings.STORAGE_EXPORTS, ws_b, asset_b)
            os.makedirs(exp_dir_b, exist_ok=True)
            exp_path_b = os.path.join(exp_dir_b, "out_b.mp4")
            with open(exp_path_b, "wb") as f:
                f.write(sample_bytes)

            trans_id, seg_id, cand_id, job_b, exp_b = (str(uuid.uuid4()) for _ in range(5))
            notif_b, notif_a = str(uuid.uuid4()), str(uuid.uuid4())

            async with AsyncSessionLocal() as db:
                from sqlalchemy import select
                ma = (await db.execute(select(MediaAsset).where(MediaAsset.id == asset_b))).scalar_one()
                ma.thumbnail_path = thumb_b
                db.add(Export(
                    id=exp_b, workspace_id=ws_b, project_id=proj_b,
                    file_name="out_b.mp4", file_path=exp_path_b,
                    file_size_bytes=len(sample_bytes), target_platform="tiktok",
                ))
                db.add(ProcessingJob(
                    id=job_b, workspace_id=ws_b, project_id=proj_b,
                    media_asset_id=asset_b, job_type="AI_CLIPPING_PIPELINE", status="queued",
                ))
                db.add(Transcript(id=trans_id, project_id=proj_b, media_asset_id=asset_b, workspace_id=ws_b, full_text="Hello world"))
                db.add(TranscriptSegment(id=seg_id, transcript_id=trans_id, start_time=0.0, end_time=1.5, text="Hello world"))
                db.add(ClipCandidate(
                    id=cand_id, project_id=proj_b, media_asset_id=asset_b, workspace_id=ws_b,
                    title="Clip 1", start_time=0.0, end_time=1.5, hook_text="Hook", preview_path=preview_b,
                ))
                db.add(Notification(id=notif_b, user_id=uid_b, workspace_id=ws_b, title="Render Done", message="Ready"))
                await db.commit()

            # Tenant A blocked from Tenant B media, stream, thumbnail, exports, and jobs
            assert (await client.get(f"/api/v1/media/{asset_b}", headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/media/{asset_b}/thumbnail", headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/media/{asset_b}/stream", headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/exports/{exp_b}/download", headers=hdr_a)).status_code == 403
            assert (await client.post("/api/v1/exports/", json={"media_asset_id": asset_b, "project_id": proj_a}, headers=hdr_b)).status_code == 403
            assert (await client.get(f"/api/v1/jobs/{job_b}", headers=hdr_a)).status_code == 403
            assert (await client.post(f"/api/v1/jobs/{job_b}/cancel", headers=hdr_a)).status_code == 403

            # All 9+ /clipping/* endpoints reject Tenant A (403) and unauthenticated /preview (401)
            assert (await client.post("/api/v1/clipping/analyze", json={"media_asset_id": asset_b, "workspace_id": ws_a}, headers=hdr_b)).status_code == 403
            assert (await client.post("/api/v1/clipping/analyze", json={"media_asset_id": asset_b}, headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/clipping/status/{job_b}", headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/clipping/transcript/{asset_b}", headers=hdr_a)).status_code == 403
            assert (await client.put(f"/api/v1/clipping/transcript/segments/{seg_id}", json={"text": "hacked"}, headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/clipping/candidates/{asset_b}", headers=hdr_a)).status_code == 403
            assert (await client.put(f"/api/v1/clipping/candidates/{cand_id}", json={"title": "hacked"}, headers=hdr_a)).status_code == 403
            assert (await client.post(f"/api/v1/clipping/candidates/{cand_id}/approve", headers=hdr_a)).status_code == 403
            assert (await client.post(f"/api/v1/clipping/candidates/{cand_id}/reject", headers=hdr_a)).status_code == 403
            assert (await client.get(f"/api/v1/clipping/candidates/{cand_id}/preview")).status_code == 401
            assert (await client.get(f"/api/v1/clipping/candidates/{cand_id}/preview", headers=hdr_a)).status_code == 403

            # Valid Tenant B authorized requests succeed (including Range header hardening -> 416)
            assert (await client.get(f"/api/v1/clipping/status/{job_b}", headers=hdr_b)).status_code == 200
            assert (await client.get(f"/api/v1/clipping/transcript/{asset_b}", headers=hdr_b)).status_code == 200
            assert (await client.get(f"/api/v1/clipping/candidates/{asset_b}", headers=hdr_b)).status_code == 200
            assert (await client.get(f"/api/v1/clipping/candidates/{cand_id}/preview", headers=hdr_b)).status_code == 200
            assert (await client.get(f"/api/v1/clipping/candidates/{cand_id}/preview", headers={**hdr_b, "Range": "bytes=abc-def"})).status_code == 416
            r_app = await client.post(f"/api/v1/clipping/candidates/{cand_id}/approve", headers=hdr_b)
            assert r_app.status_code == 200 and r_app.json()["status"] == "approved"

            # Notifications: empty for A, DB-backed for B, mark-as-read & isolation
            r_na = await client.get("/api/v1/notifications/", headers=hdr_a)
            assert r_na.status_code == 200 and r_na.json()["data"] == []
            r_nb = await client.get("/api/v1/notifications/", headers=hdr_b)
            assert r_nb.status_code == 200 and len(r_nb.json()["data"]) == 1 and r_nb.json()["data"][0]["is_read"] is False
            assert (await client.post(f"/api/v1/notifications/{notif_b}/read", headers=hdr_a)).status_code == 403
            assert (await client.post(f"/api/v1/notifications/{notif_a}/read", headers=hdr_a)).status_code == 404
            r_read = await client.post(f"/api/v1/notifications/{notif_b}/read", headers=hdr_b)
            assert r_read.status_code == 200 and r_read.json()["data"]["is_read"] is True

    asyncio.run(_run())


def test_path_containment_worker_security_and_ai_fallback():
    # Path traversal defenses
    for bad_path in ("../../etc/passwd", "..\\..\\app.db", "sub/\x00evil.mp4", os.path.abspath("C:/Windows/System32/cmd.exe")):
        with pytest.raises(ValueError):
            resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, bad_path)

    # AI fallback must fail explicitly when real weights/runtime unavailable & refuse silent demo calls
    async def _run_ai_and_worker():
        await init_db()
        sample_mp4 = os.path.join(settings.STORAGE_TEMPORARY, f"wrk_{uuid.uuid4().hex[:6]}.mp4")
        _make_synthetic_mp4(sample_mp4)

        fb = DeterministicFallbackProvider()
        with pytest.raises(RuntimeError):
            await fb.transcribe(sample_mp4)

        # Force faster_whisper failure cleanly to verify TranscriptionUnavailableError
        eng = TranscriptionEngine(model_size="base", allow_synthetic_demo=False)

        async def _boom(*_args, **_kwargs):
            raise RuntimeError("Missing model weights")

        eng.faster_provider.transcribe = _boom  # type: ignore[method-assign]
        with pytest.raises(TranscriptionUnavailableError):
            await eng.transcribe_video(sample_mp4)

        # Worker handler must reject cross-tenant asset access & ignore payload file_path injection
        ws_a, ws_b, aid, jid = (str(uuid.uuid4()) for _ in range(4))
        uid = str(uuid.uuid4())
        async with AsyncSessionLocal() as db:
            db.add(Profile(id=uid, email=f"wrk_{uid[:6]}@example.test", password_hash=hash_password("WorkerPass123!"), is_active=True))
            db.add(Workspace(id=ws_a, name="WA", slug=f"wa-{uid[:6]}", owner_id=uid))
            db.add(Workspace(id=ws_b, name="WB", slug=f"wb-{uid[:6]}", owner_id=uid))
            db.add(MediaAsset(id=aid, workspace_id=ws_b, file_name="v.mp4", file_path=sample_mp4, file_size_bytes=os.path.getsize(sample_mp4), rights_confirmed=True))
            await db.commit()

            handler = MediaProbeHandler()
            cross_job = ProcessingJob(id=jid, workspace_id=ws_a, media_asset_id=aid, job_type="MEDIA_PROBE")
            with pytest.raises(PermissionError):
                await handler.execute(cross_job, {"media_asset_id": aid, "file_path": "/etc/passwd"}, db)

    asyncio.run(_run_ai_and_worker())


def test_brand_studio_auth_isolation_and_workflows(tmp_path):
    bs_db = tmp_path / "bs_sec.db"
    bs_blobs = tmp_path / "bs_blobs"
    bs_blobs.mkdir()
    shutil.copy2("apps/brand-studio/app.db", bs_db)

    secret = "brand-studio-test-secret-0123456789abcdef0123"
    port = 4015

    # Seed two isolated workspaces in copied SQLite DB (Owner A member 1 in WS 1, Owner B member 2 in WS 2)
    con = sqlite3.connect(bs_db)
    con.execute("INSERT OR IGNORE INTO workspaces (id, name, created_at) VALUES (1, 'Workspace A', 1700000000000)")
    con.execute("INSERT OR IGNORE INTO members (id, workspace_id, name, role, created_at) VALUES (1, 1, 'Owner A', 'owner', 1700000000000)")
    con.execute("INSERT INTO workspaces (id, name, created_at) VALUES (2, 'Workspace B', 1700000000000)")
    con.execute("INSERT INTO members (id, workspace_id, name, role, created_at) VALUES (2, 2, 'Owner B', 'owner', 1700000000000)")
    con.commit()
    con.close()

    now = int(time.time())
    tok_a = _sign_hs256({"sub": 1, "workspaceId": 1, "exp": now + 600}, secret)
    tok_b = _sign_hs256({"sub": 2, "workspaceId": 2, "exp": now + 600}, secret)
    tok_forged = _sign_hs256({"sub": 1, "workspaceId": 1, "exp": now + 600}, "wrong-secret-0123456789abcdef0123456789")
    tok_expired = _sign_hs256({"sub": 1, "workspaceId": 1, "exp": now - 10}, secret)
    tok_none = _sign_hs256({"sub": 1, "workspaceId": 1, "exp": now + 600}, secret, alg="none")

    env = os.environ.copy()
    env.update({
        "HOST": "127.0.0.1",
        "PORT": str(port),
        "DATABASE_PATH": str(bs_db),
        "BLOBS_DIR": str(bs_blobs),
        "BRAND_STUDIO_SECRET": secret,
    })

    proc = subprocess.Popen(
        [
            "node",
            "apps/brand-studio/node_modules/tsx/dist/cli.mjs",
            "--tsconfig",
            "apps/brand-studio/server/tsconfig.json",
            "apps/brand-studio/server/src/server.ts",
        ],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    def bs_req(path_or_action: str, args=None, token=None, method="POST"):
        if method == "GET":
            req = urllib.request.Request(f"http://127.0.0.1:{port}{path_or_action}", method="GET")
        else:
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/actions",
                data=json.dumps({"action": path_or_action, "args": args or {}}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                raw = r.read()
                return r.status, (json.loads(raw) if method == "POST" else raw)
        except urllib.error.HTTPError as e:
            body = json.loads(e.read().decode("utf-8", errors="replace"))
            e.close()
            return e.code, body

    try:
        ready = False
        for _ in range(60):
            time.sleep(0.5)
            try:
                st, _ = bs_req("/api/health", method="GET")
                if st == 200:
                    ready = True
                    break
            except Exception:
                pass
        assert ready, "Brand Studio test server failed to start"

        # 1. Unauthenticated and forged/expired/alg-none tokens rejected (401)
        assert bs_req("getBootstrap")[0] == 401
        for bad in (tok_forged, tok_expired, tok_none):
            assert bs_req("getBootstrap", token=bad)[0] == 401
        assert bs_req("/blobs/assets/1/fake.png", method="GET")[0] == 401
        assert bs_req("/api/blobs/assets/1/fake.png", method="GET")[0] == 401

        # 2. Traversal & .meta.json access rejected (403)
        assert bs_req("/api/blobs/../../app.db", token=tok_a, method="GET")[0] == 403
        assert bs_req("/api/blobs/assets/1/logo.meta.json", token=tok_a, method="GET")[0] == 403

        # 3. Spoofed memberId rejected (403)
        assert bs_req("createBrandKit", {
            "memberId": 2, "name": "Spoof", "palette": ["#112233"], "fonts": ["Inter"],
            "tone": "Direct", "restrictedWords": [], "logoAssetId": None,
        }, token=tok_a)[0] == 403

        # 4. Authorized Workspace B creates assets, brand kit, campaign, plan, render, review, CSV export
        png_bytes = _make_png(64, 64)
        png_b64 = base64.b64encode(png_bytes).decode("ascii")
        st_up, res_up = bs_req("uploadAsset", {
            "memberId": 2, "name": "B Logo", "folder": "logos", "tags": ["b"], "ownerName": "Tenant B",
            "license": "Proprietary", "mime": "image/png", "width": 64, "height": 64,
            "dataBase64": png_b64, "thumbBase64": png_b64,
        }, token=tok_b)
        assert st_up == 200
        asset_b_url = res_up["result"]["asset"]["url"]
        assert asset_b_url.startswith("/api/blobs/")
        assert bs_req(asset_b_url, method="GET")[0] == 401
        assert bs_req(asset_b_url, token=tok_a, method="GET")[0] == 403
        assert bs_req(asset_b_url, token=tok_b, method="GET")[0] == 200

        st_bk, res_bk = bs_req("createBrandKit", {
            "memberId": 2, "name": "=CMD|'/C calc'!A0", "palette": ["#112233"], "fonts": ["Inter"],
            "tone": "Clear", "restrictedWords": ["badword"], "logoAssetId": res_up["result"]["asset"]["id"],
        }, token=tok_b)
        assert st_bk == 200
        st_camp, res_camp = bs_req("createCampaign", {
            "memberId": 2, "brandKitId": res_bk["result"]["brandKitId"],
            "name": "B Launch", "objective": "=1+1", "offer": "Offer", "audience": "Buyers",
            "channels": ["Blog"], "language": "English", "startDate": "2026-12-08",
        }, token=tok_b)
        assert st_camp == 200
        camp_b_id = res_camp["result"]["campaignId"]
        assert bs_req("generatePlan", {"memberId": 2, "campaignId": camp_b_id}, token=tok_b)[0] == 200
        camp_det = bs_req("getCampaign", {"campaignId": camp_b_id}, token=tok_b)[1]["result"]
        design_del = next(d for d in camp_det["deliverables"] if d["kind"] == "design")
        design_rev_id = design_del["revisions"][-1]["id"]

        # Tenant A blocked from Tenant B brand kits, campaigns, revisions, renders, exports
        assert bs_req("listBrandKits", {"workspaceId": 2}, token=tok_a)[0] == 403
        assert bs_req("listCampaigns", {"workspaceId": 2}, token=tok_a)[0] == 403
        assert bs_req("getCampaign", {"campaignId": camp_b_id}, token=tok_a)[0] == 403
        assert bs_req("getRevision", {"revisionId": design_rev_id}, token=tok_a)[0] == 403
        assert bs_req("startRender", {"memberId": 1, "revisionId": design_rev_id, "preset": "1080x1080"}, token=tok_a)[0] == 403

        # Authorized render -> done -> failRender blocked on done
        st_sr, res_sr = bs_req("startRender", {"memberId": 2, "revisionId": design_rev_id, "preset": "1080x1080"}, token=tok_b)
        assert st_sr == 200
        job_b_id = res_sr["result"]["job"]["id"]
        render_png_b64 = base64.b64encode(_make_png(1080, 1080)).decode("ascii")
        assert bs_req("completeRender", {"jobId": job_b_id, "dataBase64": render_png_b64}, token=tok_a)[0] == 403
        assert bs_req("completeRender", {"jobId": job_b_id, "dataBase64": render_png_b64}, token=tok_b)[0] == 200
        assert bs_req("failRender", {"jobId": job_b_id, "error": "overwrite attempt"}, token=tok_b)[0] == 400

        # Review token workflow: invalid & expired rejected, valid works + scoped blob works, post-decision comment blocked
        assert bs_req("getReviewByToken", {"token": "invalid-review-code-999"})[0] == 400
        # Seed an expired review token directly in copied test DB
        con2 = sqlite3.connect(bs_db)
        con2.execute(
            "INSERT INTO reviews (revision_id, workspace_id, token, expires_at, created_at) VALUES (?, ?, ?, ?, ?)",
            (design_rev_id, 2, "expired-tok-12345678", 1000, 1000),
        )
        con2.commit()
        con2.close()
        assert bs_req("getReviewByToken", {"token": "expired-tok-12345678"})[0] == 400

        st_sub, body_sub = bs_req("submitReview", {"memberId": 2, "revisionId": design_rev_id, "expiryHours": 24}, token=tok_b)
        assert st_sub == 200 and "result" in body_sub, f"submitReview failed ({st_sub}): {body_sub}"
        rev_sub = body_sub["result"]
        raw_tok = rev_sub["token"]
        listed_revs = bs_req("listReviews", {"workspaceId": 2}, token=tok_b)[1]["result"]["reviews"]
        assert listed_revs[0]["token"].endswith("…") and listed_revs[0]["token"] != raw_tok
        assert bs_req("getReviewByToken", {"token": raw_tok})[0] == 200
        # Scoped review token can access this review's rendered PNG, but NOT arbitrary workspace assets
        assert bs_req(f"/api/blobs/renders/job-{job_b_id}.png?reviewToken={raw_tok}", method="GET")[0] == 200
        assert bs_req(f"{asset_b_url}?reviewToken={raw_tok}", method="GET")[0] == 403
        assert bs_req("decideReview", {"token": raw_tok, "reviewerName": "Client", "decision": "approved", "comment": "OK"})[0] == 200
        assert bs_req("addReviewComment", {"token": raw_tok, "authorName": "Spammer", "body": "Late comment"})[0] == 400

        # Test CSV formula injection neutralization on text deliverable BEFORE approval
        text_del = next(d for d in camp_det["deliverables"] if d["kind"] == "text")
        text_rev_id = text_del["revisions"][-1]["id"]
        assert bs_req("updateDeliverable", {
            "memberId": 2, "deliverableId": text_del["id"], "headline": "=SUM(1,2)", "caption": "+cmd", "cta": "@evil", "suggestedDate": "2026-12-09",
        }, token=tok_b)[0] == 200
        rev_text_sub = bs_req("submitReview", {"memberId": 2, "revisionId": text_rev_id, "expiryHours": 24}, token=tok_b)[1]["result"]
        assert bs_req("decideReview", {"token": rev_text_sub["token"], "reviewerName": "Client", "decision": "approved", "comment": "OK"})[0] == 200

        # Tenant A blocked from buildExport; Tenant B buildExport neutralizes formula cells
        assert bs_req("buildExport", {"memberId": 1, "campaignId": camp_b_id}, token=tok_a)[0] == 403
        exp_res = bs_req("buildExport", {"memberId": 2, "campaignId": camp_b_id}, token=tok_b)[1]["result"]
        assert len(exp_res["files"]) == 2
        assert exp_res["files"][0]["downloadUrl"].startswith("/api/blobs/")
        assert "\"'=SUM(1,2)\"" in exp_res["captionsCsv"]
        assert "\"'+cmd\"" in exp_res["captionsCsv"]
        assert "\"'@evil\"" in exp_res["captionsCsv"]

    finally:
        subprocess.run(f"taskkill /F /T /PID {proc.pid}", capture_output=True, shell=True)
        try:
            proc.wait(timeout=5)
        except Exception:
            pass
        if proc.stdout:
            proc.stdout.close()
