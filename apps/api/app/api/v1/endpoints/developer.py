"""
Creator Engine — Developer Platform: Signed Webhooks, Extension Manifests & OpenAPI Coverage (`/api/v1/developer`)
"""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json
import secrets
import socket
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_workspace_role
from app.schemas.common import APIResponse

router = APIRouter()

_WEBHOOK_STORE: Dict[str, Dict[str, Any]] = {}
_DELIVERY_LOG: List[Dict[str, Any]] = []
_SEEN_IDEMPOTENCY_KEYS: set[str] = set()

ALLOWED_EXTENSION_CAPABILITIES = {"export.preset", "scene.read", "brand.read", "asset.read"}
FORBIDDEN_EXTENSION_CAPABILITIES = {"shell.exec", "fs.write", "electron.ipc", "network.unrestricted"}


def _validate_webhook_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ("https", "http") or not parsed.hostname:
        raise HTTPException(status_code=400, detail="Webhook URL must use http:// or https:// with a valid hostname.")
    host = parsed.hostname.lower()
    if host in ("localhost", "127.0.0.1", "::1", "0.0.0.0") or host.endswith(".local"):
        raise HTTPException(status_code=400, detail="SSRF protection: loopback and local webhook destinations are blocked.")
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise HTTPException(status_code=400, detail="SSRF protection: private/reserved IP webhook destinations are blocked.")
    except ValueError:
        # Domain name: verify it does not resolve to private/loopback when resolvable
        try:
            resolved = socket.gethostbyname(host)
            ip = ipaddress.ip_address(resolved)
            if ip.is_private or ip.is_loopback or ip.is_link_local:
                raise HTTPException(status_code=400, detail="SSRF protection: destination resolves to private/loopback IP.")
        except socket.gaierror:
            pass


def sign_webhook_payload(secret: str, timestamp: str, body_bytes: bytes) -> str:
    msg = timestamp.encode("utf-8") + b"." + body_bytes
    digest = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def verify_webhook_signature(secret: str, timestamp: str, body_bytes: bytes, signature_header: str) -> bool:
    expected = sign_webhook_payload(secret, timestamp, body_bytes)
    return hmac.compare_digest(expected, signature_header.strip())


class WebhookRegisterRequest(BaseModel):
    workspace_id: str
    url: str = Field(..., min_length=10, max_length=500)
    events: List[str] = Field(default_factory=lambda: ["scene.exported", "campaign.completed", "review.decided"])


class WebhookTestDispatchRequest(BaseModel):
    event_type: str = "scene.exported"
    payload: Dict[str, Any] = Field(default_factory=dict)
    idempotency_key: Optional[str] = None
    offline_mode: bool = True


class ExtensionManifest(BaseModel):
    id: str = Field(..., min_length=3, max_length=100)
    version: str = Field(..., min_length=3, max_length=32)
    name: str = Field(..., min_length=2, max_length=120)
    capabilities: List[str] = Field(default_factory=list)
    permissions: List[str] = Field(default_factory=list)
    enabled: bool = False
    trusted: bool = False
    entrypoint: Optional[str] = None


@router.get("/webhooks", response_model=APIResponse[List[Dict[str, Any]]], summary="List Workspace Webhooks (Masked Secrets)")
async def list_webhooks(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    rows = [
        {k: v for k, v in w.items() if k != "secret"}
        for w in _WEBHOOK_STORE.values()
        if w["workspace_id"] == workspace_id and not w["revoked"]
    ]
    return APIResponse(data=rows)


@router.post("/webhooks", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Register Signed Webhook Endpoint")
async def register_webhook(
    req: WebhookRegisterRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Only workspace owners or admins may register webhooks.")
    _validate_webhook_url(req.url)
    hook_id = f"wh_{uuid.uuid4().hex[:12]}"
    raw_secret = f"whsec_{secrets.token_hex(24)}"
    rec = {
        "id": hook_id,
        "workspace_id": req.workspace_id,
        "url": req.url,
        "events": req.events,
        "secret": raw_secret,
        "secret_prefix": raw_secret[:12] + "...",
        "revoked": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _WEBHOOK_STORE[hook_id] = rec
    return APIResponse(
        data={**{k: v for k, v in rec.items() if k != "secret"}, "signing_secret_once": raw_secret},
        message="Webhook registered. Store signing_secret_once securely; it will not be shown again.",
    )


@router.delete("/webhooks/{hook_id}", response_model=APIResponse[Dict[str, Any]], summary="Revoke Webhook Endpoint")
async def revoke_webhook(
    hook_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    hook = _WEBHOOK_STORE.get(hook_id)
    if not hook:
        raise HTTPException(status_code=404, detail="Webhook not found.")
    role = await get_user_workspace_role(hook["workspace_id"], user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    hook["revoked"] = True
    return APIResponse(data={"id": hook_id, "revoked": True})


@router.post("/webhooks/{hook_id}/test-dispatch", response_model=APIResponse[Dict[str, Any]], summary="Build Signed Webhook Delivery Envelope (Offline-Safe)")
async def test_dispatch_webhook(
    hook_id: str,
    req: WebhookTestDispatchRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    hook = _WEBHOOK_STORE.get(hook_id)
    if not hook or hook["revoked"]:
        raise HTTPException(status_code=404, detail="Active webhook not found.")
    await get_user_workspace_role(hook["workspace_id"], user, db)

    idem = req.idempotency_key or str(uuid.uuid4())
    if idem in _SEEN_IDEMPOTENCY_KEYS:
        return APIResponse(data={"idempotency_key": idem, "deduplicated": True, "dispatched": False})
    _SEEN_IDEMPOTENCY_KEYS.add(idem)

    event_id = f"evt_{uuid.uuid4().hex[:12]}"
    ts = str(int(datetime.now(timezone.utc).timestamp()))
    envelope = {"event_id": event_id, "event_type": req.event_type, "workspace_id": hook["workspace_id"], "payload": req.payload}
    body_bytes = json.dumps(envelope, separators=(",", ":"), sort_keys=True).encode("utf-8")
    sig = sign_webhook_payload(hook["secret"], ts, body_bytes)

    log_entry = {
        "event_id": event_id,
        "hook_id": hook_id,
        "event_type": req.event_type,
        "idempotency_key": idem,
        "offline_mode": req.offline_mode,
        "dispatched": False if req.offline_mode else False,
        "headers_redacted": {
            "X-CreatorEngine-Event-Id": event_id,
            "X-CreatorEngine-Timestamp": ts,
            "X-CreatorEngine-Signature": sig[:20] + "...[redacted]",
        },
    }
    _DELIVERY_LOG.append(log_entry)
    return APIResponse(
        data={
            **log_entry,
            "signature": sig,
            "timestamp": ts,
            "body_json": body_bytes.decode("utf-8"),
        },
        message="Signed webhook envelope generated (offline_mode=true: no external network dispatch attempted).",
    )


@router.post("/extensions/validate", response_model=APIResponse[Dict[str, Any]], summary="Validate Extension Manifest & Capability Allowlist")
async def validate_extension_manifest(manifest: ExtensionManifest):
    forbidden = [c for c in manifest.capabilities if c in FORBIDDEN_EXTENSION_CAPABILITIES]
    unknown = [c for c in manifest.capabilities if c not in ALLOWED_EXTENSION_CAPABILITIES and c not in FORBIDDEN_EXTENSION_CAPABILITIES]
    errors: List[str] = []
    if forbidden:
        errors.append(f"Forbidden capabilities rejected: {', '.join(forbidden)}")
    if unknown:
        errors.append(f"Unsupported capabilities not in allowlist: {', '.join(unknown)}")
    if not manifest.trusted and manifest.enabled:
        errors.append("Untrusted extensions must remain disabled by default (enabled=false).")
    return APIResponse(
        data={
            "valid": len(errors) == 0,
            "errors": errors,
            "manifest": manifest.model_dump(),
            "allowed_capabilities": sorted(ALLOWED_EXTENSION_CAPABILITIES),
        }
    )


@router.get("/extensions/examples", response_model=APIResponse[List[Dict[str, Any]]], summary="List Built-In Safe Declarative Extension Presets")
async def list_extension_examples():
    return APIResponse(
        data=[
            {
                "id": "ext.aether.export_preset",
                "version": "1.0.0",
                "name": "Aether 4K PNG Export Preset",
                "capabilities": ["export.preset", "scene.read"],
                "permissions": ["read:workspace_scenes"],
                "enabled": True,
                "trusted": True,
                "preset_config": {"format": "png", "scale": 2, "color_profile": "sRGB"},
            }
        ]
    )


@router.get("/openapi-coverage", response_model=APIResponse[Dict[str, Any]], summary="Enumerate Supported OpenAPI Routes & Operation IDs")
async def get_openapi_coverage(request: Request):
    spec = request.app.openapi()
    operations = []
    for path, methods_map in sorted(spec.get("paths", {}).items()):
        for method, meta in sorted(methods_map.items()):
            if method.lower() in ("head", "options"):
                continue
            operations.append(
                {
                    "method": method.upper(),
                    "path": path,
                    "operation_id": meta.get("operationId", ""),
                    "summary": meta.get("summary", ""),
                }
            )
    return APIResponse(data={"total_operations": len(operations), "operations": operations})
