from fastapi import APIRouter
from typing import List, Dict, Any

router = APIRouter()

MOCK_PROJECTS = [
  {
    "id": "proj-1",
    "title": "Alex Hormozi Podcast Breakdown",
    "duration": "48:12",
    "status": "Ready",
    "clips_count": 8,
    "created_at": "2 hours ago",
    "thumbnail": "https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=600&auto=format&fit=crop&q=80"
  },
  {
    "id": "proj-2",
    "title": "SaaS Growth Secrets 2026",
    "duration": "18:40",
    "status": "Processing",
    "clips_count": 4,
    "created_at": "5 hours ago",
    "thumbnail": "https://images.unsplash.com/photo-1551836022-d5d88e9218df?w=600&auto=format&fit=crop&q=80"
  },
  {
    "id": "proj-3",
    "title": "AI Engineering Masterclass",
    "duration": "1:14:05",
    "status": "Ready",
    "clips_count": 14,
    "created_at": "Yesterday",
    "thumbnail": "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop&q=80"
  }
]

@router.get("/", summary="List all projects")
async def list_projects() -> List[Dict[str, Any]]:
    return MOCK_PROJECTS
