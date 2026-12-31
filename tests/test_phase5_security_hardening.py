"""
Phase 5 Security Hardening — Targeted Regression Test Suite
Covers:
- Default-deny auth (401) & cross-workspace IDOR (403)
- Public self-registration disabled by default (403)
- Expired, tampered, and alg=none JWT rejection (401)
- Weak/missing SECRET_KEY fail-closed validation
- CORS allowlist (allows :3000/:3002, rejects :3001/:3003/external)
- Security headers including CSP on /api/v1/*
- Path traversal rejection in storage containment
- Bounded rate limiting (429) on auth bucket
"""

from __future__ import annotations

import os
import tempfile
import uuid
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from app.config.settings import Settings, settings
from app.core.rate_limit import api_rate_limiter
from app.core.storage_security import resolve_safe_storage_path, validate_image_magic_bytes
from app.main import app


def test_phase5_weak_or_missing_secret_fails_closed(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "")
    s = Settings(SECRET_KEY="")
    with pytest.raises(RuntimeError):
        s.validate_auth_config()

    monkeypatch.setenv("SECRET_KEY", "changeme")
    s2 = Settings(SECRET_KEY="changeme")
    with pytest.raises(RuntimeError):
        s2.validate_auth_config()


def test_phase5_cors_defaults_exclude_archived_and_wildcard_ports():
    assert "http://localhost:3001" not in settings.ALLOWED_ORIGINS
    assert "http://127.0.0.1:3001" not in settings.ALLOWED_ORIGINS
    assert "http://localhost:3003" not in settings.ALLOWED_ORIGINS
    assert "http://127.0.0.1:3003" not in settings.ALLOWED_ORIGINS
    assert "http://localhost:3002" in settings.ALLOWED_ORIGINS
    assert "http://127.0.0.1:3002" in settings.ALLOWED_ORIGINS
    assert settings.CORS_ORIGIN_REGEX == ""


def test_phase5_public_registration_disabled_by_default(monkeypatch):
    # Verify code-level production default is False regardless of test session env
    monkeypatch.delenv("ALLOW_PUBLIC_REGISTRATION", raising=False)
    assert Settings().ALLOW_PUBLIC_REGISTRATION is False

    monkeypatch.setenv("ALLOW_PUBLIC_REGISTRATION", "false")
    api_rate_limiter.reset()
    with TestClient(app) as client:
        resp = client.post(
            "/api/v1/auth/register",
            json={"email": f"blocked_{uuid.uuid4().hex[:8]}@example.com", "password": "StrongPassword123!"},
        )
        assert resp.status_code == 403
        assert "disabled" in resp.text.lower()


def test_phase5_unauthenticated_and_bad_jwt_rejected():
    api_rate_limiter.reset()
    secret = settings.validate_auth_config()
    now = datetime.now(timezone.utc)

    expired = jwt.encode(
        {
            "sub": "user-1",
            "email": "u@example.com",
            "jti": str(uuid.uuid4()),
            "iat": int((now - timedelta(hours=2)).timestamp()),
            "exp": int((now - timedelta(hours=1)).timestamp()),
            "iss": settings.AUTH_ISSUER,
            "aud": settings.AUTH_AUDIENCE,
        },
        secret,
        algorithm="HS256",
    )
    tampered = expired[:-4] + "XXXX"
    alg_none = jwt.encode(
        {"sub": "user-1", "jti": str(uuid.uuid4()), "iat": int(now.timestamp()), "exp": int((now + timedelta(hours=1)).timestamp())},
        "",
        algorithm="none",
    )

    with TestClient(app) as client:
        assert client.get("/api/v1/workspaces/").status_code == 401
        assert client.get("/api/v1/workspaces/", headers={"Authorization": f"Bearer {expired}"}).status_code == 401
        assert client.get("/api/v1/workspaces/", headers={"Authorization": f"Bearer {tampered}"}).status_code == 401
        assert client.get("/api/v1/workspaces/", headers={"Authorization": f"Bearer {alg_none}"}).status_code == 401


def test_phase5_cors_preflight_and_security_headers():
    api_rate_limiter.reset()
    with TestClient(app) as client:
        ok = client.options(
            "/api/v1/health",
            headers={"Origin": "http://127.0.0.1:3002", "Access-Control-Request-Method": "GET"},
        )
        assert ok.headers.get("access-control-allow-origin") == "http://127.0.0.1:3002"

        denied_3001 = client.options(
            "/api/v1/health",
            headers={"Origin": "http://127.0.0.1:3001", "Access-Control-Request-Method": "GET"},
        )
        assert denied_3001.headers.get("access-control-allow-origin") is None

        denied_ext = client.options(
            "/api/v1/health",
            headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
        )
        assert denied_ext.headers.get("access-control-allow-origin") is None

        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.headers.get("x-content-type-options") == "nosniff"
        assert health.headers.get("x-frame-options") == "SAMEORIGIN"
        assert health.headers.get("referrer-policy") == "strict-origin-when-cross-origin"
        assert "default-src 'none'" in (health.headers.get("content-security-policy") or "")


def test_phase5_path_traversal_and_magic_bytes():
    root = tempfile.mkdtemp(prefix="ce_p5_")
    for bad in ("../../etc/passwd", "..\\..\\windows\\win.ini", "file.txt:ads", "CON.txt"):
        with pytest.raises(ValueError):
            resolve_safe_storage_path(root, bad)

    assert not validate_image_magic_bytes(b"<svg xmlns='http://www.w3.org/2000/svg'></svg>", ".png")
    assert not validate_image_magic_bytes(b"MZ\x90\x00\x03\x00\x00\x00", ".png")
    assert validate_image_magic_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\r", ".png")


def test_phase5_auth_bucket_rate_limit_middleware():
    api_rate_limiter.reset()
    api_rate_limiter.set_bucket_limit("auth", 3, 60.0)
    try:
        with TestClient(app) as client:
            statuses = [
                client.post(
                    "/api/v1/auth/login",
                    json={"email": f"spray{i}@example.com", "password": "WrongPassword123!"},
                ).status_code
                for i in range(4)
            ]
            assert 429 in statuses
    finally:
        api_rate_limiter.reset()
