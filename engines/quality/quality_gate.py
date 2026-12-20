"""
Creator Engine — Visual Quality Intelligence & Deterministic QualityGate v2.0
(`engines.quality.quality_gate`)

Evaluates SceneGraph v1.0 & optional BrandDNA v1.0 using strictly measurable rules
across 9 deterministic check categories:
- QG-01: Foreground layer overlap / collision (IoU > 0)
- QG-02: Canvas bounds clipping
- QG-03: Platform safe-zone intrusion
- QG-04: Text overflow / wrapping fit
- QG-05: WCAG 2.1 contrast ratio against canvas & CTA container fills
- QG-06: BrandDNA compliance, restricted terms, and typography consistency
- QG-07: Alignment consistency across stacked foreground copy & CTA layers
- QG-08: Missing media / brand asset bindings
- QG-09: Export compatibility (even pixel dimensions, valid geometries, color/font hygiene)

Epistemic honesty:
- Automated checks measure mathematical, geometric, typographic, brand, and export
  constraints. They CANNOT measure subjective aesthetic appeal or creative originality.
"""

from __future__ import annotations

from collections import Counter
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

EPISTEMIC_QUALITY_NOTICE = (
    "QualityGate measures deterministic constraints (overflow, contrast, alignment, safe zones, "
    "missing assets, brand rules, restricted terms, typography consistency, and export compatibility). "
    "An automated score cannot evaluate subjective aesthetic quality or emotional resonance."
)


@dataclass(frozen=True)
class QualityViolation:
    code: str
    severity: str  # "blocking" | "warning"
    layer_id: Optional[str]
    message: str
    measured_value: Optional[str] = None
    correction_suggestion: Optional[str] = None
    category: str = "general"
    auto_fixable: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "code": self.code,
            "category": self.category,
            "severity": self.severity,
            "layer_id": self.layer_id,
            "message": self.message,
            "measured_value": self.measured_value,
            "correction_suggestion": self.correction_suggestion,
            "auto_fixable": self.auto_fixable,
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
    """Run all 9 measurable Visual Quality Intelligence checks and return violations & score."""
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

    # QG-09: Export compatibility (canvas dimensions & aspect bounds)
    if scene.canvas.width % 2 != 0 or scene.canvas.height % 2 != 0:
        violations.append(
            QualityViolation(
                code="QG-09",
                category="export_compatibility",
                severity="warning",
                layer_id=None,
                message=f"Canvas dimensions {scene.canvas.width}x{scene.canvas.height} are not even pixels (required for H.264/WebM/PDF clean rasterization).",
                measured_value=f"{scene.canvas.width}x{scene.canvas.height}",
                correction_suggestion="Snap canvas width and height to nearest even integers.",
            )
        )
    if scene.canvas.width < 240 or scene.canvas.height < 240 or scene.canvas.width > 4096 or scene.canvas.height > 4096:
        violations.append(
            QualityViolation(
                code="QG-09",
                category="export_compatibility",
                severity="blocking",
                layer_id=None,
                message=f"Canvas dimensions {scene.canvas.width}x{scene.canvas.height} fall outside safe export range [240..4096px].",
                measured_value=f"{scene.canvas.width}x{scene.canvas.height}",
                correction_suggestion="Clamp export canvas dimensions between 240px and 4096px.",
            )
        )

    # Locate optional CTA container fill so cta_text contrast is measured against its button background
    cta_bg_hex: Optional[str] = None
    for lyr in scene.layers:
        if lyr.visible and lyr.role == "cta_container" and lyr.style.fill:
            cta_bg_hex = _resolve_hex(lyr.style.fill, brand_dna, "#7650D7")
            break

    visible_fg: List[Tuple[str, str, Dict[str, float]]] = []
    copy_stack_xs: List[Tuple[str, str, float]] = []
    distinct_fonts: Counter[str] = Counter()
    headline_sizes: List[float] = []
    body_sizes: List[float] = []

    for layer in scene.layers:
        if not layer.visible or layer.type == "group":
            continue

        g = layer.geometry
        rect = {"x": g.x, "y": g.y, "width": g.width, "height": g.height}
        is_bg = layer.role == "background_media"
        is_fg = not is_bg and layer.role != "decorative"

        # QG-09: Layer geometry export validity
        if g.width <= 0 or g.height <= 0:
            violations.append(
                QualityViolation(
                    code="QG-09",
                    category="export_compatibility",
                    severity="blocking",
                    layer_id=layer.id,
                    message=f"Layer '{layer.id}' has non-positive export geometry ({g.width}x{g.height}).",
                    measured_value=f"{g.width:.1f}x{g.height:.1f}",
                    correction_suggestion="Ensure layer width and height are strictly positive.",
                )
            )

        # QG-02: Canvas bounds
        if g.x < 0 or g.y < 0 or (g.x + g.width) > canvas_w + 0.5 or (g.y + g.height) > canvas_h + 0.5:
            violations.append(
                QualityViolation(
                    code="QG-02",
                    category="bounds",
                    severity="blocking",
                    layer_id=layer.id,
                    message=f"Layer '{layer.id}' extends outside canvas bounds ({int(canvas_w)}x{int(canvas_h)}).",
                    measured_value=f"({g.x:.0f},{g.y:.0f},{g.x+g.width:.0f},{g.y+g.height:.0f})",
                    correction_suggestion="Reposition or resize layer inside canvas boundaries via Reflow.",
                )
            )

        # QG-03: Safe zone intrusion for critical foreground text/CTA/logo
        if layer.role in ("headline", "kicker", "subtext", "cta_container", "cta_text", "brand_logo", "disclaimer"):
            if g.x < safe_min_x - 1 or g.y < safe_min_y - 1 or (g.x + g.width) > safe_max_x + 1 or (g.y + g.height) > safe_max_y + 1:
                violations.append(
                    QualityViolation(
                        code="QG-03",
                        category="safe_zone",
                        severity="warning",
                        layer_id=layer.id,
                        message=f"Layer '{layer.id}' ({layer.role}) intrudes into '{scene.canvas.safeZonePreset}' UI safe zone.",
                        measured_value=f"safe=[{safe_min_x:.0f},{safe_min_y:.0f}..{safe_max_x:.0f},{safe_max_y:.0f}]",
                        correction_suggestion=f"Move '{layer.id}' inside safe zone '{scene.canvas.safeZonePreset}'.",
                    )
                )

        if layer.role in ("headline", "kicker", "subtext", "cta_container", "disclaimer"):
            copy_stack_xs.append((layer.id, layer.role, round(g.x, 1)))

        # QG-08: Missing media / brand assets
        content_dict = layer.content.model_dump() if layer.content else {}
        asset_ref = content_dict.get("assetId") or content_dict.get("assetUrl") or content_dict.get("url") or content_dict.get("src")
        if layer.type in ("image", "video", "lottie"):
            if not asset_ref or str(asset_ref).strip().lower().startswith("missing"):
                violations.append(
                    QualityViolation(
                        code="QG-08",
                        category="missing_assets",
                        severity="blocking" if (asset_ref and str(asset_ref).strip().lower().startswith("missing")) else "warning",
                        layer_id=layer.id,
                        message=f"Media layer '{layer.id}' ({layer.type}) has no bound studio asset or URL.",
                        measured_value="unbound_media",
                        correction_suggestion="Select or import an asset in Asset Library for this layer.",
                        auto_fixable=False,
                    )
                )

        # QG-04 & QG-05 & Typography tracking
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
                        category="text_overflow",
                        severity="blocking",
                        layer_id=layer.id,
                        message=f"Text in '{layer.id}' overflows slot (estimated {lines} lines, {needed_h:.0f}px vs {g.height:.0f}px).",
                        measured_value=f"lines={lines}, height={needed_h:.0f}px/{g.height:.0f}px",
                        correction_suggestion="Reflow text box height or scale fontSize cleanly to eliminate overflow.",
                    )
                )

            if layer.role == "headline":
                headline_sizes.append(fs)
            elif layer.role in ("subtext", "disclaimer"):
                body_sizes.append(fs)
            if layer.style.fontFamily:
                distinct_fonts[layer.style.fontFamily.split(",")[0].strip().lower()] += 1

            # QG-05: WCAG contrast against surface (CTA container fill if cta_text, else canvas bg)
            target_bg_hex = (cta_bg_hex or bg_hex) if layer.role == "cta_text" else bg_hex
            fg_hex = _resolve_hex(layer.style.fill, brand_dna, "#F0F0F6") or "#F0F0F6"
            ratio = contrast_ratio(fg_hex, target_bg_hex)
            min_req = (
                brand_dna.deterministicRules.minContrastLarge
                if (fs >= 24.0 and brand_dna)
                else (brand_dna.deterministicRules.minContrastBody if brand_dna else (3.0 if fs >= 24.0 else 4.5))
            )
            if ratio < 3.0:
                violations.append(
                    QualityViolation(
                        code="QG-05",
                        category="contrast",
                        severity="blocking",
                        layer_id=layer.id,
                        message=f"Critical contrast failure on '{layer.id}' ({ratio:.2f}:1 < 3.00:1 minimum).",
                        measured_value=f"{ratio:.2f}:1",
                        correction_suggestion="Switch text fill to high-contrast '$dna.color.text_primary' or '$dna.color.text_inverse'.",
                    )
                )
            elif ratio < min_req:
                violations.append(
                    QualityViolation(
                        code="QG-05",
                        category="contrast",
                        severity="warning",
                        layer_id=layer.id,
                        message=f"Low contrast warning on '{layer.id}' ({ratio:.2f}:1 < {min_req:.2f}:1).",
                        measured_value=f"{ratio:.2f}:1",
                        correction_suggestion=f"Increase text/background contrast to >= {min_req:.1f}:1.",
                    )
                )

        # QG-06: BrandDNA compliance & restricted words
        if brand_dna:
            if layer.role == "brand_logo":
                if g.width < brand_dna.deterministicRules.logoGovernance.minWidthPx:
                    violations.append(
                        QualityViolation(
                            code="QG-06",
                            category="brand_rules",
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
                            category="brand_rules",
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
                            code="QG-08",
                            category="missing_assets",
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
                            category="brand_rules",
                            severity="warning",
                            layer_id=layer.id,
                            message=f"Off-palette hex '{layer.style.fill}' used on brand-locked layer '{layer.id}'.",
                            measured_value=layer.style.fill,
                            correction_suggestion="Use a BrandDNA token ('$dna.color.primary' / '$dna.color.text_primary').",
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
                            category="typography",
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
                            category="restricted_terms",
                            severity="blocking",
                            layer_id=layer.id,
                            message=f"Restricted brand words found in '{layer.id}': {', '.join(hits)}.",
                            measured_value=", ".join(hits),
                            correction_suggestion=f"Remove or rephrase restricted terms: {', '.join(hits)}.",
                            auto_fixable=False,
                        )
                    )
                if layer.role == "headline":
                    word_count = len(text_val.split())
                    max_words = brand_dna.deterministicRules.lexicalRules.maxHeadlineWords
                    if word_count > max_words:
                        violations.append(
                            QualityViolation(
                                code="QG-06",
                                category="brand_rules",
                                severity="warning",
                                layer_id=layer.id,
                                message=f"Headline exceeds BrandDNA maxHeadlineWords ({word_count} > {max_words}).",
                                measured_value=f"{word_count}/{max_words}",
                                correction_suggestion=f"Shorten headline to <= {max_words} words.",
                                auto_fixable=False,
                            )
                        )

        if is_fg:
            visible_fg.append((layer.id, layer.role, rect))

    # Document-wide typography hierarchy & font count consistency
    if headline_sizes and body_sizes and max(headline_sizes) <= max(body_sizes):
        violations.append(
            QualityViolation(
                code="QG-06",
                category="typography",
                severity="warning",
                layer_id=None,
                message=f"Visual typography hierarchy is inverted: headline ({max(headline_sizes):.0f}px) <= body ({max(body_sizes):.0f}px).",
                measured_value=f"{max(headline_sizes):.0f}px <= {max(body_sizes):.0f}px",
                correction_suggestion="Scale headline larger than body/subtext font size.",
            )
        )
    if len(distinct_fonts) > 3:
        violations.append(
            QualityViolation(
                code="QG-06",
                category="typography",
                severity="warning",
                layer_id=None,
                message=f"Composition uses {len(distinct_fonts)} distinct font families/tokens (recommended <= 3).",
                measured_value=f"{len(distinct_fonts)} fonts",
                correction_suggestion="Consolidate copy layers onto BrandDNA heading, body, and caption fonts.",
            )
        )

    # QG-07: Alignment consistency across stacked copy / CTA column
    if len(copy_stack_xs) >= 3:
        x_buckets = Counter(round(x / 8.0) * 8.0 for _, _, x in copy_stack_xs)
        modal_x = x_buckets.most_common(1)[0][0]
        for lid, lrole, lx in copy_stack_xs:
            drift = abs(lx - modal_x)
            if drift > 16.0:
                violations.append(
                    QualityViolation(
                        code="QG-07",
                        category="alignment",
                        severity="warning",
                        layer_id=lid,
                        message=f"Layer '{lid}' ({lrole}) X={lx:.0f}px drifts {drift:.0f}px from column grid X={modal_x:.0f}px.",
                        measured_value=f"drift={drift:.0f}px",
                        correction_suggestion=f"Align '{lid}' X coordinate to {modal_x:.0f}px.",
                    )
                )

    # Extra standalone copy strings checked against BrandDNA lexical rules
    if brand_dna and extra_text_checks:
        for idx, snippet in enumerate(extra_text_checks):
            hits = find_restricted_terms(snippet, brand_dna.deterministicRules.lexicalRules.restrictedWords)
            if hits:
                violations.append(
                    QualityViolation(
                        code="QG-06",
                        category="restricted_terms",
                        severity="blocking",
                        layer_id=None,
                        message=f"Restricted brand terms in copy block #{idx + 1}: {', '.join(hits)}.",
                        measured_value=", ".join(hits),
                        correction_suggestion=f"Remove restricted terms: {', '.join(hits)}.",
                        auto_fixable=False,
                    )
                )

    # QG-01: Pairwise overlap / collision among visible non-hero foreground layers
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
                        category="collision",
                        severity="blocking",
                        layer_id=id_a,
                        message=f"Layer '{id_a}' ({role_a}) collides with '{id_b}' ({role_b}) over {inter:.0f} px^2.",
                        measured_value=f"{inter:.0f}px2",
                        correction_suggestion=f"Reflow stack spacing to separate '{id_a}' and '{id_b}'.",
                    )
                )

    blocking_count = sum(1 for v in violations if v.severity == "blocking")
    warning_count = sum(1 for v in violations if v.severity == "warning")
    deduction = blocking_count * 25 + warning_count * 8
    score = max(0, 100 - deduction)

    categories_checked = [
        "text_overflow",
        "contrast",
        "alignment",
        "safe_zone",
        "missing_assets",
        "brand_rules",
        "restricted_terms",
        "typography",
        "export_compatibility",
    ]
    category_counts = Counter(v.category for v in violations)

    return {
        "evaluation_mode": "deterministic_rule_engine",
        "passed": blocking_count == 0,
        "score": score,
        "blocking_count": blocking_count,
        "warning_count": warning_count,
        "checks_executed": categories_checked,
        "category_summary": {cat: category_counts.get(cat, 0) for cat in categories_checked},
        "epistemic_notice": EPISTEMIC_QUALITY_NOTICE,
        "violations": [v.to_dict() for v in violations],
    }


def apply_quality_auto_fixes(
    scene_input: Dict[str, Any] | SceneGraphV1,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    preview_only: bool = False,
    selected_codes: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Deterministically resolve mechanical BrandDNA, typography, alignment, contrast,
    export-dimension, and layout violations without inventing copy or mutating user restrictions.
    Supports `preview_only=True` and selective fix filtering (`selected_codes`).
    """
    import copy
    from engines.reflow.reflow_solver import compute_scene_hash, reflow_scene_graph

    before = evaluate_scene_quality(scene_input, brand_dna_input)
    scene_dict = copy.deepcopy(
        scene_input.model_dump() if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input).model_dump()
    )
    brand_dna: Optional[BrandDNAV1] = None
    if brand_dna_input is not None:
        brand_dna = brand_dna_input if isinstance(brand_dna_input, BrandDNAV1) else validate_brand_dna(brand_dna_input)

    codes_filter = {c.upper() for c in selected_codes} if selected_codes else None
    def _wants(code: str) -> bool:
        return codes_filter is None or code in codes_filter

    fixes_applied: List[str] = []

    # QG-09: Normalize canvas dimensions to even exportable pixels
    if _wants("QG-09"):
        cw = int(scene_dict["canvas"]["width"])
        ch = int(scene_dict["canvas"]["height"])
        nw = max(240, min(4096, cw - (cw % 2)))
        nh = max(240, min(4096, ch - (ch % 2)))
        if (nw, nh) != (cw, ch):
            scene_dict["canvas"]["width"] = nw
            scene_dict["canvas"]["height"] = nh
            fixes_applied.append(f"Normalized canvas dimensions from {cw}x{ch} to even {nw}x{nh} for export compatibility.")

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
            if _wants("QG-06") and constraints.get("lockBrandToken") and style.get("fill", "").startswith("#"):
                if style["fill"].upper() not in approved_hexes:
                    style["fill"] = "$dna.color.text_primary" if lyr["type"] == "text" else "$dna.color.primary"
                    fixes_applied.append(f"Snapped off-palette fill on '{lyr['id']}' to BrandDNA token.")

            if _wants("QG-06") and lyr["type"] == "text" and style.get("fontFamily") and not str(style["fontFamily"]).startswith("$dna.font."):
                if str(style["fontFamily"]).split(",")[0].strip().lower() not in approved_fonts:
                    style["fontFamily"] = "$dna.font.heading" if lyr["role"] in ("headline", "kicker") else "$dna.font.body"
                    fixes_applied.append(f"Replaced unsupported fontFamily on '{lyr['id']}' with BrandDNA token.")

            if _wants("QG-06") and lyr["role"] == "brand_logo":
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

    # Run deterministic layout reflow when overflow/bounds/safe-zone/contrast/alignment fixes apply
    if any(_wants(c) for c in ("QG-01", "QG-02", "QG-03", "QG-04", "QG-05", "QG-07")):
        scene_dict = reflow_scene_graph(
            scene_dict,
            target_aspect=scene_dict["canvas"]["aspectRatio"],
            target_safe_zone=scene_dict["canvas"]["safeZonePreset"],
            brand_dna_input=brand_dna,
            target_format=scene_dict["canvas"].get("formatProfile"),
            custom_width=scene_dict["canvas"]["width"] if scene_dict["canvas"]["aspectRatio"] == "custom" else None,
            custom_height=scene_dict["canvas"]["height"] if scene_dict["canvas"]["aspectRatio"] == "custom" else None,
        )
        fixes_applied.append("Aligned grid columns, safe zones, wrapped text fits, and WCAG contrast via Reflow.")

    scene_dict["provenance"]["contentHash"] = compute_scene_hash(scene_dict)
    after = evaluate_scene_quality(scene_dict, brand_dna)
    scene_dict["provenance"]["qualityGateScore"] = after["score"]

    return {
        "preview_only": preview_only,
        "scene": scene_dict,
        "before": before,
        "after": after,
        "score_delta": after["score"] - before["score"],
        "fixes_applied": fixes_applied or ["Verified all deterministic constraints."],
    }
