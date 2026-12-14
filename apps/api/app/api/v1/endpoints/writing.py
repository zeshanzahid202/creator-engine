"""
Creator Engine — Writing Studio & AI Provider Endpoints (`/api/v1/writing`)
Supports deterministic rule-structured marketing copy + optional live Ollama/BYOK AI providers,
explicitly reporting provider availability and persisting BrandDNA compliance evaluations.
"""

import json
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_workspace_role
from app.models.creative import BrandDNAVersion, CopyDocument
from app.models.business import UsageEvent
from app.models.projects import Project
from app.schemas.common import APIResponse
from engines.intelligence.provider_registry import (
    AIProviderUnavailableError,
    generate_structured_copy,
    get_ai_provider_status,
)
from engines.quality.brand_dna import find_restricted_terms, validate_brand_dna

router = APIRouter()


class WritingGenerateRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    brand_version_id: Optional[str] = None
    doc_type: str = "social_caption"
    topic: str = Field(..., min_length=2, max_length=500)
    objective: str = Field(default="Drive qualified product signups", min_length=2, max_length=500)
    cta: str = Field(default="Learn More", min_length=1, max_length=120)
    language: str = "en"
    mode: str = "deterministic"  # deterministic | ollama | byok | gemini
    model_override: Optional[str] = None
    allow_deterministic_fallback: bool = False
    persist: bool = True


class WritingUpdateRequest(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None
    hooks: Optional[List[str]] = None
    hashtags: Optional[List[str]] = None


def _evaluate_copy_compliance(title: str, body: str, dna_row: Optional[BrandDNAVersion]) -> Dict[str, Any]:
    if not dna_row:
        return {"brand_checked": False, "compliant": True, "issues": []}
    dna = validate_brand_dna(json.loads(dna_row.dna_json))
    rules = dna.deterministicRules
    issues: List[Dict[str, str]] = []
    title_words = len(title.strip().split())
    if title_words > rules.lexicalRules.maxHeadlineWords:
        issues.append({
            "rule": "MAX_HEADLINE_WORDS",
            "severity": "warning",
            "message": f"Title has {title_words} words (limit {rules.lexicalRules.maxHeadlineWords}).",
        })
    for label, text in (("title", title), ("body", body)):
        hits = find_restricted_terms(text, rules.lexicalRules.restrictedWords)
        if hits:
            issues.append({
                "rule": "RESTRICTED_WORDS",
                "severity": "blocking",
                "message": f"Forbidden brand terms in {label}: {', '.join(hits)}.",
            })
    blocking = sum(1 for i in issues if i["severity"] == "blocking")
    return {"brand_checked": True, "brand_name": dna.brandName, "compliant": blocking == 0, "issues": issues}


def _serialize_copy(doc: CopyDocument) -> Dict[str, Any]:
    return {
        "id": doc.id,
        "workspace_id": doc.workspace_id,
        "project_id": doc.project_id,
        "brand_version_id": doc.brand_version_id,
        "doc_type": doc.doc_type,
        "title": doc.title,
        "body": doc.body,
        "hooks": json.loads(doc.hooks_json or "[]"),
        "hashtags": json.loads(doc.hashtags_json or "[]"),
        "compliance": json.loads(doc.compliance_json or "{}"),
        "generation_mode": doc.generation_mode,
        "created_at": doc.created_at,
        "updated_at": doc.updated_at,
    }


@router.get("/providers/status", response_model=APIResponse[Dict[str, Any]], summary="Inspect Live AI Provider Readiness")
async def ai_provider_status(user: AuthenticatedUser = Depends(get_current_user)):
    _ = user
    return APIResponse(data=await get_ai_provider_status())


@router.get("/", response_model=APIResponse[List[Dict[str, Any]]], summary="List Persisted Copy Documents")
async def list_copy_documents(
    workspace_id: str,
    project_id: Optional[str] = None,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    conds = [CopyDocument.workspace_id == workspace_id]
    if project_id:
        conds.append(CopyDocument.project_id == project_id)
    rows = (await db.execute(select(CopyDocument).where(*conds).order_by(desc(CopyDocument.updated_at)))).scalars().all()
    return APIResponse(data=[_serialize_copy(r) for r in rows])


@router.post("/generate", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Generate and Check Branded Marketing Copy")
async def generate_copy(
    req: WritingGenerateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if req.persist and role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot persist copy documents.")

    if req.project_id:
        proj = (await db.execute(select(Project).where(Project.id == req.project_id))).scalar_one_or_none()
        if not proj or proj.workspace_id != req.workspace_id:
            raise HTTPException(status_code=403, detail="Project does not belong to target workspace.")

    brand_row: Optional[BrandDNAVersion] = None
    brand_name = "Creator Brand"
    tone = "authoritative"
    if req.brand_version_id:
        brand_row = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == req.brand_version_id))).scalar_one_or_none()
        if not brand_row or brand_row.workspace_id != req.workspace_id:
            raise HTTPException(status_code=404, detail="Referenced BrandDNA version not found in workspace.")
        dna = validate_brand_dna(json.loads(brand_row.dna_json))
        brand_name = dna.brandName
        tone = dna.advisoryGuidance.voiceTone

    try:
        generated = await generate_structured_copy(
            topic=req.topic,
            objective=req.objective,
            doc_type=req.doc_type,
            brand_name=brand_name,
            tone=tone,
            cta=req.cta,
            language=req.language,
            mode=req.mode,
            model_override=req.model_override,
            allow_deterministic_fallback=req.allow_deterministic_fallback,
        )
    except AIProviderUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    compliance = _evaluate_copy_compliance(generated["title"], generated["body"], brand_row)
    if not req.persist:
        return APIResponse(data={**generated, "compliance": compliance})

    db.add(
        UsageEvent(
            id=str(uuid.uuid4()),
            workspace_id=req.workspace_id,
            event_type="ai_copy_generation",
            quantity=1.0,
            unit=generated["generation_mode"],
            metadata_json=json.dumps(
                {
                    "prompt_version": generated.get("prompt_version", "v1.1.0"),
                    "latency_ms": generated.get("latency_ms", 0.0),
                    "fallback_used": generated.get("fallback_used", False),
                }
            ),
        )
    )

    doc = CopyDocument(
        id=str(uuid.uuid4()),
        workspace_id=req.workspace_id,
        project_id=req.project_id,
        brand_version_id=req.brand_version_id,
        doc_type=req.doc_type,
        title=generated["title"],
        body=generated["body"],
        hooks_json=json.dumps(generated["hooks"]),
        hashtags_json=json.dumps(generated["hashtags"]),
        compliance_json=json.dumps(compliance),
        generation_mode=generated["generation_mode"],
        created_by_id=user.user_id,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return APIResponse(data=_serialize_copy(doc), message=f"Generated copy ({generated['generation_mode']}).")


@router.patch("/{copy_id}", response_model=APIResponse[Dict[str, Any]], summary="Edit Copy Document & Re-Validate Brand Compliance")
async def update_copy_document(
    copy_id: str,
    req: WritingUpdateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(CopyDocument).where(CopyDocument.id == copy_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Copy document not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    if req.title is not None:
        doc.title = req.title.strip()
    if req.body is not None:
        doc.body = req.body
    if req.hooks is not None:
        doc.hooks_json = json.dumps(req.hooks)
    if req.hashtags is not None:
        doc.hashtags_json = json.dumps(req.hashtags)

    brand_row = None
    if doc.brand_version_id:
        brand_row = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == doc.brand_version_id))).scalar_one_or_none()
    doc.compliance_json = json.dumps(_evaluate_copy_compliance(doc.title, doc.body, brand_row))

    await db.commit()
    await db.refresh(doc)
    return APIResponse(data=_serialize_copy(doc), message="Copy document updated and brand compliance checked.")
