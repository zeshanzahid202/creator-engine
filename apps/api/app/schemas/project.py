from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field

class ProjectCreate(BaseModel):
    workspace_id: str
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    project_type: str = Field(default="clipping", description="clipping, editor, captions, reframe, thumbnail")
    target_platform: Optional[str] = "tiktok"
    target_aspect_ratio: Optional[str] = "9:16"
    preferred_clip_length: Optional[str] = "30-60s"
    caption_style: Optional[str] = "viral_karaoke"

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    thumbnail_url: Optional[str] = None

class ProjectSettingResponse(BaseModel):
    target_aspect_ratio: str
    target_platform: str
    preferred_clip_length: str
    caption_style: str
    color_preset: str
    audio_normalized: bool
    ai_speaker_tracking: bool

class ProjectResponse(BaseModel):
    id: str
    workspace_id: str
    created_by_id: Optional[str]
    title: str
    description: Optional[str]
    project_type: str
    status: str
    thumbnail_url: Optional[str]
    duration_seconds: float
    clips_count: int
    created_at: datetime
    updated_at: datetime
    settings: Optional[ProjectSettingResponse] = None
