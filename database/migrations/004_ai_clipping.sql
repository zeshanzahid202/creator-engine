-- ============================================================================
-- UniEraX Creator Engine - Migration 004: AI Clipping & Highlight Intelligence
-- Supports Transcripts, Words, Scenes, Highlight Candidates, and Clip Previews
-- ============================================================================

-- 1. Transcripts enhancements
ALTER TABLE transcripts ADD COLUMN media_asset_id UUID REFERENCES media_assets(id) ON DELETE CASCADE;
ALTER TABLE transcripts ADD COLUMN workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE;
ALTER TABLE transcripts ADD COLUMN status VARCHAR(32) NOT NULL DEFAULT 'completed';
ALTER TABLE transcripts ADD COLUMN processing_time_seconds FLOAT DEFAULT 0.0;

-- 2. Transcript Segments enhancements
ALTER TABLE transcript_segments ADD COLUMN is_user_edited BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE transcript_segments ADD COLUMN speaker_label VARCHAR(64);

-- 3. Detected Scenes enhancements
ALTER TABLE detected_scenes ADD COLUMN media_asset_id UUID REFERENCES media_assets(id) ON DELETE CASCADE;

-- 4. Clip Candidates enhancements
ALTER TABLE clip_candidates ADD COLUMN media_asset_id UUID REFERENCES media_assets(id) ON DELETE CASCADE;
ALTER TABLE clip_candidates ADD COLUMN workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE;
ALTER TABLE clip_candidates ADD COLUMN title VARCHAR(255);
ALTER TABLE clip_candidates ADD COLUMN suggested_hashtags TEXT DEFAULT '[]';
ALTER TABLE clip_candidates ADD COLUMN status VARCHAR(32) NOT NULL DEFAULT 'pending_review';
ALTER TABLE clip_candidates ADD COLUMN preview_path VARCHAR(1024);
ALTER TABLE clip_candidates ADD COLUMN preview_job_id UUID REFERENCES processing_jobs(id) ON DELETE SET NULL;

-- 5. Indexes for fast lookups
CREATE INDEX IF NOT EXISTS idx_transcripts_media ON transcripts(media_asset_id);
CREATE INDEX IF NOT EXISTS idx_transcripts_ws ON transcripts(workspace_id);
CREATE INDEX IF NOT EXISTS idx_detected_scenes_media ON detected_scenes(media_asset_id);
CREATE INDEX IF NOT EXISTS idx_clip_candidates_media ON clip_candidates(media_asset_id);
CREATE INDEX IF NOT EXISTS idx_clip_candidates_ws ON clip_candidates(workspace_id);
CREATE INDEX IF NOT EXISTS idx_clip_candidates_status ON clip_candidates(status);
