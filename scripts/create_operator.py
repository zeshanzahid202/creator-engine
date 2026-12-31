#!/usr/bin/env python3
"""
Creator Engine — Local Operator Provisioning Script (Phase 5)
Safely creates an owner/operator account directly in the configured SQLite/DB
when public self-registration (ALLOW_PUBLIC_REGISTRATION=false) is disabled.
Never logs passwords or tokens.
"""

from __future__ import annotations

import argparse
import asyncio
import getpass
import os
import sys
import uuid

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
API_DIR = os.path.join(REPO_ROOT, "apps", "api")
for path in (REPO_ROOT, API_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

from sqlalchemy import select

from app.core.auth import hash_password
from app.core.database import AsyncSessionLocal, init_db
from app.models.identity import Profile, UserPreference, Workspace, WorkspaceMember


async def provision_operator(email: str, password: str, full_name: str) -> None:
    normalized_email = email.strip().lower()
    if "@" not in normalized_email or len(normalized_email) < 5:
        raise ValueError("A valid email address is required.")
    if len(password) < 10:
        raise ValueError("Operator password must be at least 10 characters.")

    await init_db()
    async with AsyncSessionLocal() as db:
        existing = (await db.execute(select(Profile).where(Profile.email == normalized_email))).scalar_one_or_none()
        if existing:
            print(f"[SKIP] Operator account already exists for: {normalized_email}")
            return

        user_id = str(uuid.uuid4())
        profile = Profile(
            id=user_id,
            email=normalized_email,
            password_hash=hash_password(password),
            is_active=True,
            full_name=full_name.strip() or normalized_email.split("@")[0].title(),
            creator_type="operator",
            onboarding_completed=True,
        )
        db.add(profile)

        ws_id = str(uuid.uuid4())
        db.add(Workspace(
            id=ws_id,
            name=f"{profile.full_name}'s Workspace",
            slug=f"operator-{user_id[:8]}",
            owner_id=user_id,
            plan_tier="local",
            is_personal=True,
        ))
        db.add(WorkspaceMember(
            id=str(uuid.uuid4()),
            workspace_id=ws_id,
            user_id=user_id,
            role="owner",
        ))
        db.add(UserPreference(
            id=str(uuid.uuid4()),
            user_id=user_id,
            theme="dark",
            preferred_platforms='["tiktok", "shorts"]',
        ))
        await db.commit()
        print(f"[OK] Local operator provisioned: {normalized_email} (workspace={ws_id})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local Creator Engine operator account.")
    parser.add_argument("--email", required=True, help="Operator email address")
    parser.add_argument("--name", default="Local Operator", help="Display name")
    args = parser.parse_args()

    password = os.environ.get("CE_OPERATOR_PASSWORD") or getpass.getpass("Operator password (min 10 chars): ")
    try:
        asyncio.run(provision_operator(args.email, password, args.name))
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
