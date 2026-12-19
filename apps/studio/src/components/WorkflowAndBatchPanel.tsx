import React, { useEffect, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import { InspectorTabs, WorkspaceHeaderBar } from "./WorkspaceFramework";

interface WorkflowRunItem {
  id: string;
  campaign_name: string;
  status: string;
  quality_score?: number;
  output_scene_id?: string;
  zip_export_id?: string;
  download_url?: string;
  steps: Array<Record<string, unknown>>;
  created_at: string;
}

interface BatchJobItem {
  id: string;
  name: string;
  status: string;
  total_items: number;
  succeeded_items: number;
  failed_items: number;
  zip_download_url?: string;
  items: Array<Record<string, unknown>>;
  created_at: string;
}

export function WorkflowOrchestratorPanel({
  client,
  workspaceId,
  projectId,
  brandVersionId,
  onOpenScene,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  brandVersionId: string;
  onOpenScene: (sceneId: string) => void;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [runs, setRuns] = useState<WorkflowRunItem[]>([]);
  const [campaignName, setCampaignName] = useState("Q1 Enterprise Launch Workflow");
  const [offer, setOffer] = useState("Ship brand-governed creative packs in one workflow");
  const [aspectRatio, setAspectRatio] = useState("1:1");
  const [busy, setBusy] = useState(false);

  const loadRuns = async () => {
    try {
      const res = await client.listWorkflows(workspaceId);
      setRuns(res.data || []);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  useEffect(() => {
    if (workspaceId) void loadRuns();
  }, [workspaceId]);

  const handleExecute = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      const res = await client.executeWorkflow({
        workspace_id: workspaceId,
        project_id: projectId || undefined,
        brand_version_id: brandVersionId || undefined,
        campaign_name: campaignName,
        offer,
        aspect_ratio: aspectRatio,
      });
      await loadRuns();
      onNotify(`Workflow DAG completed with status: ${res.data.status}.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const downloadZip = async (url: string, filename: string) => {
    try {
      const blob = await client.fetchBinary(url);
      const href = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = href;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(href);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  return (
    <div className="ce-grid-2">
      <form className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }} onSubmit={handleExecute}>
        <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>7-Step Production Workflow DAG</h2>
        <p style={{ margin: 0, fontSize: 12, color: "var(--ce-muted)" }}>
          Executes Brief Validation -&gt; BrandDNA Check -&gt; Copy -&gt; Scene Compose -&gt; Reflow -&gt; QualityGate -&gt; SVG/PNG/ZIP Export.
        </p>
        <div>
          <label className="ce-label">Workflow Run Name</label>
          <input className="ce-input" value={campaignName} onChange={(e) => setCampaignName(e.target.value)} required />
        </div>
        <div>
          <label className="ce-label">Headline / Offer Brief</label>
          <input className="ce-input" value={offer} onChange={(e) => setOffer(e.target.value)} required />
        </div>
        <div>
          <label className="ce-label">Target Aspect Ratio</label>
          <select className="ce-select" value={aspectRatio} onChange={(e) => setAspectRatio(e.target.value)}>
            <option value="1:1">1:1 Square</option>
            <option value="9:16">9:16 Reels / Story</option>
            <option value="16:9">16:9 Landscape</option>
            <option value="4:5">4:5 Portrait Feed</option>
          </select>
        </div>
        <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
          Execute 7-Step DAG Run
        </button>
      </form>

      <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
        <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Workflow History ({runs.length})</h2>
        <div style={{ display: "grid", gap: 10, maxHeight: 460, overflowY: "auto" }}>
          {runs.map((r) => (
            <div key={r.id} style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", display: "grid", gap: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                <div>
                  <strong>{r.campaign_name}</strong>
                  <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
                    Status: {r.status} {typeof r.quality_score === "number" ? `· QG ${r.quality_score}/100` : ""}
                  </div>
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  {r.output_scene_id && (
                    <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => onOpenScene(r.output_scene_id!)}>
                      Open Scene
                    </button>
                  )}
                  {r.download_url && (
                    <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => downloadZip(r.download_url!, `${r.id.slice(0, 8)}_workflow.zip`)}>
                      Download ZIP
                    </button>
                  )}
                  {r.status === "failed" && (
                    <button
                      type="button"
                      className="ce-btn"
                      style={{ padding: "4px 8px", fontSize: 11 }}
                      onClick={() => client.retryWorkflow(r.id).then(() => loadRuns())}
                    >
                      Retry Step
                    </button>
                  )}
                </div>
              </div>
              <div style={{ display: "grid", gap: 4 }}>
                {r.steps.map((s, idx) => (
                  <div key={idx} style={{ fontSize: 11, display: "flex", justifyContent: "space-between", borderTop: "1px solid var(--ce-border)", paddingTop: 4 }}>
                    <span>{String(s.title || s.step_key)}</span>
                    <span className={s.status === "completed" ? "ce-badge-ok" : s.status === "failed" ? "ce-badge-danger" : ""}>
                      {String(s.status)} ({String(s.duration_ms ?? 0)} ms)
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

const DEFAULT_CSV_SAMPLE = `slug,headline,subtext,cta,aspect_ratio
launch-square,Automate Brand Campaigns,Consistent deliverables in seconds,Get Started,1:1
launch-vertical,Zero Off-Brand Assets,Deterministic WCAG & safe-zone checks,Explore Now,9:16
launch-wide,Built for Acquisition,Headless SDK + SceneGraph engine,Book Demo,16:9`;

export function BatchAutomationPanel({
  client,
  workspaceId,
  projectId,
  brandVersionId,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  brandVersionId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [batches, setBatches] = useState<BatchJobItem[]>([]);
  const [batchName, setBatchName] = useState("Multi-Market Batch Pack");
  const [csvText, setCsvText] = useState(DEFAULT_CSV_SAMPLE);
  const [busy, setBusy] = useState(false);

  const loadBatches = async () => {
    try {
      const res = await client.listBatches(workspaceId);
      setBatches(res.data || []);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  useEffect(() => {
    if (workspaceId) void loadBatches();
  }, [workspaceId]);

  const handleRunBatch = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      const res = await client.executeBatch({
        workspace_id: workspaceId,
        project_id: projectId || undefined,
        brand_version_id: brandVersionId || undefined,
        name: batchName,
        csv_text: csvText,
      });
      await loadBatches();
      onNotify(`Batch "${res.data.name}": ${res.data.succeeded_items}/${res.data.total_items} items rendered.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const downloadFile = async (url: string, filename: string) => {
    try {
      const blob = await client.fetchBinary(url);
      const href = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = href;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(href);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  return (
    <div className="ce-grid-2">
      <form className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }} onSubmit={handleRunBatch}>
        <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Batch Creative Production (CSV)</h2>
        <div>
          <label className="ce-label">Batch Job Name</label>
          <input className="ce-input" value={batchName} onChange={(e) => setBatchName(e.target.value)} required />
        </div>
        <div>
          <label className="ce-label">CSV Data Rows (slug, headline, subtext, cta, aspect_ratio)</label>
          <textarea className="ce-textarea" rows={7} value={csvText} onChange={(e) => setCsvText(e.target.value)} required />
        </div>
        <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
          Render Batch &amp; Package ZIP
        </button>
      </form>

      <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
        <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Batch Jobs ({batches.length})</h2>
        <div style={{ display: "grid", gap: 10, maxHeight: 460, overflowY: "auto" }}>
          {batches.map((b) => (
            <div key={b.id} style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", display: "grid", gap: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <strong>{b.name}</strong>
                  <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
                    {b.succeeded_items}/{b.total_items} succeeded · {b.failed_items} failed
                  </div>
                </div>
                {b.zip_download_url && (
                  <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => downloadFile(b.zip_download_url!, `${b.id.slice(0, 8)}_batch.zip`)}>
                    Bulk ZIP
                  </button>
                )}
              </div>
              {b.items.map((it) => (
                <div key={String(it.id)} style={{ fontSize: 11, display: "flex", justifyContent: "space-between", alignItems: "center", borderTop: "1px solid var(--ce-border)", paddingTop: 4 }}>
                  <span>
                    #{String(it.row_index)} {String(it.slug)} ({String(it.aspect_ratio)}) · {String(it.status)}
                    {typeof it.quality_score === "number" ? ` · QG ${it.quality_score}` : ""}
                  </span>
                  <div style={{ display: "flex", gap: 4 }}>
                    {Boolean(it.png_download_url) && (
                      <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => downloadFile(String(it.png_download_url), `${String(it.slug)}.png`)}>
                        PNG
                      </button>
                    )}
                    {it.status === "failed" && (
                      <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => client.retryBatchItem(b.id, String(it.id)).then(() => loadBatches())}>
                        Retry
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/** Studio 14: Automation Studio (Pipeline DAG + CSV Batch Switcher) */
export function AutomationStudioPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  brandVersionId: string;
  onOpenScene: (sceneId: string) => void;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [subMode, setSubMode] = useState<"dag" | "batch">("dag");
  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Automation Studio — Workflow DAG & CSV Batch Production"
        paradigm="14. Automation Studio"
        subtitle="Deterministic 7-step creative execution pipelines and spreadsheet-driven batch generation."
        extraControls={
          <div style={{ width: 250 }}>
            <InspectorTabs
              tabs={[
                { id: "dag", label: "7-Step DAG" },
                { id: "batch", label: "CSV Batch" },
              ]}
              active={subMode}
              onChange={setSubMode}
            />
          </div>
        }
      />
      {subMode === "dag" ? (
        <WorkflowOrchestratorPanel {...props} />
      ) : (
        <BatchAutomationPanel
          client={props.client}
          workspaceId={props.workspaceId}
          projectId={props.projectId}
          brandVersionId={props.brandVersionId}
          onNotify={props.onNotify}
        />
      )}
    </div>
  );
}
