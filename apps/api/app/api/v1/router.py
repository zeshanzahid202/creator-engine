from fastapi import APIRouter
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.workspaces import router as workspaces_router
from app.api.v1.endpoints.projects import router as projects_router
from app.api.v1.endpoints.media_and_jobs import (
    media_router,
    jobs_router,
    clips_router,
    exports_router,
    usage_router,
    notifications_router
)
from app.api.v1.endpoints.clipping import router as clipping_router
from app.api.v1.endpoints.brands import router as brands_router
from app.api.v1.endpoints.scenes import router as scenes_router
from app.api.v1.endpoints.writing import router as writing_router
from app.api.v1.endpoints.campaigns import router as campaigns_router
from app.api.v1.endpoints.audio import router as audio_router
from app.api.v1.endpoints.reviews import router as reviews_router
from app.api.v1.endpoints.workflows import router as workflows_router
from app.api.v1.endpoints.batch import router as batch_router
from app.api.v1.endpoints.images import router as images_router
from app.api.v1.endpoints.video_gen import router as video_gen_router
from app.api.v1.endpoints.publishing import router as publishing_router
from app.api.v1.endpoints.stock import router as stock_router
from app.api.v1.endpoints.elements import router as elements_router
from app.api.v1.endpoints.library import router as library_router
from app.api.v1.endpoints.providers import providers_router, external_assets_router
from app.api.v1.endpoints.fonts import router as fonts_router
from app.api.v1.endpoints.genome import router as intelligence_router
from app.api.v1.endpoints.developer import router as developer_router

api_router = APIRouter()

api_router.include_router(health_router, tags=["Health & Diagnostics"])
api_router.include_router(auth_router, prefix="/auth", tags=["Authentication & Onboarding"])
api_router.include_router(workspaces_router, prefix="/workspaces", tags=["Workspaces & RBAC"])
api_router.include_router(projects_router, prefix="/projects", tags=["Project Management"])
api_router.include_router(media_router, prefix="/media", tags=["Media Library"])
api_router.include_router(jobs_router, prefix="/jobs", tags=["Background AI Processing"])
api_router.include_router(clips_router, prefix="/clips", tags=["Clip Candidates & Highlights"])
api_router.include_router(clipping_router, tags=["AI Clipping & Highlight Intelligence"])
api_router.include_router(exports_router, prefix="/exports", tags=["Export & Render"])
api_router.include_router(usage_router, prefix="/usage", tags=["Usage Metering"])
api_router.include_router(notifications_router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(brands_router, prefix="/brands", tags=["Brand DNA Governance"])
api_router.include_router(scenes_router, prefix="/scenes", tags=["SceneGraph Studio & Rendering"])
api_router.include_router(writing_router, prefix="/writing", tags=["Writing Studio & AI Providers"])
api_router.include_router(campaigns_router, prefix="/campaigns", tags=["Campaign Factory & Batch Export"])
api_router.include_router(workflows_router, prefix="/workflows", tags=["Creative Production Workflow DAG"])
api_router.include_router(batch_router, prefix="/batch", tags=["Batch Creative Automation"])
api_router.include_router(audio_router, prefix="/audio", tags=["Audio Studio & WAV Processing"])
api_router.include_router(reviews_router, prefix="/reviews", tags=["Review & Approvals"])
api_router.include_router(images_router, prefix="/images", tags=["Image Studio & Processing"])
api_router.include_router(video_gen_router, prefix="/video-gen", tags=["AI Video Generation Infrastructure"])
api_router.include_router(publishing_router, prefix="/publishing", tags=["Social Publishing & Calendar"])
api_router.include_router(stock_router, prefix="/stock", tags=["Clean-Room Stock Media Library"])
api_router.include_router(elements_router, prefix="/elements", tags=["Creative Elements Library"])
api_router.include_router(library_router, prefix="/library", tags=["Asset Management & License Manifest"])
api_router.include_router(providers_router, prefix="/providers", tags=["Provider Registry & Live Discovery"])
api_router.include_router(external_assets_router, prefix="/assets/external", tags=["External Licensed Asset Discovery"])
api_router.include_router(fonts_router, prefix="/fonts", tags=["Curated Offline Google Fonts Library"])
api_router.include_router(intelligence_router, prefix="/intelligence", tags=["Creative Genome & Cross-Studio Intelligence"])
api_router.include_router(developer_router, prefix="/developer", tags=["Developer Platform, Webhooks & Extensions"])
