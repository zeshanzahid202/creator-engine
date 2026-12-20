"""
Creator Engine — External Media Discovery & Compliance Service (`engines.media.external_assets`)
Supports:
- Openverse (images & audio, no key, commercial filter, attribution metadata)
- Unsplash (images, mandatory photographer attribution + download-event tracking!)
- Pixabay (images & videos, 24-hour local response cache per Pixabay API TOS!)
- Iconify (vector icon search + SVG URLs + license metadata)
- Pexels (explicitly DISABLED until API access is confirmed)
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import httpx

from engines.intelligence.external_providers import (
    ExternalProviderRegistry,
    external_provider_registry,
    request_with_bounded_retry,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_PIXABAY_CACHE_TTL_SECONDS = 24 * 60 * 60  # 24 hours per Pixabay API guideline
_MAX_IMPORT_BYTES = 25 * 1024 * 1024


def _storage_base() -> Path:
    try:
        from app.config.settings import settings
        return Path(settings.MEDIA_STORAGE_ROOT)
    except Exception:
        return _REPO_ROOT / "storage"


def _cache_dir() -> Path:
    env_dir = os.getenv("EXTERNAL_CACHE_DIR", "").strip()
    d = Path(env_dir) if env_dir else (_storage_base() / "cache" / "external")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _imports_dir() -> Path:
    env_dir = os.getenv("EXTERNAL_IMPORTS_DIR", "").strip()
    d = Path(env_dir) if env_dir else (_storage_base() / "cache" / "imports")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _validate_external_url(url: str, *, resolve_dns: bool = False) -> str:
    from engines.security.guards import validate_public_http_url

    return validate_public_http_url(url, allow_localhost=False, require_https=False, resolve_dns=resolve_dns)


def _safe_filename(name: str, fallback_ext: str = "") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "_", name).strip("._") or f"asset_{uuid.uuid4().hex[:8]}"
    if fallback_ext and not cleaned.lower().endswith(fallback_ext.lower()):
        cleaned = f"{cleaned}{fallback_ext}"
    return cleaned[:120]


def _append_unsplash_utm(url: Optional[str]) -> Optional[str]:
    if not url:
        return None
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}utm_source=creator_engine&utm_medium=referral"


class PixabayCache:
    """Persistent 24-hour JSON response cache respecting Pixabay API caching guidelines."""

    def __init__(self, cache_root: Optional[Path] = None, ttl_seconds: int = _PIXABAY_CACHE_TTL_SECONDS):
        self._explicit_root = Path(cache_root) if cache_root else None
        self.ttl_seconds = ttl_seconds

    @property
    def root(self) -> Path:
        d = self._explicit_root or (_cache_dir() / "pixabay")
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _key_path(self, key: str) -> Path:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:32]
        return self.root / f"{digest}.json"

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        path = self._key_path(key)
        if not path.is_file():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if (time.time() - float(payload.get("cached_at", 0))) > self.ttl_seconds:
                path.unlink(missing_ok=True)
                return None
            return payload.get("data")
        except Exception:
            return None

    def set(self, key: str, data: Dict[str, Any]) -> None:
        path = self._key_path(key)
        path.write_text(json.dumps({"cached_at": time.time(), "data": data}), encoding="utf-8")


class ExternalAssetService:
    """Unified discovery across Openverse, Unsplash, Pixabay (24h cached), and Iconify."""

    def __init__(
        self,
        registry: Optional[ExternalProviderRegistry] = None,
        pixabay_cache: Optional[PixabayCache] = None,
    ):
        self.registry = registry or external_provider_registry
        self.pixabay_cache = pixabay_cache or PixabayCache()

    async def search(
        self,
        query: str,
        asset_type: str = "all",  # all | image | audio | video | icon
        source: str = "all",  # all | openverse | unsplash | pixabay | iconify | pexels
        commercial_only: bool = True,
        page: int = 1,
        page_size: int = 12,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        q = (query or "").strip() or "studio"
        page_size = max(1, min(page_size, 24))
        offline_mode = bool(self.registry.get_settings(workspace_id=workspace_id).get("offline_mode", False))
        results: List[Dict[str, Any]] = []
        source_status: Dict[str, Dict[str, Any]] = {}

        if source == "pexels":
            source_status["pexels"] = {"status": "disabled", "count": 0, "message": "Pexels is disabled until API access becomes available."}
            return {"query": q, "results": [], "source_status": source_status, "offline_mode": offline_mode}

        if offline_mode:
            source_status["offline"] = {"status": "offline", "count": 0, "message": "Offline Mode active — use built-in CC0 Stock Library, local Lucide icons, and cached TypeVault fonts."}
            return {"query": q, "results": [], "source_status": source_status, "offline_mode": True}

        if source in ("all", "openverse") and asset_type in ("all", "image", "audio"):
            ov_items: List[Dict[str, Any]] = []
            ov_err = None
            if asset_type in ("all", "image"):
                ri = await self._search_openverse("images", q, commercial_only, page, page_size if asset_type == "image" else 8)
                ov_items.extend(ri["items"])
                ov_err = ri.get("error")
            if asset_type in ("all", "audio"):
                ra = await self._search_openverse("audio", q, commercial_only, page, page_size if asset_type == "audio" else 6)
                ov_items.extend(ra["items"])
                ov_err = ov_err or ra.get("error")
            results.extend(ov_items)
            source_status["openverse"] = {"status": "ok" if ov_items or not ov_err else "error", "count": len(ov_items), "message": ov_err or "Live Openverse API"}

        if source in ("all", "iconify") and asset_type in ("all", "icon"):
            ir = await self._search_iconify(q, limit=min(page_size, 18))
            results.extend(ir["items"])
            source_status["iconify"] = ir["status"]

        if source in ("all", "unsplash") and asset_type in ("all", "image"):
            u_key = self.registry.get_secret("unsplash", workspace_id=workspace_id)
            if not u_key:
                source_status["unsplash"] = {"status": "not_configured", "count": 0, "message": "Configure UNSPLASH_ACCESS_KEY in Integrations."}
            else:
                ur = await self._search_unsplash(q, u_key, page, page_size if asset_type == "image" else 6, workspace_id=workspace_id)
                results.extend(ur["items"])
                source_status["unsplash"] = ur["status"]

        if source in ("all", "pixabay") and asset_type in ("all", "image", "video"):
            p_key = self.registry.get_secret("pixabay", workspace_id=workspace_id)
            if not p_key:
                source_status["pixabay"] = {"status": "not_configured", "count": 0, "message": "Configure PIXABAY_API_KEY in Integrations."}
            else:
                p_items: List[Dict[str, Any]] = []
                p_err = None
                cache_hits = 0
                if asset_type in ("all", "image"):
                    rpi = await self._search_pixabay("image", q, p_key, page, page_size if asset_type == "image" else 6)
                    p_items.extend(rpi["items"])
                    p_err = rpi.get("error")
                    if rpi.get("cached"):
                        cache_hits += 1
                if asset_type in ("all", "video"):
                    rpv = await self._search_pixabay("video", q, p_key, page, page_size if asset_type == "video" else 4)
                    p_items.extend(rpv["items"])
                    p_err = p_err or rpv.get("error")
                    if rpv.get("cached"):
                        cache_hits += 1
                results.extend(p_items)
                source_status["pixabay"] = {
                    "status": "ok" if p_items or not p_err else "error",
                    "count": len(p_items),
                    "cached": cache_hits > 0,
                    "message": p_err or ("Cached (24h Pixabay policy)" if cache_hits else "Live Pixabay API (cached 24h)"),
                }

        if source == "all":
            source_status["pexels"] = {"status": "disabled", "count": 0, "message": "Disabled until API access becomes available."}

        return {"query": q, "page": page, "commercial_only": commercial_only, "offline_mode": False, "results": results, "source_status": source_status}

    async def _search_openverse(self, kind: str, query: str, commercial_only: bool, page: int, page_size: int) -> Dict[str, Any]:
        params: Dict[str, Any] = {"q": query, "page": page, "page_size": page_size}
        if commercial_only:
            params["license_type"] = "commercial"
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                r, _ = await request_with_bounded_retry(
                    client,
                    "GET",
                    f"https://api.openverse.org/v1/{kind}/",
                    max_retries=1,
                    params=params,
                    headers={"User-Agent": "CreatorEngine/1.0"},
                )
                if r.status_code != 200:
                    return {"items": [], "error": f"Openverse {kind} HTTP {r.status_code}"}
                items = []
                for row in r.json().get("results", []):
                    lic = str(row.get("license", "")).upper()
                    ver = row.get("license_version", "")
                    lic_label = f"CC {lic} {ver}".strip() if lic and lic not in ("CC0", "PDM") else (lic or "Creative Commons")
                    items.append({
                        "id": f"openverse:{kind}:{row.get('id')}",
                        "title": row.get("title") or f"Openverse {kind[:-1]}",
                        "asset_type": "audio" if kind == "audio" else "image",
                        "source": "openverse",
                        "source_label": f"Openverse ({row.get('source', 'CC')})",
                        "preview_url": row.get("thumbnail") or row.get("url"),
                        "download_url": row.get("url"),
                        "source_url": row.get("foreign_landing_url") or row.get("url"),
                        "author": row.get("creator") or "Unknown creator",
                        "license": lic_label,
                        "license_url": row.get("license_url") or "https://creativecommons.org/licenses/",
                        "commercial_use": "NC" not in lic,
                        "attribution_required": lic not in ("CC0", "PDM"),
                        "attribution_text": row.get("attribution") or f'"{row.get("title")}" by {row.get("creator")} ({lic_label})',
                        "provenance": f"Openverse v1/{kind} • provider={row.get('source', 'openverse')}",
                        "metadata": {"width": row.get("width"), "height": row.get("height"), "duration": row.get("duration"), "filetype": row.get("filetype")},
                    })
                return {"items": items, "error": None}
        except Exception as exc:
            return {"items": [], "error": f"Openverse error: {type(exc).__name__}"}

    async def _search_iconify(self, query: str, limit: int = 12) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                r = await client.get("https://api.iconify.design/search", params={"query": query, "limit": limit})
                if r.status_code != 200:
                    return {"items": [], "status": {"status": "error", "count": 0, "message": f"Iconify HTTP {r.status_code}"}}
                data = r.json()
                cols = data.get("collections", {})
                items = []
                for name in data.get("icons", []):
                    prefix = name.split(":")[0] if ":" in name else ""
                    ci = cols.get(prefix, {})
                    lic = ci.get("license") or {}
                    lic_title = lic.get("title") or "Open Source Icon License"
                    svg_url = f"https://api.iconify.design/{name.replace(':', '/')}.svg"
                    items.append({
                        "id": f"iconify:{name}",
                        "title": name,
                        "asset_type": "icon",
                        "source": "iconify",
                        "source_label": f"Iconify ({ci.get('name', prefix)})",
                        "preview_url": svg_url,
                        "download_url": svg_url,
                        "source_url": f"https://icon-sets.iconify.design/{prefix}/",
                        "author": (ci.get("author") or {}).get("name", prefix or "Iconify"),
                        "license": lic_title,
                        "license_url": lic.get("url", "https://iconify.design/docs/icons/"),
                        "commercial_use": True,
                        "attribution_required": "cc-by" in lic_title.lower(),
                        "attribution_text": f"Icon '{name}' ({lic_title})",
                        "provenance": f"Iconify API ({prefix})",
                        "metadata": {"icon_name": name, "collection": prefix},
                    })
                return {"items": items, "status": {"status": "ok", "count": len(items), "message": "Live Iconify API"}}
        except Exception as exc:
            return {"items": [], "status": {"status": "error", "count": 0, "message": f"Iconify error: {type(exc).__name__}"}}

    async def _search_unsplash(
        self,
        query: str,
        api_key: str,
        page: int,
        per_page: int,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                r, _ = await request_with_bounded_retry(
                    client,
                    "GET",
                    "https://api.unsplash.com/search/photos",
                    max_retries=1,
                    params={"query": query, "page": page, "per_page": per_page},
                    headers={"Authorization": f"Client-ID {api_key}", "Accept-Version": "v1"},
                )
                if r.status_code != 200:
                    return {"items": [], "status": {"status": "error", "count": 0, "message": f"Unsplash HTTP {r.status_code}"}}
                rem = r.headers.get("X-Ratelimit-Remaining")
                if rem is not None:
                    self.registry.vault.record_telemetry(
                        "unsplash",
                        workspace_id=workspace_id,
                        success=True,
                        quota={"label": "Rate Limit", "used": f"{rem} left", "limit": r.headers.get("X-Ratelimit-Limit", "50/hr"), "cost": "$0.00"},
                    )
                items = []
                for row in r.json().get("results", []):
                    user = row.get("user") or {}
                    links = row.get("links") or {}
                    urls = row.get("urls") or {}
                    user_url = _append_unsplash_utm((user.get("links") or {}).get("html"))
                    items.append({
                        "id": f"unsplash:{row.get('id')}",
                        "title": row.get("alt_description") or row.get("description") or "Unsplash Photo",
                        "asset_type": "image",
                        "source": "unsplash",
                        "source_label": "Unsplash",
                        "preview_url": urls.get("small"),
                        "download_url": urls.get("regular"),
                        "source_url": _append_unsplash_utm(links.get("html")),
                        "download_location": links.get("download_location"),  # Mandatory event tracking
                        "author": user.get("name") or "Unsplash Photographer",
                        "author_url": user_url,
                        "license": "Unsplash License",
                        "license_url": "https://unsplash.com/license",
                        "commercial_use": True,
                        "attribution_required": True,
                        "attribution_text": f"Photo by {user.get('name', 'Creator')} on Unsplash",
                        "provenance": f"Unsplash API • id={row.get('id')}",
                        "metadata": {"width": row.get("width"), "height": row.get("height"), "download_location": links.get("download_location")},
                    })
                return {"items": items, "status": {"status": "ok", "count": len(items), "message": "Live Unsplash API"}}
        except Exception as exc:
            return {"items": [], "status": {"status": "error", "count": 0, "message": f"Unsplash error: {type(exc).__name__}"}}

    async def trigger_unsplash_download(self, download_location: str, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """Fire Unsplash's required download-event tracking callback per Unsplash API guidelines."""
        from engines.security.guards import safe_http_get, validate_public_http_url

        api_key = self.registry.get_secret("unsplash", workspace_id=workspace_id)
        if not api_key:
            raise ValueError("Unsplash Access Key is not configured.")
        validate_public_http_url(
            download_location,
            allow_localhost=False,
            require_https=True,
            allowed_hosts={"api.unsplash.com"},
            resolve_dns=False,
        )
        async with httpx.AsyncClient(timeout=8.0) as client:
            r = await safe_http_get(
                client,
                download_location,
                headers={"Authorization": f"Client-ID {api_key}", "Accept-Version": "v1"},
                allowed_hosts={"api.unsplash.com"},
                require_https=True,
                resolve_dns=False,
                max_redirects=0,
            )
            if r.status_code != 200:
                raise RuntimeError(f"Unsplash download tracking failed with HTTP {r.status_code}")
            return {"tracked": True, "status_code": r.status_code, "url": r.json().get("url")}

    async def _search_pixabay(self, kind: str, query: str, api_key: str, page: int, per_page: int) -> Dict[str, Any]:
        cache_key = f"pixabay:{kind}:{query.lower()}:{page}:{per_page}"
        cached = self.pixabay_cache.get(cache_key)
        if cached is not None:
            return {"items": cached.get("items", []), "error": None, "cached": True}

        endpoint = "https://pixabay.com/api/" if kind == "image" else "https://pixabay.com/api/videos/"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                r, _ = await request_with_bounded_retry(
                    client,
                    "GET",
                    endpoint,
                    max_retries=1,
                    params={"key": api_key, "q": query, "page": page, "per_page": per_page, "safesearch": "true"},
                )
                if r.status_code != 200:
                    return {"items": [], "error": f"Pixabay {kind} HTTP {r.status_code}", "cached": False}
                rem = r.headers.get("X-RateLimit-Remaining")
                if rem is not None:
                    self.registry.vault.record_telemetry(
                        "pixabay",
                        success=True,
                        quota={"label": "Rate Limit (24h cached)", "used": f"{rem} left", "limit": r.headers.get("X-RateLimit-Limit", "100/60s"), "cost": "$0.00"},
                    )
                items = []
                for row in r.json().get("hits", []):
                    if kind == "video":
                        videos = row.get("videos") or {}
                        med = videos.get("medium") or videos.get("small") or {}
                        items.append({
                            "id": f"pixabay:video:{row.get('id')}",
                            "title": row.get("tags") or "Pixabay Video",
                            "asset_type": "video",
                            "source": "pixabay",
                            "source_label": "Pixabay Video",
                            "preview_url": med.get("thumbnail"),
                            "download_url": med.get("url"),
                            "source_url": row.get("pageURL"),
                            "author": row.get("user") or "Pixabay Creator",
                            "license": "Pixabay Content License",
                            "license_url": "https://pixabay.com/service/license-summary/",
                            "commercial_use": True,
                            "attribution_required": False,
                            "attribution_text": f"Video by {row.get('user', 'Creator')} via Pixabay",
                            "provenance": f"Pixabay Video API • id={row.get('id')} (cached 24h)",
                            "metadata": {"duration": row.get("duration"), "width": med.get("width"), "height": med.get("height")},
                        })
                    else:
                        items.append({
                            "id": f"pixabay:image:{row.get('id')}",
                            "title": row.get("tags") or "Pixabay Image",
                            "asset_type": "image",
                            "source": "pixabay",
                            "source_label": "Pixabay Photo",
                            "preview_url": row.get("webformatURL"),
                            "download_url": row.get("largeImageURL") or row.get("webformatURL"),
                            "source_url": row.get("pageURL"),
                            "author": row.get("user") or "Pixabay Creator",
                            "license": "Pixabay Content License",
                            "license_url": "https://pixabay.com/service/license-summary/",
                            "commercial_use": True,
                            "attribution_required": False,
                            "attribution_text": f"Image by {row.get('user', 'Creator')} via Pixabay",
                            "provenance": f"Pixabay Image API • id={row.get('id')} (cached 24h)",
                            "metadata": {"width": row.get("imageWidth"), "height": row.get("imageHeight")},
                        })
                self.pixabay_cache.set(cache_key, {"items": items})
                return {"items": items, "error": None, "cached": False}
        except Exception as exc:
            return {"items": [], "error": f"Pixabay {kind} error: {type(exc).__name__}", "cached": False}

    async def import_asset_file(self, asset: Dict[str, Any], workspace_id: str = "default") -> Dict[str, Any]:
        """Download a single authorized asset locally (SSRF-safe, SVG-sanitized, image-dimension checked)."""
        from engines.security.guards import (
            inspect_image_dimensions,
            safe_http_get,
            sanitize_svg_bytes,
            validate_lottie_bytes,
            validate_public_http_url,
        )

        if asset.get("source") == "unsplash":
            dl_loc = asset.get("download_location") or (asset.get("metadata") or {}).get("download_location")
            if dl_loc:
                try:
                    await self.trigger_unsplash_download(str(dl_loc), workspace_id=workspace_id)
                except Exception:
                    pass

        url = asset.get("download_url") or asset.get("preview_url")
        if not url:
            raise ValueError("Asset does not include a downloadable URL.")
        validate_public_http_url(url, allow_localhost=False, require_https=False, resolve_dns=True)

        safe_ws = re.sub(r"[^a-zA-Z0-9_-]+", "", workspace_id)[:40] or "default"
        dest_dir = _imports_dir() / safe_ws
        dest_dir.mkdir(parents=True, exist_ok=True)

        async with httpx.AsyncClient(timeout=25.0) as client:
            r = await safe_http_get(
                client,
                url,
                headers={"User-Agent": "CreatorEngine/1.0"},
                allow_localhost=False,
                resolve_dns=True,
                max_redirects=3,
                max_bytes=_MAX_IMPORT_BYTES,
            )
            if r.status_code != 200:
                raise RuntimeError(f"Asset download failed with HTTP {r.status_code}")
            payload = r.content
            if len(payload) > _MAX_IMPORT_BYTES:
                raise ValueError("Asset exceeds 25 MB single-file import limit.")
            ctype = (r.headers.get("content-type") or "").split(";")[0].strip().lower()
            ext_map = {
                "image/jpeg": ".jpg",
                "image/png": ".png",
                "image/webp": ".webp",
                "image/svg+xml": ".svg",
                "audio/mpeg": ".mp3",
                "audio/wav": ".wav",
                "audio/ogg": ".ogg",
                "video/mp4": ".mp4",
                "application/json": ".json",
            }
            parsed_ext = os.path.splitext(urlparse(url).path)[1].lower()
            ext = ext_map.get(ctype) or (parsed_ext if len(parsed_ext) <= 6 else ".bin")
            if ext == ".svg" or ctype == "image/svg+xml":
                payload = sanitize_svg_bytes(payload)
                ctype = "image/svg+xml"
            elif ext in (".png", ".jpg", ".jpeg", ".webp"):
                inspect_image_dimensions(payload)
            elif ext in (".json", ".lottie"):
                validate_lottie_bytes(payload, filename=f"import{ext}")

            fname = _safe_filename(f"{asset.get('source', 'ext')}_{str(asset.get('title', 'asset'))[:40]}_{uuid.uuid4().hex[:6]}", ext)
            out_path = dest_dir / fname
            out_path.write_bytes(payload)

            return {
                "id": uuid.uuid4().hex,
                "workspace_id": safe_ws,
                "file_name": fname,
                "mime_type": ctype or "application/octet-stream",
                "file_size_bytes": len(payload),
                "local_path": str(out_path.resolve()),
                "source": asset.get("source"),
                "license": asset.get("license"),
                "attribution_text": asset.get("attribution_text"),
            }


external_asset_service = ExternalAssetService()
