from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

# Media Schemas
class MediaFolderCreate(BaseModel):
    workspace_id: str
    name: str
    parent_id: Optional[str] = None

class MediaFolderResponse(BaseModel):
    id: str
    workspace_id: str
    name: str
    parent_id: Optional[str]
    created_at: datetime

class MediaAssetCreate(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    folder_id: Optional[str] = None
    file_name: str
    file_path: str
    file_size_bytes: int
    mime_type: str = "video/mp4"
    duration_seconds: Optional[float] = 0.0
    width: Optional[int] = None
    height: Optional[int] = None
    codec: Optional[str] = None
    fps: Optional[float] = None
    aspect_ratio: Optional[str] = None
    rights_confirmed: bool = True

class MediaAssetResponse(BaseModel):
    id: str
    workspace_id: str
    project_id: Optional[str]
    folder_id: Optional[str]
    file_name: str
    file_path: str
    file_size_bytes: int
    mime_type: str
    duration_seconds: Optional[float]
    width: Optional[int]
    height: Optional[int]
    codec: Optional[str]
    fps: Optional[float] = None
    aspect_ratio: Optional[str] = None
    thumbnail_path: Optional[str] = None
    proxy_path: Optional[str] = None
    status: Optional[str] = "ready"
    stream_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    rights_confirmed: bool
    created_at: datetime

# Video Processing Operation Requests
class TrimRequest(BaseModel):
    start_seconds: float
    end_seconds: float
    accurate: bool = True

class ReframeRequest(BaseModel):
    target_aspect: str = "9:16" # 9:16, 16:9, 1:1, 4:5
    mode: str = "fit" # fit, crop

class ExportRequest(BaseModel):
    media_asset_id: str
    project_id: Optional[str] = None
    resolution: str = "1080p" # 720p, 1080p, 4k
    quality: str = "standard" # draft, standard, high
    target_platform: str = "tiktok"

class ExportResponse(BaseModel):
    id: str
    workspace_id: str
    project_id: Optional[str]
    file_name: str
    file_path: str
    file_size_bytes: int
    target_platform: str
    download_url: Optional[str]
    created_at: datetime

# Job Schemas
class JobCreate(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    media_asset_id: Optional[str] = None
    job_type: str
    payload: Optional[Dict[str, Any]] = None

class JobResponse(BaseModel):
    id: str
    workspace_id: str
    project_id: Optional[str]
    media_asset_id: Optional[str] = None
    job_type: str
    status: str
    progress_percentage: int
    current_stage: str
    attempt_count: int
    error_message: Optional[str]
    result: Optional[Dict[str, Any]] = None
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime

# Clip Schemas
class ClipResponse(BaseModel):
    id: str
    project_id: str
    workspace_id: str
    title: str
    description: Optional[str]
    start_time: float
    end_time: float
    duration_seconds: float
    aspect_ratio: str
    viral_score: int
    status: str
    preview_url: Optional[str]
    export_url: Optional[str]
    created_at: datetime

# Usage Schemas
class UsageSummaryResponse(BaseModel):
    workspace_id: str
    total_upload_duration_minutes: float
    total_transcription_minutes: float
    total_render_duration_minutes: float
    total_exports_count: int
    storage_consumed_mb: float

# Notification Schemas
class NotificationResponse(BaseModel):
    id: str
    user_id: str
    workspace_id: Optional[str]
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: datetime
