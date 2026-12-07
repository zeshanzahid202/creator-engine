from fastapi import APIRouter
from api.v1.endpoints import health, clipping, projects

api_router = APIRouter()
api_router.include_router(health.router, tags=["System & Health"])
api_router.include_router(clipping.router, prefix="/clipping", tags=["AI Clipping"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
