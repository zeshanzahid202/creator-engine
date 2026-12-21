import shutil
import platform
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import get_db
from app.config.settings import settings
from app.schemas.common import APIResponse
from engines.rendering.utils.ffmpeg_base import (
    MediaRuntimeError,
    detect_media_runtime_capabilities,
    evaluate_commercial_media_compliance,
)

router = APIRouter()

@router.get("/health", summary="System Health & Hardware Readiness")
async def health_check(db: AsyncSession = Depends(get_db)):
    total, used, free = shutil.disk_usage(".")

    # Test database connectivity
    db_status = "connected"
    try:
        await db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    try:
        media_runtime = detect_media_runtime_capabilities().to_summary()
    except MediaRuntimeError as exc:
        media_runtime = {"available": False, "error": str(exc)}

    import importlib.util
    has_scenedetect = importlib.util.find_spec("scenedetect") is not None
    has_whisper = importlib.util.find_spec("faster_whisper") is not None

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.APP_ENV,
        "database": {
            "status": db_status,
            "engine": "PostgreSQL (Supabase)" if "postgres" in settings.DATABASE_URL else "SQLite (Local Verified)"
        },
        "system": {
            "os": platform.system(),
            "release": platform.release(),
            "python": platform.python_version()
        },
        "storage": {
            "total_gb": round(total / (1024**3), 2),
            "free_gb": round(free / (1024**3), 2),
            "used_gb": round(used / (1024**3), 2)
        },
        "media_runtime": media_runtime,
        "engines": {
            "image_pipeline": "OpenCV + NumPy (Clean-Room)",
            "scene_detection": "PySceneDetect (ContentAware)" if has_scenedetect else "FFmpeg Scene Filter",
            "whisper_pipeline": "Faster-Whisper Installed (Model Weights Optional)" if has_whisper else "Unconfigured",
            "provider_registry": "ProviderRegistry (Deterministic + Ollama + Gemini + OpenAI-Compatible)",
        }
    }


@router.get("/health/media-license", summary="Audit FFmpeg LGPL & Codec Distribution Compliance")
async def media_license_audit():
    return evaluate_commercial_media_compliance()

@router.get("/ready", summary="Readiness Probe for Orchestration")
async def readiness_probe(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"ready": True}


@router.get("/modules/manifest", summary="Versioned Creator Engine Module Manifest")
async def get_module_manifest():
    from engines.shared_contracts import CREATOR_MODULE_MANIFEST, MODULE_MANIFEST_VERSION
    return {
        "version": MODULE_MANIFEST_VERSION,
        "modules": list(CREATOR_MODULE_MANIFEST),
    }
