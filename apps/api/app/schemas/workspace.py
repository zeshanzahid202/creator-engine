from typing import Optional, List, Literal
from datetime import datetime
from pydantic import BaseModel, Field

class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    plan_tier: Optional[str] = "free"

class WorkspaceUpdate(BaseModel):
    name: Optional[str] = None
    logo_url: Optional[str] = None

class WorkspaceResponse(BaseModel):
    id: str
    name: str
    slug: str
    owner_id: str
    plan_tier: str
    logo_url: Optional[str]
    is_personal: bool
    created_at: datetime
    role: Optional[str] = None # Injected for current user

class MemberAddRequest(BaseModel):
    email: str
    role: Literal["admin", "editor", "reviewer", "viewer"] = Field(
        default="editor",
        description="admin, editor, reviewer, viewer",
    )

class MemberResponse(BaseModel):
    id: str
    workspace_id: str
    user_id: str
    email: str
    full_name: Optional[str]
    role: str
    created_at: datetime
