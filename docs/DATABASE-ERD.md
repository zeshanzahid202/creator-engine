# UniEraX Creator Engine — Entity Relationship Diagram (ERD)
**Phase 02 Database Architecture**

This diagram depicts the 26 production tables across all 5 functional domains, illustrating primary keys, foreign key constraints, and 1:N / N:M relationships.

```mermaid
erDiagram
    %% ========================================================
    %% 1. IDENTITY & WORKSPACE DOMAIN
    %% ========================================================
    PROFILES ||--o{ WORKSPACES : "owns"
    PROFILES ||--o{ WORKSPACE_MEMBERS : "participates_in"
    PROFILES ||--o{ USER_PREFERENCES : "has"
    PROFILES ||--o{ AUDIT_LOGS : "triggers"
    PROFILES ||--o{ NOTIFICATIONS : "receives"

    WORKSPACES ||--o{ WORKSPACE_MEMBERS : "contains"
    WORKSPACES ||--o{ WORKSPACE_INVITATIONS : "issues"
    WORKSPACES ||--o{ PROJECTS : "owns"
    WORKSPACES ||--o{ MEDIA_ASSETS : "stores"
    WORKSPACES ||--o{ MEDIA_FOLDERS : "organizes"
    WORKSPACES ||--o{ PROCESSING_JOBS : "executes"
    WORKSPACES ||--o{ BRAND_KITS : "defines"
    WORKSPACES ||--o{ USAGE_EVENTS : "incurs"

    %% ========================================================
    %% 2. PROJECT & MEDIA DOMAIN
    %% ========================================================
    PROJECTS ||--o{ PROJECT_SETTINGS : "configures"
    PROJECTS ||--o{ MEDIA_ASSETS : "contains"
    PROJECTS ||--o{ PROCESSING_JOBS : "spawns"
    PROJECTS ||--o{ TRANSCRIPTS : "transcribed_into"
    PROJECTS ||--o{ DETECTED_SCENES : "segmented_into"
    PROJECTS ||--o{ CLIP_CANDIDATES : "evaluates"
    PROJECTS ||--o{ CLIPS : "generates"
    PROJECTS ||--o{ TIMELINES : "edits"

    MEDIA_FOLDERS ||--o{ MEDIA_ASSETS : "categorizes"

    %% ========================================================
    %% 3. AI PROCESSING DOMAIN
    %% ========================================================
    PROCESSING_JOBS ||--o{ JOB_ATTEMPTS : "retries"
    TRANSCRIPTS ||--o{ TRANSCRIPT_SEGMENTS : "chunked_into"

    %% ========================================================
    %% 4. EDITING & RENDERING DOMAIN
    %% ========================================================
    TIMELINES ||--o{ TIMELINE_REVISIONS : "versions"
    TIMELINES ||--o{ CAPTION_TRACKS : "displays"
    TIMELINES ||--o{ RENDER_JOBS : "renders_via"
    CAPTION_TRACKS ||--o{ CAPTION_SEGMENTS : "contains"
    RENDER_JOBS ||--o{ EXPORTS : "produces"

    %% ========================================================
    %% TABLE ATTRIBUTE DEFINITIONS
    %% ========================================================
    PROFILES {
        uuid id PK
        string email UK
        string full_name
        string creator_type
        boolean onboarding_completed
        timestamptz created_at
    }

    WORKSPACES {
        uuid id PK
        string name
        string slug UK
        uuid owner_id FK
        string plan_tier
        boolean is_personal
        timestamptz created_at
    }

    WORKSPACE_MEMBERS {
        uuid id PK
        uuid workspace_id FK
        uuid user_id FK
        string role
        timestamptz joined_at
    }

    PROJECTS {
        uuid id PK
        uuid workspace_id FK
        uuid created_by FK
        string title
        string status
        jsonb settings
        timestamptz created_at
    }

    MEDIA_ASSETS {
        uuid id PK
        uuid workspace_id FK
        string file_name
        string file_path
        bigint file_size_bytes
        boolean rights_confirmed
        timestamptz created_at
    }

    PROCESSING_JOBS {
        uuid id PK
        uuid workspace_id FK
        uuid project_id FK
        string job_type
        string status
        integer progress_percent
        jsonb payload
        jsonb result
    }

    TRANSCRIPTS {
        uuid id PK
        uuid project_id FK
        uuid media_asset_id FK
        string language
        text full_text
    }

    TRANSCRIPT_SEGMENTS {
        uuid id PK
        uuid transcript_id FK
        numeric start_time
        numeric end_time
        text text
        numeric confidence
    }

    CLIP_CANDIDATES {
        uuid id PK
        uuid project_id FK
        numeric start_time
        numeric end_time
        numeric virality_score
        text hook_summary
    }

    CLIPS {
        uuid id PK
        uuid project_id FK
        string title
        numeric start_time
        numeric end_time
        string status
    }

    TIMELINES {
        uuid id PK
        uuid project_id FK
        jsonb tracks_data
        numeric duration_seconds
    }

    CAPTION_TRACKS {
        uuid id PK
        uuid timeline_id FK
        string style_preset
        jsonb typography
    }

    EXPORTS {
        uuid id PK
        uuid workspace_id FK
        uuid project_id FK
        string file_path
        string export_format
        string target_platform
    }

    USAGE_EVENTS {
        uuid id PK
        uuid workspace_id FK
        string event_type
        numeric quantity
        string unit
        timestamptz timestamp
    }
```
