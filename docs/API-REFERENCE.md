# UniEraX Creator Engine — REST API Reference
**Version 1.0 (v1) • Phase 02 Production Specification**

## 1. Global API Conventions

### Base URL & Versioning
- **Local Development:** `http://localhost:8000/api/v1`
- **Network Interface:** `http://0.0.0.0:8000/api/v1`

### Authentication Header
All protected endpoints require a Bearer token issued during `/auth/login` or `/auth/register`:
```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Standard Response Envelope
Successful responses return HTTP `200` (or `201 Created` / `204 No Content`):
```json
{
  "data": { ... },
  "error": null,
  "meta": {
    "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "timestamp": "2026-11-21T02:30:00Z"
  }
}
```

### Standard Error Envelope
Failed responses return an appropriate HTTP status code (`400`, `401`, `403`, `404`, `422`, `500`) with structured error details:
```json
{
  "error": {
    "code": "PERMISSION_DENIED",
    "message": "User does not have editor permission in workspace",
    "details": null
  },
  "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

---

## 2. Health & Hardware Diagnostics

### `GET /health`
Returns system operational status, storage capacity, and local AI model engine states.
- **Auth Required:** No
- **Response `200 OK`:**
```json
{
  "status": "healthy",
  "service": "UniEraX Creator Engine API",
  "version": "1.0.0",
  "environment": "development",
  "database": {
    "status": "connected",
    "engine": "PostgreSQL (Supabase) / SQLite (Local Verified)"
  },
  "storage": {
    "total_gb": 476.22,
    "free_gb": 40.12,
    "used_gb": 436.10
  },
  "engines": {
    "whisper_pipeline": "Faster-Whisper (INT8 CPU)",
    "vision_tracking": "MediaPipe (CPU Face/Mesh)",
    "scene_detection": "PySceneDetect (ContentAware)",
    "ollama_bridge": "localhost:11434 (Optional)"
  }
}
```

### `GET /ready`
Readiness probe for process orchestrators and Docker Swarm/Kubernetes.
- **Auth Required:** No
- **Response `200 OK`:**
```json
{
  "ready": true,
  "timestamp": "2026-11-21T02:30:00.000000Z"
}
```

---

## 3. Authentication & Onboarding Endpoints

### `POST /auth/register`
Creates a new creator account and automatically provisions their default personal workspace.
- **Body:**
```json
{
  "email": "creator@unierax.com",
  "password": "StrongPassword123!",
  "full_name": "Alex Creator"
}
```
- **Response `201 Created`:**
```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer",
  "expires_in": 604800,
  "user": {
    "id": "e2a3b4c5-6789-4abc-def0-123456789abc",
    "email": "creator@unierax.com",
    "role": "authenticated"
  },
  "profile": {
    "id": "e2a3b4c5-6789-4abc-def0-123456789abc",
    "full_name": "Alex Creator",
    "creator_type": "content_creator",
    "onboarding_completed": false
  }
}
```

### `POST /auth/login`
Authenticates with credentials and returns a signed JWT.
- **Body:**
```json
{
  "email": "creator@unierax.com",
  "password": "StrongPassword123!"
}
```

### `GET /auth/me`
Retrieves authenticated user details, linked workspaces, and profile.
- **Auth Required:** Yes
- **Response `200 OK`:**
```json
{
  "user": {
    "id": "e2a3b4c5-6789-4abc-def0-123456789abc",
    "email": "creator@unierax.com"
  },
  "profile": {
    "full_name": "Alex Creator",
    "creator_type": "youtuber",
    "onboarding_completed": true
  },
  "workspaces": [
    {
      "id": "1d5158f6-ebe5-4fa3-9466-2908c1c61073",
      "name": "Alex Creator Studio",
      "role": "owner"
    }
  ]
}
```

### `POST /auth/onboarding`
Saves the multi-step onboarding choices (creator type, distribution platforms, rights affirmation).
- **Auth Required:** Yes
- **Body:**
```json
{
  "creator_type": "youtuber",
  "target_platforms": ["youtube_shorts", "tiktok", "instagram_reels"],
  "rights_affirmed": true,
  "disclosure_affirmed": true
}
```

---

## 4. Workspace Management & RBAC

### `GET /workspaces/`
Lists all workspaces the authenticated user belongs to.
- **Response `200 OK`:**
```json
{
  "items": [
    {
      "id": "1d5158f6-ebe5-4fa3-9466-2908c1c61073",
      "name": "Apex Media Agency",
      "slug": "apex-media-agency",
      "plan_tier": "agency_pro",
      "role": "owner"
    }
  ],
  "total": 1
}
```

### `POST /workspaces/`
Creates a new segregated workspace container.
- **Body:**
```json
{
  "name": "Viral Shorts Studio",
  "slug": "viral-shorts-studio"
}
```

### `GET /workspaces/{id}/members`
Retrieves members and assigned roles within a workspace.
- **Permission Required:** Member (`viewer`, `editor`, `admin`, `owner`)

### `POST /workspaces/{id}/members`
Adds a team member to the workspace.
- **Permission Required:** `admin` or `owner`
- **Body:**
```json
{
  "user_id": "4b3c2d1e-0f9a-8b7c-6d5e-4f3a2b1c0d9e",
  "role": "editor"
}
```

---

## 5. Projects API

### `GET /projects/?workspace_id={id}`
Lists projects belonging to the specified workspace with optional search, status filtering, and pagination.
- **Query Parameters:**
  - `workspace_id` *(required)*: UUID
  - `status` *(optional)*: `draft`, `transcribing`, `clipping`, `ready_for_review`, `completed`
  - `search` *(optional)*: String search query
  - `page` *(default: 1)*: Page number
  - `limit` *(default: 20)*: Page size

### `POST /projects/`
Creates a new project in the workspace.
- **Permission Required:** `editor`, `admin`, `owner`
- **Body:**
```json
{
  "workspace_id": "1d5158f6-ebe5-4fa3-9466-2908c1c61073",
  "title": "Alex Hormozi Podcast Episode #42",
  "description": "High-retention shorts pipeline",
  "status": "draft",
  "settings": {
    "target_aspect_ratio": "9:16",
    "caption_preset": "hormozi_bold"
  }
}
```

### `GET /projects/{id}`
Retrieves full project metadata and settings.

### `PATCH /projects/{id}`
Updates project title, description, status, or settings.

### `DELETE /projects/{id}`
Deletes project and cascades deletions across associated timelines and clips.
- **Permission Required:** `admin` or `owner`

---

## 6. Media Library & AI Background Jobs

### `POST /media/`
Registers an ingested media file into the database.
- **Validation Rule:** `rights_confirmed` must be explicitly `true`.
- **Body:**
```json
{
  "workspace_id": "1d5158f6-ebe5-4fa3-9466-2908c1c61073",
  "project_id": "3a7b8c9d-0e1f-2a3b-4c5d-6e7f8a9b0c1d",
  "file_name": "podcast_master_episode_42.mp4",
  "file_path": "storage/uploads/podcast_master_episode_42.mp4",
  "file_size_bytes": 48392104,
  "mime_type": "video/mp4",
  "rights_confirmed": true
}
```

### `POST /jobs/`
Queues a background compute task for local worker execution.
- **Body:**
```json
{
  "workspace_id": "1d5158f6-ebe5-4fa3-9466-2908c1c61073",
  "project_id": "3a7b8c9d-0e1f-2a3b-4c5d-6e7f8a9b0c1d",
  "job_type": "transcription",
  "priority": 10,
  "payload": {
    "engine": "faster-whisper",
    "model_size": "tiny.en",
    "compute_type": "int8"
  }
}
```

### `GET /usage/summary?workspace_id={id}`
Aggregates live storage consumption, audio transcription minutes, and clipping runs.
