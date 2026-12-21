# Creator Engine — Schema Registry & Data Lifecycle

**Database Engine:** SQLAlchemy (Async) + SQLite (local default) / PostgreSQL (production)  
**Migrations:** `database/alembic/versions/0001` through `0005` (no duplicate tables)

```mermaid
erDiagram
    WORKSPACES ||--o{ PROJECTS : contains
    WORKSPACES ||--o{ MEDIA_ASSETS : owns
    WORKSPACES ||--o{ PROCESSING_JOBS : scopes
    WORKSPACES ||--o{ EXPORTS : scopes
    PROJECTS ||--o{ MEDIA_ASSETS : organizes
    PROJECTS ||--o{ SCENE_DOCUMENTS : contains
    PROJECTS ||--o{ COPY_DOCUMENTS : contains
    PROJECTS ||--o{ PROCESSING_JOBS : tracks
    SCENE_DOCUMENTS ||--o{ SCENE_REVISIONS : versions
    PROCESSING_JOBS ||--o{ JOB_ATTEMPTS : audits
    MEDIA_ASSETS ||--o{ TRANSCRIPTS : transcribes
    WORKSPACES ||--o{ BRAND_DNA_VERSIONS : governs
    WORKSPACES ||--o{ CAMPAIGNS : orchestrates
    WORKSPACES ||--o{ WORKFLOW_DEFINITIONS : automates
    WORKSPACES ||--o{ REVIEW_REQUESTS : approves
```

## Canonical Table Ownership

| Domain | Tables | Primary Model File |
| :--- | :--- | :--- |
| Identity & RBAC | `users`, `workspaces`, `workspace_members` | `apps/api/app/models/identity.py` |
| Projects & Media | `projects`, `media_assets`, `timelines`, `caption_tracks` | `apps/api/app/models/projects.py` |
| Jobs & AI Clipping | `processing_jobs`, `job_attempts`, `transcripts`, `transcript_segments`, `clip_candidates`, `clips` | `apps/api/app/models/ai.py` |
| Exports & Renders | `render_jobs`, `exports` | `apps/api/app/models/editing.py` |
| Creative OS & Governance | `brand_dna_versions`, `scene_documents`, `scene_revisions`, `copy_documents`, `campaigns`, `campaign_deliverables`, `workflow_definitions`, `workflow_runs`, `review_requests` | `apps/api/app/models/creative.py` |
