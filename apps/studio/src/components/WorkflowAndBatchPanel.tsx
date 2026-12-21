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

interface CanvasNode {
  id: string;
  type: string;
  label: string;
  x: number;
  y: number;
  config?: Record<string, string>;
}

interface CanvasEdge {
  source: string;
  target: string;
}

const DEFAULT_CANVAS_NODES: CanvasNode[] = [
  { id: "n_inputs", type: "inputs", label: "Brief Inputs", x: 30, y: 40, config: { port: "brief -> brand/copy" } },
  { id: "n_brand", type: "brand", label: "BrandDNA Check", x: 210, y: 40, config: { port: "tokens -> scene" } },
  { id: "n_copy", type: "copy", label: "Copy Generation", x: 390, y: 40, config: { port: "text -> scene" } },
  { id: "n_scene", type: "scene", label: "Scene Compose", x: 570, y: 40, config: { port: "scene -> quality" } },
  { id: "n_quality", type: "quality", label: "QualityGate", x: 390, y: 155, config: { port: "qg -> export" } },
  { id: "n_export", type: "export", label: "SVG/PNG/ZIP Export", x: 570, y: 155, config: { port: "terminal" } },
];

const DEFAULT_CANVAS_EDGES: CanvasEdge[] = [
  { source: "n_inputs", target: "n_brand" },
  { source: "n_brand", target: "n_copy" },
  { source: "n_copy", target: "n_scene" },
  { source: "n_scene", target: "n_quality" },
  { source: "n_quality", target: "n_export" },
];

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
  const [recipes, setRecipes] = useState<Array<{ recipe_id: string; name: string; description: string; campaign_name: string; offer: string; aspect_ratio: string }>>([]);
  const [campaignName, setCampaignName] = useState("Q1 Enterprise Launch Workflow");
  const [offer, setOffer] = useState("Ship brand-governed creative packs in one workflow");
  const [aspectRatio, setAspectRatio] = useState("1:1");
  const [busy, setBusy] = useState(false);

  const storageKey = `ce_workflow_canvas_v1_${workspaceId || "default"}`;
  const [nodes, setNodes] = useState<CanvasNode[]>(DEFAULT_CANVAS_NODES);
  const [edges, setEdges] = useState<CanvasEdge[]>(DEFAULT_CANVAS_EDGES);
  const [selectedNodeId, setSelectedNodeId] = useState<string>("n_inputs");
  const [newNodeType, setNewNodeType] = useState<string>("transform");
  const [connectSrc, setConnectSrc] = useState<string>("n_inputs");
  const [connectTgt, setConnectTgt] = useState<string>("n_brand");
  const [zoom, setZoom] = useState<number>(1);
  const [validationState, setValidationState] = useState<{ valid: boolean; errors: string[]; order: string[] } | null>(null);
  const [pendingProposal, setPendingProposal] = useState<{ name: string; nodes: CanvasNode[]; edges: CanvasEdge[] } | null>(null);

  const loadRuns = async () => {
    try {
      const [res, rec] = await Promise.all([
        client.listWorkflows(workspaceId),
        client.listWorkflowRecipes(),
      ]);
      setRuns(res.data || []);
      setRecipes(rec.data || []);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  useEffect(() => {
    if (workspaceId) {
      void loadRuns();
      try {
        const raw = localStorage.getItem(storageKey);
        if (raw) {
          const parsed = JSON.parse(raw) as { nodes?: CanvasNode[]; edges?: CanvasEdge[] };
          if (Array.isArray(parsed.nodes) && parsed.nodes.length > 0) {
            setNodes(parsed.nodes);
            setEdges(parsed.edges || []);
          }
        }
      } catch {
        // ignore invalid local cache
      }
    }
  }, [workspaceId]);

  const validateGraph = async (nextNodes: CanvasNode[], nextEdges: CanvasEdge[]) => {
    try {
      const res = await client.validateWorkflowDag({
        nodes: nextNodes.map((n) => ({ id: n.id, type: n.type, label: n.label, config: n.config })),
        edges: nextEdges,
      });
      setValidationState({ valid: res.data.valid, errors: res.data.errors, order: res.data.topological_order });
      return res.data;
    } catch (err) {
      onNotify((err as Error).message, true);
      return null;
    }
  };

  const handleSaveCanvas = () => {
    localStorage.setItem(storageKey, JSON.stringify({ nodes, edges }));
    onNotify(`Saved visual DAG (${nodes.length} nodes, ${edges.length} edges) with coordinates.`);
  };

  const handleReopenCanvas = () => {
    try {
      const raw = localStorage.getItem(storageKey);
      if (!raw) return onNotify("No saved visual DAG found for this workspace.", true);
      const parsed = JSON.parse(raw) as { nodes: CanvasNode[]; edges: CanvasEdge[] };
      setNodes(parsed.nodes || []);
      setEdges(parsed.edges || []);
      onNotify("Reopened saved visual DAG from workspace storage.");
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const handleAddNode = () => {
    const id = `n_${newNodeType}_${nodes.length + 1}`;
    const col = nodes.length % 4;
    const row = Math.floor(nodes.length / 4);
    const next = [...nodes, { id, type: newNodeType, label: `${newNodeType.toUpperCase()} Node`, x: 30 + col * 180, y: 40 + row * 115, config: { port: "typed" } }];
    setNodes(next);
    setSelectedNodeId(id);
  };

  const handleConnect = async () => {
    const candidateEdges = [...edges, { source: connectSrc, target: connectTgt }];
    const check = await validateGraph(nodes, candidateEdges);
    if (check && !check.valid) {
      onNotify(`Connection rejected: ${check.errors[0]}`, true);
      return;
    }
    setEdges(candidateEdges);
    onNotify(`Connected ${connectSrc} -> ${connectTgt}.`);
  };

  const handleExecute = async (e: React.FormEvent) => {
    e.preventDefault();
    const check = await validateGraph(nodes, edges);
    if (check && !check.valid) {
      return onNotify(`DAG validation failed: ${check.errors[0]}`, true);
    }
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

  const selectedNode = nodes.find((n) => n.id === selectedNodeId);

  return (
    <div style={{ display: "grid", gap: 16 }}>
      {/* Visual WorkflowCanvas */}
      <div className="ce-card" style={{ display: "grid", gap: 12 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
          <div>
            <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Visual WorkflowCanvas (Typed DAG &amp; Cycle Validation)</h2>
            <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
              Visual coordinates persisted independently of backend DAG execution authority.
            </div>
          </div>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => setZoom((z) => Math.max(0.7, +(z - 0.1).toFixed(1)))}>Zoom -</button>
            <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => setZoom(1)}>100%</button>
            <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => setZoom((z) => Math.min(1.4, +(z + 0.1).toFixed(1)))}>Zoom +</button>
            <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => { setNodes([]); setEdges([]); setValidationState(null); }}>Clear Blank</button>
            <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={handleSaveCanvas}>Save DAG</button>
            <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={handleReopenCanvas}>Reopen Saved</button>
            <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => void validateGraph(nodes, edges)}>Validate DAG</button>
            <button
              type="button"
              className="ce-btn"
              style={{ padding: "4px 8px", fontSize: 11 }}
              onClick={() =>
                setPendingProposal({
                  name: "Copilot Brand-Safe Reflow Proposal",
                  nodes: DEFAULT_CANVAS_NODES,
                  edges: DEFAULT_CANVAS_EDGES,
                })
              }
            >
              Copilot Propose DAG
            </button>
          </div>
        </div>

        {pendingProposal && (
          <div style={{ padding: 10, borderRadius: 8, background: "rgba(255, 74, 31,0.1)", border: "1px solid rgba(255, 74, 31,0.35)", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
            <span style={{ fontSize: 12 }}>
              <strong>Copilot Proposal:</strong> Apply "{pendingProposal.name}" ({pendingProposal.nodes.length} typed nodes)?
            </span>
            <div style={{ display: "flex", gap: 6 }}>
              <button
                type="button"
                className="ce-btn ce-btn-primary"
                style={{ padding: "4px 9px", fontSize: 11 }}
                onClick={() => {
                  setNodes(pendingProposal.nodes);
                  setEdges(pendingProposal.edges);
                  setPendingProposal(null);
                  onNotify("Applied confirmed Copilot workflow proposal.");
                }}
              >
                Confirm Proposal
              </button>
              <button type="button" className="ce-btn" style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setPendingProposal(null)}>
                Dismiss
              </button>
            </div>
          </div>
        )}

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center", fontSize: 11.5 }}>
          <select className="ce-select" style={{ width: 140 }} value={newNodeType} onChange={(e) => setNewNodeType(e.target.value)}>
            <option value="inputs">inputs</option>
            <option value="brand">brand</option>
            <option value="copy">copy</option>
            <option value="scene">scene</option>
            <option value="transform">transform</option>
            <option value="quality">quality</option>
            <option value="approval">approval</option>
            <option value="export">export</option>
          </select>
          <button type="button" className="ce-btn" style={{ padding: "4px 9px", fontSize: 11 }} onClick={handleAddNode}>+ Add Typed Node</button>
          <span style={{ color: "var(--ce-muted)" }}>| Connect:</span>
          <select className="ce-select" style={{ width: 130 }} value={connectSrc} onChange={(e) => setConnectSrc(e.target.value)}>
            {nodes.map((n) => <option key={n.id} value={n.id}>{n.id}</option>)}
          </select>
          <span>-&gt;</span>
          <select className="ce-select" style={{ width: 130 }} value={connectTgt} onChange={(e) => setConnectTgt(e.target.value)}>
            {nodes.map((n) => <option key={n.id} value={n.id}>{n.id}</option>)}
          </select>
          <button type="button" className="ce-btn" style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => void handleConnect()}>Connect Nodes</button>
        </div>

        <div style={{ position: "relative", height: 260, overflow: "auto", borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)" }}>
          <div style={{ position: "relative", width: 820, height: 250, transform: `scale(${zoom})`, transformOrigin: "top left" }}>
            <svg width={820} height={250} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
              {edges.map((ed, idx) => {
                const s = nodes.find((n) => n.id === ed.source);
                const t = nodes.find((n) => n.id === ed.target);
                if (!s || !t) return null;
                return (
                  <line
                    key={idx}
                    x1={s.x + 75}
                    y1={s.y + 28}
                    x2={t.x + 75}
                    y2={t.y + 28}
                    stroke="#FF4A1F"
                    strokeWidth={2}
                  />
                );
              })}
            </svg>
            {nodes.map((n) => (
              <button
                key={n.id}
                type="button"
                onClick={() => setSelectedNodeId(n.id)}
                style={{
                  position: "absolute",
                  left: n.x,
                  top: n.y,
                  width: 150,
                  padding: "8px 10px",
                  borderRadius: 8,
                  textAlign: "left",
                  background: "var(--ce-surface)",
                  border: selectedNodeId === n.id ? "2px solid #FF4A1F" : "1px solid var(--ce-border)",
                  color: "var(--ce-text)",
                  cursor: "pointer",
                }}
              >
                <div className="ce-mono" style={{ fontSize: 9.5, color: "#E7DCC8" }}>{n.type.toUpperCase()}</div>
                <div style={{ fontSize: 11.5, fontWeight: 600 }}>{n.label}</div>
              </button>
            ))}
          </div>
        </div>

        <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8, fontSize: 11.5 }}>
          {selectedNode && (
            <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
              <span className="ce-mono">Inspector [{selectedNode.id}]:</span>
              <input
                className="ce-input"
                style={{ width: 180, padding: "4px 8px" }}
                value={selectedNode.label}
                onChange={(e) => setNodes((prev) => prev.map((x) => (x.id === selectedNode.id ? { ...x, label: e.target.value } : x)))}
              />
              <button
                type="button"
                className="ce-btn"
                style={{ padding: "4px 8px", fontSize: 11 }}
                onClick={() => setNodes((prev) => prev.map((x) => (x.id === selectedNode.id ? { ...x, x: x.x + 20 } : x)))}
              >
                Nudge +X
              </button>
            </div>
          )}
          {validationState && (
            <span className={`ce-badge ${validationState.valid ? "ce-badge-ok" : "ce-badge-danger"}`}>
              {validationState.valid ? `DAG Valid (${validationState.order.join(" -> ")})` : validationState.errors[0]}
            </span>
          )}
        </div>
      </div>

      <div className="ce-grid-2">
        <form className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }} onSubmit={handleExecute}>
          <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>7-Step Production Workflow DAG</h2>
          {recipes.length > 0 && (
            <div>
              <label className="ce-label">Reusable Workflow Recipe</label>
              <select
                className="ce-select"
                defaultValue=""
                onChange={(e) => {
                  const rec = recipes.find((r) => r.recipe_id === e.target.value);
                  if (rec) {
                    setCampaignName(rec.campaign_name);
                    setOffer(rec.offer);
                    setAspectRatio(rec.aspect_ratio);
                    onNotify(`Loaded recipe "${rec.name}".`);
                  }
                }}
              >
                <option value="">-- Select Recipe --</option>
                {recipes.map((r) => (
                  <option key={r.recipe_id} value={r.recipe_id}>{r.name}</option>
                ))}
              </select>
            </div>
          )}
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
                      <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => client.retryWorkflow(r.id).then(() => loadRuns())}>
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
  const [namingPattern, setNamingPattern] = useState("{batch}_{index}_{slug}_{aspect}");
  const [csvText, setCsvText] = useState(DEFAULT_CSV_SAMPLE);
  const [csvPreview, setCsvPreview] = useState<{ valid: boolean; total_rows: number; errors: string[]; preview_rows: Array<{ row_index: number; slug: string; aspect_ratio: string; output_name: string }>; concurrency_limit: number; memory_budget_mb: number } | null>(null);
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

  const handlePreviewCsv = async () => {
    try {
      const res = await client.previewBatchCsv(csvText, namingPattern);
      setCsvPreview(res.data);
      onNotify(`CSV Preview: ${res.data.total_rows} rows mapped (concurrency=${res.data.concurrency_limit}, budget=${res.data.memory_budget_mb}MB).`, !res.data.valid);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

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
        naming_pattern: namingPattern,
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
          <label className="ce-label">Output Naming Pattern</label>
          <input className="ce-input" value={namingPattern} onChange={(e) => setNamingPattern(e.target.value)} required />
        </div>
        <div>
          <label className="ce-label">CSV Data Rows (slug, headline, subtext, cta, aspect_ratio)</label>
          <textarea className="ce-textarea" rows={7} value={csvText} onChange={(e) => setCsvText(e.target.value)} required />
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button type="button" className="ce-btn" onClick={() => void handlePreviewCsv()}>
            Preview &amp; Validate CSV
          </button>
          <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
            Render Batch &amp; Package ZIP
          </button>
        </div>
        {csvPreview && (
          <div className="ce-mono" style={{ fontSize: 11, padding: 10, borderRadius: 8, background: "var(--ce-elevated)", display: "grid", gap: 4 }}>
            <div>
              <strong>Mapped Rows:</strong> {csvPreview.total_rows} · <strong>Concurrency:</strong> {csvPreview.concurrency_limit} · <strong>Budget:</strong> {csvPreview.memory_budget_mb} MB
            </div>
            {csvPreview.errors.length > 0 && <div style={{ color: "#f87171" }}>{csvPreview.errors.join("; ")}</div>}
            {csvPreview.preview_rows.slice(0, 5).map((r) => (
              <div key={r.row_index}>#{r.row_index} {r.slug} -&gt; {r.output_name} ({r.aspect_ratio})</div>
            ))}
          </div>
        )}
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
                    {b.succeeded_items}/{b.total_items} succeeded · {b.failed_items} failed · {b.status}
                  </div>
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  {b.zip_download_url && (
                    <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => downloadFile(b.zip_download_url!, `${b.id.slice(0, 8)}_batch.zip`)}>
                      Bulk ZIP
                    </button>
                  )}
                  {b.status !== "cancelled" && (
                    <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => client.cancelBatchJob(b.id).then(() => loadBatches())}>
                      Cancel
                    </button>
                  )}
                </div>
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
