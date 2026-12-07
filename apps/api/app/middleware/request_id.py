import uuid
import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging import logger

class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        req_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        request.state.request_id = req_id

        start_time = time.time()
        response = await call_next(request)
        duration = time.time() - start_time

        response.headers["X-Request-ID"] = req_id
        response.headers["X-Process-Time"] = f"{duration:.4f}s"

        logger.info(
            f"[{req_id[:8]}] {request.method} {request.url.path} "
            f"-> Status {response.status_code} in {duration:.4f}s"
        )
        return response
