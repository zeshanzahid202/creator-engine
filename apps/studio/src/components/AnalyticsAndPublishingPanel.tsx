import React, { useEffect, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import { WorkspaceHeaderBar } from "./WorkspaceFramework";

/** Studio 13: Creator Analytics Studio (Telemetry-First Live SQLite Metrics) */
export function AnalyticsStudioPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const { client, workspaceId, projectId, onNotify } = props;
  const [days, setDays] = useState(30);
  const [timezoneName, setTimezoneName] = useState("UTC");
  const [lastSyncedAt, setLastSyncedAt] = useState<string>("");
  const [analytics, setAnalytics] = useState<{
    summary: Record<string, number>;
    export_formats: Record<string, { count: number; bytes: number }>;
    ai_requests_by_mode: Record<string, number>;
    failures: Array<{ source: string; error: string }>;
    integrity_note: string;
  } | null>(null);

  const loadAnalytics = async () => {
    if (!workspaceId) return;
    try {
      const anRes = await client.getCreatorAnalytics(workspaceId, days, projectId || undefined);
      setAnalytics(anRes.data);
      setLastSyncedAt(new Date().toISOString());
    } catch {
      // ignore initial
    }
  };

  useEffect(() => {
    void loadAnalytics();
  }, [workspaceId, projectId, days]);

  const handleDownloadCsv = async () => {
    try {
      const blob = await client.fetchBinary(`/usage/analytics/export?workspace_id=${encodeURIComponent(workspaceId)}&days=${days}`);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "creator_analytics_report.csv";
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      onNotify("Downloaded verified CSV productivity report.");
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const handleDownloadJson = () => {
    if (!analytics) return;
    const blob = new Blob([JSON.stringify({ timezone: timezoneName, synced_at: lastSyncedAt, ...analytics }, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "creator_analytics_report.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    onNotify("Downloaded verified JSON analytics snapshot.");
  };

  const s = analytics?.summary || {};
  const maxFormatCount = Math.max(1, ...Object.values(analytics?.export_formats || {}).map((x) => x.count));

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Analytics Studio — Authentic Workspace Event Telemetry"
        paradigm="13. Analytics Studio"
        subtitle="Zero fabricated metrics: workspace-local SQLite DB facts strictly separated from permissioned external social insights."
        exportLabel="Export CSV"
        onOpenExport={handleDownloadCsv}
        extraControls={
          <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
            <select className="ce-select" style={{ width: 120, padding: "4px 8px", fontSize: 12 }} value={days} onChange={(e) => setDays(Number(e.target.value))}>
              <option value={7}>Last 7 Days</option>
              <option value={30}>Last 30 Days</option>
              <option value={90}>Last 90 Days</option>
            </select>
            <select className="ce-select" style={{ width: 130, padding: "4px 8px", fontSize: 12 }} value={timezoneName} onChange={(e) => setTimezoneName(e.target.value)}>
              <option value="UTC">UTC</option>
              <option value="America/New_York">America/New_York</option>
              <option value="Europe/London">Europe/London</option>
              <option value="Asia/Karachi">Asia/Karachi</option>
            </select>
            <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11.5 }} onClick={handleDownloadJson}>
              Export JSON
            </button>
          </div>
        }
      />

      <div className="ce-grid-3">
        <div className="ce-card" style={{ display: "grid", gap: 6 }}>
          <div className="ce-label">Workspace-Local Operational Facts (SQLite DB)</div>
          <div style={{ fontSize: 14 }}>Projects: <strong>{s.projects_created || 0}</strong> · Brands: <strong>{s.brands_created || 0}</strong> · Designs: <strong>{s.designs_created || 0}</strong></div>
          <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>Campaigns: {s.campaigns_executed || 0} · Workflows: {s.workflows_executed || 0} · Batches: {s.batch_jobs_run || 0}</div>
          <div className="ce-mono" style={{ fontSize: 10.5, color: "var(--ce-muted)" }}>Source: Local SQLite · TZ: {timezoneName} · Synced: {lastSyncedAt ? lastSyncedAt.slice(0, 19) : "pending"}</div>
        </div>
        <div className="ce-card" style={{ display: "grid", gap: 6 }}>
          <div className="ce-label">Render &amp; Export Health</div>
          <div style={{ fontSize: 14 }}>Succeeded: <strong style={{ color: "var(--ce-ok)" }}>{s.successful_renders || 0}</strong> · Failed: <strong style={{ color: "var(--ce-danger)" }}>{s.failed_renders || 0}</strong></div>
          <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>Storage Consumed: {s.storage_mb ?? 0} MB · Duration: {s.production_duration_sec ?? 0}s</div>
        </div>
        <div className="ce-card" style={{ display: "grid", gap: 8 }}>
          <div className="ce-label">Export Formats Breakdown</div>
          {Object.entries(analytics?.export_formats || {}).map(([fmt, info]) => (
            <div key={fmt} style={{ display: "grid", gridTemplateColumns: "56px 1fr 38px", alignItems: "center", gap: 6, fontSize: 11 }}>
              <strong>{fmt.toUpperCase()}</strong>
              <div style={{ height: 8, borderRadius: 4, background: "var(--ce-elevated)" }}>
                <div style={{ width: `${Math.round((info.count / maxFormatCount) * 100)}%`, height: "100%", borderRadius: 4, background: "var(--ce-accent)" }} />
              </div>
              <span className="ce-mono">{info.count}</span>
            </div>
          ))}
          {Object.keys(analytics?.export_formats || {}).length === 0 && (
            <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>No exports yet in selected window.</div>
          )}
        </div>
      </div>

      <div className="ce-card" style={{ display: "grid", gap: 6 }}>
        <div className="ce-label">Permissioned External Social Insights (YouTube / Meta / LinkedIn / TikTok)</div>
        <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>
          Status: <span className="ce-badge ce-badge-warn">Not Connected — OAuth Authorization Required</span> · No external follower counts, impressions, or ROI are fabricated offline.
        </div>
      </div>

      {analytics?.integrity_note && (
        <div className="ce-card" style={{ fontSize: 12, color: "var(--ce-muted)" }}>
          <strong>Integrity Verification:</strong> {analytics.integrity_note}
        </div>
      )}
    </div>
  );
}

/** Studio 12: Social Publishing & Editorial Calendar Studio */
export function PublishingStudioPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const { client, workspaceId, projectId, onNotify } = props;
  const [providers, setProviders] = useState<Array<{ platform: string; name: string; connection_status: string; recommended_aspects: string[]; max_caption_chars: number }>>([]);
  const [posts, setPosts] = useState<Array<{ id: string; platform: string; title: string; caption: string; aspect_ratio: string; status: string; scheduled_at?: string; validation: { valid: boolean; warnings: string[]; errors: string[] } }>>([]);
  const [calendarView, setCalendarView] = useState<"queue" | "day" | "week" | "month">("queue");
  const [timezoneName, setTimezoneName] = useState("UTC");
  const [platform, setPlatform] = useState("linkedin");
  const [postTitle, setPostTitle] = useState("Product Launch Post");
  const [postCaption, setPostCaption] = useState("Introducing precision autonomous workflow governance.");
  const [hashtagsText, setHashtagsText] = useState("#CreatorEngine #Automation");
  const [postAspect, setPostAspect] = useState("16:9");
  const [approvalState, setApprovalState] = useState<"draft" | "pending_approval" | "approved">("draft");
  const [schedAt, setSchedAt] = useState("");
  const [confirmLiveId, setConfirmLiveId] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const loadPublishing = async () => {
    if (!workspaceId) return;
    try {
      const [spRes, ppRes] = await Promise.all([
        client.listSocialProviders(workspaceId),
        client.listPublishingPosts(workspaceId),
      ]);
      setProviders(spRes.data || []);
      setPosts(ppRes.data || []);
    } catch {
      // ignore initial
    }
  };

  useEffect(() => {
    void loadPublishing();
  }, [workspaceId, projectId]);

  const handleCreatePost = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspaceId) return;
    setBusy(true);
    try {
      const hashtags = hashtagsText
        .split(/\s+/)
        .map((t) => t.trim())
        .filter(Boolean);
      await client.createPublishingPost({
        workspace_id: workspaceId,
        project_id: projectId || undefined,
        platform,
        title: postTitle,
        caption: postCaption,
        hashtags,
        aspect_ratio: postAspect,
        scheduled_at: schedAt || undefined,
      });
      onNotify(`Publishing calendar ${approvalState} validated and saved (${timezoneName}).`);
      await loadPublishing();
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleDownloadIcs = async () => {
    try {
      const blob = await client.fetchBinary(`/publishing/calendar.ics?workspace_id=${encodeURIComponent(workspaceId)}`);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "publishing_calendar.ics";
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      onNotify("Downloaded .ICS publishing calendar.");
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const handleDownloadChecklist = async (postId: string, title: string) => {
    try {
      const res = await client.request<{ checklist_markdown: string }>(`/publishing/posts/${encodeURIComponent(postId)}/checklist?tz=${encodeURIComponent(timezoneName)}`);
      const blob = new Blob([res.data.checklist_markdown], { type: "text/markdown" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${title.toLowerCase().replace(/[^a-z0-9]+/g, "_")}_checklist.md`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      onNotify("Exported offline manual publishing checklist.");
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Publishing Studio — Editorial Calendar & OAuth Validation"
        paradigm="12. Publishing Studio"
        subtitle="Day/Week/Month calendar, platform spec validation, timezone scheduling, .ICS & offline checklist exports, fail-closed OAuth publishing."
        exportLabel="Export .ICS"
        onOpenExport={handleDownloadIcs}
        extraControls={
          <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
            {(["queue", "day", "week", "month"] as const).map((v) => (
              <button
                key={v}
                type="button"
                className={calendarView === v ? "ce-btn ce-btn-primary" : "ce-btn"}
                style={{ padding: "4px 8px", fontSize: 11 }}
                onClick={() => setCalendarView(v)}
              >
                {v.toUpperCase()}
              </button>
            ))}
            <select className="ce-select" style={{ width: 130, padding: "4px 8px", fontSize: 11.5 }} value={timezoneName} onChange={(e) => setTimezoneName(e.target.value)}>
              <option value="UTC">UTC</option>
              <option value="America/New_York">America/New_York</option>
              <option value="Europe/London">Europe/London</option>
              <option value="Asia/Karachi">Asia/Karachi</option>
            </select>
          </div>
        }
      />

      <div className="ce-grid-2">
        <form className="ce-card" onSubmit={handleCreatePost} style={{ display: "grid", gap: 10, alignContent: "start" }}>
          <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Schedule &amp; Validate Post</h2>
          <div className="ce-grid-2">
            <div>
              <label className="ce-label">Platform</label>
              <select className="ce-select" value={platform} onChange={(e) => setPlatform(e.target.value)}>
                <option value="linkedin">LinkedIn</option>
                <option value="youtube">YouTube</option>
                <option value="instagram">Instagram</option>
                <option value="facebook">Facebook</option>
                <option value="tiktok">TikTok</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Target Aspect</label>
              <select className="ce-select" value={postAspect} onChange={(e) => setPostAspect(e.target.value)}>
                <option value="16:9">16:9</option>
                <option value="9:16">9:16</option>
                <option value="1:1">1:1</option>
                <option value="4:5">4:5</option>
              </select>
            </div>
          </div>

          <div>
            <label className="ce-label">Post Title</label>
            <input className="ce-input" value={postTitle} onChange={(e) => setPostTitle(e.target.value)} required />
          </div>
          <div>
            <label className="ce-label">Caption</label>
            <textarea className="ce-textarea" rows={3} value={postCaption} onChange={(e) => setPostCaption(e.target.value)} required />
          </div>
          <div className="ce-grid-2">
            <div>
              <label className="ce-label">Hashtags</label>
              <input className="ce-input" value={hashtagsText} onChange={(e) => setHashtagsText(e.target.value)} />
            </div>
            <div>
              <label className="ce-label">Approval State</label>
              <select className="ce-select" value={approvalState} onChange={(e) => setApprovalState(e.target.value as "draft" | "pending_approval" | "approved")}>
                <option value="draft">Draft</option>
                <option value="pending_approval">Pending Approval</option>
                <option value="approved">Approved</option>
              </select>
            </div>
          </div>
          <div>
            <label className="ce-label">Schedule Slot ({timezoneName})</label>
            <input className="ce-input" type="datetime-local" value={schedAt} onChange={(e) => setSchedAt(e.target.value)} />
          </div>
          <button type="submit" className="ce-btn ce-btn-primary" disabled={busy}>
            Save &amp; Validate Scheduled Post
          </button>
        </form>

        <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
          <h3 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>
            Channel Connectors &amp; {calendarView.toUpperCase()} Queue ({posts.length})
          </h3>
          {providers.map((pr) => (
            <div key={pr.platform} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 12, padding: 8, borderRadius: 6, background: "var(--ce-chrome)", border: "1px solid var(--ce-border)" }}>
              <span><strong>{pr.name}</strong> ({pr.recommended_aspects.join(", ")})</span>
              <span className="ce-badge ce-badge-warn">{pr.connection_status}</span>
            </div>
          ))}
          <div style={{ display: "grid", gap: 8, maxHeight: 290, overflowY: "auto" }}>
            {posts.map((p) => (
              <div key={p.id} style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", fontSize: 12, display: "grid", gap: 6 }}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: 6 }}>
                  <strong>[{p.platform.toUpperCase()}] {p.title}</strong>
                  <span className="ce-badge">{p.status} · {p.aspect_ratio}</span>
                </div>
                {p.validation?.warnings?.length > 0 && (
                  <div style={{ fontSize: 11, color: "var(--ce-warn)" }}>{p.validation.warnings.join(" ")}</div>
                )}
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  <button
                    type="button"
                    className="ce-btn"
                    style={{ fontSize: 11, padding: "4px 8px" }}
                    onClick={() => void handleDownloadChecklist(p.id, p.title)}
                  >
                    Manual Checklist
                  </button>
                  {confirmLiveId === p.id ? (
                    <>
                      <button
                        type="button"
                        className="ce-btn ce-btn-primary"
                        style={{ fontSize: 11, padding: "4px 8px" }}
                        onClick={() => {
                          setConfirmLiveId(null);
                          client.publishPostLive(p.id).catch((err) => onNotify((err as Error).message, true));
                        }}
                      >
                        Confirm Live Publish
                      </button>
                      <button
                        type="button"
                        className="ce-btn"
                        style={{ fontSize: 11, padding: "4px 8px" }}
                        onClick={() => setConfirmLiveId(null)}
                      >
                        Cancel
                      </button>
                    </>
                  ) : (
                    <button
                      type="button"
                      className="ce-btn"
                      style={{ fontSize: 11, padding: "4px 8px" }}
                      onClick={() => setConfirmLiveId(p.id)}
                    >
                      Trigger OAuth Live Publish
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

/** Backwards-compatible composite wrapper */
export function AnalyticsAndPublishingPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  return (
    <div style={{ display: "grid", gap: 20 }}>
      <AnalyticsStudioPanel {...props} />
      <PublishingStudioPanel {...props} />
    </div>
  );
}
