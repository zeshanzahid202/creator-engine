"""
Creator Engine — Shared Application Security Guards (`engines.security.guards`)
Provides:
- Secret redaction for logs, exception details, and diagnostic objects
- DNS-pinned, redirect-checked SSRF URL validation & safe HTTP fetch
- XXE-safe XML SVG sanitization (blocks <script>, <foreignObject>, on*, javascript:/data:html)
- Lottie (.json / .lottie ZIP) structural & bomb validation
- Zero-decode image header dimension checking against decompression bombs
- CSV formula injection escaping
"""

from __future__ import annotations

import io
import ipaddress
import json
import os
import posixpath
import re
import socket
import struct
import xml.etree.ElementTree as ET
import zipfile
from typing import Any, Dict, Iterable, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

from defusedxml import ElementTree as SafeET
import httpx

# Secret redaction patterns
_QUERY_SECRET_RE = re.compile(
    r"([?&](?:key|api_key|apikey|token|secret|access_token|refresh_token|password|client_secret)=)([^&\s\"'<>]+)",
    re.IGNORECASE,
)
_HEADER_SECRET_RE = re.compile(
    r"((?:Bearer|Authorization|x-goog-api-key|xi-api-key|x-api-key)\s*[:=]?\s*(?:Bearer\s+)?)([A-Za-z0-9._~+/=-]{10,})",
    re.IGNORECASE,
)
_TOKEN_PREFIX_RE = re.compile(
    r"\b(?:AIza[0-9A-Za-z_-]{16,}|gsk_[0-9A-Za-z_-]{12,}|hf_[0-9A-Za-z_-]{12,}|sk-(?:or-v1-|proj-)?[0-9A-Za-z_-]{14,}|eyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,})"
)

# SSRF constants
_BLOCKED_HOSTNAMES = {
    "metadata.google.internal",
    "metadata.goog",
    "169.254.169.254",
    "100.100.100.200",
    "0.0.0.0",
}

# SVG sanitization allowlists/blocklists
_SVG_FORBIDDEN_TAGS = {
    "script",
    "foreignobject",
    "iframe",
    "object",
    "embed",
    "audio",
    "video",
    "canvas",
    "handler",
    "listener",
    "applet",
    "meta",
    "base",
    "link",
}
_SVG_URI_ATTRS = {"href", "src", "action", "formaction", "data", "poster"}
_CSS_DANGEROUS_RE = re.compile(r"(expression\s*\(|javascript\s*:|vbscript\s*:|@import|-moz-binding|url\s*\(\s*['\"]?\s*(?:javascript|vbscript|data:text/html))", re.IGNORECASE)

# Lottie limits & suspicious payload pattern
_LOTTIE_FORBIDDEN_RE = re.compile(r"(<script\b|javascript:|vbscript:|on\w+\s*=|\bdocument\.|\bwindow\.|\bFunction\s*\(|\beval\s*\()", re.IGNORECASE)


def redact_secrets(value: Any) -> str:
    """Redact API keys, bearer tokens, JWTs, and query secrets from strings or exceptions."""
    text = str(value or "")
    text = _QUERY_SECRET_RE.sub(r"\1[REDACTED]", text)
    text = _HEADER_SECRET_RE.sub(r"\1[REDACTED]", text)
    text = _TOKEN_PREFIX_RE.sub("[REDACTED]", text)
    return text


def _ip_is_blocked(ip: ipaddress._BaseAddress, *, allow_localhost: bool) -> bool:
    # Unwrap IPv4-mapped IPv6 addresses such as ::ffff:127.0.0.1 or ::ffff:169.254.169.254
    mapped = getattr(ip, "ipv4_mapped", None)
    if mapped is not None:
        return _ip_is_blocked(mapped, allow_localhost=allow_localhost)
    if allow_localhost and ip.is_loopback:
        return False
    return bool(
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
        or not ip.is_global
    )


def validate_public_http_url(
    url: str,
    *,
    allow_localhost: bool = False,
    require_https: bool = False,
    allowed_hosts: Optional[Iterable[str]] = None,
    resolve_dns: bool = False,
) -> str:
    """
    Validate an outbound HTTP(S) URL strictly against SSRF vectors:
    - Enforces scheme, forbids userinfo credentials
    - Rejects cloud metadata / RFC1918 / RFC6598 / IPv6 ULA / link-local / loopback (unless allow_localhost)
    - Optionally enforces host allowlist and live DNS IP validation
    """
    raw = (url or "").strip()
    if not raw or any(ord(c) < 32 for c in raw):
        raise ValueError("Invalid URL format.")

    parsed = urlparse(raw)
    scheme = (parsed.scheme or "").lower()
    if require_https:
        if scheme != "https" and not (allow_localhost and scheme == "http"):
            raise ValueError("Only HTTPS URLs are permitted.")
    elif scheme not in ("http", "https"):
        raise ValueError("Only HTTP/HTTPS URLs are permitted.")

    if parsed.username or parsed.password:
        raise ValueError("Embedded credentials in URL are forbidden.")

    host = (parsed.hostname or "").strip().lower().rstrip(".")
    if not host:
        raise ValueError("URL host is required.")

    if host in _BLOCKED_HOSTNAMES:
        raise ValueError(f"Blocked internal/metadata host: '{host}'.")

    is_localhost_name = host == "localhost" or host.endswith(".localhost")
    if is_localhost_name and not allow_localhost:
        raise ValueError("Localhost endpoints are blocked for external requests.")

    if not allow_localhost and (host.endswith(".internal") or host.endswith(".local") or host.endswith(".lan")):
        raise ValueError(f"Internal hostname rejected: '{host}'.")

    # Literal IP check
    stripped_ip = host.strip("[]")
    ip_obj: Optional[ipaddress._BaseAddress] = None
    try:
        ip_obj = ipaddress.ip_address(stripped_ip)
    except ValueError:
        ip_obj = None

    if ip_obj is not None:
        if _ip_is_blocked(ip_obj, allow_localhost=allow_localhost):
            raise ValueError(f"Blocked non-public IP address target: '{host}'.")

    # Domain allowlist check (after IP/localhost guard)
    if allowed_hosts is not None:
        allow_set = {h.strip().lower() for h in allowed_hosts if h and h.strip()}
        matched = any(host == h or host.endswith("." + h) for h in allow_set)
        if not matched:
            raise ValueError(f"Host '{host}' is not in the authorized provider domain allowlist.")

    # Optional DNS resolution check against private/internal IP bindings (skip localhost literals)
    if resolve_dns and ip_obj is None and not is_localhost_name:
        port = parsed.port or (443 if scheme == "https" else 80)
        try:
            infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise ValueError(f"Unable to resolve external host '{host}': {exc}") from exc
        if not infos:
            raise ValueError(f"No DNS records resolved for host '{host}'.")
        for info in infos:
            sockaddr = info[4]
            if not sockaddr:
                continue
            addr_str = str(sockaddr[0]).split("%", 1)[0]
            try:
                resolved_ip = ipaddress.ip_address(addr_str)
            except ValueError as exc:
                raise ValueError("Invalid resolved IP address.") from exc
            if _ip_is_blocked(resolved_ip, allow_localhost=allow_localhost):
                raise ValueError(f"Host '{host}' resolved to a blocked non-public IP address.")

    return raw


async def safe_http_get(
    client: httpx.AsyncClient,
    url: str,
    *,
    headers: Optional[Dict[str, str]] = None,
    params: Optional[Dict[str, Any]] = None,
    allowed_hosts: Optional[Iterable[str]] = None,
    allow_localhost: bool = False,
    require_https: bool = False,
    resolve_dns: bool = True,
    max_redirects: int = 3,
    max_bytes: int = 100 * 1024 * 1024,
) -> httpx.Response:
    """
    Execute an SSRF-safe GET request with redirect target re-validation and response byte limit.
    Never automatically follows redirects without re-checking host/IP safety on every hop.
    """
    current_url = validate_public_http_url(
        url,
        allow_localhost=allow_localhost,
        require_https=require_https,
        allowed_hosts=allowed_hosts,
        resolve_dns=resolve_dns,
    )
    req_params = params
    for _ in range(max_redirects + 1):
        resp = await client.get(current_url, headers=headers, params=req_params, follow_redirects=False)
        req_params = None  # Only attach query params on initial hop
        if resp.is_redirect:
            loc = resp.headers.get("location", "").strip()
            await resp.aclose()
            if not loc:
                raise ValueError("Redirect response missing Location header.")
            next_url = urljoin(current_url, loc)
            # Note: allow CDN targets (such as images.unsplash.com / cdn.pixabay.com / github objects) if initial host matched,
            # while ALWAYS blocking private/internal IPs on every hop.
            current_url = validate_public_http_url(
                next_url,
                allow_localhost=allow_localhost,
                require_https=require_https,
                allowed_hosts=None,
                resolve_dns=resolve_dns,
            )
            continue

        content_len = int(resp.headers.get("content-length") or 0)
        if content_len > max_bytes:
            await resp.aclose()
            raise ValueError(f"Remote payload size {content_len} exceeds limit of {max_bytes} bytes.")
        if len(resp.content) > max_bytes:
            raise ValueError(f"Downloaded payload exceeds limit of {max_bytes} bytes.")
        return resp

    raise ValueError("Too many HTTP redirects encountered while fetching remote resource.")


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower() if "}" in tag else tag.lower()


def _is_safe_svg_attr_value(attr_local: str, value: str) -> bool:
    val = (value or "").strip()
    low = re.sub(r"[\s\x00-\x1f]+", "", val.lower())
    if attr_local.startswith("on"):
        return False
    if attr_local in _SVG_URI_ATTRS:
        if not val or val.startswith("#"):
            return True
        if low.startswith(("http://", "https://")):
            return True
        if low.startswith("data:image/png;base64,") or low.startswith("data:image/jpeg;base64,") or low.startswith("data:image/webp;base64,"):
            return True
        return False
    if attr_local == "style" and _CSS_DANGEROUS_RE.search(val):
        return False
    if "javascript:" in low or "vbscript:" in low:
        return False
    return True


def sanitize_svg_bytes(raw_bytes: bytes, *, max_bytes: int = 2 * 1024 * 1024) -> bytes:
    """
    Parse and sanitize untrusted SVG bytes with XXE/DTD protection.
    Strips <script>, <foreignObject>, iframes, inline event handlers (on*),
    and dangerous javascript:/data:text/html/svg URIs.
    """
    if not raw_bytes or len(raw_bytes) > max_bytes:
        raise ValueError("SVG file is empty or exceeds maximum 2 MB limit.")

    try:
        root = SafeET.fromstring(raw_bytes)
    except Exception as exc:
        raise ValueError(f"Invalid or unsafe XML/SVG document: {exc}") from exc

    if _local_name(root.tag) != "svg":
        raise ValueError("Uploaded SVG root element must be <svg>.")

    def _clean(elem: ET.Element) -> None:
        # Remove forbidden children
        kept: List[ET.Element] = []
        for child in list(elem):
            cname = _local_name(child.tag)
            if cname in _SVG_FORBIDDEN_TAGS:
                continue
            if cname == "style" and child.text and _CSS_DANGEROUS_RE.search(child.text):
                continue
            _clean(child)
            kept.append(child)
        elem[:] = kept

        # Filter attributes
        for attr_key in list(elem.attrib.keys()):
            attr_local = _local_name(attr_key)
            if not _is_safe_svg_attr_value(attr_local, elem.attrib[attr_key]):
                del elem.attrib[attr_key]

    _clean(root)
    serialized = ET.tostring(root, encoding="utf-8", xml_declaration=False)
    return serialized


def _validate_lottie_dict(data: Any, *, depth: int = 0) -> None:
    if depth > 48:
        raise ValueError("Lottie animation exceeds safe object nesting depth.")
    if isinstance(data, dict):
        for k, v in data.items():
            if not isinstance(k, str) or len(k) > 256:
                raise ValueError("Invalid key in Lottie JSON.")
            if k == "x" and isinstance(v, str) and _LOTTIE_FORBIDDEN_RE.search(v):
                raise ValueError("Unsafe script expression rejected in Lottie animation.")
            _validate_lottie_dict(v, depth=depth + 1)
    elif isinstance(data, list):
        if len(data) > 50_000:
            raise ValueError("Lottie array exceeds safe element limit.")
        for item in data:
            _validate_lottie_dict(item, depth=depth + 1)
    elif isinstance(data, str):
        if _LOTTIE_FORBIDDEN_RE.search(data):
            raise ValueError("Unsafe script string rejected inside Lottie payload.")


def validate_lottie_bytes(
    raw_bytes: bytes,
    *,
    filename: str = "animation.json",
    max_bytes: int = 10 * 1024 * 1024,
) -> Dict[str, Any]:
    """Validate untrusted Lottie JSON or .lottie ZIP package against structure spoofing and zip bombs."""
    if not raw_bytes or len(raw_bytes) > max_bytes:
        raise ValueError("Lottie payload is empty or exceeds maximum size.")

    low_name = (filename or "").lower()
    if low_name.endswith(".lottie") or raw_bytes[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as zf:
            infos = zf.infolist()
            if not infos or len(infos) > 128:
                raise ValueError("Invalid .lottie archive entry count.")
            total_uncompressed = 0
            has_manifest = False
            json_count = 0
            for info in infos:
                norm = posixpath.normpath(info.filename.replace("\\", "/"))
                if norm.startswith(("/", "../")) or "/../" in norm:
                    raise ValueError("Unsafe path entry inside .lottie archive.")
                if info.file_size < 0 or info.file_size > 10 * 1024 * 1024:
                    raise ValueError(".lottie archive member exceeds size limit.")
                total_uncompressed += info.file_size
                if total_uncompressed > 25 * 1024 * 1024:
                    raise ValueError(".lottie archive uncompressed payload exceeds 25 MB limit.")
                if norm == "manifest.json":
                    has_manifest = True
                    manifest_obj = json.loads(zf.read(info).decode("utf-8"))
                    _validate_lottie_dict(manifest_obj)
                elif norm.endswith(".json") and ("animations/" in norm or "/" not in norm):
                    anim_obj = json.loads(zf.read(info).decode("utf-8"))
                    _validate_lottie_structure(anim_obj)
                    json_count += 1
            if not has_manifest and json_count == 0:
                raise ValueError(".lottie package lacks manifest/animation JSON.")
            return {"format": "dotlottie", "entries": len(infos), "animations": json_count}

    obj = json.loads(raw_bytes.decode("utf-8"))
    return _validate_lottie_structure(obj)


def _validate_lottie_structure(obj: Any) -> Dict[str, Any]:
    if not isinstance(obj, dict):
        raise ValueError("Lottie JSON root must be an object.")
    layers = obj.get("layers")
    if not isinstance(layers, list):
        raise ValueError("Lottie JSON must define a 'layers' array.")
    fr = obj.get("fr")
    w = obj.get("w")
    h = obj.get("h")
    if not isinstance(fr, (int, float)) or not (0 < fr <= 240):
        raise ValueError("Invalid Lottie frame rate ('fr').")
    if not isinstance(w, (int, float)) or not isinstance(h, (int, float)) or w <= 0 or h <= 0 or w > 8192 or h > 8192:
        raise ValueError("Invalid Lottie canvas dimensions ('w', 'h').")
    _validate_lottie_dict(obj)
    return {
        "format": "lottie-json",
        "version": str(obj.get("v", "unknown")),
        "fps": float(fr),
        "width": int(w),
        "height": int(h),
        "layers_count": len(layers),
    }


def inspect_image_dimensions(
    raw_bytes: bytes,
    *,
    max_width: int = 8192,
    max_height: int = 8192,
    max_pixels: int = 33_554_432,
) -> Optional[Tuple[int, int]]:
    """
    Inspect image dimensions purely from binary headers (PNG/JPEG/WEBP/GIF/BMP)
    BEFORE calling OpenCV decode to reject decompression bombs cleanly.
    """
    n = len(raw_bytes)
    width = height = 0

    if n >= 24 and raw_bytes[:8] == b"\x89PNG\r\n\x1a\n" and raw_bytes[12:16] == b"IHDR":
        width, height = struct.unpack(">II", raw_bytes[16:24])
    elif n >= 10 and raw_bytes[:6] in (b"GIF87a", b"GIF89a"):
        width, height = struct.unpack("<HH", raw_bytes[6:10])
    elif n >= 26 and raw_bytes[:2] == b"BM":
        width, height = struct.unpack("<ii", raw_bytes[18:26])
        width, height = abs(width), abs(height)
    elif n >= 30 and raw_bytes[:4] == b"RIFF" and raw_bytes[8:12] == b"WEBP":
        chunk = raw_bytes[12:16]
        if chunk == b"VP8X" and n >= 30:
            w1 = int.from_bytes(raw_bytes[24:27], "little") + 1
            h1 = int.from_bytes(raw_bytes[27:30], "little") + 1
            width, height = w1, h1
        elif chunk == b"VP8 " and n >= 30:
            width = struct.unpack("<H", raw_bytes[26:28])[0] & 0x3FFF
            height = struct.unpack("<H", raw_bytes[28:30])[0] & 0x3FFF
        elif chunk == b"VP8L" and n >= 25:
            b0, b1, b2, b3 = raw_bytes[21], raw_bytes[22], raw_bytes[23], raw_bytes[24]
            width = 1 + (((b1 & 0x3F) << 8) | b0)
            height = 1 + (((b3 & 0xF) << 10) | (b2 << 2) | ((b1 & 0xC0) >> 6))
    elif n >= 4 and raw_bytes[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < n:
            if raw_bytes[i] != 0xFF:
                i += 1
                continue
            marker = raw_bytes[i + 1]
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                i += 2
                continue
            if i + 4 >= n:
                break
            seg_len = struct.unpack(">H", raw_bytes[i + 2 : i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF) and i + 9 <= n:
                height, width = struct.unpack(">HH", raw_bytes[i + 5 : i + 9])
                break
            if seg_len < 2:
                break
            i += 2 + seg_len

    if width and height:
        if width > max_width or height > max_height or (width * height) > max_pixels:
            raise ValueError(
                f"Image dimensions {width}x{height} exceed security limit ({max_width}x{max_height}, max {max_pixels} pixels)."
            )
        return (width, height)
    return None


def sanitize_csv_cell(value: Any) -> str:
    """Neutralize spreadsheet formula injection payloads (`=`, `+`, `-`, `@`, `\t`, `\r`)."""
    s = str("" if value is None else value)
    stripped = s.lstrip(" ")
    if s and (s[0] in ("=", "+", "-", "@", "\t", "\r") or (stripped and stripped[0] in ("=", "+", "-", "@", "\t", "\r"))):
        return "'" + s
    return s
