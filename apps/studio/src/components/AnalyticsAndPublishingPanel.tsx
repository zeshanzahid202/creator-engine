import React, { useEffect, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";

export function AnalyticsAndPublishingPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const { client, workspaceId, projectId, onNotify } = props;
  const [days, setDays] = useState(30);
  const [analytics, setAnalytics] = useState<{
    summary: Record<string, number>;
    export_formats: Record<string, { count: number; bytes: number }>;
    ai_requests_by_mode: Record<string, number>;
    failures: Array<{ source: string; error: string }>;
    integrity_note: string;
  } | null>(null);

  const [providers, setProviders] = useState<Array<{ platform: string; name: string; connection_status: string; recommended_aspects: string[]; max_caption_chars: number }>>([]);
  const [posts, setPosts] = useState<Array<{ id: string; platform: string; title: string; caption: string; aspect_ratio: string; status: string; validation: { valid: boolean; warnings: string[]; errors: string[] } }>>([]);
  const [platform, setPlatform] = useState("linkedin");
  const [postTitle, setPostTitle] = useState("Product Launch Post");
  const [postCaption, setPostCaption] = useState("Introducing precision autonomous workflow governance.");
  const [postAspect, setPostAspect] = useState("16:9");
  const [schedAt, setSchedAt] = useState("");
  const [busy, setBusy] = useState(false);

  const loadAll = async () => {
    if (!workspaceId) return;
    try {
      const [anRes, spRes, ppRes] = await Promise.all([
        client.getCreatorAnalytics(workspaceId, days, projectId || undefined),
        client.listSocialProviders(workspaceId),
        client.listPublishingPosts(workspaceId),
      ]);
      setAnalytics(anRes.data);
      setProviders(spRes.data || []);
      setPosts(ppRes.data || []);
    } catch {
      // ignore initial
    }
  };

  useEffect(() => {
    loadAll();
  }, [workspaceId, projectId, days]);

  const handleDownloadCsv = async () => {
    try {
      const blob = await client.fetchBinary(`/usage/analytics/export?workspace_id=${encodeURIComponent(workspaceId)}&days=${days}`);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "creator_analytics_report.csv";
      a.click();
      onNotify("Downloaded verified CSV productivity report.");
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const handleCreatePost = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspaceId) return;
    setBusy(true);
    try {
      await client.createPublishingPost({
        workspace_id: workspaceId,
        project_id: projectId || undefined,
        platform,
        title: postTitle,
        caption: postCaption,
        aspect_ratio: postAspect,
        scheduled_at: schedAt || undefined,
      });
      onNotify("Publishing calendar draft validated and saved.");
      await loadAll();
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
      onNotify("Downloaded .ICS publishing calendar.");
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const s = analytics?.summary || {};
  const maxFormatCount = Math.max(1, ...Object.values(analytics?.export_formats || {}).map((x) => x.count));

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div className="ce-card" style={{ display: "grid", gap: 12 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
          <h2 style={{ margin: 0, fontSize: 16 }}>Creator Analytics (Live DB Event Telemetry)</h2>
          <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
            <select className="ce-select" value={days} onChange={(e) => setDays(Number(e.target.value))}>
              <option value={7}>Last 7 Days</option>
              <option value={30}>Last 30 Days</option>
              <option value={90}>Last 90 Days</option>
            </select>
            <button type="button" className="ce-btn ce-btn-primary" onClick={handleDownloadCsv}>
              Export CSV Report
            </button>
          </div>
        </div>

        <div className="ce-grid-3">
          <div style={{ padding: 10, borderRadius: 8, border: "1px solid var(--ce-border)" }}>
            <div className="ce-label">Production Volume</div>
            <div style={{ fontSize: 13 }}>Projects: <strong>{s.projects_created || 0}</strong> · Brands: <strong>{s.brands_created || 0}</strong> · Designs: <strong>{s.designs_created || 0}</strong></div>
            <div style={{ fontSize: 12, color: "var(--ce-muted)", marginTop: 4 }}>Campaigns: {s.campaigns_executed || 0} · Workflows: {s.workflows_executed || 0} · Batches: {s.batch_jobs_run || 0}</div>
          </div>
          <div style={{ padding: 10, borderRadius: 8, border: "1px solid var(--ce-border)" }}>
            <div className="ce-label">Render & Export Health</div>
            <div style={{ fontSize: 13 }}>Succeeded: <strong style={{ color: "#10b981" }}>{s.successful_renders || 0}</strong> · Failed: <strong style={{ color: "#f87171" }}>{s.failed_renders || 0}</strong></div>
            <div style={{ fontSize: 12, color: "var(--ce-muted)", marginTop: 4 }}>Storage Consumed: {s.storage_mb ?? 0} MB · Duration: {s.production_duration_sec ?? 0}s</div>
          </div>
          <div style={{ padding: 10, borderRadius: 8, border: "1px solid var(--ce-border)" }}>
            <div className="ce-label">Export Formats Breakdown</div>
            {Object.entries(analytics?.export_formats || {}).map(([fmt, info]) => (
              <div key={fmt} style={{ display: "grid", gridTemplateColumns: "56px 1fr 38px", alignItems: "center", gap: 6, fontSize: 11, marginBottom: 4 }}>
                <strong>{fmt.toUpperCase()}</strong>
                <div style={{ height: 8, borderRadius: 4, background: "rgba(148,163,184,0.2)" }}>
                  <div style={{ width: `${Math.round((info.count / maxFormatCount) * 100)}%`, height: "100%", borderRadius: 4, background: "var(--ce-accent)" }} />
                </div>
                <span>{info.count}</span>
              </div>
            ))}
            {Object.keys(analytics?.export_formats || {}).length === 0 && (
              <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>No exports yet in window.</div>
            )}
          </div>
        </div>
        {analytics?.integrity_note && <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>{analytics.integrity_note}</div>}
      </div>

      <div className="ce-grid-2">
        <form className="ce-card" onSubmit={handleCreatePost} style={{ display: "grid", gap: 10, alignContent: "start" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h2 style={{ margin: 0, fontSize: 16 }}>Social Publishing Calendar & Validation</h2>
            <button type="button" className="ce-btn" onClick={handleDownloadIcs}>Export .ICS</button>
          </div>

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
            <textarea className="ce-textarea" rows={2} value={postCaption} onChange={(e) => setPostCaption(e.target.value)} required />
          </div>
          <div>
            <label className="ce-label">Schedule Slot (Optional)</label>
            <input className="ce-input" type="datetime-local" value={schedAt} onChange={(e) => setSchedAt(e.target.value)} />
          </div>
          <button type="submit" className="ce-btn ce-btn-primary" disabled={busy}>
            Save & Validate Scheduled Post
          </button>
        </form>

        <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
          <h3 style={{ margin: 0, fontSize: 15 }}>OAuth Connections & Queue ({posts.length})</h3>
          {providers.map((pr) => (
            <div key={pr.platform} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 12, padding: 6, borderRadius: 6, border: "1px solid var(--ce-border)" }}>
              <span><strong>{pr.name}</strong> ({pr.recommended_aspects.join(", ")})</span>
              <span className="ce-badge ce-badge-warn">{pr.connection_status}</span>
            </div>
          ))}
          <div style={{ display: "grid", gap: 6, maxHeight: 220, overflowY: "auto" }}>
            {posts.map((p) => (
              <div key={p.id} style={{ padding: 8, borderRadius: 8, border: "1px solid var(--ce-border)", fontSize: 12, display: "grid", gap: 4 }}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: 6 }}>
                  <strong>[{p.platform.toUpperCase()}] {p.title}</strong>
                  <span className="ce-badge">{p.status}</span>
                </div>
                {p.validation?.warnings?.length > 0 && (
                  <div style={{ fontSize: 11, color: "#fbbf24" }}>{p.validation.warnings.join(" ")}</div>
                )}
                <button
                  type="button"
                  className="ce-btn"
                  style={{ justifySelf: "start", fontSize: 11 }}
                  onClick={() => client.publishPostLive(p.id).catch((err) => onNotify((err as Error).message, true))}
                >
                  Trigger OAuth Live Publish
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
