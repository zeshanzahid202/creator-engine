"""
Creator Engine — Curated Offline Google Fonts Library Engine (`engines.media.font_library`)

Integrates Google Fonts' official GitHub repository (https://github.com/google/fonts, branch: main)
as an on-demand offline typography library.

Design principles:
- Zero font binaries bundled in the repository; only lightweight metadata ships in
  `engines/media/data/google_fonts_catalog.json`.
- Selected font binaries (.ttf) are downloaded strictly on demand into
  `{cache_root}/{licenseDir}/{slug}/`.
- Every downloaded family automatically preserves its official license file
  (`OFL.txt`, `LICENSE.txt`, or `UFL.txt`) alongside optional `AUTHORS.txt` /
  `CONTRIBUTORS.txt` notices and a `manifest.json` provenance record.
- Strict allow-listed upstream URL checks and path traversal protection.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

RAW_BASE = "https://raw.githubusercontent.com/google/fonts/main"
REPO_URL = "https://github.com/google/fonts/tree/main"
ALLOWED_LICENSE_DIRS = {"ofl", "apache", "ufl"}
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
SAFE_FILENAME_RE = re.compile(r"^[A-Za-z0-9._\[\],-]+$")
USER_AGENT = "CreatorEngine-ATELIER-FontLibrary/1.0"

LICENSE_DEFAULTS: Dict[str, Tuple[str, str]] = {
    "ofl": ("OFL.txt", "OFL"),
    "apache": ("LICENSE.txt", "APACHE2"),
    "ufl": ("UFL.txt", "UFL"),
}

CATEGORY_MAP: Dict[str, str] = {
    "SERIF": "serif",
    "SANS_SERIF": "sans-serif",
    "DISPLAY": "display",
    "HANDWRITING": "handwriting",
    "MONOSPACE": "monospace",
}

SUBSET_LABELS: Dict[str, str] = {
    "latin": "Latin",
    "latin-ext": "Latin Extended",
    "cyrillic": "Cyrillic",
    "cyrillic-ext": "Cyrillic Extended",
    "greek": "Greek",
    "greek-ext": "Greek Extended",
    "vietnamese": "Vietnamese",
    "arabic": "Arabic",
    "hebrew": "Hebrew",
    "devanagari": "Devanagari",
    "bengali": "Bengali",
    "tamil": "Tamil",
    "telugu": "Telugu",
    "gujarati": "Gujarati",
    "kannada": "Kannada",
    "malayalam": "Malayalam",
    "thai": "Thai",
    "japanese": "Japanese",
    "korean": "Korean",
    "chinese-simplified": "Chinese (Simplified)",
    "chinese-traditional": "Chinese (Traditional)",
    "khmer": "Khmer",
    "myanmar": "Myanmar",
    "symbols": "Symbols",
    "symbols2": "Symbols 2",
    "math": "Math",
}

CATALOG_PATH = Path(__file__).resolve().parent / "data" / "google_fonts_catalog.json"

_MIME_MAP = {
    ".ttf": "font/ttf",
    ".otf": "font/otf",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".txt": "text/plain; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".html": "text/html; charset=utf-8",
}

_catalog_cache: Optional[Dict[str, Any]] = None


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def get_font_mime_type(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    return _MIME_MAP.get(ext, "application/octet-stream")


def is_safe_google_fonts_url(url_str: str) -> bool:
    """Allow-list only HTTPS raw.githubusercontent.com/google/fonts/main/ URLs without traversal."""
    try:
        parsed = urllib.parse.urlparse(url_str)
    except Exception:
        return False
    return (
        parsed.scheme == "https"
        and parsed.netloc == "raw.githubusercontent.com"
        and parsed.path.startswith("/google/fonts/main/")
        and ".." not in urllib.parse.unquote(parsed.path)
    )


def safe_font_path(cache_root: Path, license_dir: str, slug: str, filename: str = "") -> Path:
    """Resolve a path strictly inside `{cache_root}/{license_dir}/{slug}/`."""
    if license_dir not in ALLOWED_LICENSE_DIRS:
        raise ValueError(f"Invalid license directory: {license_dir}")
    if not SLUG_RE.match(slug or ""):
        raise ValueError(f"Invalid font slug: {slug}")
    root_resolved = cache_root.resolve()
    base = (root_resolved / license_dir / slug).resolve()
    try:
        base.relative_to(root_resolved)
    except ValueError as exc:
        raise ValueError("Path traversal rejected") from exc
    if not filename:
        return base
    if (
        not SAFE_FILENAME_RE.match(filename)
        or ".." in filename
        or "/" in filename
        or "\\" in filename
    ):
        raise ValueError(f"Invalid filename: {filename}")
    full = (base / filename).resolve()
    try:
        full.relative_to(base)
    except ValueError as exc:
        raise ValueError("Path traversal rejected") from exc
    return full


def load_font_catalog(reload: bool = False) -> Dict[str, Any]:
    global _catalog_cache
    if _catalog_cache is not None and not reload:
        return _catalog_cache
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    _catalog_cache = data
    return data


def list_catalog_fonts(
    category: str = "all",
    script: str = "all",
    license_code: str = "all",
    query: str = "",
) -> Dict[str, Any]:
    catalog = load_font_catalog()
    fonts: List[Dict[str, Any]] = catalog.get("fonts", [])
    q = (query or "").strip().lower()
    cat = (category or "all").strip().lower()
    scr = (script or "all").strip().lower()
    lic = (license_code or "all").strip().upper()

    filtered: List[Dict[str, Any]] = []
    for f in fonts:
        if cat == "variable" and not f.get("isVariable"):
            continue
        elif cat == "multilingual" and not f.get("isMultilingual"):
            continue
        elif cat in ("serif", "sans-serif", "display", "handwriting", "monospace") and f.get("category") != cat:
            continue

        if scr != "all" and scr not in [s.lower() for s in f.get("subsets", [])]:
            continue
        if lic != "ALL" and str(f.get("license", "")).upper() != lic:
            continue

        if q:
            haystack = " ".join(
                [
                    str(f.get("family", "")),
                    str(f.get("slug", "")),
                    str(f.get("category", "")),
                    str(f.get("license", "")),
                    " ".join(f.get("designers", [])),
                    " ".join(f.get("tags", [])),
                    " ".join(f.get("subsets", [])),
                    " ".join(f.get("subsetLabels", [])),
                ]
            ).lower()
            if q not in haystack:
                continue
        filtered.append(f)

    return {
        "schemaVersion": catalog.get("schemaVersion", 1),
        "sourceRepo": catalog.get("sourceRepo", "https://github.com/google/fonts"),
        "sourceBranch": catalog.get("sourceBranch", "main"),
        "fontCount": len(filtered),
        "totalCatalogCount": len(fonts),
        "categories": catalog.get("categories", []),
        "licenses": catalog.get("licenses", []),
        "fonts": filtered,
    }


def _registry_path(cache_root: Path) -> Path:
    return cache_root / "registry.json"


def _prefs_path(cache_root: Path) -> Path:
    return cache_root / "preferences.json"


def _read_json(path: Path, fallback: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return fallback


def _write_json_atomic(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def load_registry(cache_root: Path) -> Dict[str, Any]:
    reg_path = _registry_path(cache_root)
    if not reg_path.is_file():
        for legacy in (cache_root / "installed.json", cache_root.parent / "installed.json"):
            if legacy.is_file():
                reg_path = legacy
                break
    reg = _read_json(reg_path, {"version": 1, "fonts": {}})
    if not isinstance(reg, dict):
        return {"version": 1, "fonts": {}}
    reg.setdefault("version", 1)
    reg.setdefault("fonts", {})
    return reg


def save_registry(cache_root: Path, registry: Dict[str, Any]) -> None:
    _write_json_atomic(_registry_path(cache_root), registry)


def load_preferences(cache_root: Path) -> Dict[str, Any]:
    prefs = _read_json(_prefs_path(cache_root), {"favorites": [], "customFonts": []})
    if not isinstance(prefs, dict):
        return {"favorites": [], "customFonts": []}
    prefs.setdefault("favorites", [])
    prefs.setdefault("customFonts", [])
    return prefs


def save_preferences(cache_root: Path, favorites: List[str], custom_fonts: List[Dict[str, Any]]) -> Dict[str, Any]:
    payload = {
        "favorites": [s for s in favorites if isinstance(s, str) and SLUG_RE.match(s)],
        "customFonts": custom_fonts[:100] if isinstance(custom_fonts, list) else [],
        "updatedAt": _utc_now_iso(),
    }
    _write_json_atomic(_prefs_path(cache_root), payload)
    return payload


def build_local_file_url(license_dir: str, slug: str, filename: str, api_prefix: str = "/api/v1/fonts") -> str:
    return (
        f"{api_prefix}/file/"
        f"{urllib.parse.quote(license_dir, safe='')}/"
        f"{urllib.parse.quote(slug, safe='')}/"
        f"{urllib.parse.quote(filename, safe='')}"
    )


def summarize_installed(cache_root: Path, prune_missing: bool = True) -> Dict[str, Any]:
    registry = load_registry(cache_root)
    fonts_map: Dict[str, Any] = registry.get("fonts", {})
    dirty = False
    if prune_missing:
        for slug in list(fonts_map.keys()):
            entry = fonts_map[slug]
            lic_dir = entry.get("licenseDir", "ofl")
            valid_files = []
            for f in entry.get("files", []):
                try:
                    fp = safe_font_path(cache_root, lic_dir, slug, f.get("filename", ""))
                    if fp.is_file():
                        valid_files.append(f)
                    else:
                        dirty = True
                except ValueError:
                    dirty = True
            if not valid_files:
                fonts_map.pop(slug, None)
                dirty = True
            else:
                entry["files"] = valid_files
        if dirty:
            save_registry(cache_root, registry)

    entries = list(fonts_map.values())
    total_bytes = 0
    total_files = 0
    for entry in entries:
        for f in entry.get("files", []):
            total_bytes += int(f.get("size") or f.get("bytes") or 0)
            total_files += 1
        total_bytes += int(entry.get("licenseSize", 0) or 0)

    entries.sort(key=lambda e: str(e.get("downloadedAt") or e.get("installedAt") or ""), reverse=True)
    return {
        "familyCount": len(entries),
        "fileCount": total_files,
        "totalBytes": total_bytes,
        "fonts": entries,
    }


def _default_fetcher(url: str, method: str = "GET", timeout: int = 20) -> Tuple[int, bytes]:
    if not is_safe_google_fonts_url(url):
        raise ValueError(f"Blocked non-Google-Fonts URL: {url}")
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = b"" if method == "HEAD" else resp.read()
            return resp.status, body
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"Upstream fetch failed for {url}: {exc}") from exc


FetcherFn = Callable[[str, str], Tuple[int, bytes]]


def download_font_files(
    cache_root: Path,
    payload: Dict[str, Any],
    fetcher: Optional[FetcherFn] = None,
    api_prefix: str = "/api/v1/fonts",
) -> Dict[str, Any]:
    """
    Download selected font binaries on demand from google/fonts and automatically
    preserve the family's official license file (OFL.txt, LICENSE.txt, or UFL.txt).
    """
    fetch_fn: FetcherFn = fetcher or (lambda u, m="GET": _default_fetcher(u, m))
    slug = str(payload.get("slug", "")).strip()
    license_dir = str(payload.get("licenseDir", "ofl")).strip()
    if license_dir not in ALLOWED_LICENSE_DIRS or not SLUG_RE.match(slug):
        raise ValueError("Invalid font license directory or slug.")

    files = payload.get("files") or []
    if not isinstance(files, list) or len(files) == 0:
        raise ValueError("Select at least one font file to download.")

    force = bool(payload.get("force", False))
    default_lic_file, default_lic_code = LICENSE_DEFAULTS[license_dir]
    requested_lic_file = str(payload.get("licenseFile") or default_lic_file)
    license_code = str(payload.get("license") or default_lic_code)

    font_dir = safe_font_path(cache_root, license_dir, slug)
    font_dir.mkdir(parents=True, exist_ok=True)

    # 1. Preserve official license file
    saved_lic_file = requested_lic_file
    lic_dest = safe_font_path(cache_root, license_dir, slug, saved_lic_file)
    license_size = 0
    if not force and lic_dest.is_file():
        license_size = lic_dest.stat().st_size
    else:
        saved = False
        candidates: List[str] = [requested_lic_file]
        for cand in ("OFL.txt", "LICENSE.txt", "UFL.txt"):
            if cand not in candidates:
                candidates.append(cand)
        for cand in candidates:
            url = f"{RAW_BASE}/{license_dir}/{slug}/{urllib.parse.quote(cand)}"
            status_code, data = fetch_fn(url, "GET")
            if status_code == 200 and data:
                dest = safe_font_path(cache_root, license_dir, slug, cand)
                dest.write_bytes(data)
                saved_lic_file = cand
                license_size = len(data)
                saved = True
                break
        if not saved:
            raise RuntimeError(f"Failed to preserve official license file for {license_dir}/{slug}.")

    # Optional attribution/metadata notices (best effort)
    extra_notices: List[str] = []
    for notice in ("AUTHORS.txt", "CONTRIBUTORS.txt", "DESCRIPTION.en_us.html"):
        notice_dest = safe_font_path(cache_root, license_dir, slug, notice)
        if notice_dest.is_file():
            extra_notices.append(notice)
            continue
        try:
            st, buf = fetch_fn(f"{RAW_BASE}/{license_dir}/{slug}/{notice}", "GET")
            if st == 200 and buf:
                notice_dest.write_bytes(buf)
                extra_notices.append(notice)
        except Exception:
            pass

    # 2. Download selected font binaries
    registry = load_registry(cache_root)
    existing = registry.get("fonts", {}).get(slug)
    file_map: Dict[str, Dict[str, Any]] = {
        f["filename"]: f for f in (existing.get("files", []) if existing else [])
    }

    downloaded_count = 0
    for f in files:
        filename = str(f.get("filename", "")).strip()
        dest = safe_font_path(cache_root, license_dir, slug, filename)
        if not force and dest.is_file():
            size = dest.stat().st_size
        else:
            upstream = f.get("rawUrl") or f"{RAW_BASE}/{license_dir}/{slug}/{urllib.parse.quote(filename)}"
            if not is_safe_google_fonts_url(upstream):
                raise ValueError(f"Blocked non-Google-Fonts URL: {upstream}")
            st, buf = fetch_fn(upstream, "GET")
            if st != 200 or not buf:
                raise RuntimeError(f"Upstream HTTP {st} for {filename}")
            dest.write_bytes(buf)
            size = len(buf)
            downloaded_count += 1

        file_map[filename] = {
            "filename": filename,
            "style": f.get("style") or "normal",
            "weight": int(f.get("weight") or 400),
            "isVariable": bool(f.get("isVariable")),
            "size": size,
            "localUrl": build_local_file_url(license_dir, slug, filename, api_prefix=api_prefix),
        }

    entry: Dict[str, Any] = {
        "slug": slug,
        "family": payload.get("family") or slug,
        "licenseDir": license_dir,
        "licenseFile": saved_lic_file,
        "license": license_code,
        "licenseLocalUrl": build_local_file_url(license_dir, slug, saved_lic_file, api_prefix=api_prefix),
        "licenseUpstreamUrl": f"{RAW_BASE}/{license_dir}/{slug}/{saved_lic_file}",
        "licenseSize": license_size,
        "extraNotices": extra_notices,
        "copyright": payload.get("copyright") or "",
        "designers": payload.get("designers") or [],
        "category": payload.get("category") or "sans-serif",
        "isVariable": bool(payload.get("isVariable")),
        "isMultilingual": bool(payload.get("isMultilingual")),
        "isRtl": bool(payload.get("isRtl")),
        "axes": payload.get("axes") or [],
        "weights": payload.get("weights") or [],
        "subsets": payload.get("subsets") or [],
        "repoUrl": f"{REPO_URL}/{license_dir}/{slug}",
        "downloadedAt": _utc_now_iso(),
        "files": sorted(file_map.values(), key=lambda x: (int(x["weight"]), str(x["style"]))),
    }

    manifest_path = safe_font_path(cache_root, license_dir, slug, "manifest.json")
    manifest_path.write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")

    registry.setdefault("fonts", {})[slug] = entry
    save_registry(cache_root, registry)

    return {
        "entry": entry,
        "downloadedCount": downloaded_count or len(files),
        "summary": summarize_installed(cache_root, prune_missing=False),
    }


def remove_cached_font(cache_root: Path, slug: str, filename: Optional[str] = None) -> Dict[str, Any]:
    if not SLUG_RE.match(slug or ""):
        raise ValueError("Invalid font slug.")
    registry = load_registry(cache_root)
    fonts_map = registry.get("fonts", {})
    entry = fonts_map.get(slug)
    if not entry:
        raise FileNotFoundError(f"Font '{slug}' is not installed locally.")

    lic_dir = entry.get("licenseDir", "ofl")
    if filename:
        target = safe_font_path(cache_root, lic_dir, slug, filename)
        if target.exists():
            target.unlink()
        entry["files"] = [f for f in entry.get("files", []) if f.get("filename") != filename]
        if not entry["files"]:
            folder = safe_font_path(cache_root, lic_dir, slug)
            shutil.rmtree(folder, ignore_errors=True)
            fonts_map.pop(slug, None)
    else:
        folder = safe_font_path(cache_root, lic_dir, slug)
        shutil.rmtree(folder, ignore_errors=True)
        fonts_map.pop(slug, None)

    save_registry(cache_root, registry)
    return summarize_installed(cache_root, prune_missing=False)


def read_font_license(
    cache_root: Path,
    slug: str,
    license_dir: Optional[str] = None,
    license_file: Optional[str] = None,
    fetcher: Optional[FetcherFn] = None,
) -> Dict[str, Any]:
    if not SLUG_RE.match(slug or ""):
        raise ValueError("Invalid font slug.")
    registry = load_registry(cache_root)
    entry = registry.get("fonts", {}).get(slug)
    cat_match = None if entry else next(
        (f for f in load_font_catalog().get("fonts", []) if f.get("slug") == slug),
        None,
    )
    eff_dir = (entry.get("licenseDir") if entry else None) or license_dir or (cat_match.get("licenseDir") if cat_match else None) or "ofl"
    if eff_dir not in ALLOWED_LICENSE_DIRS:
        raise ValueError("Invalid license directory.")
    def_file, def_code = LICENSE_DEFAULTS[eff_dir]
    eff_file = (entry.get("licenseFile") if entry else None) or license_file or (cat_match.get("licenseFile") if cat_match else None) or def_file
    eff_code = (entry.get("license") if entry else None) or (cat_match.get("license") if cat_match else None) or def_code

    local_path = safe_font_path(cache_root, eff_dir, slug, eff_file)
    if local_path.is_file():
        text = local_path.read_text(encoding="utf-8", errors="replace")
        return {
            "slug": slug,
            "licenseDir": eff_dir,
            "licenseFile": eff_file,
            "license": eff_code,
            "source": "disk",
            "upstreamUrl": f"{RAW_BASE}/{eff_dir}/{slug}/{eff_file}",
            "localCached": True,
            "text": text,
        }

    fetch_fn: FetcherFn = fetcher or (lambda u, m="GET": _default_fetcher(u, m))
    upstream = f"{RAW_BASE}/{eff_dir}/{slug}/{urllib.parse.quote(eff_file)}"
    st, buf = fetch_fn(upstream, "GET")
    if st != 200 or not buf:
        raise FileNotFoundError(f"License file not found for {eff_dir}/{slug}/{eff_file}.")
    return {
        "slug": slug,
        "licenseDir": eff_dir,
        "licenseFile": eff_file,
        "license": eff_code,
        "source": "github",
        "upstreamUrl": f"{RAW_BASE}/{eff_dir}/{slug}/{eff_file}",
        "localCached": False,
        "text": buf.decode("utf-8", errors="replace"),
    }


def _parse_str(block: str, field: str) -> Optional[str]:
    m = re.search(rf'^\s*{re.escape(field)}:\s*"((?:\\.|[^"\\])*)"', block, re.MULTILINE)
    if not m:
        return None
    return m.group(1).replace('\\"', '"').replace("\\\\", "\\")


def _parse_all_str(block: str, field: str) -> List[str]:
    matches = re.findall(rf'^\s*{re.escape(field)}:\s*"((?:\\.|[^"\\])*)"', block, re.MULTILINE)
    return [m.replace('\\"', '"').replace("\\\\", "\\") for m in matches]


def _parse_num(block: str, field: str) -> Optional[float]:
    m = re.search(rf'^\s*{re.escape(field)}:\s*(-?\d+(?:\.\d+)?)', block, re.MULTILINE)
    return float(m.group(1)) if m else None


def _extract_blocks(text: str, block_name: str) -> List[str]:
    blocks: List[str] = []
    pat = re.compile(rf"{re.escape(block_name)}\s*\{{")
    pos = 0
    while True:
        m = pat.search(text, pos)
        if not m:
            break
        start = m.end()
        depth = 1
        i = start
        while i < len(text) and depth > 0:
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
            i += 1
        blocks.append(text[start : i - 1])
        pos = i
    return blocks


def parse_metadata_pb(metadata_text: str, license_dir: str, slug: str, license_file: Optional[str] = None) -> Dict[str, Any]:
    """Parse an official google/fonts METADATA.pb document into catalog entry format."""
    name = _parse_str(metadata_text, "name") or slug
    designer_raw = _parse_str(metadata_text, "designer") or "Unknown"
    designers = [d.strip() for d in designer_raw.split(",") if d.strip()]
    license_raw = _parse_str(metadata_text, "license")
    category_raw = _parse_str(metadata_text, "category") or "SANS_SERIF"
    category = CATEGORY_MAP.get(category_raw, category_raw.lower().replace("_", "-"))
    date_added = _parse_str(metadata_text, "date_added") or ""
    subsets = [s for s in _parse_all_str(metadata_text, "subsets") if s != "menu"]
    languages = _parse_all_str(metadata_text, "languages")[:12]

    copyright_str = ""
    files: List[Dict[str, Any]] = []
    for fb in _extract_blocks(metadata_text, "fonts"):
        filename = _parse_str(fb, "filename")
        if not filename:
            continue
        style = _parse_str(fb, "style") or "normal"
        weight_val = _parse_num(fb, "weight")
        weight = int(weight_val) if weight_val is not None else 400
        full_name = _parse_str(fb, "full_name") or name
        ps_name = _parse_str(fb, "post_script_name") or ""
        cp = _parse_str(fb, "copyright")
        if cp and not copyright_str:
            copyright_str = cp
        files.append(
            {
                "filename": filename,
                "style": style,
                "weight": weight,
                "fullName": full_name,
                "postScriptName": ps_name,
                "isVariable": "[" in filename and "]" in filename,
                "rawUrl": f"{RAW_BASE}/{license_dir}/{slug}/{urllib.parse.quote(filename)}",
            }
        )

    axes: List[Dict[str, Any]] = []
    for ab in _extract_blocks(metadata_text, "axes"):
        tag = _parse_str(ab, "tag")
        min_v = _parse_num(ab, "min_value")
        max_v = _parse_num(ab, "max_value")
        if tag and min_v is not None and max_v is not None:
            default_v = 400 if tag == "wght" else (100 if tag == "wdth" else (min_v if min_v >= 0 else 0))
            if tag == "opsz":
                default_v = min(max(14, min_v), max_v)
            elif tag in ("slnt", "GRAD", "SOFT", "WONK", "CASL"):
                default_v = 0
            elif tag == "CRSV":
                default_v = 0.5
            axes.append(
                {
                    "tag": tag,
                    "min": int(min_v) if float(min_v).is_integer() else min_v,
                    "max": int(max_v) if float(max_v).is_integer() else max_v,
                    "default": int(default_v) if isinstance(default_v, float) and default_v.is_integer() else default_v,
                }
            )

    is_variable = len(axes) > 0 or any(f["isVariable"] for f in files)
    wght_axis = next((a for a in axes if a["tag"] == "wght"), None)
    if is_variable and wght_axis:
        min_w, max_w = int(wght_axis["min"]), int(wght_axis["max"])
        weights = [w for w in (100, 200, 300, 400, 500, 600, 700, 800, 900) if min_w <= w <= max_w] or [400]
    else:
        weights = sorted({f["weight"] for f in files}) or [400]

    def_lic_file, def_lic_code = LICENSE_DEFAULTS[license_dir]
    eff_lic_file = license_file or def_lic_file
    non_latin = [s for s in subsets if s not in {"latin", "latin-ext", "vietnamese", "symbols", "symbols2", "math", "menu"}]
    is_rtl = "arabic" in subsets or "hebrew" in subsets or "urdu" in slug or "arabic" in slug

    return {
        "slug": slug,
        "family": name,
        "category": category,
        "tags": ["github-import", "variable" if is_variable else "static"],
        "designers": designers,
        "copyright": copyright_str,
        "license": license_raw or def_lic_code,
        "licenseDir": license_dir,
        "licenseFile": eff_lic_file,
        "licenseUrl": f"{RAW_BASE}/{license_dir}/{slug}/{eff_lic_file}",
        "repoUrl": f"{REPO_URL}/{license_dir}/{slug}",
        "metadataUrl": f"{RAW_BASE}/{license_dir}/{slug}/METADATA.pb",
        "dateAdded": date_added,
        "isVariable": is_variable,
        "isMultilingual": len(non_latin) >= 1 or len(subsets) >= 4,
        "isRtl": is_rtl,
        "hasItalic": any(f["style"] == "italic" for f in files) or any(a["tag"] == "ital" for a in axes),
        "weights": weights,
        "axes": axes,
        "subsets": subsets,
        "subsetLabels": [SUBSET_LABELS.get(s, s.title()) for s in subsets],
        "languages": languages,
        "sampleText": (
            "تصميم الخطوط الحديثة يجمع بين الوضوح والجمال"
            if is_rtl
            else "The quick brown fox jumps over the lazy dog — 0123456789"
        ),
        "files": files,
        "fromLiveLookup": True,
    }


def lookup_font_from_github(query: str, fetcher: Optional[FetcherFn] = None) -> Optional[Dict[str, Any]]:
    slug = re.sub(r"[^a-z0-9]", "", str(query or "").lower())
    if not slug or not SLUG_RE.match(slug):
        raise ValueError("Enter a valid font family name or slug (e.g. Poppins, Montserrat).")

    fetch_fn: FetcherFn = fetcher or (lambda u, m="GET": _default_fetcher(u, m))
    for lic_dir in ("ofl", "apache", "ufl"):
        st, buf = fetch_fn(f"{RAW_BASE}/{lic_dir}/{slug}/METADATA.pb", "GET")
        if st == 200 and buf:
            metadata_text = buf.decode("utf-8", errors="replace")
            def_file, _ = LICENSE_DEFAULTS[lic_dir]
            lic_file = def_file
            for cand in (def_file, "OFL.txt", "LICENSE.txt", "UFL.txt"):
                cs, _ = fetch_fn(f"{RAW_BASE}/{lic_dir}/{slug}/{cand}", "HEAD")
                if cs == 200:
                    lic_file = cand
                    break
            return parse_metadata_pb(metadata_text, lic_dir, slug, license_file=lic_file)
    return None


def build_compliance_manifest(cache_root: Path) -> Dict[str, Any]:
    registry = load_registry(cache_root)
    fonts_map = registry.get("fonts", {})
    lines = [
        "# Creator Engine — TypeVault Font Licenses Summary",
        "",
        f"Generated: {_utc_now_iso()}",
        "Source Repository: https://github.com/google/fonts (branch: main)",
        "",
        "All font binaries below were downloaded on demand and paired with their official upstream license files.",
        "",
    ]
    entries = sorted(fonts_map.values(), key=lambda e: str(e.get("family", "")).lower())
    if not entries:
        lines.append("_No fonts are currently downloaded offline._")
    else:
        for f in entries:
            lines.append(f"## {f.get('family')}")
            lines.append(f"- **License:** {f.get('license')} (`{f.get('licenseFile')}`)")
            lines.append(f"- **Repository Folder:** `{f.get('licenseDir')}/{f.get('slug')}`")
            lines.append(f"- **Designers:** {', '.join(f.get('designers') or []) or 'Unknown'}")
            if f.get("copyright"):
                lines.append(f"- **Copyright:** {f['copyright']}")
            cached_files = ", ".join(f"`{x.get('filename')}`" for x in f.get("files", []))
            lines.append(f"- **Files Cached:** {cached_files}")
            lines.append(f"- **Upstream:** https://github.com/google/fonts/tree/main/{f.get('licenseDir')}/{f.get('slug')}")
            lines.append("")

    return {
        "generatedAt": _utc_now_iso(),
        "sourceRepo": "https://github.com/google/fonts",
        "registry": registry,
        "markdown": "\n".join(lines),
    }
