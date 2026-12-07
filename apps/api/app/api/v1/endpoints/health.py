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
            "whisper_pipeline": "Faster-Whisper (INT8 CPU)",
            "vision_tracking": "MediaPipe (CPU Face/Mesh)",
            "scene_detection": "PySceneDetect (ContentAware)",
            "ollama_bridge": "localhost:11434 (Optional)"
        }
    }

@router.get("/ready", summary="Readiness Probe for Orchestration")
async def readiness_probe(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"ready": True}
