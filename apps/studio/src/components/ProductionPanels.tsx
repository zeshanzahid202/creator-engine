import React, { useEffect, useState } from "react";
import { marked } from "marked";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import type { BrandDNAV1 } from "@creator-engine/brand-engine";
import { computeTimelineDurationSec, splitClipAtPlayhead, type TimelineClipItem } from "@creator-engine/scene-engine";
import { WaveSurferPanel } from "./WaveSurferPanel";

function renderSafeMarkdownHtml(markdownText: string): string {
  const rawHtml = marked.parse(markdownText || "", { async: false }) as string;
  return rawHtml
    .replace(/<script[\s\S]*?>[\s\S]*?<\/script>/gi, "")
    .replace(/<(iframe|object|embed|style)[\s\S]*?>[\s\S]*?<\/\1>/gi, "")
    .replace(/\son\w+="[^"]*"/gi, "")
    .replace(/\son\w+='[^']*'/gi, "");
}

function downloadTextArtifact(filename: string, content: string, mime: string): void {
  const blob = new Blob([content], { type: mime });
  const href = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = href;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(href);
}

interface BrandPanelProps {
  client: CreatorEngineClient;
  workspaceId: string;
  brands: Array<{ id: string; brand_kit_id: string; brand_name: string; version_no: number; contrast_ratio: number; dna: BrandDNAV1 }>;
  activeBrandId: string;
  onSelectBrand: (id: string) => void;
  onRefreshBrands: () => Promise<void>;
  onNotify: (msg: string, isError?: boolean) => void;
}

export function BrandStudioPanel({
  client,
  workspaceId,
  brands,
  activeBrandId,
  onSelectBrand,
  onRefreshBrands,
  onNotify,
}: BrandPanelProps): React.ReactElement {
  const [brandName, setBrandName] = useState("Apex Studio Brand");
  const [primary, setPrimary] = useState("#0057FF");
  const [accent, setAccent] = useState("#00C8E8");
  const [bgHex, setBgHex] = useState("#0B1220");
  const [textHex, setTextHex] = useState("#F7F9FC");
  const [restrictedCsv, setRestrictedCsv] = useState("guaranteed, miracle, free forever");
  const [maxWords, setMaxWords] = useState(12);
  const [voiceTone, setVoiceTone] = useState("authoritative");
  const [testHeadline, setTestHeadline] = useState("Guaranteed growth without limits");
  const [validationResult, setValidationResult] = useState<Record<string, unknown> | null>(null);
  const [busy, setBusy] = useState(false);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      const res = await client.createBrand({
        workspace_id: workspaceId,
        brand_name: brandName,
        palette: {
          primary,
          secondary: "#20232E",
          accent,
          background: bgHex,
          surface: "#191B24",
          text_primary: textHex,
          text_inverse: "#101116",
        },
        restricted_words: restrictedCsv.split(",").map((s) => s.trim()).filter(Boolean),
        max_headline_words: maxWords,
        voice_tone: voiceTone,
      });
      await onRefreshBrands();
      onSelectBrand(res.data.id);
      onNotify(`Created BrandDNA "${res.data.brand_name}".`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleCheck = async () => {
    if (!activeBrandId) return;
    setBusy(true);
    try {
      const res = await client.validateBrandContent(activeBrandId, { headline: testHeadline });
      setValidationResult(res.data as unknown as Record<string, unknown>);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="ce-grid-2">
      <form className="ce-card" onSubmit={handleCreate} style={{ display: "grid", gap: 12 }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Create BrandDNA v1.0 Profile</h2>
        <div>
          <label className="ce-label">Brand Name</label>
          <input className="ce-input" value={brandName} onChange={(e) => setBrandName(e.target.value)} required />
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
          <div>
            <label className="ce-label">Primary Hex ({primary})</label>
            <input className="ce-input" type="color" value={primary} onChange={(e) => setPrimary(e.target.value)} />
          </div>
          <div>
            <label className="ce-label">Accent Hex ({accent})</label>
            <input className="ce-input" type="color" value={accent} onChange={(e) => setAccent(e.target.value)} />
          </div>
          <div>
            <label className="ce-label">Background Hex ({bgHex})</label>
            <input className="ce-input" type="color" value={bgHex} onChange={(e) => setBgHex(e.target.value)} />
          </div>
          <div>
            <label className="ce-label">Text Primary Hex ({textHex})</label>
            <input className="ce-input" type="color" value={textHex} onChange={(e) => setTextHex(e.target.value)} />
          </div>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
          <div>
            <label className="ce-label">Voice Tone (Advisory)</label>
            <select className="ce-select" value={voiceTone} onChange={(e) => setVoiceTone(e.target.value)}>
              <option value="authoritative">Authoritative</option>
              <option value="energetic">Energetic</option>
              <option value="minimal">Minimal</option>
              <option value="conversational">Conversational</option>
            </select>
          </div>
          <div>
            <label className="ce-label">Max Headline Words</label>
            <input className="ce-input" type="number" min={2} max={40} value={maxWords} onChange={(e) => setMaxWords(Number(e.target.value))} />
          </div>
        </div>
        <div>
          <label className="ce-label">Restricted Words (Comma-Separated Deterministic Blocklist)</label>
          <input className="ce-input" value={restrictedCsv} onChange={(e) => setRestrictedCsv(e.target.value)} />
        </div>
        <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
          Save Validated BrandDNA
        </button>
      </form>

      <div style={{ display: "grid", gap: 16 }}>
        <div className="ce-card" style={{ display: "grid", gap: 10 }}>
          <h2 style={{ margin: 0, fontSize: 16 }}>Saved Brands ({brands.length})</h2>
          {brands.length === 0 ? (
            <p style={{ color: "var(--ce-muted)", fontSize: 13 }}>No persisted brands yet.</p>
          ) : (
            brands.map((b) => (
              <div
                key={b.id}
                style={{
                  padding: 10,
                  borderRadius: 8,
                  background: "var(--ce-elevated)",
                  border: activeBrandId === b.id ? "1px solid var(--ce-accent)" : "1px solid transparent",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                }}
              >
                <div>
                  <strong style={{ fontSize: 13 }}>{b.brand_name}</strong>{" "}
                  <span className="ce-badge">v{b.version_no}</span>
                  <div style={{ fontSize: 11, color: "var(--ce-muted)", marginTop: 4 }}>
                    Contrast: {b.contrast_ratio}:1 · Restricted: {b.dna.deterministicRules.lexicalRules.restrictedWords.join(", ") || "None"}
                  </div>
                </div>
                <button type="button" className="ce-btn" onClick={() => onSelectBrand(b.id)}>
                  {activeBrandId === b.id ? "Active" : "Use"}
                </button>
              </div>
            ))
          )}
        </div>

        <div className="ce-card" style={{ display: "grid", gap: 10 }}>
          <h2 style={{ margin: 0, fontSize: 16 }}>Deterministic Consistency Checker</h2>
          <input className="ce-input" value={testHeadline} onChange={(e) => setTestHeadline(e.target.value)} />
          <button className="ce-btn" type="button" disabled={busy || !activeBrandId} onClick={handleCheck}>
            Validate Copy Against BrandDNA
          </button>
          {validationResult && (
            <pre style={{ fontSize: 11, background: "var(--ce-elevated)", padding: 10, borderRadius: 8, overflowX: "auto", margin: 0 }}>
              {JSON.stringify(validationResult, null, 2)}
            </pre>
          )}
        </div>
      </div>
    </div>
  );
}

export function WritingStudioPanel({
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
  const [docs, setDocs] = useState<Array<{ id: string; title: string; doc_type: string; body: string; hooks: string[]; hashtags: string[]; generation_mode: string; compliance: Record<string, unknown> }>>([]);
  const [topic, setTopic] = useState("Automate Multi-Format Brand Campaigns at Zero Cloud Render Cost");
  const [objective, setObjective] = useState("Book enterprise demos with brand marketing leads");
  const [docType, setDocType] = useState("social_caption");
  const [mode, setMode] = useState("deterministic");
  const [ollamaUrl, setOllamaUrl] = useState("http://127.0.0.1:11434");
  const [geminiModel, setGeminiModel] = useState("gemini-2.5-flash");
  const [geminiKey, setGeminiKey] = useState("");
  const [byokUrl, setByokUrl] = useState("https://api.openai.com/v1");
  const [byokKey, setByokKey] = useState("");
  const [testResult, setTestResult] = useState<string>("");
  const [briefOut, setBriefOut] = useState<Record<string, unknown> | null>(null);
  const [editorMarkdown, setEditorMarkdown] = useState("# Launch Narrative\n\n## Core Value\nAutomate every channel with **BrandDNA governance**.\n\n- Zero manual re-formatting\n- Verified PNG / SVG / PDF / WebM outputs");
  const [editorTab, setEditorTab] = useState<"split" | "preview">("split");
  const [busy, setBusy] = useState(false);

  const load = async () => {
    try {
      const r = await client.listCopyDocs(workspaceId);
      setDocs(r.data || []);
    } catch (e) {
      onNotify((e as Error).message, true);
    }
  };

  useEffect(() => {
    if (workspaceId) load();
  }, [workspaceId]);

  const handleSaveProviders = async () => {
    if (!workspaceId) return;
    setBusy(true);
    try {
      await client.configureAiProviders({
        workspace_id: workspaceId,
        ollama_base_url: ollamaUrl,
        gemini_model: geminiModel,
        ...(geminiKey ? { gemini_api_key: geminiKey } : {}),
        byok_base_url: byokUrl,
        ...(byokKey ? { byok_api_key: byokKey } : {}),
      });
      setGeminiKey("");
      setByokKey("");
      onNotify("Saved session AI provider settings (credentials held in memory only).");
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleTestProvider = async () => {
    if (!workspaceId) return;
    setBusy(true);
    try {
      const r = await client.testAiProvider(workspaceId, mode);
      setTestResult(`${r.data.provider}: ${r.data.reachable ? "ONLINE" : "UNAVAILABLE"} (${r.data.latency_ms} ms) — ${r.data.detail}`);
      onNotify(r.data.detail, !r.data.reachable);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleGenBrief = async () => {
    if (!workspaceId) return;
    setBusy(true);
    try {
      const r = await client.generateCreativeBrief({
        workspace_id: workspaceId,
        brand_version_id: brandVersionId || undefined,
        product_name: topic.slice(0, 80),
        target_audience: "Enterprise Creative & Brand Ops Teams",
        goal: objective,
        mode,
        allow_deterministic_fallback: true,
      });
      setBriefOut(r.data);
      setEditorMarkdown(`# ${r.data.campaign_name}\n\n**Offer:** ${r.data.offer}\n\n**Objective:** ${r.data.objective}\n\n## Key Messages\n${(r.data.key_messages || []).map((m: string) => `- ${m}`).join("\n")}`);
      onNotify(`Creative brief synthesized (${r.data.generation_mode}).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      const res = await client.generateCopy({
        workspace_id: workspaceId,
        project_id: projectId || undefined,
        brand_version_id: brandVersionId || undefined,
        doc_type: docType,
        topic,
        objective,
        mode,
        persist: true,
      });
      await load();
      const firstDoc = res.data as unknown as { title?: string; body?: string; generation_mode: string };
      if (firstDoc.body) {
        setEditorMarkdown(`# ${firstDoc.title || topic}\n\n${firstDoc.body}`);
      }
      onNotify(`Saved copy document (${res.data.generation_mode}).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div className="ce-grid-2">
        <form className="ce-card" onSubmit={handleGenerate} style={{ display: "grid", gap: 12 }}>
          <h2 style={{ margin: 0, fontSize: 16 }}>Writing Studio & Creative Brief Synthesizer</h2>
          <div>
            <label className="ce-label">Content Type</label>
            <select className="ce-select" value={docType} onChange={(e) => setDocType(e.target.value)}>
              <option value="social_caption">Social Caption</option>
              <option value="ad_copy">Advertising Copy</option>
              <option value="email">Email Sequence</option>
              <option value="script">Short Video Script</option>
              <option value="blog_post">Blog Post (Markdown)</option>
              <option value="article">Long-Form Article (Markdown)</option>
            </select>
          </div>
          <div>
            <label className="ce-label">Topic / Product Hook</label>
            <textarea className="ce-textarea" rows={3} value={topic} onChange={(e) => setTopic(e.target.value)} required />
          </div>
          <div>
            <label className="ce-label">Campaign Objective</label>
            <input className="ce-input" value={objective} onChange={(e) => setObjective(e.target.value)} required />
          </div>
          <div>
            <label className="ce-label">Execution Provider Mode (Transparent Labeling)</label>
            <select className="ce-select" value={mode} onChange={(e) => setMode(e.target.value)}>
              <option value="deterministic">Deterministic Template Engine (PKR 0, Offline Safe)</option>
              <option value="ollama">Local Ollama LLM (Requires live local daemon)</option>
              <option value="byok">BYOK OpenAI-Compatible AI (Requires API key)</option>
              <option value="gemini">Google Gemini REST API (Requires API key)</option>
            </select>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
              Generate & Persist Copy
            </button>
            <button className="ce-btn" type="button" disabled={busy} onClick={handleGenBrief}>
              Synthesize Campaign Brief
            </button>
            <button className="ce-btn" type="button" disabled={busy} onClick={handleTestProvider}>
              Test Provider
            </button>
          </div>
          {testResult && <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>{testResult}</div>}
          {briefOut && (
            <pre style={{ fontSize: 11, background: "var(--ce-elevated)", padding: 8, borderRadius: 8, overflowX: "auto", margin: 0 }}>
              {JSON.stringify(briefOut, null, 2)}
            </pre>
          )}
        </form>

        <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
          <h2 style={{ margin: 0, fontSize: 16 }}>Saved Copy Documents ({docs.length})</h2>
          <div style={{ display: "grid", gap: 10, maxHeight: 340, overflowY: "auto" }}>
            {docs.map((d) => (
              <div key={d.id} style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", fontSize: 12 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                  <strong>{d.title}</strong>
                  <span className="ce-badge">{d.generation_mode}</span>
                </div>
                <p style={{ margin: "6px 0", whiteSpace: "pre-wrap" }}>{d.body}</p>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
                  <div style={{ fontSize: 11, color: d.compliance?.compliant === false ? "var(--ce-danger)" : "var(--ce-ok)" }}>
                    Brand Check: {d.compliance?.brand_checked ? (d.compliance?.compliant ? "Compliant" : "Violations Found") : "No Brand Attached"}
                  </div>
                  <div style={{ display: "flex", gap: 4 }}>
                    <button
                      type="button"
                      className="ce-btn"
                      style={{ padding: "2px 6px", fontSize: 10 }}
                      onClick={() => setEditorMarkdown(`# ${d.title}\n\n${d.body}`)}
                    >
                      Open in Editor
                    </button>
                    <button
                      type="button"
                      className="ce-btn"
                      style={{ padding: "2px 6px", fontSize: 10 }}
                      onClick={() => downloadTextArtifact(`${d.doc_type}_${d.id.slice(0, 6)}.md`, `# ${d.title}\n\n${d.body}\n`, "text/markdown")}
                    >
                      .MD
                    </button>
                    <button
                      type="button"
                      className="ce-btn"
                      style={{ padding: "2px 6px", fontSize: 10 }}
                      onClick={() => downloadTextArtifact(`${d.doc_type}_${d.id.slice(0, 6)}.txt`, `${d.title}\n\n${d.body}\n`, "text/plain")}
                    >
                      .TXT
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "grid", gap: 8 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <strong style={{ fontSize: 13 }}>Rich-Text Markdown Editor & Live Preview (`marked`)</strong>
              <div style={{ display: "flex", gap: 4 }}>
                <button type="button" className="ce-btn" style={{ padding: "2px 7px", fontSize: 11 }} onClick={() => setEditorMarkdown((m) => `${m}\n\n## Key Section`)}>+ H2</button>
                <button type="button" className="ce-btn" style={{ padding: "2px 7px", fontSize: 11 }} onClick={() => setEditorMarkdown((m) => `${m}\n**Highlight:** `)}>+ Bold</button>
                <button type="button" className="ce-btn" style={{ padding: "2px 7px", fontSize: 11 }} onClick={() => setEditorMarkdown((m) => `${m}\n- Action point`)}>+ List</button>
                <button type="button" className="ce-btn" style={{ padding: "2px 7px", fontSize: 11 }} onClick={() => setEditorTab(editorTab === "split" ? "preview" : "split")}>
                  {editorTab === "split" ? "Preview Only" : "Split View"}
                </button>
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: editorTab === "split" ? "1fr 1fr" : "1fr", gap: 8 }}>
              {editorTab === "split" && (
                <textarea
                  className="ce-textarea"
                  rows={7}
                  aria-label="Markdown Source Editor"
                  value={editorMarkdown}
                  onChange={(e) => setEditorMarkdown(e.target.value)}
                />
              )}
              <div
                data-testid="markdown-live-preview"
                style={{
                  padding: 10,
                  borderRadius: 8,
                  background: "var(--ce-elevated)",
                  border: "1px solid var(--ce-border)",
                  fontSize: 12,
                  maxHeight: 190,
                  overflowY: "auto",
                }}
                dangerouslySetInnerHTML={{ __html: renderSafeMarkdownHtml(editorMarkdown) }}
              />
            </div>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              <button
                type="button"
                className="ce-btn"
                style={{ fontSize: 11 }}
                onClick={() => downloadTextArtifact("creator_document.md", editorMarkdown, "text/markdown")}
              >
                Export Document (.MD)
              </button>
              <button
                type="button"
                className="ce-btn"
                style={{ fontSize: 11 }}
                onClick={() =>
                  downloadTextArtifact(
                    "creator_document.html",
                    `<!doctype html><html><body style="font-family:system-ui;max-width:740px;margin:40px auto;">${renderSafeMarkdownHtml(editorMarkdown)}</body></html>`,
                    "text/html"
                  )
                }
              >
                Export Rendered HTML (.HTML)
              </button>
            </div>
          </div>

          <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "grid", gap: 8 }}>
            <strong style={{ fontSize: 13 }}>AI Provider Settings (Session-Only, Zero Persistence)</strong>
            <div className="ce-grid-2">
              <div>
                <label className="ce-label">Ollama Base URL</label>
                <input className="ce-input" placeholder="http://127.0.0.1:11434" value={ollamaUrl} onChange={(e) => setOllamaUrl(e.target.value)} />
              </div>
              <div>
                <label className="ce-label">Google Gemini Model</label>
                <input className="ce-input" placeholder="gemini-2.5-flash" value={geminiModel} onChange={(e) => setGeminiModel(e.target.value)} />
              </div>
            </div>
            <div className="ce-grid-2">
              <div>
                <label className="ce-label">Session GEMINI_API_KEY</label>
                <input className="ce-input" type="password" placeholder="Optional GEMINI_API_KEY" value={geminiKey} onChange={(e) => setGeminiKey(e.target.value)} />
              </div>
              <div>
                <label className="ce-label">Session BYOK API Key</label>
                <input className="ce-input" type="password" placeholder="Optional OpenAI-Compatible Key" value={byokKey} onChange={(e) => setByokKey(e.target.value)} />
              </div>
            </div>
            <div className="ce-grid-2" style={{ alignItems: "end" }}>
              <div>
                <label className="ce-label">BYOK Base URL</label>
                <input className="ce-input" placeholder="https://api.openai.com/v1" value={byokUrl} onChange={(e) => setByokUrl(e.target.value)} />
              </div>
              <button type="button" className="ce-btn" disabled={busy} onClick={handleSaveProviders}>Apply Session Provider Config</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export function CampaignFactoryPanel({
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
  const [campaigns, setCampaigns] = useState<Array<{ id: string; name: string; status: string; deliverables: Array<{ id: string; channel: string; aspect_ratio: string; scene_id?: string; quality_score: number; quality_passed: boolean; headline: string }> }>>([]);
  const [name, setName] = useState("Q1 Clean-Room Launch");
  const [offer, setOffer] = useState("One-Click Multi-Format Brand Campaigns");
  const [objective, setObjective] = useState("Scale creative output with zero brand drift");
  const [channels, setChannels] = useState<string[]>(["instagram_feed", "tiktok", "linkedin"]);
  const [busy, setBusy] = useState(false);

  const load = async () => {
    try {
      const r = await client.listCampaigns(workspaceId);
      setCampaigns(r.data || []);
    } catch (e) {
      onNotify((e as Error).message, true);
    }
  };

  useEffect(() => {
    if (workspaceId) load();
  }, [workspaceId]);

  const toggleChannel = (ch: string) => {
    setChannels((prev) => (prev.includes(ch) ? prev.filter((x) => x !== ch) : [...prev, ch]));
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (channels.length === 0) return onNotify("Select at least one channel.", true);
    setBusy(true);
    try {
      const res = await client.createCampaign({
        workspace_id: workspaceId,
        project_id: projectId || undefined,
        brand_version_id: brandVersionId || undefined,
        name,
        offer,
        objective,
        channels,
      });
      await load();
      onNotify(`Generated campaign "${res.data.name}" with ${res.data.deliverables.length} multi-format deliverables.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleExportZip = async (campaignId: string) => {
    setBusy(true);
    try {
      const res = await client.exportCampaignZip(campaignId);
      const blob = await client.fetchBinary(res.data.download_url);
      const href = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = href;
      a.download = res.data.file_name;
      a.click();
      URL.revokeObjectURL(href);
      onNotify(`Exported verified Campaign ZIP (${(res.data.file_size_bytes / 1024).toFixed(1)} KB).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="ce-grid-2">
      <form className="ce-card" onSubmit={handleGenerate} style={{ display: "grid", gap: 12 }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>One-Click Campaign Factory</h2>
        <div>
          <label className="ce-label">Campaign Name</label>
          <input className="ce-input" value={name} onChange={(e) => setName(e.target.value)} required />
        </div>
        <div>
          <label className="ce-label">Core Headline / Offer</label>
          <input className="ce-input" value={offer} onChange={(e) => setOffer(e.target.value)} required />
        </div>
        <div>
          <label className="ce-label">Objective</label>
          <input className="ce-input" value={objective} onChange={(e) => setObjective(e.target.value)} required />
        </div>
        <div>
          <label className="ce-label">Target Formats & Channels</label>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            {["instagram_feed", "instagram_story", "tiktok", "youtube_shorts", "linkedin", "facebook_feed"].map((ch) => (
              <label key={ch} style={{ fontSize: 12, padding: "4px 8px", borderRadius: 6, background: "var(--ce-elevated)" }}>
                <input type="checkbox" checked={channels.includes(ch)} onChange={() => toggleChannel(ch)} /> {ch}
              </label>
            ))}
          </div>
        </div>
        <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
          Generate Multi-Format Deliverables
        </button>
      </form>

      <div className="ce-card" style={{ display: "grid", gap: 12 }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Persisted Campaigns ({campaigns.length})</h2>
        <div style={{ display: "grid", gap: 12, maxHeight: 460, overflowY: "auto" }}>
          {campaigns.map((c) => (
            <div key={c.id} style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", display: "grid", gap: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong>{c.name}</strong>
                <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "4px 10px", fontSize: 11 }} disabled={busy} onClick={() => handleExportZip(c.id)}>
                  Export Campaign ZIP
                </button>
              </div>
              {c.deliverables.map((d) => (
                <div key={d.id} style={{ fontSize: 12, display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, paddingTop: 6, borderTop: "1px solid var(--ce-border)" }}>
                  <span>
                    <strong>{d.channel}</strong> ({d.aspect_ratio}) · QG: {d.quality_score}/100
                  </span>
                  {d.scene_id && (
                    <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 11 }} onClick={() => onOpenScene(d.scene_id!)}>
                      Edit Scene
                    </button>
                  )}
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export function AssetsAudioVideoPanel({
  client,
  workspaceId,
  projectId,
  assets,
  onRefreshAssets,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  assets: Array<{ id: string; file_name: string; mime_type: string; file_size_bytes: number; width?: number; height?: number; duration_seconds?: number; status: string }>;
  onRefreshAssets: () => Promise<void>;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [selectedAssetId, setSelectedAssetId] = useState("");
  const [gainDb, setGainDb] = useState(3);
  const [highpassHz, setHighpassHz] = useState(80);
  const [fadeInSec, setFadeInSec] = useState(0.5);
  const [fadeOutSec, setFadeOutSec] = useState(0.5);
  const [waveformPeaks, setWaveformPeaks] = useState<number[]>([]);
  const [waveformMeta, setWaveformMeta] = useState<{ duration: number; peakDb: number } | null>(null);
  const [audioPreviewUrl, setAudioPreviewUrl] = useState<string>("");

  const [videoAspectRatio, setVideoAspectRatio] = useState("9:16");
  const [videoTrimStart, setVideoTrimStart] = useState(0);
  const [videoTrimEnd, setVideoTrimEnd] = useState(3);
  const [videoOverlayText, setVideoOverlayText] = useState("Creator Engine Render");
  const [videoOverlayImageAssetId, setVideoOverlayImageAssetId] = useState("");
  const [videoAudioAssetId, setVideoAudioAssetId] = useState("");
  const [videoContainer, setVideoContainer] = useState("webm");
  const [transitionStyle, setTransitionStyle] = useState("fade");
  const [timelineClips, setTimelineClips] = useState<TimelineClipItem[]>([]);
  const [videoPreviewUrl, setVideoPreviewUrl] = useState<string>("");
  const [videoOutputName, setVideoOutputName] = useState<string>("");
  const [busy, setBusy] = useState(false);
  const [stockKind, setStockKind] = useState<"all" | "image" | "svg" | "audio">("all");
  const [stockItems, setStockItems] = useState<Array<{ id: string; title: string; kind: string; category: string; mime_type: string; file_name: string; license: string }>>([]);

  React.useEffect(() => {
    client.listStockMedia(stockKind).then((r) => setStockItems(r.data || [])).catch(() => {});
  }, [stockKind]);

  const handleImportStock = async (stockId: string) => {
    if (!workspaceId) return;
    setBusy(true);
    try {
      const res = await client.importStockMedia(stockId, workspaceId, projectId || undefined);
      await onRefreshAssets();
      setSelectedAssetId(res.data.id);
      if (res.data.mime_type.startsWith("audio/")) {
        setVideoAudioAssetId(res.data.id);
      }
      onNotify(`Imported stock asset "${res.data.file_name}" into project assets.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const selectedAssetObj = assets.find((a) => a.id === selectedAssetId);

  const addClipToTimeline = () => {
    if (!selectedAssetId) return;
    const item: TimelineClipItem = {
      id: `clip_${Math.random().toString(36).slice(2, 7)}`,
      media_asset_id: selectedAssetId,
      label: selectedAssetObj?.file_name || "Clip",
      start_sec: videoTrimStart,
      end_sec: Math.max(videoTrimStart + 0.5, videoTrimEnd),
      speed: 1.0,
    };
    setTimelineClips((prev) => [...prev, item]);
    onNotify(`Added "${item.label}" to multi-clip timeline.`);
  };

  const handleLoadWaveform = async () => {
    if (!selectedAssetId) return;
    setBusy(true);
    try {
      const res = await client.getAudioWaveform(selectedAssetId, 96);
      setWaveformPeaks(res.data.peaks || []);
      setWaveformMeta({ duration: res.data.duration_seconds, peakDb: res.data.peak_dbfs });
      onNotify(`Extracted ${res.data.peaks.length} real PCM waveform bins (${res.data.duration_seconds}s).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleComposeVideo = async () => {
    const activeClips =
      timelineClips.length > 0
        ? timelineClips.map((c) => ({
            media_asset_id: c.media_asset_id,
            start_sec: c.start_sec,
            end_sec: c.end_sec,
            speed: c.speed,
          }))
        : selectedAssetId
        ? [
            {
              media_asset_id: selectedAssetId,
              start_sec: videoTrimStart,
              end_sec: videoTrimEnd > videoTrimStart ? videoTrimEnd : undefined,
              speed: 1.0,
            },
          ]
        : [];
    if (activeClips.length === 0) return;
    setBusy(true);
    try {
      const res = await client.composeVideoTimeline({
        workspace_id: workspaceId,
        project_id: projectId || undefined,
        clips: activeClips,
        aspect_ratio: videoAspectRatio,
        container: videoContainer,
        transition_style: transitionStyle,
        overlay_text: videoOverlayText || undefined,
        overlay_image_asset_id: videoOverlayImageAssetId || undefined,
        audio_asset_id: videoAudioAssetId || undefined,
      });
      const blob = await client.fetchBinary(res.data.download_url);
      if (videoPreviewUrl) URL.revokeObjectURL(videoPreviewUrl);
      const href = URL.createObjectURL(blob);
      setVideoPreviewUrl(href);
      setVideoOutputName(res.data.file_name);
      onNotify(`Composed ${res.data.aspect_ratio} ${res.data.container.toUpperCase()} (${(res.data.file_size_bytes / 1024).toFixed(1)} KB).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleUploadAsset = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusy(true);
    try {
      const lower = file.name.toLowerCase();
      if (lower.endsWith(".mp4") || lower.endsWith(".webm") || lower.endsWith(".mov")) {
        await client.uploadVideo(workspaceId, file, projectId || undefined);
      } else {
        await client.uploadCreativeAsset(workspaceId, file, projectId || undefined);
      }
      await onRefreshAssets();
      onNotify(`Uploaded "${file.name}".`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleAudioProcess = async () => {
    if (!selectedAssetId) return;
    setBusy(true);
    try {
      const res = await client.processAudioWav({
        workspace_id: workspaceId,
        media_asset_id: selectedAssetId,
        gain_db: gainDb,
        highpass_hz: highpassHz,
        fade_in_sec: fadeInSec,
        fade_out_sec: fadeOutSec,
        normalize: true,
      });
      const blob = await client.fetchBinary(res.data.download_url);
      if (audioPreviewUrl) URL.revokeObjectURL(audioPreviewUrl);
      const href = URL.createObjectURL(blob);
      setAudioPreviewUrl(href);
      const a = document.createElement("a");
      a.href = href;
      a.download = res.data.file_name;
      a.click();
      onNotify(`Processed WAV (${res.data.duration_seconds}s, ${res.data.sample_rate}Hz).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="ce-grid-2">
      <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Asset Library ({assets.length})</h2>
        <div>
          <label className="ce-label">Upload Image (PNG/JPEG/WEBP), Audio (WAV/MP3/OGG), or Video (MP4/WEBM)</label>
          <input className="ce-input" type="file" disabled={busy} onChange={handleUploadAsset} />
        </div>
        <div style={{ display: "grid", gap: 8, maxHeight: 240, overflowY: "auto" }}>
          {assets.map((a) => (
            <div key={a.id} style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", fontSize: 12, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <strong>{a.file_name}</strong>
                <div style={{ color: "var(--ce-muted)", fontSize: 11 }}>
                  {a.mime_type} · {(a.file_size_bytes / 1024).toFixed(1)} KB · status: {a.status}
                </div>
              </div>
              <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={() => setSelectedAssetId(a.id)}>
                {selectedAssetId === a.id ? "Selected" : "Select"}
              </button>
            </div>
          ))}
        </div>

        <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 12, display: "grid", gap: 8 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <strong style={{ fontSize: 13 }}>Built-In Clean-Room Stock Library (CC0 / Original)</strong>
            <div style={{ display: "flex", gap: 4 }}>
              {(["all", "image", "svg", "audio"] as const).map((k) => (
                <button
                  key={k}
                  type="button"
                  className={stockKind === k ? "ce-btn ce-btn-primary" : "ce-btn"}
                  style={{ padding: "3px 8px", fontSize: 10.5 }}
                  onClick={() => setStockKind(k)}
                >
                  {k.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
          <div style={{ display: "grid", gap: 6, maxHeight: 250, overflowY: "auto" }}>
            {stockItems.map((st) => (
              <div
                key={st.id}
                style={{
                  padding: 8,
                  borderRadius: 8,
                  background: "var(--ce-elevated)",
                  border: "1px solid var(--ce-border)",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: 8,
                  fontSize: 11.5,
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 8, minWidth: 0 }}>
                  {st.kind !== "audio" ? (
                    <img
                      src={client.getStockPreviewUrl(st.id)}
                      alt={st.title}
                      style={{ width: 40, height: 28, objectFit: "cover", borderRadius: 4, background: "#0B1220", flexShrink: 0 }}
                    />
                  ) : (
                    <span className="ce-badge ce-badge-cyan" style={{ fontSize: 9.5 }}>WAV</span>
                  )}
                  <div style={{ minWidth: 0 }}>
                    <div style={{ fontWeight: 600, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{st.title}</div>
                    <div style={{ fontSize: 10.5, color: "var(--ce-muted)" }}>{st.category} · {st.license}</div>
                  </div>
                </div>
                <button
                  type="button"
                  className="ce-btn"
                  style={{ padding: "4px 8px", fontSize: 10.5, flexShrink: 0 }}
                  disabled={busy}
                  onClick={() => handleImportStock(st.id)}
                >
                  + Import
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="ce-card" style={{ display: "grid", gap: 12 }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Audio Studio (FFmpeg WAV Mastering)</h2>
        <div>
          <label className="ce-label">Source Audio / Video Asset</label>
          <select className="ce-select" value={selectedAssetId} onChange={(e) => setSelectedAssetId(e.target.value)}>
            <option value="">-- Select Audio / Video Asset --</option>
            {assets
              .filter((a) => a.mime_type.startsWith("audio/") || a.mime_type.startsWith("video/") || /\.(wav|mp3|ogg|mp4|webm|mov)$/i.test(a.file_name))
              .map((a) => (
                <option key={a.id} value={a.id}>
                  {a.file_name} ({a.mime_type})
                </option>
              ))}
          </select>
        </div>
        <div style={{ display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
          <span style={{ fontSize: 11, color: "var(--ce-muted)" }}>Presets:</span>
          {[
            { label: "Broadcast Voice", gain: 4, hp: 100, fi: 0.2, fo: 0.3 },
            { label: "Podcast Warmth", gain: 2, hp: 75, fi: 0.4, fo: 0.5 },
            { label: "Social Punch", gain: 6, hp: 120, fi: 0.1, fo: 0.2 },
            { label: "Ambient Bed", gain: -6, hp: 60, fi: 0.8, fo: 1.0 },
          ].map((pr) => (
            <button
              key={pr.label}
              type="button"
              className="ce-btn"
              style={{ padding: "3px 8px", fontSize: 10.5 }}
              onClick={() => {
                setGainDb(pr.gain);
                setHighpassHz(pr.hp);
                setFadeInSec(pr.fi);
                setFadeOutSec(pr.fo);
              }}
            >
              {pr.label}
            </button>
          ))}
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
          <div>
            <label className="ce-label">Gain (dB)</label>
            <input className="ce-input" type="number" min={-30} max={24} value={gainDb} onChange={(e) => setGainDb(Number(e.target.value))} />
          </div>
          <div>
            <label className="ce-label">Noise High-Pass (Hz)</label>
            <input className="ce-input" type="number" min={0} max={1000} value={highpassHz} onChange={(e) => setHighpassHz(Number(e.target.value))} />
          </div>
          <div>
            <label className="ce-label">Fade-In (s)</label>
            <input className="ce-input" type="number" step="0.1" min={0} max={15} value={fadeInSec} onChange={(e) => setFadeInSec(Number(e.target.value))} />
          </div>
          <div>
            <label className="ce-label">Fade-Out (s)</label>
            <input className="ce-input" type="number" step="0.1" min={0} max={15} value={fadeOutSec} onChange={(e) => setFadeOutSec(Number(e.target.value))} />
          </div>
        </div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button className="ce-btn" type="button" disabled={busy || !selectedAssetId} onClick={handleLoadWaveform}>
            Analyze Waveform
          </button>
          <button className="ce-btn ce-btn-primary" type="button" disabled={busy || !selectedAssetId} onClick={handleAudioProcess}>
            Process & Download WAV
          </button>
        </div>
        {waveformPeaks.length > 0 && (
          <div style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", display: "grid", gap: 6 }}>
            <div style={{ fontSize: 11, color: "var(--ce-muted)", display: "flex", justifyContent: "space-between" }}>
              <span>PCM Waveform Envelope ({waveformPeaks.length} bins)</span>
              {waveformMeta && <span>{waveformMeta.duration}s · Peak {waveformMeta.peakDb} dBFS</span>}
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 2, height: 52 }}>
              {waveformPeaks.map((pk, idx) => (
                <div
                  key={idx}
                  style={{
                    flex: 1,
                    height: `${Math.max(8, Math.round(pk * 100))}%`,
                    background: "var(--ce-accent)",
                    borderRadius: 2,
                  }}
                />
              ))}
            </div>
          </div>
        )}
        {audioPreviewUrl && <audio controls src={audioPreviewUrl} style={{ width: "100%" }} />}

        <WaveSurferPanel
          client={client}
          workspaceId={workspaceId}
          projectId={projectId}
          assetId={selectedAssetId}
          assetName={selectedAssetObj?.file_name}
          trimStart={videoTrimStart}
          trimEnd={videoTrimEnd}
          onRegionChange={(s, e) => {
            setVideoTrimStart(s);
            setVideoTrimEnd(e);
          }}
          onUploadedVoiceAsset={async (newId) => {
            await onRefreshAssets();
            setSelectedAssetId(newId);
            setVideoAudioAssetId(newId);
          }}
          onNotify={onNotify}
        />

        <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 12, display: "grid", gap: 10 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 6 }}>
            <h3 style={{ margin: 0, fontSize: 15 }}>Multi-Clip Video Timeline Studio</h3>
            <div style={{ display: "flex", gap: 6 }}>
              <button type="button" className="ce-btn" style={{ padding: "4px 9px", fontSize: 11 }} disabled={!selectedAssetId} onClick={addClipToTimeline}>
                + Add Clip to Timeline
              </button>
              {timelineClips.length > 0 && (
                <button type="button" className="ce-btn" style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setTimelineClips([])}>
                  Clear ({computeTimelineDurationSec(timelineClips)}s)
                </button>
              )}
            </div>
          </div>

          {timelineClips.length > 0 && (
            <div style={{ display: "grid", gap: 6, padding: 8, borderRadius: 8, background: "var(--ce-elevated)" }}>
              <div style={{ fontSize: 11, color: "var(--ce-muted)", display: "flex", justifyContent: "space-between" }}>
                <span>Timeline Track ({timelineClips.length} clip(s))</span>
                <span>Estimated Output: {computeTimelineDurationSec(timelineClips)}s</span>
              </div>
              {timelineClips.map((c, idx) => (
                <div key={c.id} style={{ display: "flex", gap: 6, alignItems: "center", fontSize: 11, flexWrap: "wrap" }}>
                  <span className="ce-badge">#{idx + 1}</span>
                  <strong style={{ minWidth: 90 }}>{c.label}</strong>
                  <span>{c.start_sec}s–{c.end_sec}s</span>
                  <select
                    className="ce-select"
                    style={{ width: 80, padding: "2px 6px", fontSize: 11 }}
                    value={c.speed}
                    onChange={(e) =>
                      setTimelineClips((prev) =>
                        prev.map((item) => (item.id === c.id ? { ...item, speed: Number(e.target.value) } : item))
                      )
                    }
                  >
                    <option value={0.5}>0.5x</option>
                    <option value={1}>1.0x</option>
                    <option value={1.5}>1.5x</option>
                    <option value={2}>2.0x</option>
                  </select>
                  <button
                    type="button"
                    className="ce-btn"
                    style={{ padding: "2px 6px", fontSize: 10 }}
                    onClick={() => setTimelineClips((prev) => splitClipAtPlayhead(prev, c.id, (c.start_sec + c.end_sec) / 2))}
                  >
                    Split
                  </button>
                  <button
                    type="button"
                    className="ce-btn"
                    style={{ padding: "2px 6px", fontSize: 10 }}
                    onClick={() => setTimelineClips((prev) => prev.filter((item) => item.id !== c.id))}
                  >
                    Remove
                  </button>
                </div>
              ))}
            </div>
          )}

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8 }}>
            <div>
              <label className="ce-label">Aspect Ratio</label>
              <select className="ce-select" value={videoAspectRatio} onChange={(e) => setVideoAspectRatio(e.target.value)}>
                <option value="9:16">9:16 Vertical (720x1280)</option>
                <option value="16:9">16:9 Landscape (1280x720)</option>
                <option value="1:1">1:1 Square (720x720)</option>
                <option value="4:5">4:5 Portrait (720x900)</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Format</label>
              <select className="ce-select" value={videoContainer} onChange={(e) => setVideoContainer(e.target.value)}>
                <option value="webm">WebM (VP9, Royalty-Free)</option>
                <option value="mp4">MP4 (Configured Codec)</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Clip Transition</label>
              <select className="ce-select" value={transitionStyle} onChange={(e) => setTransitionStyle(e.target.value)}>
                <option value="fade">Crossfade</option>
                <option value="wipeleft">Wipe Left</option>
                <option value="wiperight">Wipe Right</option>
                <option value="wipeup">Wipe Up</option>
                <option value="slideleft">Slide Left</option>
                <option value="slideright">Slide Right</option>
                <option value="circleopen">Circle Open</option>
                <option value="dissolve">Dissolve</option>
                <option value="radial">Radial Wipe</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Trim Start (s)</label>
              <input className="ce-input" type="number" step="0.5" min={0} value={videoTrimStart} onChange={(e) => setVideoTrimStart(Number(e.target.value))} />
            </div>
            <div>
              <label className="ce-label">Trim End (s)</label>
              <input className="ce-input" type="number" step="0.5" min={0.5} value={videoTrimEnd} onChange={(e) => setVideoTrimEnd(Number(e.target.value))} />
            </div>
          </div>
          <div>
            <label className="ce-label">Text Overlay Badge</label>
            <input className="ce-input" value={videoOverlayText} onChange={(e) => setVideoOverlayText(e.target.value)} />
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            <div>
              <label className="ce-label">Image Overlay (Optional)</label>
              <select className="ce-select" value={videoOverlayImageAssetId} onChange={(e) => setVideoOverlayImageAssetId(e.target.value)}>
                <option value="">-- None --</option>
                {assets
                  .filter((a) => a.mime_type.startsWith("image/"))
                  .map((a) => (
                    <option key={a.id} value={a.id}>{a.file_name}</option>
                  ))}
              </select>
            </div>
            <div>
              <label className="ce-label">Audio Track (Optional)</label>
              <select className="ce-select" value={videoAudioAssetId} onChange={(e) => setVideoAudioAssetId(e.target.value)}>
                <option value="">-- Muted (-an) --</option>
                {assets
                  .filter((a) => a.mime_type.startsWith("audio/"))
                  .map((a) => (
                    <option key={a.id} value={a.id}>{a.file_name}</option>
                  ))}
              </select>
            </div>
          </div>
          <button className="ce-btn ce-btn-primary" type="button" disabled={busy || (!selectedAssetId && timelineClips.length === 0)} onClick={handleComposeVideo}>
            Render Video Timeline Export
          </button>
          {videoPreviewUrl && (
            <div style={{ display: "grid", gap: 6 }}>
              <video controls src={videoPreviewUrl} style={{ width: "100%", maxHeight: 240, borderRadius: 8 }} />
              <a className="ce-btn" href={videoPreviewUrl} download={videoOutputName || "timeline.webm"}>
                Download {videoOutputName || "Composed Video"}
              </a>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export function ReviewApprovalPanel({
  client,
  workspaceId,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [reviews, setReviews] = useState<Array<{ id: string; title: string; token_prefix: string; decision?: string; decided_by_name?: string; comments: Array<{ id: string; author_name: string; body: string }> }>>([]);
  const [title, setTitle] = useState("Q1 Launch Creative Sign-Off");
  const [commentText, setCommentText] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);

  const load = async () => {
    try {
      const r = await client.listReviews(workspaceId);
      setReviews(r.data || []);
    } catch (e) {
      onNotify((e as Error).message, true);
    }
  };

  useEffect(() => {
    if (workspaceId) load();
  }, [workspaceId]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      const res = await client.createReview({ workspace_id: workspaceId, title });
      await load();
      onNotify(`Review created (${res.data.title}).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="ce-grid-2">
      <form className="ce-card" onSubmit={handleCreate} style={{ display: "grid", gap: 12, alignContent: "start" }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Create Approval Review</h2>
        <input className="ce-input" value={title} onChange={(e) => setTitle(e.target.value)} required />
        <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
          + Create Review Request (Hashed Token)
        </button>
      </form>

      <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Review Queue ({reviews.length})</h2>
        {reviews.length === 0 && (
          <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>No review requests created yet. Submit a scene or campaign review on the left.</div>
        )}
        {reviews.map((r) => (
          <div key={r.id} style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", display: "grid", gap: 8 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong>{r.title}</strong>
              <span className={`ce-badge ${r.decision === "approved" ? "ce-badge-ok" : r.decision ? "ce-badge-warn" : ""}`}>
                {r.decision || "pending_review"}
              </span>
            </div>
            <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>Token prefix: {r.token_prefix}</div>
            {r.comments.map((c) => (
              <div key={c.id} style={{ fontSize: 12, padding: 6, borderRadius: 6, background: "var(--ce-surface)" }}>
                <strong>{c.author_name}:</strong> {c.body}
              </div>
            ))}
            {!r.decision && (
              <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                <input
                  className="ce-input"
                  style={{ flex: "1 1 200px", minWidth: 0 }}
                  placeholder="Add review comment..."
                  value={commentText[r.id] || ""}
                  onChange={(e) => setCommentText((p) => ({ ...p, [r.id]: e.target.value }))}
                />
                <button
                  type="button"
                  className="ce-btn"
                  onClick={() =>
                    client.addReviewComment(r.id, commentText[r.id] || "Looks solid.").then(() => load())
                  }
                >
                  Comment
                </button>
                <button
                  type="button"
                  className="ce-btn ce-btn-primary"
                  onClick={() => client.decideReview(r.id, "approved").then(() => load())}
                >
                  Approve
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
