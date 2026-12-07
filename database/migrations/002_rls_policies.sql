-- ========================================================================
-- UniEraX Creator Engine — 002_rls_policies.sql
-- Supabase Row Level Security (RLS) & Multi-Tenant Isolation Policies
-- ========================================================================

-- Enable Row Level Security on all core tables
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspaces ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspace_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspace_invitations ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_preferences ENABLE ROW LEVEL SECURITY;
ALTER TABLE projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE project_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE media_folders ENABLE ROW LEVEL SECURITY;
ALTER TABLE media_assets ENABLE ROW LEVEL SECURITY;
ALTER TABLE processing_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE transcripts ENABLE ROW LEVEL SECURITY;
ALTER TABLE transcript_segments ENABLE ROW LEVEL SECURITY;
ALTER TABLE clips ENABLE ROW LEVEL SECURITY;
ALTER TABLE timelines ENABLE ROW LEVEL SECURITY;
ALTER TABLE caption_tracks ENABLE ROW LEVEL SECURITY;
ALTER TABLE render_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE exports ENABLE ROW LEVEL SECURITY;
ALTER TABLE brand_kits ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE usage_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

-- ------------------------------------------------------------------------
-- Helper Function: Check Workspace Membership
-- ------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION is_member_of_workspace(ws_id UUID)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM workspace_members
        WHERE workspace_id = ws_id
          AND user_id = auth.uid()
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ------------------------------------------------------------------------
-- Profiles Policies
-- ------------------------------------------------------------------------
CREATE POLICY "Users can view their own profile"
ON profiles FOR SELECT
USING (auth.uid() = id);

CREATE POLICY "Users can update their own profile"
ON profiles FOR UPDATE
USING (auth.uid() = id);

-- ------------------------------------------------------------------------
-- Workspaces Policies
-- ------------------------------------------------------------------------
CREATE POLICY "Members can view workspaces they belong to"
ON workspaces FOR SELECT
USING (is_member_of_workspace(id) OR owner_id = auth.uid());

CREATE POLICY "Authenticated users can create workspaces"
ON workspaces FOR INSERT
WITH CHECK (auth.uid() = owner_id);

CREATE POLICY "Owners and Admins can update workspace"
ON workspaces FOR UPDATE
USING (
    EXISTS (
        SELECT 1 FROM workspace_members
        WHERE workspace_id = workspaces.id
          AND user_id = auth.uid()
          AND role IN ('owner', 'admin')
    )
);

-- ------------------------------------------------------------------------
-- Workspace Members Policies
-- ------------------------------------------------------------------------
CREATE POLICY "Members can view workspace member roster"
ON workspace_members FOR SELECT
USING (is_member_of_workspace(workspace_id));

CREATE POLICY "Admins and Owners can manage workspace members"
ON workspace_members FOR ALL
USING (
    EXISTS (
        SELECT 1 FROM workspace_members m
        WHERE m.workspace_id = workspace_members.workspace_id
          AND m.user_id = auth.uid()
          AND m.role IN ('owner', 'admin')
    )
);

-- ------------------------------------------------------------------------
-- Projects Policies (Multi-Tenant Isolation)
-- ------------------------------------------------------------------------
CREATE POLICY "Members can view projects in their workspace"
ON projects FOR SELECT
USING (is_member_of_workspace(workspace_id));

CREATE POLICY "Editors and above can create projects"
ON projects FOR INSERT
WITH CHECK (
    EXISTS (
        SELECT 1 FROM workspace_members
        WHERE workspace_id = projects.workspace_id
          AND user_id = auth.uid()
          AND role IN ('owner', 'admin', 'editor')
    )
);

CREATE POLICY "Editors and above can update projects"
ON projects FOR UPDATE
USING (
    EXISTS (
        SELECT 1 FROM workspace_members
        WHERE workspace_id = projects.workspace_id
          AND user_id = auth.uid()
          AND role IN ('owner', 'admin', 'editor')
    )
);

CREATE POLICY "Admins and Owners can delete projects"
ON projects FOR DELETE
USING (
    EXISTS (
        SELECT 1 FROM workspace_members
        WHERE workspace_id = projects.workspace_id
          AND user_id = auth.uid()
          AND role IN ('owner', 'admin')
    )
);

-- ------------------------------------------------------------------------
-- Media Assets Policies
-- ------------------------------------------------------------------------
CREATE POLICY "Members can view media assets in their workspace"
ON media_assets FOR SELECT
USING (is_member_of_workspace(workspace_id));

CREATE POLICY "Editors can insert media assets in their workspace"
ON media_assets FOR INSERT
WITH CHECK (is_member_of_workspace(workspace_id));

-- ------------------------------------------------------------------------
-- Processing Jobs Policies
-- ------------------------------------------------------------------------
CREATE POLICY "Members can view jobs in their workspace"
ON processing_jobs FOR SELECT
USING (is_member_of_workspace(workspace_id));

-- ------------------------------------------------------------------------
-- Clips Policies
-- ------------------------------------------------------------------------
CREATE POLICY "Members can view clips in their workspace"
ON clips FOR SELECT
USING (is_member_of_workspace(workspace_id));

-- ------------------------------------------------------------------------
-- Notifications Policies
-- ------------------------------------------------------------------------
CREATE POLICY "Users can view and update their own notifications"
ON notifications FOR ALL
USING (auth.uid() = user_id);
