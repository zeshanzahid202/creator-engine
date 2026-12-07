# UniEraX Creator Engine — Database Schema Specification
**Phase 02 Architecture & Data Dictionary**

## 1. Overview & Architectural Principles

The UniEraX Creator Engine database is designed as a sovereign, multi-tenant relational persistence system. It supports high-throughput media asset indexing, multi-track timeline editing, asynchronous AI job orchestration, and strict organizational tenant segregation.

- **Primary Dialect:** PostgreSQL 15+ (Production / Supabase)
- **Local Embedded Dialect:** SQLite 3.38+ with `aiosqlite` & WAL Mode for offline-first zero-latency workflows
- **Identifier Strategy:** UUIDv4 identifiers across all domain tables (`gen_random_uuid()` / `uuid_generate_v4()`)
- **Temporal Strategy:** `TIMESTAMPTZ` (UTC ISO 8601) with automated `set_updated_at()` trigger execution
- **Multi-Tenancy Isolation:** Every resource references a tenant `workspace_id` with foreign key cascade deletion and Row Level Security (RLS) enforcement.

---

## 2. Entity Groups & Table Catalog (26 Tables)

### Group 1: Identity & Workspace Domain
1. `profiles`: Extended user identity linked to Supabase Auth (`auth.users.id`).
2. `workspaces`: Sovereign organizational containers isolating media, projects, and billing.
3. `workspace_members`: Junction table managing user memberships and RBAC roles within a workspace.
4. `workspace_invitations`: Pending workspace invitations with cryptographic tokens and expiration.
5. `user_preferences`: Creator-level preferences (theme, default aspect ratios, safe zones, notifications).

### Group 2: Project & Media Domain
6. `projects`: High-level creative container representing a video production campaign.
7. `project_settings`: Per-project configuration overrides (default export presets, caption styling).
8. `media_folders`: Hierarchical file organizational structure within a workspace.
9. `media_assets`: Master registry for ingested video, audio, image, and subtitle assets with copyright affirmation metadata.

### Group 3: AI Processing & Intelligence Domain
10. `processing_jobs`: Asynchronous compute tasks executed by local worker engines.
11. `job_attempts`: Execution telemetry, error stacks, duration, and hardware profiles for job retries.
12. `transcripts`: Full-length speech recognition output from Faster-Whisper.
13. `transcript_segments`: Word-level and sentence-level timestamped chunks with confidence scoring.
14. `detected_scenes`: Visual cuts and transition boundaries detected by PySceneDetect.
15. `clip_candidates`: AI-scored viral segments identified by speech saliency and visual motion.
16. `clips`: Approved short-form video assets created from candidate segments.

### Group 4: Timeline & Editing Domain
17. `timelines`: Non-destructive multi-track editor state for the Creator Canvas.
18. `timeline_revisions`: Immutable historical snapshots of timeline state for undo/redo and branching.
19. `caption_tracks`: Configurable caption layers associated with timelines.
20. `caption_segments`: Individual animated text cues with styling, positions, and kinetic animations.
21. `render_jobs`: Queued FFmpeg composition and export render tasks.
22. `exports`: Final rendered video deliverables ready for distribution.

### Group 5: Business Operations, Governance & Auditing
23. `usage_events`: High-resolution metering events for AI processing minutes and storage consumption.
24. `brand_kits`: Custom brand styles (fonts, color palettes, intro/outro bumpers, logos).
25. `notifications`: In-app system alerts, task completion signals, and team invitations.
26. `audit_logs`: Immutable compliance trail recording all administrative and data-mutation actions.

---

## 3. Detailed Data Dictionary

### 1. `profiles`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default: `gen_random_uuid()` | Corresponds to Auth User UUID |
| `email` | `VARCHAR(255)` | `NOT NULL`, `UNIQUE` | User's verified email address |
| `full_name` | `VARCHAR(255)` | `NULLABLE` | Display name of the creator |
| `avatar_url` | `VARCHAR(1024)` | `NULLABLE` | Profile picture URI |
| `creator_type` | `VARCHAR(64)` | Default: `'content_creator'` | Role (`youtuber`, `streamer`, `video_editor`, `freelancer`, `marketing_agency`, `content_creator`) |
| `onboarding_completed` | `BOOLEAN` | `NOT NULL`, Default: `FALSE` | Indicates completion of the 6-step onboarding wizard |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Profile creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Last mutation timestamp |

### 2. `workspaces`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default: `gen_random_uuid()` | Workspace UUID |
| `name` | `VARCHAR(255)` | `NOT NULL` | Human-readable studio name |
| `slug` | `VARCHAR(255)` | `NOT NULL`, `UNIQUE` | URL-safe slug |
| `owner_id` | `UUID` | `NOT NULL`, `REFERENCES profiles(id) ON DELETE CASCADE` | Creator owning the workspace |
| `plan_tier` | `VARCHAR(64)` | `NOT NULL`, Default: `'free'` | Plan type (`free`, `creator_pro`, `agency_pro`, `enterprise`) |
| `logo_url` | `VARCHAR(1024)` | `NULLABLE` | Brand logo URI |
| `is_personal` | `BOOLEAN` | `NOT NULL`, Default: `TRUE` | Whether this is the user's default personal space |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Last mutation timestamp |

### 3. `workspace_members`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default: `gen_random_uuid()` | Membership UUID |
| `workspace_id` | `UUID` | `NOT NULL`, `REFERENCES workspaces(id) ON DELETE CASCADE` | Parent workspace |
| `user_id` | `UUID` | `NOT NULL`, `REFERENCES profiles(id) ON DELETE CASCADE` | Associated user |
| `role` | `VARCHAR(32)` | `NOT NULL`, Default: `'editor'` | RBAC role: `owner`, `admin`, `editor`, `reviewer`, `viewer` |
| `joined_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Timestamp when user joined |
| *Constraint* | `UNIQUE(workspace_id, user_id)` | | Prevents duplicate memberships |

### 4. `projects`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default: `gen_random_uuid()` | Project UUID |
| `workspace_id` | `UUID` | `NOT NULL`, `REFERENCES workspaces(id) ON DELETE CASCADE` | Owning workspace |
| `created_by` | `UUID` | `NOT NULL`, `REFERENCES profiles(id) ON DELETE SET NULL` | Author user |
| `title` | `VARCHAR(255)` | `NOT NULL` | Project title |
| `description` | `TEXT` | `NULLABLE` | Extended project notes |
| `status` | `VARCHAR(64)` | `NOT NULL`, Default: `'draft'` | Status: `draft`, `transcribing`, `clipping`, `ready_for_review`, `reframing`, `completed`, `archived` |
| `settings` | `JSONB` | `NOT NULL`, Default: `'{}'` | Timeline presets, duration, clipping preferences |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Last mutation timestamp |

### 5. `media_assets`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default: `gen_random_uuid()` | Media asset UUID |
| `workspace_id` | `UUID` | `NOT NULL`, `REFERENCES workspaces(id) ON DELETE CASCADE` | Workspace isolation key |
| `folder_id` | `UUID` | `NULLABLE`, `REFERENCES media_folders(id) ON DELETE SET NULL` | Organizational directory |
| `uploaded_by` | `UUID` | `NOT NULL`, `REFERENCES profiles(id) ON DELETE SET NULL` | Uploader identity |
| `file_name` | `VARCHAR(255)` | `NOT NULL` | Original filename |
| `file_path` | `VARCHAR(1024)` | `NOT NULL` | Relative path inside `storage/uploads/` |
| `file_size_bytes` | `BIGINT` | `NOT NULL` | Exact byte count on disk |
| `mime_type` | `VARCHAR(128)` | `NOT NULL` | MIME type (e.g. `video/mp4`, `audio/wav`) |
| `duration_seconds` | `NUMERIC(10, 3)` | `NULLABLE` | Media playback length in seconds |
| `width` | `INTEGER` | `NULLABLE` | Video pixel width |
| `height` | `INTEGER` | `NULLABLE` | Video pixel height |
| `fps` | `NUMERIC(6, 2)` | `NULLABLE` | Frame rate |
| `rights_confirmed` | `BOOLEAN` | `NOT NULL`, Default: `FALSE` | Mandatory copyright ownership affirmation flag |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Ingestion timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Last mutation timestamp |

### 6. `processing_jobs`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default: `gen_random_uuid()` | Background Job UUID |
| `workspace_id` | `UUID` | `NOT NULL`, `REFERENCES workspaces(id) ON DELETE CASCADE` | Workspace key |
| `project_id` | `UUID` | `NULLABLE`, `REFERENCES projects(id) ON DELETE CASCADE` | Optional project association |
| `job_type` | `VARCHAR(64)` | `NOT NULL` | Type: `transcription`, `scene_detection`, `clipping`, `reframing`, `audio_enhancement`, `render` |
| `status` | `VARCHAR(32)` | `NOT NULL`, Default: `'queued'` | State: `queued`, `processing`, `completed`, `failed`, `cancelled` |
| `priority` | `INTEGER` | `NOT NULL`, Default: `10` | Worker queue priority (higher runs first) |
| `progress_percent` | `INTEGER` | `NOT NULL`, Default: `0` | Job execution progress (0-100) |
| `payload` | `JSONB` | `NOT NULL`, Default: `'{}'` | Input parameters for AI engine |
| `result` | `JSONB` | `NULLABLE` | Output parameters & generated entity links |
| `error_message` | `TEXT` | `NULLABLE` | Failure stack trace if job failed |
| `started_at` | `TIMESTAMPTZ` | `NULLABLE` | Worker pickup timestamp |
| `completed_at` | `TIMESTAMPTZ` | `NULLABLE` | Job completion timestamp |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default: `NOW()` | Queue registration timestamp |

---

## 4. Indexing Strategy & Performance Rules

1. **Foreign Key Indexes:**
   Every foreign key column (`workspace_id`, `project_id`, `user_id`, `owner_id`, `job_id`) is indexed with B-Tree indexes to ensure $O(\log n)$ lookup speed on nested joins.
2. **Compound Filter Indexes:**
   - `idx_projects_ws_status`: `(workspace_id, status)` optimizes dashboard project listings.
   - `idx_jobs_ws_status`: `(workspace_id, status)` optimizes worker polling and queue inspection.
   - `idx_usage_ws_time`: `(workspace_id, timestamp)` accelerates billing and quota aggregation queries.
3. **Unique Keys:**
   - `workspaces(slug)`: Guarantees URL-safe unique subpaths.
   - `workspace_members(workspace_id, user_id)`: Prevents duplicate membership records.
   - `profiles(email)`: Enforces unique user registrations.
