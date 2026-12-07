from fastapi import APIRouter
from core.config import settings
import shutil
import platform
import os

router = APIRouter()

@router.get("/health", summary="Service Health and Diagnostics")
async def health_check():
    total, used, free = shutil.disk_usage(".")
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.APP_ENV,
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
        "engines": {
            "whisper_enabled": settings.ENABLE_LOCAL_WHISPER,
            "whisper_model": settings.WHISPER_MODEL_SIZE,
            "ollama_enabled": settings.ENABLE_LOCAL_OLLAMA
        }
    }
