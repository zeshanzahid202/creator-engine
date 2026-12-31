"""Pytest session isolation configuration for Creator Engine.

Sets temporary database, storage paths, and test signing secrets BEFORE importing
application modules so original workspace databases and storage files are never touched.
"""

import os
import secrets
import shutil
import sys
import tempfile
import pytest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_API_DIR = os.path.join(_ROOT, "apps", "api")
for _p in (_ROOT, _API_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

_TEST_SESSION_TMP = tempfile.mkdtemp(prefix="creator_engine_pytest_")
_TEST_STORAGE = os.path.join(_TEST_SESSION_TMP, "storage")
for _sub in ("uploads", "previews", "exports", "temporary"):
    os.makedirs(os.path.join(_TEST_STORAGE, _sub), exist_ok=True)

os.environ["APP_ENV"] = "test"
os.environ["SECRET_KEY"] = secrets.token_urlsafe(48)
os.environ["BRAND_STUDIO_SECRET"] = secrets.token_urlsafe(48)
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_TEST_SESSION_TMP.replace(os.sep, '/')}/pytest_isolated.db"
os.environ["MEDIA_STORAGE_ROOT"] = _TEST_STORAGE
os.environ["STORAGE_UPLOADS"] = os.path.join(_TEST_STORAGE, "uploads")
os.environ["STORAGE_PREVIEWS"] = os.path.join(_TEST_STORAGE, "previews")
os.environ["STORAGE_EXPORTS"] = os.path.join(_TEST_STORAGE, "exports")
os.environ["STORAGE_TEMPORARY"] = os.path.join(_TEST_STORAGE, "temporary")
os.environ["PROVIDER_VAULT_DIR"] = os.path.join(_TEST_STORAGE, "providers")
os.environ["TYPEVAULT_STORE_DIR"] = os.path.join(_TEST_STORAGE, "typevault")
os.environ["AUTH_RATE_LIMIT_PER_MINUTE"] = "200"
# Historical integration tests provision ephemeral users via /auth/register inside isolated temp DBs.
# Production default remains False (enforced by test_phase5_public_registration_disabled_by_default).
os.environ.setdefault("ALLOW_PUBLIC_REGISTRATION", "true")


@pytest.fixture(scope="session", autouse=True)
def _verify_and_cleanup_isolated_session():
    from app.config.settings import settings

    assert "unierax.db" not in settings.DATABASE_URL
    assert os.path.realpath(settings.MEDIA_STORAGE_ROOT).startswith(os.path.realpath(_TEST_SESSION_TMP))
    yield
    shutil.rmtree(_TEST_SESSION_TMP, ignore_errors=True)
