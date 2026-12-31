"""
Creator Engine — Bounded In-Memory Sliding-Window API Rate Limiter & Security Headers
Protects auth, external provider discovery, AI synthesis, uploads, and heavy export endpoints
from burst abuse without unbounded memory growth on 8 GB systems.
"""

from __future__ import annotations

import os
import threading
import time
from collections import deque
from typing import Deque, Dict, Optional, Tuple

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


_BUCKET_LIMITS: Dict[str, Tuple[int, float]] = {
    "auth": (15, 60.0),
    "providers_live": (45, 60.0),
    "external_assets": (45, 60.0),
    "upload_import": (60, 60.0),
    "heavy_render": (60, 60.0),
    "default": (600, 60.0),
}


def _classify_bucket(path: str, method: str) -> str:
    p = path.lower()
    if p.startswith("/api/v1/auth/"):
        return "auth"
    if p.startswith("/api/v1/providers/") and method in ("POST", "PUT", "DELETE"):
        return "providers_live"
    if "/providers/probe" in p or "/providers/google-fonts/live" in p:
        return "providers_live"
    if p.startswith("/api/v1/assets/external/"):
        return "external_assets"
    if "/upload" in p or "/import" in p:
        return "upload_import"
    if any(tok in p for tok in ("/export", "/compose", "/animate-export", "/batch-export", "/clipping/analyze", "/ai-video")):
        return "heavy_render"
    return "default"


class SlidingWindowRateLimiter:
    """Thread-safe bounded sliding-window limiter."""

    def __init__(self, max_keys: int = 10_000):
        self._max_keys = max_keys
        self._lock = threading.Lock()
        self._buckets: Dict[str, Deque[float]] = {}
        self._custom_limits: Optional[Dict[str, Tuple[int, float]]] = None

    def set_bucket_limit(self, bucket: str, limit: int, window_seconds: float) -> None:
        with self._lock:
            if self._custom_limits is None:
                self._custom_limits = dict(_BUCKET_LIMITS)
            self._custom_limits[bucket] = (max(1, int(limit)), max(1.0, float(window_seconds)))

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()
            self._custom_limits = None

    def check(self, client_key: str, bucket: str) -> Tuple[bool, int, int]:
        limits = self._custom_limits or _BUCKET_LIMITS
        max_reqs, window_sec = limits.get(bucket, limits["default"])
        now = time.monotonic()
        cutoff = now - window_sec
        full_key = f"{bucket}:{client_key}"

        with self._lock:
            if len(self._buckets) >= self._max_keys and full_key not in self._buckets:
                # Evict stale buckets first, else oldest inserted entry
                stale = [k for k, dq in self._buckets.items() if not dq or dq[-1] < cutoff]
                for k in stale[:512]:
                    self._buckets.pop(k, None)
                if len(self._buckets) >= self._max_keys:
                    oldest_key = next(iter(self._buckets))
                    self._buckets.pop(oldest_key, None)

            dq = self._buckets.get(full_key)
            if dq is None:
                dq = deque()
                self._buckets[full_key] = dq

            while dq and dq[0] <= cutoff:
                dq.popleft()

            if len(dq) >= max_reqs:
                retry_after = max(1, int(window_sec - (now - dq[0])) + 1)
                return False, 0, retry_after

            dq.append(now)
            remaining = max(0, max_reqs - len(dq))
            return True, remaining, 0


api_rate_limiter = SlidingWindowRateLimiter()


class SecurityAndRateLimitMiddleware(BaseHTTPMiddleware):
    """Attach security headers and enforce bounded per-bucket API rate limiting."""

    def __init__(self, app, cors_header_fn=None):
        super().__init__(app)
        self._cors_header_fn = cors_header_fn

    async def dispatch(self, request: Request, call_next):
        path = request.url.path or "/"
        method = (request.method or "GET").upper()

        if os.getenv("CE_DISABLE_RATE_LIMIT", "0") != "1" and path.startswith("/api/") and method != "OPTIONS":
            bucket = _classify_bucket(path, method)
            client_ip = (request.client.host if request.client else "unknown") or "unknown"
            # Separate rate-limit client scopes cleanly if test override header isn't spoofed across sessions;
            # auth bearer hash distinguishes authenticated users behind shared NAT.
            auth_hdr = request.headers.get("authorization", "")
            key_suffix = str(hash(auth_hdr[-24:])) if len(auth_hdr) > 24 else "anon"
            allowed, remaining, retry_after = api_rate_limiter.check(f"{client_ip}:{key_suffix}", bucket)
            if not allowed:
                headers = {"Retry-After": str(retry_after), "X-RateLimit-Bucket": bucket}
                if self._cors_header_fn:
                    headers.update(self._cors_header_fn(request))
                return JSONResponse(
                    status_code=429,
                    content={
                        "success": False,
                        "error": {
                            "code": "RATE_LIMIT_EXCEEDED",
                            "message": f"Too many requests for '{bucket}' bucket. Retry after {retry_after}s.",
                            "retry_after_seconds": retry_after,
                        },
                    },
                    headers=headers,
                )
        else:
            remaining = None

        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if path.startswith("/api/") and not path.endswith("/openapi.json"):
            response.headers.setdefault("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
        if remaining is not None:
            response.headers.setdefault("X-RateLimit-Remaining", str(remaining))
        return response
