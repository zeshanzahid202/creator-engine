"""
Creator Engine — Universal Creative Scene Graph v1.0 (`SceneGraph v1.0`)
Clean-room canonical intermediate representation & strict deterministic validator.
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Literal, Optional, Set, Union
from pydantic import BaseModel, Field, field_validator, model_validator

from engines.shared_contracts import PLATFORM_SAFE_ZONES

SCENE_GRAPH_SCHEMA_VERSION = "1.0.0"

SceneKind = Literal["graphic", "video_composition"]
LayerType = Literal[
    "text",
    "rect",
    "ellipse",
    "image",
    "logo_slot",
    "video_clip",
    "caption_track",
    "group",
    "path",
    "table",
    "chart",
    "qr",
]
LayerRole = Literal[
    "background_media",
    "hero_media",
    "brand_logo",
    "kicker",
    "headline",
    "subtext",
    "cta_container",
    "cta_text",
    "disclaimer",
    "surface",
    "decorative",
]
PinX = Literal["left", "center", "right", "stretch"]
PinY = Literal["top", "middle", "bottom", "stretch"]

_ASSET_REF_RE = re.compile(r"^(?:(?:asset|stock|element)://)?[A-Za-z0-9][A-Za-z0-9._-]{1,127}$")
_DNA_TOKEN_RE = re.compile(r"^\$dna\.[a-z0-9_]+(?:\.[a-z0-9_]+)+$")
_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


class SceneGraphValidationError(ValueError):
    """Raised when a SceneGraph v1.0 payload violates structural or semantic invariants."""


class MarginBox(BaseModel):
    top: float = 0.0
    right: float = 0.0
    bottom: float = 0.0
    left: float = 0.0

    @model_validator(mode="after")
    def _validate_non_negative(self) -> "MarginBox":
        for side in ("top", "right", "bottom", "left"):
            val = getattr(self, side)
            if not math.isfinite(val) or val < 0:
                raise ValueError(f"margin.{side} must be finite and >= 0")
        return self


class CanvasBackground(BaseModel):
    type: Literal["solid", "gradient"] = "solid"
    value: str

    @field_validator("value")
    @classmethod
    def _validate_bg_value(cls, value: str) -> str:
        s = value.strip()
        if _DNA_TOKEN_RE.match(s) or _HEX_COLOR_RE.match(s):
            return s
        raise ValueError("canvas.background.value must be a 6-digit hex or $dna.* token")


class CanvasGuide(BaseModel):
    axis: Literal["x", "y"]
    position: float


class SceneCanvas(BaseModel):
    width: int
    height: int
    aspectRatio: Literal["1:1", "4:5", "3:4", "9:16", "16:9", "1.91:1", "1.75:1", "21:9", "custom"]
    fps: float = 30.0
    durationMs: int = 0
    background: CanvasBackground
    safeZonePreset: str = "square_clean"
    formatProfile: Optional[str] = None
    gridEnabled: Optional[bool] = None
    gridSize: Optional[int] = None
    rulersEnabled: Optional[bool] = None
    guides: Optional[List[CanvasGuide]] = None

    @field_validator("width", "height")
    @classmethod
    def _positive_dims(cls, value: int) -> int:
        if value <= 0 or value > 16384:
            raise ValueError("Canvas dimensions must be within 1..16384 px")
        return value

    @field_validator("fps")
    @classmethod
    def _valid_fps(cls, value: float) -> float:
        if not math.isfinite(value) or value <= 0 or value > 240:
            raise ValueError("Canvas fps must be > 0 and <= 240")
        return value

    @field_validator("durationMs")
    @classmethod
    def _valid_duration(cls, value: int) -> int:
        if value < 0:
            raise ValueError("Canvas durationMs must be >= 0")
        return value

    @field_validator("safeZonePreset")
    @classmethod
    def _valid_safe_zone(cls, value: str) -> str:
        if value not in PLATFORM_SAFE_ZONES:
            raise ValueError(f"Unsupported safeZonePreset '{value}'")
        return value


class LayerGeometry(BaseModel):
    x: float
    y: float
    width: float
    height: float
    rotation: float = 0.0
    scaleX: float = 1.0
    scaleY: float = 1.0
    opacity: float = 1.0
    zIndex: int = 0

    @model_validator(mode="after")
    def _validate_geometry(self) -> "LayerGeometry":
        for field_name in ("x", "y", "width", "height", "rotation", "scaleX", "scaleY", "opacity"):
            val = getattr(self, field_name)
            if not math.isfinite(val):
                raise ValueError(f"geometry.{field_name} must be finite")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Layer geometry width and height must be > 0")
        if abs(self.rotation) > 360.0:
            raise ValueError("Layer geometry rotation must be within [-360, 360] degrees")
        if self.scaleX <= 0 or self.scaleX > 100.0 or self.scaleY <= 0 or self.scaleY > 100.0:
            raise ValueError("Layer geometry scaleX and scaleY must be in (0, 100]")
        if self.opacity < 0.0 or self.opacity > 1.0:
            raise ValueError("Layer geometry opacity must be within [0, 1]")
        if self.zIndex < 0:
            raise ValueError("Layer geometry zIndex must be >= 0")
        return self


class LayerConstraints(BaseModel):
    pinX: PinX = "left"
    pinY: PinY = "top"
    marginPx: MarginBox = Field(default_factory=MarginBox)
    minFontSize: Optional[float] = None
    maxFontSize: Optional[float] = None
    maxLines: Optional[int] = None
    preserveAspect: bool = True
    lockBrandToken: bool = True

    @model_validator(mode="after")
    def _validate_bounds(self) -> "LayerConstraints":
        if self.minFontSize is not None and (not math.isfinite(self.minFontSize) or self.minFontSize <= 0):
            raise ValueError("minFontSize must be > 0")
        if self.maxFontSize is not None and (not math.isfinite(self.maxFontSize) or self.maxFontSize <= 0):
            raise ValueError("maxFontSize must be > 0")
        if self.minFontSize is not None and self.maxFontSize is not None and self.minFontSize > self.maxFontSize:
            raise ValueError("minFontSize cannot exceed maxFontSize")
        if self.maxLines is not None and self.maxLines <= 0:
            raise ValueError("maxLines must be >= 1")
        return self


class GradientSpec(BaseModel):
    enabled: bool = True
    startColor: str = "#7650D7"
    endColor: str = "#49D5DF"
    angleDeg: float = 135.0

    @field_validator("startColor", "endColor")
    @classmethod
    def _validate_stop(cls, value: str) -> str:
        s = value.strip()
        if _DNA_TOKEN_RE.match(s) or _HEX_COLOR_RE.match(s):
            return s
        raise ValueError(f"Gradient color must be a 6-digit hex or $dna.* token, got '{value}'")


class CropBox(BaseModel):
    """Normalized image crop box in [0.0, 1.0] coordinates."""

    x: float = 0.0
    y: float = 0.0
    width: float = 1.0
    height: float = 1.0

    @model_validator(mode="after")
    def _validate_crop(self) -> "CropBox":
        if not (0.0 <= self.x < 1.0 and 0.0 <= self.y < 1.0):
            raise ValueError("crop x and y must be in [0.0, 1.0)")
        if not (0.01 <= self.width <= 1.0 and 0.01 <= self.height <= 1.0):
            raise ValueError("crop width and height must be in [0.01, 1.0]")
        if self.x + self.width > 1.001 or self.y + self.height > 1.001:
            raise ValueError("crop region exceeds normalized [0, 1] image bounds")
        return self


class ShadowSpec(BaseModel):
    enabled: bool = False
    color: str = "#000000"
    blur: float = 12.0
    offsetX: float = 0.0
    offsetY: float = 6.0


class ChartDataSpec(BaseModel):
    kind: Literal["bar", "line", "pie"] = "bar"
    title: Optional[str] = None
    labels: List[str] = Field(default_factory=list)
    values: List[float] = Field(default_factory=list)
    unit: Optional[str] = None


class TableDataSpec(BaseModel):
    headers: List[str] = Field(default_factory=list)
    rows: List[List[str]] = Field(default_factory=list)
    headerBg: Optional[str] = None
    striped: bool = True


class LayerStyle(BaseModel):
    fill: Optional[str] = None
    stroke: Optional[str] = None
    strokeWidth: Optional[float] = None
    strokeDash: Optional[List[float]] = None
    cornerRadius: Optional[float] = None
    blendMode: Optional[Literal["normal", "multiply", "screen", "overlay", "darken", "lighten"]] = None
    shadow: Optional[ShadowSpec] = None
    patternFill: Optional[Literal["none", "dots", "stripes", "grid"]] = None
    fontFamily: Optional[str] = None
    fontSize: Optional[float] = None
    fontWeight: Optional[Union[str, int]] = None
    fontStyle: Optional[Literal["normal", "italic"]] = None
    letterSpacing: Optional[float] = None
    textDirection: Optional[Literal["ltr", "rtl"]] = None
    textTransform: Optional[Literal["none", "uppercase", "lowercase", "capitalize"]] = None
    fontVariationSettings: Optional[str] = None
    fontLicense: Optional[str] = None
    lineHeight: Optional[float] = None
    align: Optional[Literal["left", "center", "right"]] = None
    gradient: Optional[GradientSpec] = None
    clipMask: Optional[Literal["none", "rounded", "circle"]] = None

    @field_validator("fill", "stroke")
    @classmethod
    def _validate_fill(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        s = value.strip()
        if not s or s.lower() == "none" or _DNA_TOKEN_RE.match(s) or _HEX_COLOR_RE.match(s):
            return s
        raise ValueError(f"style color must be a 6-digit hex, 'none', or $dna.* token, got '{value}'")

    @field_validator("fontSize")
    @classmethod
    def _validate_font_size(cls, value: Optional[float]) -> Optional[float]:
        if value is not None and (not math.isfinite(value) or value <= 0):
            raise ValueError("style.fontSize must be > 0")
        return value

    @field_validator("lineHeight")
    @classmethod
    def _validate_line_height(cls, value: Optional[float]) -> Optional[float]:
        if value is not None and (not math.isfinite(value) or value <= 0 or value > 5.0):
            raise ValueError("style.lineHeight must be in (0, 5.0]")
        return value


class LayerContent(BaseModel):
    text: Optional[str] = None
    assetId: Optional[str] = None
    fit: Optional[Literal["cover", "contain", "fill"]] = None
    crop: Optional[CropBox] = None
    mediaStartMs: Optional[int] = None
    mediaEndMs: Optional[int] = None
    clipStartMs: Optional[int] = None
    clipEndMs: Optional[int] = None
    cameraTrackId: Optional[str] = None
    pathData: Optional[str] = None
    shapeKind: Optional[Literal["rect", "polygon", "star", "line", "arrow", "path"]] = None
    points: Optional[List[float]] = None
    sides: Optional[int] = None
    textOnPath: Optional[str] = None
    qrPayload: Optional[str] = None
    chartSpec: Optional[ChartDataSpec] = None
    tableData: Optional[TableDataSpec] = None
    styleTokenId: Optional[str] = None

    @field_validator("assetId")
    @classmethod
    def _validate_asset_id(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        s = value.strip()
        stripped = re.sub(r"^(?:asset|stock|element)://", "", s)
        if not s or ".." in s or "/" in stripped or "\\" in s:
            raise ValueError("Malformed assetId reference")
        if not _ASSET_REF_RE.match(s):
            raise ValueError("Malformed assetId reference format")
        return s

    @model_validator(mode="after")
    def _validate_timeline_bounds(self) -> "LayerContent":
        if self.mediaStartMs is not None and self.mediaStartMs < 0:
            raise ValueError("content.mediaStartMs must be >= 0")
        if self.mediaEndMs is not None and self.mediaEndMs < 0:
            raise ValueError("content.mediaEndMs must be >= 0")
        if self.mediaStartMs is not None and self.mediaEndMs is not None and self.mediaEndMs < self.mediaStartMs:
            raise ValueError("content.mediaEndMs cannot be earlier than mediaStartMs")
        if self.clipStartMs is not None and self.clipStartMs < 0:
            raise ValueError("content.clipStartMs must be >= 0")
        if self.clipEndMs is not None and self.clipEndMs < 0:
            raise ValueError("content.clipEndMs must be >= 0")
        if self.clipStartMs is not None and self.clipEndMs is not None and self.clipEndMs <= self.clipStartMs:
            raise ValueError("content.clipEndMs must be > clipStartMs")
        return self


class SceneLayer(BaseModel):
    id: str = Field(..., min_length=1, max_length=128)
    type: LayerType
    role: LayerRole
    priority: int = Field(default=1, ge=1)
    visible: bool = True
    locked: bool = False
    parentId: Optional[str] = None
    geometry: LayerGeometry
    constraints: LayerConstraints = Field(default_factory=LayerConstraints)
    style: LayerStyle = Field(default_factory=LayerStyle)
    content: LayerContent = Field(default_factory=LayerContent)


class ScenePage(BaseModel):
    """Multi-page scene slide definition sharing parent canvas aspect or carrying overrides."""

    id: str = Field(..., min_length=1, max_length=128)
    name: str = Field(..., min_length=1, max_length=128)
    layers: List[SceneLayer] = Field(..., min_length=1)
    notes: Optional[str] = None
    layoutType: Optional[str] = None
    theme: Optional[str] = None
    background: Optional[CanvasBackground] = None


class SceneProvenance(BaseModel):
    sourceTemplateId: str = Field(..., min_length=1)
    contentHash: str = Field(..., min_length=8)
    qualityGateScore: Optional[int] = Field(default=None, ge=0, le=100)
    migratedFrom: Optional[str] = None


class AnimationKeyframe(BaseModel):
    timeMs: float = Field(ge=0.0)
    value: float
    easing: Literal["linear", "easeIn", "easeOut", "easeInOut", "bounceOut", "cubicBezier"] = "easeInOut"
    bezierPoints: Optional[List[float]] = None


class AnimationTrack(BaseModel):
    layerId: str = Field(..., min_length=1, max_length=128)
    property: Literal["x", "y", "x_offset", "y_offset", "rotation", "scaleX", "scaleY", "opacity", "textReveal"]
    keyframes: List[AnimationKeyframe] = Field(..., min_length=1)


class SceneGraphV1(BaseModel):
    schemaVersion: str
    id: str = Field(..., min_length=1, max_length=128)
    kind: SceneKind
    brandVersionId: str = Field(..., min_length=1, max_length=128)
    canvas: SceneCanvas
    layers: List[SceneLayer] = Field(..., min_length=1)
    pages: Optional[List[ScenePage]] = None
    animations: Optional[List[AnimationTrack]] = None
    provenance: SceneProvenance

    @field_validator("schemaVersion")
    @classmethod
    def _check_schema_version(cls, value: str) -> str:
        if value != SCENE_GRAPH_SCHEMA_VERSION:
            raise ValueError(f"Unsupported schemaVersion '{value}'; expected '{SCENE_GRAPH_SCHEMA_VERSION}'")
        return value

    @model_validator(mode="after")
    def _validate_graph_invariants(self) -> "SceneGraphV1":
        seen_ids: Set[str] = set()
        layer_map: Dict[str, SceneLayer] = {}
        for layer in self.layers:
            if layer.id in seen_ids:
                raise ValueError(f"Duplicate layer id '{layer.id}'")
            seen_ids.add(layer.id)
            layer_map[layer.id] = layer

        # Parent and circular group checks
        for layer in self.layers:
            if layer.parentId is not None:
                if layer.parentId == layer.id:
                    raise ValueError(f"Layer '{layer.id}' cannot reference itself as parentId")
                parent = layer_map.get(layer.parentId)
                if parent is None:
                    raise ValueError(f"Layer '{layer.id}' references missing parentId '{layer.parentId}'")
                if parent.type != "group":
                    raise ValueError(f"Layer '{layer.id}' parent '{layer.parentId}' must have type 'group'")

        # Cycle detection across group parent links
        state: Dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

        def visit(node_id: str) -> None:
            cur = state.get(node_id, 0)
            if cur == 1:
                raise ValueError(f"Circular group parent reference involving '{node_id}'")
            if cur == 2:
                return
            state[node_id] = 1
            parent_id = layer_map[node_id].parentId
            if parent_id is not None:
                visit(parent_id)
            state[node_id] = 2

        for lid in layer_map:
            visit(lid)

        # Video composition timeline checks
        if self.kind == "video_composition":
            if self.canvas.durationMs <= 0:
                raise ValueError("video_composition scenes require canvas.durationMs > 0")
            for layer in self.layers:
                if layer.content.clipEndMs is not None and layer.content.clipEndMs > self.canvas.durationMs:
                    raise ValueError(
                        f"Layer '{layer.id}' clipEndMs ({layer.content.clipEndMs}) exceeds canvas durationMs ({self.canvas.durationMs})"
                    )

        return self


def validate_scene_graph(payload: Dict[str, Any]) -> SceneGraphV1:
    """Validate and return a strict SceneGraph v1.0 instance or raise SceneGraphValidationError."""
    try:
        return SceneGraphV1.model_validate(payload)
    except Exception as exc:
        raise SceneGraphValidationError(str(exc)) from exc


def migrate_scene_schema(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Migrate legacy v0.x or incomplete SceneGraph payloads forward to validated v1.0.0."""
    import copy
    import hashlib
    import json

    raw = copy.deepcopy(payload)
    prev_ver = str(raw.get("schemaVersion") or "0.9.0")
    if prev_ver.startswith("0.") or not raw.get("schemaVersion"):
        raw["schemaVersion"] = SCENE_GRAPH_SCHEMA_VERSION
        raw.setdefault("kind", "graphic")
        raw.setdefault("brandVersionId", "bv_default")
        canvas = raw.setdefault("canvas", {})
        canvas.setdefault("width", 1080)
        canvas.setdefault("height", 1080)
        canvas.setdefault("aspectRatio", "1:1")
        canvas.setdefault("fps", 30.0)
        canvas.setdefault("durationMs", 0)
        canvas.setdefault("safeZonePreset", "square_clean")
        if "background" not in canvas:
            canvas["background"] = {"type": "solid", "value": canvas.pop("backgroundColor", "#101116")}
        for idx, lyr in enumerate(raw.get("layers", [])):
            lyr.setdefault("role", "decorative" if lyr.get("type") != "text" else "headline")
            lyr.setdefault("priority", idx + 1)
            lyr.setdefault("visible", True)
            lyr.setdefault("locked", False)
            geom = lyr.setdefault("geometry", {})
            geom.setdefault("x", 64)
            geom.setdefault("y", 64 + idx * 96)
            geom.setdefault("width", 400)
            geom.setdefault("height", 80)
            geom.setdefault("zIndex", idx)
        prov = raw.setdefault("provenance", {})
        prov.setdefault("sourceTemplateId", "tpl_migrated")
        prov["migratedFrom"] = prev_ver
        canonical = json.dumps(raw, sort_keys=True, separators=(",", ":"))
        prov.setdefault("contentHash", hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16])
    model = validate_scene_graph(raw)
    return model.model_dump()
