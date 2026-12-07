"""
UniEraX Creator Engine — Isolated Alembic Migration Tests (Week 1 Day 4)
Strictly tests upgrade -> downgrade -> upgrade against an isolated tmp_path SQLite database.
Original workspace databases are never referenced or modified.
"""

import os
import sqlite3

from alembic import command
from alembic.config import Config

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ALEMBIC_INI = os.path.join(REPO_ROOT, "database", "alembic", "alembic.ini")


def _make_config(db_file: str) -> Config:
    cfg = Config(ALEMBIC_INI)
    cfg.set_main_option("script_location", os.path.join(REPO_ROOT, "database", "alembic"))
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_file.replace(os.sep, '/')}")
    return cfg


def test_alembic_upgrade_downgrade_roundtrip_on_isolated_db(tmp_path, monkeypatch):
    monkeypatch.delenv("ALEMBIC_DATABASE_URL", raising=False)
    db_file = str(tmp_path / "isolated_alembic_test.db")
    cfg = _make_config(db_file)

    # 1. Initial upgrade to head
    command.upgrade(cfg, "head")

    conn = sqlite3.connect(db_file)
    try:
        tables = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        expected_core = {
            "alembic_version",
            "profiles",
            "workspaces",
            "workspace_members",
            "projects",
            "media_assets",
            "processing_jobs",
            "brand_kits",
            "timelines",
            "exports",
            "audit_logs",
            "notifications",
            "revoked_tokens",
        }
        assert expected_core.issubset(tables)
        assert len(tables) == 28  # 27 unified core tables + alembic_version
    finally:
        conn.close()

    # 2. Reversible downgrade back to base
    command.downgrade(cfg, "base")

    conn = sqlite3.connect(db_file)
    try:
        tables_after_down = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        assert tables_after_down == {"alembic_version"}
    finally:
        conn.close()

    # 3. Clean re-upgrade to head verifies idempotency after full downgrade
    command.upgrade(cfg, "head")

    conn = sqlite3.connect(db_file)
    try:
        tables_reup = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        assert len(tables_reup) == 28
    finally:
        conn.close()
