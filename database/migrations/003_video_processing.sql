-- ========================================================================
-- UniEraX Creator Engine — 003_video_processing.sql
-- Video Processing & Engine Integration Schema Migration
-- ========================================================================

-- Extend media_assets with processing paths and metrics
ALTER TABLE media_assets 
    ADD COLUMN IF NOT EXISTS fps FLOAT,
    ADD COLUMN IF NOT EXISTS aspect_ratio VARCHAR(16),
    ADD COLUMN IF NOT EXISTS thumbnail_path VARCHAR(1024),
    ADD COLUMN IF NOT EXISTS proxy_path VARCHAR(1024),
    ADD COLUMN IF NOT EXISTS status VARCHAR(32) NOT NULL DEFAULT 'ready';

-- Extend processing_jobs with payload and media asset link
ALTER TABLE processing_jobs
    ALTER COLUMN project_id DROP NOT NULL,
    ADD COLUMN IF NOT EXISTS media_asset_id UUID REFERENCES media_assets(id) ON DELETE CASCADE,
    ADD COLUMN IF NOT EXISTS payload_json TEXT DEFAULT '{}',
    ADD COLUMN IF NOT EXISTS result_json TEXT DEFAULT '{}';

CREATE INDEX IF NOT EXISTS idx_media_status ON media_assets(workspace_id, status);
CREATE INDEX IF NOT EXISTS idx_jobs_media ON processing_jobs(media_asset_id);
