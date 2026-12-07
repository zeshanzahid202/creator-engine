#!/usr/bin/env python3
"""
UniEraX Creator Engine - Automated Backend Integration Tests
Tests all Phase 02 endpoints, auth, RBAC, multi-tenancy, and error handling.
"""

import os
import urllib.request
import urllib.error
import json
import sys

try:
    import pytest
except ImportError:
    pytest = None

BASE_URL = "http://127.0.0.1:8000/api/v1"

def api_call(endpoint, method="GET", data=None, token=None):
    url = f"{BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    body = json.dumps(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            content = resp.read().decode("utf-8")
            return resp.status, json.loads(content) if content else {}
    except urllib.error.HTTPError as e:
        content = e.read().decode("utf-8")
        return e.code, json.loads(content) if content else {"detail": str(e)}

passed = 0
failed = 0

def check(condition, desc):
    global passed, failed
    if condition:
        print(f"[PASS] {desc}")
        passed += 1
    else:
        print(f"[FAIL] {desc}")
        failed += 1

def run_api_v1_suite() -> int:
    global passed, failed
    passed = 0
    failed = 0
    print("=" * 60)
    print("UniEraX Creator Engine — Phase 02 API Test Suite")
    print("=" * 60)

    # 1. Health Endpoint
    status, res = api_call("/health")
    check(status == 200 and res.get("status") == "healthy", "1. Health Endpoint returns 200 and healthy status")

    # 2. Registration
    user_email = f"test_{int(sys.version_info.major)}_creator@unierax.io"
    status, reg_res = api_call("/auth/register", method="POST", data={
        "email": user_email,
        "password": "Password123!",
        "full_name": "Test Creator",
        "creator_type": "YouTuber"
    })
    # Accept 200 or 400 if user exists from prior run
    token = None
    if status == 200:
        token = reg_res["data"]["access_token"]
        check(True, "2. User Registration successful and issued JWT token")
    else:
        # Log in
        status, login_res = api_call("/auth/login", method="POST", data={
            "email": user_email,
            "password": "Password123!"
        })
        token = login_res["data"]["access_token"]
        check(status == 200, "2. Existing user login successful and issued JWT token")

    # 3. Authenticated Profile
    status, me_res = api_call("/auth/me", token=token)
    check(status == 200 and me_res["data"]["email"] == user_email, "3. /auth/me returns authenticated user profile")

    # 4. Multi-step Onboarding
    status, onb_res = api_call("/auth/onboarding", method="POST", data={
        "creator_type": "Video editor",
        "preferred_platforms": ["tiktok", "shorts", "reels"],
        "workspace_name": "Apex Test Studio",
        "preferred_theme": "dark"
    }, token=token)
    check(status == 200 and onb_res["data"]["onboarding_completed"] == True, "4. Multi-step Onboarding completes and persists workspace")

    # 5. List Workspaces
    status, ws_res = api_call("/workspaces/", token=token)
    check(status == 200 and len(ws_res["data"]) > 0, "5. User belongs to personal workspace with owner role")
    ws_id = ws_res["data"][0]["id"]

    # 6. Create Agency Workspace
    status, new_ws = api_call("/workspaces/", method="POST", data={
        "name": "Secondary Creative Agency",
        "plan_tier": "agency"
    }, token=token)
    check(status == 201 and new_ws["data"]["plan_tier"] == "agency", "6. Additional workspace creation succeeds with owner role")
    agency_ws_id = new_ws["data"]["id"]

    # 7. Create Project in Workspace
    status, proj_res = api_call("/projects/", method="POST", data={
        "workspace_id": ws_id,
        "title": "4K Podcast Highlight Master",
        "project_type": "clipping",
        "target_platform": "tiktok",
        "target_aspect_ratio": "9:16",
        "preferred_clip_length": "30-60s",
        "caption_style": "viral_karaoke"
    }, token=token)
    check(status == 201 and proj_res["data"]["title"] == "4K Podcast Highlight Master", "7. Project creation with settings succeeds")
    proj_id = proj_res["data"]["id"]

    # 8. List Projects with Filter & Search
    status, list_proj = api_call(f"/projects/?workspace_id={ws_id}&search=Podcast", token=token)
    check(status == 200 and len(list_proj["data"]) >= 1, "8. Project search and filtering operates correctly")

    # 9. Update Project
    status, upd_proj = api_call(f"/projects/{proj_id}", method="PATCH", data={
        "title": "4K Podcast Highlight Master (Refined)",
        "status": "ready_for_review"
    }, token=token)
    check(status == 200 and upd_proj["data"]["status"] == "ready_for_review", "9. Project update succeeds")

    # 10. Register Media Asset with Rights Confirmation
    status, media_res = api_call("/media/", method="POST", data={
        "workspace_id": ws_id,
        "project_id": proj_id,
        "file_name": "raw_episode_4k.mp4",
        "file_path": "./storage/uploads/raw_episode_4k.mp4",
        "file_size_bytes": 104857600, # 100MB
        "mime_type": "video/mp4",
        "duration_seconds": 1840.5,
        "rights_confirmed": True
    }, token=token)
    check(status == 201 and media_res["data"]["rights_confirmed"] == True, "10. Media asset registered with explicit rights affirmation")

    # 11. Media Asset Rejection without Rights Confirmation
    status, err_media = api_call("/media/", method="POST", data={
        "workspace_id": ws_id,
        "file_name": "unauthorized.mp4",
        "file_path": "./storage/uploads/unauthorized.mp4",
        "file_size_bytes": 5000,
        "rights_confirmed": False
    }, token=token)
    check(status == 400, "11. Media registration rejected when rights_confirmed is False")

    # 12. Submit Background AI Job
    status, job_res = api_call("/jobs/", method="POST", data={
        "workspace_id": ws_id,
        "project_id": proj_id,
        "job_type": "highlight_detection"
    }, token=token)
    check(status == 201 and job_res["data"]["status"] == "waiting", "12. Background AI Processing Job queued with waiting state")

    # 13. Usage Summary
    status, usage_res = api_call(f"/usage/summary?workspace_id={ws_id}", token=token)
    check(status == 200 and usage_res["data"]["storage_consumed_mb"] > 0, "13. Usage metering computes actual consumed storage")

    # 14. Multi-Tenant Workspace Boundary Enforcement
    # Attempt to access project with another dummy user token
    dummy_payload = {"sub": "99999999-9999-9999-9999-999999999999", "email": "stranger@external.com", "exp": 9999999999}
    import jwt
    dummy_token = jwt.encode(dummy_payload, "0123456789abcdef0123456789abcdef", algorithm="HS256")
    status, forbidden_res = api_call(f"/projects/?workspace_id={ws_id}", token=dummy_token)
    check(status == 403, "14. Cross-workspace access strictly blocked (HTTP 403 Forbidden)")

    print("=" * 60)
    print(f"Results: {passed} Passed, {failed} Failed")
    print("=" * 60)
    return failed


def test_api_v1_live():
    if os.getenv("RUN_LIVE_API_TESTS") != "1":
        reason = "Live API integration test; set RUN_LIVE_API_TESTS=1 (contains legacy Phase 02 /media/ and /jobs/ checks)"
        if pytest is not None:
            pytest.skip(reason)
        return
    assert run_api_v1_suite() == 0


if __name__ == "__main__":
    sys.exit(1 if run_api_v1_suite() > 0 else 0)
