"""
Creator Engine — BrandKit & BrandDNA v1.0 Governance Endpoints (`/api/v1/brands`)
"""

import json
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_workspace_role
from app.models.business import BrandKit
from app.models.creative import BrandDNAVersion
from app.schemas.common import APIResponse
from engines.quality.brand_dna import (
    BRAND_DNA_SCHEMA_VERSION,
    BrandDNAValidationError,
    contrast_ratio,
    find_restricted_terms,
    validate_brand_dna,
)

router = APIRouter()


class BrandPalettePayload(BaseModel):
    primary: str = "#7650D7"
    secondary: str = "#20232E"
    accent: str = "#49D5DF"
    background: str = "#101116"
    surface: str = "#191B24"
    text_primary: str = "#F0F0F6"
    text_inverse: str = "#101116"


class BrandCreateRequest(BaseModel):
    workspace_id: str
    brand_name: str = Field(..., min_length=1, max_length=128)
    palette: BrandPalettePayload = Field(default_factory=BrandPalettePayload)
    heading_font: str = "system-ui"
    body_font: str = "system-ui"
    caption_font: str = "monospace"
    logo_asset_id: str = "asset://default_brand_mark"
    min_logo_width_px: int = Field(default=96, ge=16, le=2048)
    clear_space_ratio: float = Field(default=0.25, ge=0.0, le=2.0)
    max_headline_words: int = Field(default=12, ge=1, le=60)
    restricted_words: List[str] = Field(default_factory=list)
    required_disclaimers: List[str] = Field(default_factory=list)
    voice_tone: str = "authoritative"
    cta_style: str = "direct_action"
    creative_notes: List[str] = Field(default_factory=list)


class BrandValidateContentRequest(BaseModel):
    headline: Optional[str] = None
    body: Optional[str] = None
    text_color: Optional[str] = None
    background_color: Optional[str] = None


def _build_dna_dict(version_id: str, req: BrandCreateRequest) -> Dict[str, Any]:
    return {
        "schemaVersion": BRAND_DNA_SCHEMA_VERSION,
        "brandVersionId": version_id,
        "brandName": req.brand_name.strip(),
        "deterministicRules": {
            "enforcementMode": "deterministic",
            "palette": req.palette.model_dump(),
            "typography": {
                "heading": {"family": req.heading_font, "weights": [600, 700, 800], "minSizePx": 24, "tracking": -0.02},
                "body": {"family": req.body_font, "weights": [400, 500], "minSizePx": 14, "tracking": 0.0},
                "caption": {"family": req.caption_font, "weights": [500, 700], "minSizePx": 12, "tracking": 0.02},
            },
            "logoGovernance": {
                "logoAssetId": req.logo_asset_id,
                "minWidthPx": req.min_logo_width_px,
                "clearSpaceRatio": req.clear_space_ratio,
                "allowedCorners": ["top-left", "top-right"],
            },
            "lexicalRules": {
                "maxHeadlineWords": req.max_headline_words,
                "restrictedWords": [w.strip() for w in req.restricted_words if w.strip()],
                "requiredDisclaimers": [d.strip() for d in req.required_disclaimers if d.strip()],
            },
            "minContrastBody": 4.5,
            "minContrastLarge": 3.0,
            "enforcedSafeZones": ["tiktok_reels", "ig_story", "square_clean", "landscape_web"],
        },
        "advisoryGuidance": {
            "enforcementMode": "advisory_non_deterministic",
            "voiceTone": req.voice_tone if req.voice_tone in ("authoritative", "energetic", "minimal", "conversational") else "authoritative",
            "ctaStyle": req.cta_style,
            "creativeDirectionNotes": req.creative_notes,
            "allowOptionalAiCopyRewrite": False,
        },
    }


def _serialize_brand_version(v: BrandDNAVersion) -> Dict[str, Any]:
    dna_obj = json.loads(v.dna_json)
    pal = dna_obj["deterministicRules"]["palette"]
    return {
        "id": v.id,
        "brand_kit_id": v.brand_kit_id,
        "workspace_id": v.workspace_id,
        "version_no": v.version_no,
        "brand_name": v.brand_name,
        "is_active": v.is_active,
        "contrast_ratio": round(contrast_ratio(pal["text_primary"], pal["background"]), 2),
        "dna": dna_obj,
        "created_at": v.created_at,
        "updated_at": v.updated_at,
    }


@router.get("/", response_model=APIResponse[List[Dict[str, Any]]], summary="List BrandDNA Versions in Workspace")
async def list_brands(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    stmt = (
        select(BrandDNAVersion)
        .where(BrandDNAVersion.workspace_id == workspace_id)
        .order_by(desc(BrandDNAVersion.updated_at))
    )
    rows = (await db.execute(stmt)).scalars().all()
    return APIResponse(data=[_serialize_brand_version(r) for r in rows])


@router.post("/", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Create BrandKit & Validated BrandDNA v1.0")
async def create_brand(
    req: BrandCreateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to create brand profiles.")

    kit_id = str(uuid.uuid4())
    version_id = f"bv_{uuid.uuid4().hex[:12]}"
    dna_dict = _build_dna_dict(version_id, req)
    try:
        validated = validate_brand_dna(dna_dict)
    except BrandDNAValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    kit = BrandKit(
        id=kit_id,
        workspace_id=req.workspace_id,
        name=req.brand_name.strip(),
        color_palette_json=json.dumps(list(req.palette.model_dump().values())),
        font_family=req.heading_font,
        logo_url=None,
        caption_preset="brand_governed",
        is_default=False,
    )
    db.add(kit)
    await db.flush()

    bv = BrandDNAVersion(
        id=version_id,
        brand_kit_id=kit_id,
        workspace_id=req.workspace_id,
        version_no=1,
        brand_name=req.brand_name.strip(),
        dna_json=json.dumps(validated.model_dump()),
        is_active=True,
        created_by_id=user.user_id,
    )
    db.add(bv)
    await db.commit()
    await db.refresh(bv)
    return APIResponse(data=_serialize_brand_version(bv), message="BrandDNA v1.0 created and validated.")


@router.post("/{brand_kit_id}/versions", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Publish New BrandDNA Version")
async def publish_brand_version(
    brand_kit_id: str,
    req: BrandCreateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to update brand DNA.")

    kit = (await db.execute(select(BrandKit).where(BrandKit.id == brand_kit_id))).scalar_one_or_none()
    if not kit or kit.workspace_id != req.workspace_id:
        raise HTTPException(status_code=404, detail="BrandKit not found in workspace.")

    prev_rows = (
        await db.execute(
            select(BrandDNAVersion)
            .where(BrandDNAVersion.brand_kit_id == brand_kit_id)
            .order_by(desc(BrandDNAVersion.version_no))
        )
    ).scalars().all()
    next_ver = (prev_rows[0].version_no + 1) if prev_rows else 1
    version_id = f"bv_{uuid.uuid4().hex[:12]}"
    dna_dict = _build_dna_dict(version_id, req)
    try:
        validated = validate_brand_dna(dna_dict)
    except BrandDNAValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    await db.execute(
        update(BrandDNAVersion)
        .where(BrandDNAVersion.brand_kit_id == brand_kit_id)
        .values(is_active=False)
    )
    bv = BrandDNAVersion(
        id=version_id,
        brand_kit_id=brand_kit_id,
        workspace_id=req.workspace_id,
        version_no=next_ver,
        brand_name=req.brand_name.strip(),
        dna_json=json.dumps(validated.model_dump()),
        is_active=True,
        created_by_id=user.user_id,
    )
    kit.name = req.brand_name.strip()
    kit.color_palette_json = json.dumps(list(req.palette.model_dump().values()))
    db.add(bv)
    await db.commit()
    await db.refresh(bv)
    return APIResponse(data=_serialize_brand_version(bv), message=f"Published BrandDNA v{next_ver}.")


@router.get("/{brand_version_id}", response_model=APIResponse[Dict[str, Any]], summary="Get BrandDNA Version")
async def get_brand_version(
    brand_version_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == brand_version_id))).scalar_one_or_none()
    if not bv:
        raise HTTPException(status_code=404, detail="BrandDNA version not found.")
    await get_user_workspace_role(bv.workspace_id, user, db)
    return APIResponse(data=_serialize_brand_version(bv))


@router.post("/{brand_version_id}/validate-content", response_model=APIResponse[Dict[str, Any]], summary="Validate Copy & Contrast Against BrandDNA")
async def validate_brand_content(
    brand_version_id: str,
    req: BrandValidateContentRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == brand_version_id))).scalar_one_or_none()
    if not bv:
        raise HTTPException(status_code=404, detail="BrandDNA version not found.")
    await get_user_workspace_role(bv.workspace_id, user, db)

    dna = validate_brand_dna(json.loads(bv.dna_json))
    rules = dna.deterministicRules
    issues: List[Dict[str, Any]] = []

    if req.headline:
        words = req.headline.strip().split()
        if len(words) > rules.lexicalRules.maxHeadlineWords:
            issues.append({
                "rule": "MAX_HEADLINE_WORDS",
                "severity": "warning",
                "message": f"Headline has {len(words)} words (limit {rules.lexicalRules.maxHeadlineWords}).",
            })
        hits = find_restricted_terms(req.headline, rules.lexicalRules.restrictedWords)
        if hits:
            issues.append({
                "rule": "RESTRICTED_WORDS",
                "severity": "blocking",
                "message": f"Forbidden brand terms in headline: {', '.join(hits)}.",
            })

    if req.body:
        hits = find_restricted_terms(req.body, rules.lexicalRules.restrictedWords)
        if hits:
            issues.append({
                "rule": "RESTRICTED_WORDS",
                "severity": "blocking",
                "message": f"Forbidden brand terms in body copy: {', '.join(hits)}.",
            })

    text_hex = req.text_color or rules.palette.text_primary
    bg_hex = req.background_color or rules.palette.background
    measured_contrast: Optional[float] = None
    try:
        measured_contrast = round(contrast_ratio(text_hex, bg_hex), 2)
        if measured_contrast < rules.minContrastLarge:
            issues.append({
                "rule": "WCAG_CONTRAST",
                "severity": "blocking",
                "message": f"Contrast ratio {measured_contrast}:1 is below {rules.minContrastLarge}:1 minimum.",
            })
        elif measured_contrast < rules.minContrastBody:
            issues.append({
                "rule": "WCAG_CONTRAST",
                "severity": "warning",
                "message": f"Contrast ratio {measured_contrast}:1 is below body-text standard {rules.minContrastBody}:1.",
            })
    except Exception:
        issues.append({"rule": "COLOR_FORMAT", "severity": "blocking", "message": "Invalid 6-digit hex color supplied."})

    blocking = sum(1 for i in issues if i["severity"] == "blocking")
    return APIResponse(
        data={
            "evaluation_mode": "deterministic_rule_engine",
            "brand_version_id": bv.id,
            "compliant": blocking == 0,
            "blocking_count": blocking,
            "warning_count": len(issues) - blocking,
            "measured_contrast": measured_contrast,
            "issues": issues,
        }
    )
