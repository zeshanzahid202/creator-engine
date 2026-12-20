"""
UniEraX Creator Engine — Isolated Alembic Migration Tests (Updated Day 5)
Strictly tests upgrade -> downgrade -> upgrade across baseline 0001 and Day 5 creative 0002
against an isolated tmp_path SQLite database. Original databases are never touched.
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

    # 1. Upgrade to head (0001 baseline + 0002 creative production)
    command.upgrade(cfg, "head")

    conn = sqlite3.connect(db_file)
    try:
        tables = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        expected_tables = {
            "alembic_version",
            "profiles",
            "workspaces",
            "workspace_members",
            "projects",
            "media_assets",
            "brand_kits",
            "brand_dna_versions",
            "scene_documents",
            "scene_revisions",
            "copy_documents",
            "campaigns",
            "campaign_deliverables",
            "review_requests",
            "review_comments",
            "workflow_runs",
            "batch_jobs",
            "batch_items",
            "social_accounts",
            "publishing_posts",
            "creative_genome_profiles",
            "workflow_definitions",
        }
        assert expected_tables.issubset(tables)
        assert len(tables) == 43  # 27 baseline + 8 creative + 3 workflow/batch + 2 publishing + 2 ecosystem + alembic_version
    finally:
        conn.close()

    # 2. Step-down to 0004 publishing
    command.downgrade(cfg, "0004_publishing_and_video_gen")
    conn = sqlite3.connect(db_file)
    try:
        tables_0004 = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        assert "creative_genome_profiles" not in tables_0004
        assert "workflow_definitions" not in tables_0004
        assert len(tables_0004) == 41
    finally:
        conn.close()

    # 3. Step-down to 0003 workflow/batch
    command.downgrade(cfg, "0003_workflow_batch_automation")
    conn = sqlite3.connect(db_file)
    try:
        tables_0003 = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        assert "publishing_posts" not in tables_0003
        assert len(tables_0003) == 39
    finally:
        conn.close()

    # 3. Step-down to 0002 creative production
    command.downgrade(cfg, "0002_creative_production")
    conn = sqlite3.connect(db_file)
    try:
        tables_0002 = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        assert "workflow_runs" not in tables_0002
        assert len(tables_0002) == 36
    finally:
        conn.close()

    # 3. Step-down to 0001 baseline
    command.downgrade(cfg, "0001_unified_core_baseline")
    conn = sqlite3.connect(db_file)
    try:
        tables_0001 = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        assert "scene_documents" not in tables_0001
        assert len(tables_0001) == 28
    finally:
        conn.close()

    # 3. Full downgrade to base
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

    # 5. Clean re-upgrade to head
    command.upgrade(cfg, "head")
    conn = sqlite3.connect(db_file)
    try:
        tables_reup = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        assert len(tables_reup) == 43
    finally:
        conn.close()
