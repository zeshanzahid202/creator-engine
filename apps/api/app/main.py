import sys
import os
import time
from contextlib import asynccontextmanager

# Ensure monorepo root is on sys.path
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.config.settings import settings
from app.core.logging import logger
from app.core.database import init_db
from app.middleware.request_id import RequestIDMiddleware
from app.api.v1.router import api_router
from apps.worker.services.worker_service import worker_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing UniEraX Creator Engine Backend...")
    settings.validate_auth_config()
    await init_db()
    logger.info("Database verified.")
    try:
        await worker_service.start()
        logger.info("Video processing background worker started.")
    except Exception as e:
        logger.warning(f"Could not start background worker: {e}")
    yield
    try:
        await worker_service.stop()
        logger.info("Background worker stopped.")
    except Exception:
        pass
    logger.info("Shutting down backend services.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="UniEraX Creator Engine - Production-Grade REST API Foundation (Phase 02)",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With", "X-Request-ID", "X-Workspace-Id", "X-Desktop-Session"],
)

# Request ID, Security Headers & Bounded Rate Limit Middleware
from app.core.rate_limit import SecurityAndRateLimitMiddleware
app.add_middleware(SecurityAndRateLimitMiddleware, cors_header_fn=lambda req: _cors_headers_for_request(req))
app.add_middleware(RequestIDMiddleware)

# Safe Global Exception Handlers
def _cors_headers_for_request(request: Request) -> dict[str, str]:
    import re
    origin = request.headers.get("origin", "")
    if origin and (
        origin in settings.ALLOWED_ORIGINS
        or (settings.CORS_ORIGIN_REGEX and re.match(settings.CORS_ORIGIN_REGEX, origin))
    ):
        return {"Access-Control-Allow-Origin": origin, "Access-Control-Allow-Credentials": "true"}
    return {}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    from engines.security.guards import redact_secrets

    sanitized_details = []
    for err in exc.errors():
        clean = {k: v for k, v in err.items() if k != "input"}
        if isinstance(clean.get("msg"), str):
            clean["msg"] = redact_secrets(clean["msg"])
        sanitized_details.append(clean)
    return JSONResponse(
        status_code=getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422),
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid request parameters.",
                "details": sanitized_details,
            }
        },
        headers=_cors_headers_for_request(request),
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"[{req_id}] Unhandled error on {request.url.path}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected server error occurred. Request ID logged.",
                "request_id": req_id
            }
        },
        headers=_cors_headers_for_request(request),
    )

# Mount API v1 Router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "service": settings.PROJECT_NAME,
        "tagline": "One Video. Endless Possibilities.",
        "phase": "Phase 02 — Production Backend & Multi-Tenant Engine",
        "status": "online",
        "docs_url": "/docs",
        "health_url": f"{settings.API_V1_STR}/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.API_HOST, port=settings.API_PORT, reload=settings.DEBUG)
