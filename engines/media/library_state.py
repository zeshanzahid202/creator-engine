"""
Creator Engine — Workspace Creative Library State & License Provenance Manager (`engines.media.library_state`)
Persists per-workspace Favorites, Recent Assets, Custom Collections, Pinned Reusable Brand Assets,
Reusable Typography Styles, and the unified Attribution / License Manifest on disk inside
`MEDIA_STORAGE_ROOT/library/<workspace_id>_state.json`.
"""

from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


_SAFE_WS_RE = re.compile(r"[^A-Za-z0-9._-]+")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _library_root() -> Path:
    try:
        from app.config.settings import settings

        root = Path(settings.MEDIA_STORAGE_ROOT) / "library"
    except Exception:
        root = Path(__file__).resolve().parents[2] / "storage" / "library"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _state_file(workspace_id: str) -> Path:
    clean_ws = _SAFE_WS_RE.sub("_", str(workspace_id or "default")).strip("._") or "default"
    return _library_root() / f"{clean_ws}_state.json"


def _default_state(workspace_id: str) -> Dict[str, Any]:
    return {
        "schemaVersion": 1,
        "workspace_id": workspace_id,
        "favorites": [],
        "recent": [],
        "collections": [
            {
                "id": "col_campaign_essentials",
                "name": "Campaign Essentials",
                "description": "Quick-access graphics, audio beds, and typography styles for active launches.",
                "items": [],
                "createdAt": _now_iso(),
            }
        ],
        "brand_assets": [],
        "text_styles": [
            {
                "id": "tst_editorial_display",
                "name": "Editorial Display Headline",
                "fontFamily": "Playfair Display",
                "fontSize": 64,
                "fontWeight": "700",
                "lineHeight": 1.08,
                "letterSpacing": -0.5,
                "fill": "#FAF8F4",
                "textTransform": "none",
                "textDirection": "ltr",
                "category": "Heading",
            },
            {
                "id": "tst_tech_kicker",
                "name": "Technical Mono Kicker",
                "fontFamily": "JetBrains Mono",
                "fontSize": 18,
                "fontWeight": "600",
                "lineHeight": 1.2,
                "letterSpacing": 2.0,
                "fill": "#00C8E8",
                "textTransform": "uppercase",
                "textDirection": "ltr",
                "category": "Kicker",
            },
            {
                "id": "tst_clean_body",
                "name": "Atelier Body Copy",
                "fontFamily": "Plus Jakarta Sans",
                "fontSize": 24,
                "fontWeight": "400",
                "lineHeight": 1.45,
                "letterSpacing": 0.0,
                "fill": "#E2E8F0",
                "textTransform": "none",
                "textDirection": "ltr",
                "category": "Body",
            },
            {
                "id": "tst_arabic_rtl_headline",
                "name": "Arabic Editorial RTL Headline",
                "fontFamily": "Cairo",
                "fontSize": 56,
                "fontWeight": "700",
                "lineHeight": 1.25,
                "letterSpacing": 0.0,
                "fill": "#FAF8F4",
                "textTransform": "none",
                "textDirection": "rtl",
                "category": "Multilingual",
            },
        ],
        "licenses": [],
        "updatedAt": _now_iso(),
    }


def load_library_state(workspace_id: str) -> Dict[str, Any]:
    fp = _state_file(workspace_id)
    if not fp.is_file():
        return _default_state(workspace_id)
    try:
        data = json.loads(fp.read_text(encoding="utf-8"))
        base = _default_state(workspace_id)
        for key in ("favorites", "recent", "collections", "brand_assets", "text_styles", "licenses"):
            if isinstance(data.get(key), list):
                base[key] = data[key]
        base["updatedAt"] = data.get("updatedAt") or base["updatedAt"]
        return base
    except Exception:
        return _default_state(workspace_id)


def save_library_state(workspace_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
    state["workspace_id"] = workspace_id
    state["updatedAt"] = _now_iso()
    fp = _state_file(workspace_id)
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return state


def toggle_favorite_item(workspace_id: str, item: Dict[str, Any]) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    item_id = str(item.get("id") or item.get("itemId") or "").strip()
    if not item_id:
        raise ValueError("Favorite item id is required.")
    item_type = str(item.get("itemType") or item.get("kind") or "element").strip()
    favs: List[Dict[str, Any]] = state["favorites"]
    existing_idx = next(
        (i for i, f in enumerate(favs) if f.get("itemId") == item_id and f.get("itemType") == item_type),
        None,
    )
    if existing_idx is not None:
        favs.pop(existing_idx)
        favorited = False
    else:
        favs.insert(
            0,
            {
                "itemId": item_id,
                "itemType": item_type,
                "title": str(item.get("title") or item_id),
                "category": str(item.get("category") or "general"),
                "previewUrl": item.get("previewUrl"),
                "license": str(item.get("license") or "CC0-1.0"),
                "attribution": item.get("attribution"),
                "addedAt": _now_iso(),
            },
        )
        favorited = True
    save_library_state(workspace_id, state)
    return {"favorited": favorited, "favorites": state["favorites"]}


def record_recent_item(workspace_id: str, item: Dict[str, Any]) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    item_id = str(item.get("id") or item.get("itemId") or "").strip()
    if not item_id:
        raise ValueError("Recent item id is required.")
    item_type = str(item.get("itemType") or item.get("kind") or "element").strip()
    recents = [r for r in state["recent"] if not (r.get("itemId") == item_id and r.get("itemType") == item_type)]
    recents.insert(
        0,
        {
            "itemId": item_id,
            "itemType": item_type,
            "title": str(item.get("title") or item_id),
            "category": str(item.get("category") or "general"),
            "previewUrl": item.get("previewUrl"),
            "license": str(item.get("license") or "CC0-1.0"),
            "usedAt": _now_iso(),
        },
    )
    state["recent"] = recents[:40]
    save_library_state(workspace_id, state)
    return {"recent": state["recent"]}


def create_custom_collection(workspace_id: str, name: str, description: str = "") -> Dict[str, Any]:
    clean_name = (name or "").strip()
    if len(clean_name) < 2:
        raise ValueError("Collection name must be at least 2 characters.")
    state = load_library_state(workspace_id)
    col = {
        "id": f"col_{uuid.uuid4().hex[:8]}",
        "name": clean_name[:80],
        "description": (description or "").strip()[:240],
        "items": [],
        "createdAt": _now_iso(),
    }
    state["collections"].append(col)
    save_library_state(workspace_id, state)
    return {"collection": col, "collections": state["collections"]}


def add_item_to_collection(workspace_id: str, collection_id: str, item: Dict[str, Any]) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    target = next((c for c in state["collections"] if c["id"] == collection_id), None)
    if not target:
        raise KeyError(f"Collection '{collection_id}' not found.")
    item_id = str(item.get("id") or item.get("itemId") or "").strip()
    item_type = str(item.get("itemType") or item.get("kind") or "element").strip()
    if not item_id:
        raise ValueError("Item id is required.")
    items: List[Dict[str, Any]] = target.setdefault("items", [])
    if not any(it.get("itemId") == item_id and it.get("itemType") == item_type for it in items):
        items.insert(
            0,
            {
                "itemId": item_id,
                "itemType": item_type,
                "title": str(item.get("title") or item_id),
                "category": str(item.get("category") or "general"),
                "previewUrl": item.get("previewUrl"),
                "license": str(item.get("license") or "CC0-1.0"),
                "addedAt": _now_iso(),
            },
        )
    save_library_state(workspace_id, state)
    return {"collection": target, "collections": state["collections"]}


def remove_item_from_collection(workspace_id: str, collection_id: str, item_id: str) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    target = next((c for c in state["collections"] if c["id"] == collection_id), None)
    if not target:
        raise KeyError(f"Collection '{collection_id}' not found.")
    target["items"] = [it for it in target.get("items", []) if it.get("itemId") != item_id]
    save_library_state(workspace_id, state)
    return {"collection": target, "collections": state["collections"]}


def delete_custom_collection(workspace_id: str, collection_id: str) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    state["collections"] = [c for c in state["collections"] if c["id"] != collection_id]
    save_library_state(workspace_id, state)
    return {"collections": state["collections"]}


def upsert_brand_asset(workspace_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    asset_ref = str(payload.get("assetRef") or payload.get("assetId") or "").strip()
    if not asset_ref:
        raise ValueError("assetRef is required for reusable brand asset.")
    existing = next((b for b in state["brand_assets"] if b.get("assetRef") == asset_ref), None)
    record = {
        "id": existing["id"] if existing else f"ba_{uuid.uuid4().hex[:8]}",
        "title": str(payload.get("title") or asset_ref),
        "assetRef": asset_ref,
        "kind": str(payload.get("kind") or "logo"),
        "category": str(payload.get("category") or "brand_logo"),
        "previewUrl": payload.get("previewUrl"),
        "brandVersionId": payload.get("brandVersionId"),
        "license": str(payload.get("license") or "Workspace Owned / CC0"),
        "attribution": payload.get("attribution"),
        "updatedAt": _now_iso(),
    }
    state["brand_assets"] = [record] + [b for b in state["brand_assets"] if b.get("assetRef") != asset_ref]
    save_library_state(workspace_id, state)
    return {"brand_asset": record, "brand_assets": state["brand_assets"]}


def remove_brand_asset(workspace_id: str, brand_asset_id: str) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    state["brand_assets"] = [b for b in state["brand_assets"] if b.get("id") != brand_asset_id]
    save_library_state(workspace_id, state)
    return {"brand_assets": state["brand_assets"]}


def save_text_style(workspace_id: str, style_payload: Dict[str, Any]) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    style_id = str(style_payload.get("id") or f"tst_{uuid.uuid4().hex[:8]}")
    record = {
        "id": style_id,
        "name": str(style_payload.get("name") or "Custom Text Style")[:80],
        "fontFamily": str(style_payload.get("fontFamily") or "Inter"),
        "fontSize": float(style_payload.get("fontSize") or 32.0),
        "fontWeight": str(style_payload.get("fontWeight") or "700"),
        "lineHeight": float(style_payload.get("lineHeight") or 1.2),
        "letterSpacing": float(style_payload.get("letterSpacing") or 0.0),
        "fill": str(style_payload.get("fill") or "#FAF8F4"),
        "textTransform": str(style_payload.get("textTransform") or "none"),
        "textDirection": str(style_payload.get("textDirection") or "ltr"),
        "fontVariationSettings": style_payload.get("fontVariationSettings"),
        "category": str(style_payload.get("category") or "Custom"),
        "updatedAt": _now_iso(),
    }
    state["text_styles"] = [record] + [s for s in state["text_styles"] if s.get("id") != style_id]
    save_library_state(workspace_id, state)
    return {"text_style": record, "text_styles": state["text_styles"]}


def record_license_entry(workspace_id: str, entry: Dict[str, Any]) -> Dict[str, Any]:
    state = load_library_state(workspace_id)
    asset_key = str(entry.get("asset_id") or entry.get("id") or f"lic_{uuid.uuid4().hex[:8]}")
    rec = {
        "asset_id": asset_key,
        "title": str(entry.get("title") or asset_key),
        "kind": str(entry.get("kind") or "asset"),
        "source": str(entry.get("source") or "Creator Engine"),
        "license": str(entry.get("license") or "CC0-1.0"),
        "author": str(entry.get("author") or "Creator Engine Atelier"),
        "attribution_text": str(
            entry.get("attribution_text")
            or f"{entry.get('title') or asset_key} - {entry.get('license') or 'CC0-1.0'} ({entry.get('source') or 'Creator Engine'})"
        ),
        "commercial_use": bool(entry.get("commercial_use", True)),
        "source_url": entry.get("source_url"),
        "recorded_at": _now_iso(),
    }
    state["licenses"] = [rec] + [l for l in state["licenses"] if l.get("asset_id") != asset_key]
    save_library_state(workspace_id, state)
    return rec


def build_unified_license_manifest(workspace_id: str) -> Dict[str, Any]:
    from engines.media.stock_library import STOCK_CATALOG
    from engines.media.creative_elements import CREATIVE_ELEMENTS_CATALOG
    from engines.media.typevault import list_installed_summary

    state = load_library_state(workspace_id)
    installed_fonts = list_installed_summary().get("fonts", [])

    builtin_stock = [
        {
            "asset_id": s["id"],
            "title": s["title"],
            "kind": s["kind"],
            "source": "Creator Engine Built-In Stock",
            "license": s["license"],
            "author": "Creator Engine Atelier",
            "commercial_use": True,
        }
        for s in STOCK_CATALOG
    ]
    builtin_elements = [
        {
            "asset_id": e["id"],
            "title": e["title"],
            "kind": f"element/{e['category']}",
            "source": e["source"],
            "license": e["license"],
            "author": e["author"],
            "commercial_use": True,
        }
        for e in CREATIVE_ELEMENTS_CATALOG
    ]
    font_entries = [
        {
            "asset_id": f"font:{f.get('slug')}",
            "title": f.get("family") or f.get("slug"),
            "kind": "font",
            "source": "google/fonts",
            "license": f.get("license") or "OFL-1.1",
            "author": f.get("designer") or "Google Fonts Contributors",
            "commercial_use": True,
        }
        for f in installed_fonts
    ]

    return {
        "generated_at": _now_iso(),
        "workspace_id": workspace_id,
        "summary": {
            "workspace_imported_count": len(state["licenses"]),
            "builtin_stock_count": len(builtin_stock),
            "builtin_elements_count": len(builtin_elements),
            "installed_fonts_count": len(font_entries),
        },
        "workspace_imported_assets": state["licenses"],
        "installed_fonts": font_entries,
        "builtin_stock_catalog": builtin_stock,
        "builtin_elements_catalog": builtin_elements,
    }
