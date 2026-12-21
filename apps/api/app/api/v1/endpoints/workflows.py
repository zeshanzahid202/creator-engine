"""
Creator Engine — Creative Production Workflow Orchestrator Endpoints (`/api/v1/workflows`)
"""

import json
import os
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.core.database import get_db
from app.core.dependencies import (
    AuthenticatedUser,
    get_current_user,
    get_user_workspace_role,
    resolve_workspace_project_id,
)
from app.core.storage_security import resolve_safe_storage_path
from app.models.creative import BrandDNAVersion, SceneDocument, SceneRevision, WorkflowRun
from app.models.editing import Export
from app.models.projects import Project
from app.schemas.common import APIResponse
from engines.campaign.workflow_engine import WORKFLOW_DAG_STEPS, execute_production_workflow
from engines.reflow.reflow_solver import compute_scene_hash

router = APIRouter()


class WorkflowExecuteRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    brand_version_id: Optional[str] = None
    campaign_name: str = Field(..., min_length=2, max_length=255)
    offer: str = Field(..., min_length=2, max_length=400)
    objective: str = Field(default="Drive qualified product signups", min_length=2, max_length=400)
    audience: str = Field(default="Creative teams", min_length=1, max_length=120)
    cta: str = Field(default="Explore Now", min_length=1, max_length=60)
    aspect_ratio: str = "1:1"
    template_id: str = "tpl_product_launch"
    generation_mode: str = "deterministic"
    skip_render: bool = False
    simulate_failure_step: Optional[str] = None


class WorkflowRetryRequest(BaseModel):
    from_step: Optional[str] = None
    clear_simulated_failure: bool = True


def _serialize_workflow(row: WorkflowRun) -> Dict[str, Any]:
    return {
        "id": row.id,
        "workspace_id": row.workspace_id,
        "project_id": row.project_id,
        "brand_version_id": row.brand_version_id,
        "campaign_name": row.campaign_name,
        "status": row.status,
        "brief": json.loads(row.brief_json or "{}"),
        "steps": json.loads(row.steps_json or "[]"),
        "output_scene_id": row.output_scene_id,
        "quality_score": row.quality_score,
        "zip_export_id": row.zip_export_id,
        "download_url": f"/api/v1/scenes/exports/{row.zip_export_id}/download" if row.zip_export_id else None,
        "cancel_requested": row.cancel_requested,
        "created_at": row.created_at,
        "updated_at": row.updated_at,
    }


@router.get("/dag-definition", response_model=APIResponse[List[Dict[str, Any]]], summary="Inspect Production DAG Blueprint")
async def get_dag_definition(user: AuthenticatedUser = Depends(get_current_user)):
    _ = user
    return APIResponse(data=WORKFLOW_DAG_STEPS)


@router.get("/recipes", response_model=APIResponse[List[Dict[str, Any]]], summary="List Reusable Workflow Recipes")
async def list_workflow_recipes():
    return APIResponse(
        data=[
            {
                "recipe_id": "recipe_aether_launch",
                "name": "Aether Product Launch DAG",
                "description": "Brief inputs -> BrandDNA -> Copy -> Scene -> QualityGate -> ZIP Export.",
                "campaign_name": "Aether Robotics Launch",
                "offer": "Autonomous cobots with sub-millimeter precision.",
                "aspect_ratio": "1:1",
            },
            {
                "recipe_id": "recipe_social_reflow",
                "name": "Multi-Format Social Reflow DAG",
                "description": "Portrait 9:16 Reels/Story pipeline with safe-zone and contrast validation.",
                "campaign_name": "Social Vertical Drop",
                "offer": "Consistent 9:16 brand storytelling without crop drift.",
                "aspect_ratio": "9:16",
            },
            {
                "recipe_id": "recipe_editorial_pack",
                "name": "Brand-Governed Editorial Pack DAG",
                "description": "16:9 presentation & monograph cover pipeline with strict QualityGate.",
                "campaign_name": "Nordkapp Editorial Monograph",
                "offer": "Reference studio systems engineered for clarity.",
                "aspect_ratio": "16:9",
            },
        ]
    )


class DagEdgeInput(BaseModel):
    source: str
    target: str
    sourcePort: Optional[str] = "out"
    targetPort: Optional[str] = "in"


class DagNodeInput(BaseModel):
    id: str
    type: str
    label: Optional[str] = None
    config: Optional[Dict[str, Any]] = None


class DagValidateRequest(BaseModel):
    nodes: List[DagNodeInput]
    edges: List[DagEdgeInput]


_ALLOWED_PORT_TRANSITIONS: Dict[str, List[str]] = {
    "inputs": ["brand", "copy", "scene"],
    "brand": ["copy", "scene", "quality"],
    "copy": ["scene", "quality"],
    "scene": ["transform", "quality", "export"],
    "transform": ["quality", "export"],
    "quality": ["approval", "export"],
    "approval": ["export"],
    "export": [],
}


@router.post("/validate-dag", response_model=APIResponse[Dict[str, Any]], summary="Validate Custom Visual Workflow DAG (Types & Cycles)")
async def validate_custom_dag(req: DagValidateRequest):
    node_map = {n.id: n for n in req.nodes}
    errors: List[str] = []
    indegree: Dict[str, int] = {n.id: 0 for n in req.nodes}
    adj: Dict[str, List[str]] = {n.id: [] for n in req.nodes}

    for n in req.nodes:
        if n.type not in _ALLOWED_PORT_TRANSITIONS:
            errors.append(f"Unsupported node type '{n.type}' on node '{n.id}'.")

    for e in req.edges:
        if e.source not in node_map or e.target not in node_map:
            errors.append(f"Edge references unknown node: {e.source} -> {e.target}")
            continue
        if e.source == e.target:
            errors.append(f"Self-loop cycle rejected on node '{e.source}'.")
            continue
        src_type = node_map[e.source].type
        tgt_type = node_map[e.target].type
        allowed = _ALLOWED_PORT_TRANSITIONS.get(src_type, [])
        if tgt_type not in allowed:
            errors.append(f"Invalid port connection: '{src_type}' ({e.source}) cannot connect to '{tgt_type}' ({e.target}).")
        adj[e.source].append(e.target)
        indegree[e.target] += 1

    queue = [nid for nid, deg in indegree.items() if deg == 0]
    order: List[str] = []
    while queue:
        cur = queue.pop(0)
        order.append(cur)
        for nxt in adj[cur]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)

    if len(order) != len(req.nodes):
        cyclic = [nid for nid, deg in indegree.items() if deg > 0]
        errors.append(f"Cycle detected in workflow DAG involving nodes: {', '.join(cyclic)}.")

    return APIResponse(
        data={
            "valid": len(errors) == 0,
            "errors": errors,
            "topological_order": order if len(order) == len(req.nodes) else [],
            "node_count": len(req.nodes),
            "edge_count": len(req.edges),
        }
    )


@router.get("/", response_model=APIResponse[List[Dict[str, Any]]], summary="List Workspace Production Workflow Runs")
async def list_workflows(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    rows = (
        await db.execute(
            select(WorkflowRun).where(WorkflowRun.workspace_id == workspace_id).order_by(desc(WorkflowRun.created_at))
        )
    ).scalars().all()
    return APIResponse(data=[_serialize_workflow(r) for r in rows])


async def _persist_workflow_artifacts(
    wf_id: str,
    workspace_id: str,
    project_id: Optional[str],
    brand_version_id: Optional[str],
    campaign_name: str,
    user_id: str,
    res: Dict[str, Any],
    db: AsyncSession,
):
    scene_id: Optional[str] = None
    zip_export_id: Optional[str] = None
    q_score: Optional[int] = (res.get("quality_gate") or {}).get("score")

    scn = res.get("scene")
    if scn:
        scene_id = str(uuid.uuid4())
        scn["id"] = scene_id
        db.add(
            SceneDocument(
                id=scene_id,
                workspace_id=workspace_id,
                project_id=project_id,
                brand_version_id=brand_version_id,
                title=f"{campaign_name} (Workflow)",
                kind=scn.get("kind", "graphic"),
                current_version_no=1,
                scene_json=json.dumps(scn),
                quality_score=q_score,
                created_by_id=user_id,
            )
        )
        db.add(
            SceneRevision(
                id=str(uuid.uuid4()),
                scene_id=scene_id,
                workspace_id=workspace_id,
                version_no=1,
                scene_json=json.dumps(scn),
                content_hash=compute_scene_hash(scn),
                change_summary=f"Workflow run {wf_id[:8]} output",
                created_by_id=user_id,
            )
        )

    zip_art = (res.get("artifacts") or {}).get("zip")
    if zip_art and os.path.isfile(zip_art["file_path"]):
        zip_export_id = str(uuid.uuid4())
        db.add(
            Export(
                id=zip_export_id,
                workspace_id=workspace_id,
                project_id=project_id,
                file_name=os.path.basename(zip_art["file_path"]),
                file_path=zip_art["file_path"].replace("\\", "/"),
                file_size_bytes=zip_art["file_size_bytes"],
                target_platform="workflow_package",
                download_url=f"/api/v1/scenes/exports/{zip_export_id}/download",
            )
        )
    await db.flush()
    return scene_id, zip_export_id, q_score


@router.post("/execute", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Execute End-to-End Production DAG")
async def execute_workflow(
    req: WorkflowExecuteRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot execute workflows.")

    resolved_project_id = await resolve_workspace_project_id(req.workspace_id, req.project_id, user.user_id, db)

    brand_dna = None
    if req.brand_version_id:
        bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == req.brand_version_id))).scalar_one_or_none()
        if not bv or bv.workspace_id != req.workspace_id:
            raise HTTPException(status_code=404, detail="Referenced BrandDNA version not found in workspace.")
        brand_dna = json.loads(bv.dna_json)

    wf_id = str(uuid.uuid4())
    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(req.workspace_id, "workflows", wf_id))
    brief = req.model_dump()
    res = await execute_production_workflow(brief=brief, output_dir=out_dir, brand_dna_input=brand_dna)

    scene_id, zip_export_id, q_score = await _persist_workflow_artifacts(
        wf_id, req.workspace_id, resolved_project_id, req.brand_version_id, req.campaign_name, user.user_id, res, db
    )
    row = WorkflowRun(
        id=wf_id,
        workspace_id=req.workspace_id,
        project_id=resolved_project_id,
        brand_version_id=req.brand_version_id,
        campaign_name=req.campaign_name,
        status=res["status"],
        brief_json=json.dumps(brief),
        steps_json=json.dumps(res["steps"]),
        output_scene_id=scene_id,
        quality_score=q_score,
        zip_export_id=zip_export_id,
        created_by_id=user.user_id,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return APIResponse(data=_serialize_workflow(row), message=f"Workflow run finished with status '{row.status}'.")


@router.post("/{workflow_id}/retry", response_model=APIResponse[Dict[str, Any]], summary="Retry Failed Workflow From Failed Step")
async def retry_workflow(
    workflow_id: str,
    req: WorkflowRetryRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    row = (await db.execute(select(WorkflowRun).where(WorkflowRun.id == workflow_id))).scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Workflow run not found.")
    role = await get_user_workspace_role(row.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    brief = json.loads(row.brief_json or "{}")
    if req.clear_simulated_failure:
        brief["simulate_failure_step"] = None
    existing_steps = json.loads(row.steps_json or "[]")
    target_step = req.from_step or next((s["step_key"] for s in existing_steps if s.get("status") == "failed"), "brief_validation")

    brand_dna = None
    if row.brand_version_id:
        bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == row.brand_version_id))).scalar_one_or_none()
        if bv:
            brand_dna = json.loads(bv.dna_json)

    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(row.workspace_id, "workflows", row.id))
    res = await execute_production_workflow(
        brief=brief,
        output_dir=out_dir,
        brand_dna_input=brand_dna,
        existing_steps=existing_steps,
        resume_from_step=target_step,
    )
    scene_id, zip_export_id, q_score = await _persist_workflow_artifacts(
        row.id, row.workspace_id, row.project_id, row.brand_version_id, row.campaign_name, user.user_id, res, db
    )
    row.status = res["status"]
    row.brief_json = json.dumps(brief)
    row.steps_json = json.dumps(res["steps"])
    row.output_scene_id = scene_id or row.output_scene_id
    row.quality_score = q_score if q_score is not None else row.quality_score
    row.zip_export_id = zip_export_id or row.zip_export_id
    await db.commit()
    await db.refresh(row)
    return APIResponse(data=_serialize_workflow(row), message=f"Retried workflow cleanly; status={row.status}.")


@router.post("/{workflow_id}/cancel", response_model=APIResponse[Dict[str, Any]], summary="Cancel Production Workflow")
async def cancel_workflow(
    workflow_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    row = (await db.execute(select(WorkflowRun).where(WorkflowRun.id == workflow_id))).scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Workflow run not found.")
    role = await get_user_workspace_role(row.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    row.cancel_requested = True
    if row.status in ("pending", "running", "failed"):
        row.status = "cancelled"
        steps = json.loads(row.steps_json or "[]")
        for st in steps:
            if st.get("status") in ("pending", "running"):
                st["status"] = "cancelled"
        row.steps_json = json.dumps(steps)
    await db.commit()
    await db.refresh(row)
    return APIResponse(data=_serialize_workflow(row), message="Workflow cancellation recorded.")
