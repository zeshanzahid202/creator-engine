"""
Creator Engine — Deterministic QualityGate v1.0 (`engines.quality.quality_gate`)
Evaluates SceneGraph v1.0 & optional BrandDNA v1.0 using strictly measurable rules:
- QG-01: Foreground layer overlap / collision (IoU > 0)
- QG-02: Canvas bounds clipping
- QG-03: Platform safe-zone intrusion
- QG-04: Text line/height overflow check
- QG-05: WCAG 2.1 contrast ratio against resolved background fill
- QG-06: BrandDNA compliance (restricted words, max headline words, logo min width, locked palette hexes)
Never invents AI scores; every violation cites exact layer IDs and measurements.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from engines.quality.brand_dna import (
    BrandDNAV1,
    contrast_ratio,
    find_restricted_terms,
    validate_brand_dna,
)
from engines.reflow.scene_graph import SceneGraphV1, validate_scene_graph
from engines.shared_contracts import PLATFORM_SAFE_ZONES


@dataclass(frozen=True)
class QualityViolation:
    code: str
    severity: str  # "blocking" | "warning"
    layer_id: Optional[str]
    message: str
    measured_value: Optional[str] = None
    correction_suggestion: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "code": self.code,
            "severity": self.severity,
            "layer_id": self.layer_id,
            "message": self.message,
            "measured_value": self.measured_value,
            "correction_suggestion": self.correction_suggestion,
        }


def _rect_intersection_area(a: Dict[str, float], b: Dict[str, float]) -> float:
    ax1, ay1 = a["x"], a["y"]
    ax2, ay2 = ax1 + a["width"], ay1 + a["height"]
    bx1, by1 = b["x"], b["y"]
    bx2, by2 = bx1 + b["width"], by1 + b["height"]
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    return (ix2 - ix1) * (iy2 - iy1)


def _resolve_hex(value: Optional[str], brand_dna: Optional[BrandDNAV1], default: str) -> Optional[str]:
    if not value:
        return default
    if value.startswith("#") and len(value) == 7:
        return value
    if brand_dna and value.startswith("$dna.color."):
        role = value.split(".")[-1]
        pal = brand_dna.deterministicRules.palette.model_dump()
        if role in pal:
            return pal[role]
    fallback_tokens = {
        "$dna.color.primary": "#7650D7",
        "$dna.color.secondary": "#20232E",
        "$dna.color.accent": "#49D5DF",
        "$dna.color.background": "#101116",
        "$dna.color.surface": "#191B24",
        "$dna.color.text_primary": "#F0F0F6",
        "$dna.color.text_inverse": "#101116",
    }
    return fallback_tokens.get(value, default)


def _estimate_lines(text: str, font_size: float, width: float) -> int:
    if not text:
        return 0
    avg_char = max(6.0, font_size * 0.54)
    chars_per_line = max(8, int(width / avg_char))
    lines = 1
    cur = 0
    for word in text.split():
        need = len(word) if cur == 0 else len(word) + 1
        if cur + need <= chars_per_line:
            cur += need
        else:
            lines += 1
            cur = len(word)
    return lines


def evaluate_scene_quality(
    scene_input: Dict[str, Any] | SceneGraphV1,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    extra_text_checks: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Run deterministic QualityGate v1.0 checks and return measured violations & score."""
    scene = scene_input if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input)
    brand_dna: Optional[BrandDNAV1] = None
    if brand_dna_input is not None:
        brand_dna = (
            brand_dna_input
            if isinstance(brand_dna_input, BrandDNAV1)
            else validate_brand_dna(brand_dna_input)
        )

    violations: List[QualityViolation] = []
    canvas_w = float(scene.canvas.width)
    canvas_h = float(scene.canvas.height)
    insets = PLATFORM_SAFE_ZONES[scene.canvas.safeZonePreset]
    safe_min_x = float(insets["left"])
    safe_min_y = float(insets["top"])
    safe_max_x = canvas_w - float(insets["right"])
    safe_max_y = canvas_h - float(insets["bottom"])

    bg_hex = _resolve_hex(scene.canvas.background.value, brand_dna, "#101116") or "#101116"
    approved_palette_hexes = set()
    if brand_dna:
        approved_palette_hexes = {v.upper() for v in brand_dna.deterministicRules.palette.model_dump().values()}

    visible_fg: List[Tuple[str, str, Dict[str, float]]] = []

    for layer in scene.layers:
        if not layer.visible or layer.type == "group":
            continue

        g = layer.geometry
        rect = {"x": g.x, "y": g.y, "width": g.width, "height": g.height}

        # Skip background_media for collision & safe-zone foreground checks
        is_bg = layer.role == "background_media"
        is_fg = not is_bg and layer.role != "decorative"

        # QG-02: Canvas bounds
        if g.x < 0 or g.y < 0 or (g.x + g.width) > canvas_w + 0.5 or (g.y + g.height) > canvas_h + 0.5:
            violations.append(
                QualityViolation(
                    code="QG-02",
                    severity="blocking",
                    layer_id=layer.id,
                    message=f"Layer '{layer.id}' extends outside canvas bounds ({int(canvas_w)}x{int(canvas_h)}).",
                    measured_value=f"({g.x:.0f},{g.y:.0f},{g.x+g.width:.0f},{g.y+g.height:.0f})",
                )
            )

        # QG-03: Safe zone intrusion for critical foreground text/CTA/logo
        if layer.role in ("headline", "kicker", "subtext", "cta_container", "cta_text", "brand_logo", "disclaimer"):
            if g.x < safe_min_x - 1 or g.y < safe_min_y - 1 or (g.x + g.width) > safe_max_x + 1 or (g.y + g.height) > safe_max_y + 1:
                violations.append(
                    QualityViolation(
                        code="QG-03",
                        severity="warning",
                        layer_id=layer.id,
                        message=f"Layer '{layer.id}' ({layer.role}) intrudes into '{scene.canvas.safeZonePreset}' UI safe zone.",
                        measured_value=f"safe=[{safe_min_x:.0f},{safe_min_y:.0f}..{safe_max_x:.0f},{safe_max_y:.0f}]",
                    )
                )

        # QG-04: Text overflow estimation
        text_val = (layer.content.text or "").strip() if layer.content else ""
        if layer.type == "text" and text_val:
            fs = float(layer.style.fontSize or 24.0)
            lh = float(layer.style.lineHeight or 1.2)
            lines = _estimate_lines(text_val, fs, g.width)
            needed_h = lines * fs * lh
            max_lines = layer.constraints.maxLines
            if (max_lines and lines > max_lines) or needed_h > (g.height * 1.15):
                violations.append(
                    QualityViolation(
                        code="QG-04",
                        severity="blocking",
                        layer_id=layer.id,
                        message=f"Text in '{layer.id}' overflows slot (estimated {lines} lines, {needed_h:.0f}px vs {g.height:.0f}px).",
                        measured_value=f"lines={lines}, height={needed_h:.0f}px/{g.height:.0f}px",
                    )
                )

            # QG-05: WCAG contrast check against background
            fg_hex = _resolve_hex(layer.style.fill, brand_dna, "#F0F0F6") or "#F0F0F6"
            ratio = contrast_ratio(fg_hex, bg_hex)
            min_req = (
                brand_dna.deterministicRules.minContrastLarge
                if (fs >= 24.0 and brand_dna)
                else (brand_dna.deterministicRules.minContrastBody if brand_dna else (3.0 if fs >= 24.0 else 4.5))
            )
            if ratio < 3.0:
                violations.append(
                    QualityViolation(
                        code="QG-05",
                        severity="blocking",
                        layer_id=layer.id,
                        message=f"Critical contrast failure on '{layer.id}' ({ratio:.2f}:1 < 3.00:1 minimum).",
                        measured_value=f"{ratio:.2f}:1",
                    )
                )
            elif ratio < min_req:
                violations.append(
                    QualityViolation(
                        code="QG-05",
                        severity="warning",
                        layer_id=layer.id,
                        message=f"Low contrast warning on '{layer.id}' ({ratio:.2f}:1 < {min_req:.2f}:1).",
                        measured_value=f"{ratio:.2f}:1",
                    )
                )

        # QG-06: BrandDNA compliance checks
        if brand_dna:
            if layer.role == "brand_logo":
                if g.width < brand_dna.deterministicRules.logoGovernance.minWidthPx:
                    violations.append(
                        QualityViolation(
                            code="QG-06",
                            severity="warning",
                            layer_id=layer.id,
                            message=(
                                f"Logo width {g.width:.0f}px is below BrandDNA minimum "
                                f"{brand_dna.deterministicRules.logoGovernance.minWidthPx}px."
                            ),
                            measured_value=f"{g.width:.0f}px",
                            correction_suggestion=f"Increase logo width to >= {brand_dna.deterministicRules.logoGovernance.minWidthPx}px.",
                        )
                    )
                cx = g.x + g.width / 2.0
                cy = g.y + g.height / 2.0
                corner = ("top-" if cy <= canvas_h / 2.0 else "bottom-") + ("left" if cx <= canvas_w / 2.0 else "right")
                allowed_corners = brand_dna.deterministicRules.logoGovernance.allowedCorners
                if corner not in allowed_corners:
                    violations.append(
                        QualityViolation(
                            code="QG-06",
                            severity="warning",
                            layer_id=layer.id,
                            message=f"Logo placement '{corner}' violates allowedCorners ({', '.join(allowed_corners)}).",
                            measured_value=corner,
                            correction_suggestion=f"Align logo inside '{allowed_corners[0]}' corner within safe zone.",
                        )
                    )
                if not (layer.content.assetId or text_val):
                    violations.append(
                        QualityViolation(
                            code="QG-06",
                            severity="warning",
                            layer_id=layer.id,
                            message="Brand logo slot has neither a logo assetId nor brand wordmark text.",
                            measured_value="missing_logo_content",
                            correction_suggestion=f"Assign brand asset '{brand_dna.deterministicRules.logoGovernance.logoAssetId}' or brand wordmark text.",
                        )
                    )

            if layer.constraints.lockBrandToken and layer.style.fill and layer.style.fill.startswith("#"):
                if layer.style.fill.upper() not in approved_palette_hexes:
                    violations.append(
                        QualityViolation(
                            code="QG-06",
                            severity="warning",
                            layer_id=layer.id,
                            message=f"Off-palette hex '{layer.style.fill}' used on brand-locked layer '{layer.id}'.",
                            measured_value=layer.style.fill,
                            correction_suggestion=f"Use a BrandDNA token ('$dna.color.primary' / '$dna.color.text_primary').",
                        )
                    )

            if layer.type == "text" and layer.style.fontFamily and not layer.style.fontFamily.startswith("$dna.font."):
                typo = brand_dna.deterministicRules.typography
                approved_fonts = {
                    typo.heading.family.split(",")[0].strip().lower(),
                    typo.body.family.split(",")[0].strip().lower(),
                    typo.caption.family.split(",")[0].strip().lower(),
                }
                req_font = layer.style.fontFamily.split(",")[0].strip().lower()
                if req_font and req_font not in approved_fonts:
                    violations.append(
                        QualityViolation(
                            code="QG-06",
                            severity="warning",
                            layer_id=layer.id,
                            message=f"Unsupported font '{layer.style.fontFamily}' on '{layer.id}'.",
                            measured_value=layer.style.fontFamily,
                            correction_suggestion=f"Switch fontFamily to '$dna.font.heading' ({typo.heading.family}) or '$dna.font.body' ({typo.body.family}).",
                        )
                    )

            if text_val:
                hits = find_restricted_terms(text_val, brand_dna.deterministicRules.lexicalRules.restrictedWords)
                if hits:
                    violations.append(
                        QualityViolation(
                            code="QG-06",
                            severity="blocking",
                            layer_id=layer.id,
                            message=f"Restricted brand words found in '{layer.id}': {', '.join(hits)}.",
                            measured_value=", ".join(hits),
                            correction_suggestion=f"Remove or rephrase restricted terms: {', '.join(hits)}.",
                        )
                    )
                if layer.role == "headline":
                    word_count = len(text_val.split())
                    max_words = brand_dna.deterministicRules.lexicalRules.maxHeadlineWords
                    if word_count > max_words:
                        violations.append(
                            QualityViolation(
                                code="QG-06",
                                severity="warning",
                                layer_id=layer.id,
                                message=f"Headline exceeds BrandDNA maxHeadlineWords ({word_count} > {max_words}).",
                                measured_value=f"{word_count}/{max_words}",
                                correction_suggestion=f"Shorten headline to <= {max_words} words.",
                            )
                        )

        if is_fg:
            visible_fg.append((layer.id, layer.role, rect))

    # Extra standalone copy strings checked against BrandDNA lexical rules
    if brand_dna and extra_text_checks:
        for idx, snippet in enumerate(extra_text_checks):
            hits = find_restricted_terms(snippet, brand_dna.deterministicRules.lexicalRules.restrictedWords)
            if hits:
                violations.append(
                    QualityViolation(
                        code="QG-06",
                        severity="blocking",
                        layer_id=None,
                        message=f"Restricted brand terms in copy block #{idx + 1}: {', '.join(hits)}.",
                        measured_value=", ".join(hits),
                    )
                )

    # QG-01: Pairwise overlap / collision among visible non-hero foreground layers (cta_text over cta_container exempted)
    for i in range(len(visible_fg)):
        id_a, role_a, rect_a = visible_fg[i]
        for j in range(i + 1, len(visible_fg)):
            id_b, role_b, rect_b = visible_fg[j]
            if {role_a, role_b} == {"cta_container", "cta_text"}:
                continue
            inter = _rect_intersection_area(rect_a, rect_b)
            if inter > 4.0:
                violations.append(
                    QualityViolation(
                        code="QG-01",
                        severity="blocking",
                        layer_id=id_a,
                        message=f"Layer '{id_a}' ({role_a}) collides with '{id_b}' ({role_b}) over {inter:.0f} px^2.",
                        measured_value=f"{inter:.0f}px2",
                    )
                )

    blocking_count = sum(1 for v in violations if v.severity == "blocking")
    warning_count = sum(1 for v in violations if v.severity == "warning")
    deduction = blocking_count * 25 + warning_count * 8
    score = max(0, 100 - deduction)

    return {
        "evaluation_mode": "deterministic_rule_engine",
        "passed": blocking_count == 0,
        "score": score,
        "blocking_count": blocking_count,
        "warning_count": warning_count,
        "violations": [v.to_dict() for v in violations],
    }


def apply_quality_auto_fixes(
    scene_input: Dict[str, Any] | SceneGraphV1,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
) -> Dict[str, Any]:
    """Deterministically resolve mechanical BrandDNA & layout violations without altering restricted user copy."""
    import copy
    from engines.reflow.reflow_solver import compute_scene_hash, reflow_scene_graph

    before = evaluate_scene_quality(scene_input, brand_dna_input)
    scene_dict = copy.deepcopy(
        scene_input.model_dump() if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input).model_dump()
    )
    brand_dna: Optional[BrandDNAV1] = None
    if brand_dna_input is not None:
        brand_dna = brand_dna_input if isinstance(brand_dna_input, BrandDNAV1) else validate_brand_dna(brand_dna_input)

    fixes_applied: List[str] = []
    if brand_dna:
        approved_hexes = {v.upper() for v in brand_dna.deterministicRules.palette.model_dump().values()}
        typo = brand_dna.deterministicRules.typography
        approved_fonts = {
            typo.heading.family.split(",")[0].strip().lower(),
            typo.body.family.split(",")[0].strip().lower(),
            typo.caption.family.split(",")[0].strip().lower(),
        }
        insets = PLATFORM_SAFE_ZONES[scene_dict["canvas"]["safeZonePreset"]]
        canvas_w = float(scene_dict["canvas"]["width"])
        canvas_h = float(scene_dict["canvas"]["height"])

        for lyr in scene_dict["layers"]:
            style = lyr.setdefault("style", {})
            geom = lyr["geometry"]
            constraints = lyr.get("constraints") or {}
            if constraints.get("lockBrandToken") and style.get("fill", "").startswith("#"):
                if style["fill"].upper() not in approved_hexes:
                    style["fill"] = "$dna.color.text_primary" if lyr["type"] == "text" else "$dna.color.primary"
                    fixes_applied.append(f"Snapped off-palette fill on '{lyr['id']}' to BrandDNA token.")

            if lyr["type"] == "text" and style.get("fontFamily") and not str(style["fontFamily"]).startswith("$dna.font."):
                if str(style["fontFamily"]).split(",")[0].strip().lower() not in approved_fonts:
                    style["fontFamily"] = "$dna.font.heading" if lyr["role"] in ("headline", "kicker") else "$dna.font.body"
                    fixes_applied.append(f"Replaced unsupported fontFamily on '{lyr['id']}' with BrandDNA token.")

            if lyr["role"] == "brand_logo":
                min_w = float(brand_dna.deterministicRules.logoGovernance.minWidthPx)
                if geom["width"] < min_w:
                    geom["width"] = min_w
                    fixes_applied.append(f"Expanded logo '{lyr['id']}' width to BrandDNA minimum {int(min_w)}px.")
                allowed = brand_dna.deterministicRules.logoGovernance.allowedCorners
                target_corner = allowed[0]
                cx = geom["x"] + geom["width"] / 2.0
                cy = geom["y"] + geom["height"] / 2.0
                cur_corner = ("top-" if cy <= canvas_h / 2.0 else "bottom-") + ("left" if cx <= canvas_w / 2.0 else "right")
                if cur_corner not in allowed:
                    geom["x"] = float(insets["left"]) if "left" in target_corner else float(canvas_w - insets["right"] - geom["width"])
                    geom["y"] = float(insets["top"]) if "top-" in target_corner else float(canvas_h - insets["bottom"] - geom["height"])
                    fixes_applied.append(f"Moved logo '{lyr['id']}' to allowed corner '{target_corner}'.")

    # Reflow pass snaps out-of-bounds / colliding / low-contrast text layers
    scene_dict = reflow_scene_graph(
        scene_dict,
        target_aspect=scene_dict["canvas"]["aspectRatio"],
        target_safe_zone=scene_dict["canvas"]["safeZonePreset"],
        brand_dna_input=brand_dna,
    )
    scene_dict["provenance"]["contentHash"] = compute_scene_hash(scene_dict)
    after = evaluate_scene_quality(scene_dict, brand_dna)
    scene_dict["provenance"]["qualityGateScore"] = after["score"]

    return {
        "scene": scene_dict,
        "before": before,
        "after": after,
        "fixes_applied": fixes_applied or ["Normalized safe zones and WCAG contrast via layout reflow."],
    }
