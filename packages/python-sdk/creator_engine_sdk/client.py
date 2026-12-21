"""Typed synchronous Python SDK for UniEraX Creator Engine."""

from __future__ import annotations

import hashlib
import hmac
from typing import Any, Dict, List, Optional

import httpx


class CreatorEngineError(RuntimeError):
    def __init__(self, message: str, status_code: Optional[int] = None) -> None:
        super().__init__(message)
        self.status_code = status_code


def verify_webhook_signature(secret: str, timestamp: str, body_bytes: bytes, signature_header: str) -> bool:
    msg = timestamp.encode("utf-8") + b"." + body_bytes
    expected = "sha256=" + hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_header.strip())


class CreatorEnginePythonClient:
    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8000/api/v1",
        token: Optional[str] = None,
        timeout: float = 30.0,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self._client = http_client or httpx.Client(timeout=timeout)

    def _headers(self) -> Dict[str, str]:
        hdrs: Dict[str, str] = {}
        if self.token:
            hdrs["Authorization"] = f"Bearer {self.token}"
        return hdrs

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.base_url}{path}"
        headers = {**self._headers(), **kwargs.pop("headers", {})}
        resp = self._client.request(method, url, headers=headers, **kwargs)
        if resp.status_code >= 400:
            try:
                detail = resp.json().get("detail") or resp.text
            except Exception:
                detail = resp.text
            raise CreatorEngineError(f"HTTP {resp.status_code}: {detail}", status_code=resp.status_code)
        ct = resp.headers.get("content-type", "")
        if "application/json" in ct:
            body = resp.json()
            return body.get("data", body) if isinstance(body, dict) and "data" in body else body
        return resp.content

    def health(self) -> Dict[str, Any]:
        return self._request("GET", "/health")

    def register(self, name: str, email: str, password: str) -> Dict[str, Any]:
        data = self._request("POST", "/auth/register", json={"name": name, "email": email, "password": password})
        self.token = data["access_token"]
        return data

    def login(self, email: str, password: str) -> Dict[str, Any]:
        data = self._request("POST", "/auth/login", json={"email": email, "password": password})
        self.token = data["access_token"]
        return data

    def list_workspaces(self) -> List[Dict[str, Any]]:
        return self._request("GET", "/workspaces/")

    def create_project(self, workspace_id: str, title: str, project_type: str = "campaign") -> Dict[str, Any]:
        return self._request("POST", "/projects/", json={"workspace_id": workspace_id, "title": title, "project_type": project_type})

    def list_templates(self) -> List[Dict[str, Any]]:
        return self._request("GET", "/scenes/templates")

    def create_scene(self, workspace_id: str, title: str, template_id: str = "tpl_product_launch", project_id: Optional[str] = None) -> Dict[str, Any]:
        return self._request("POST", "/scenes/", json={"workspace_id": workspace_id, "title": title, "template_id": template_id, "project_id": project_id})

    def export_scene(self, scene_id: str, fmt: str = "png") -> bytes:
        meta = self._request("POST", f"/scenes/{scene_id}/export", json={"formats": [fmt]})
        dl_url = meta["artifacts"][0]["download_url"]
        return self._request("GET", dl_url.replace("/api/v1", ""))

    def create_campaign(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("POST", "/campaigns/", json=payload)

    def execute_workflow(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("POST", "/workflows/execute", json=payload)

    def list_jobs(self, workspace_id: str) -> List[Dict[str, Any]]:
        return self._request("GET", f"/jobs/?workspace_id={workspace_id}")

    def register_webhook(self, workspace_id: str, url: str, events: Optional[List[str]] = None) -> Dict[str, Any]:
        return self._request("POST", "/developer/webhooks", json={"workspace_id": workspace_id, "url": url, "events": events or ["scene.exported"]})

    def validate_extension_manifest(self, manifest: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("POST", "/developer/extensions/validate", json=manifest)

    def openapi_coverage(self) -> Dict[str, Any]:
        return self._request("GET", "/developer/openapi-coverage")
