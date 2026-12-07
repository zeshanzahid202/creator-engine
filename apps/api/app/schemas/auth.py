from typing import Optional, List
from pydantic import BaseModel, Field

class RegisterRequest(BaseModel):
    email: str = Field(..., description="User email address")
    password: str = Field(min_length=10, max_length=256)
    full_name: Optional[str] = None
    creator_type: Optional[str] = "YouTuber"

class LoginRequest(BaseModel):
    email: str = Field(..., description="User email address")
    password: str = Field(min_length=1, max_length=256)

class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600
    user_id: str
    email: str

class ProfileResponse(BaseModel):
    id: str
    email: str
    full_name: Optional[str]
    avatar_url: Optional[str]
    creator_type: Optional[str]
    onboarding_completed: bool

class OnboardingRequest(BaseModel):
    creator_type: str = Field(description="YouTuber, Streamer, Video editor, Freelancer, Marketing agency, Content creator")
    preferred_platforms: List[str] = Field(default_factory=list, description="TikTok, YouTube Shorts, Instagram Reels, LinkedIn")
    workspace_name: str = Field(min_length=2, max_length=64)
    preferred_theme: str = Field(default="dark", description="dark, light, system")

class UserPreferenceUpdate(BaseModel):
    theme: Optional[str] = "dark"
    preferred_platforms: Optional[List[str]] = None
    notification_settings: Optional[dict] = None
