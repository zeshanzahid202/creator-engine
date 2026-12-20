import React, { useEffect, useState } from "react";
import { marked } from "marked";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import type { BrandDNAV1 } from "@creator-engine/brand-engine";
import { computeTimelineDurationSec, splitClipAtPlayhead, type TimelineClipItem } from "@creator-engine/scene-engine";
import { WaveSurferPanel } from "./WaveSurferPanel";
import { TWELVE_INDUSTRY_BRANDS } from "./IndustryEcosystemData";
import { InspectorTabs, WorkspaceHeaderBar } from "./WorkspaceFramework";
import { StudioThreeColumnDock } from "./StudioThreeColumnDock";

import { sanitizeRenderedHtml } from "../utils/security";

function renderSafeMarkdownHtml(markdownText: string): string {
  const rawHtml = marked.parse(markdownText || "", { async: false }) as string;
  return sanitizeRenderedHtml(rawHtml);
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
  const [brandName, setBrandName] = useState("Maison Luxe Atelier");
  const [primary, setPrimary] = useState("#1D4ED8");
  const [accent, setAccent] = useState("#96743D");
  const [bgHex, setBgHex] = useState("#151412");
  const [textHex, setTextHex] = useState("#FAF8F4");
  const [restrictedCsv, setRestrictedCsv] = useState("guaranteed, miracle, free forever");
  const [maxWords, setMaxWords] = useState(12);
  const [voiceTone, setVoiceTone] = useState("authoritative");
  const [testHeadline, setTestHeadline] = useState("Guaranteed growth without limits");
  const [validationResult, setValidationResult] = useState<Record<string, unknown> | null>(null);
  const [busy, setBusy] = useState(false);

  const applyIndustryPreset = (specId: string) => {
    const spec = TWELVE_INDUSTRY_BRANDS.find((b) => b.id === specId);
    if (!spec) return;
    setBrandName(`${spec.brandName} (${spec.industryLabel})`);
    setPrimary(spec.palette.primary);
    setAccent(spec.palette.accent);
    setBgHex(spec.palette.background);
    setTextHex(spec.palette.text_primary);
    setRestrictedCsv(spec.restrictedWords.join(", "));
    setVoiceTone(spec.voiceTone);
    onNotify(`Loaded "${spec.brandName}" (${spec.industryLabel}) tokens into BrandDNA editor.`);
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      const res = await client.createBrand({
        workspace_id: workspaceId,
        brand_name: brandName,
        palette: {
          primary,
          secondary: "#23221E",
          accent,
          background: bgHex,
          surface: "#191816",
          text_primary: textHex,
          text_inverse: "#151412",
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
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="BrandDNA Studio — Identity & Deterministic Governance"
        paradigm="8. BrandDNA Studio"
        subtitle="Define palettes, WCAG contrast minimums, typography hierarchies, and forbidden claim rules."
      />
      <div className="ce-grid-2">
        <form className="ce-card" onSubmit={handleCreate} style={{ display: "grid", gap: 12 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Create BrandDNA v1.0 Profile</h2>
            <select
              className="ce-select"
              style={{ width: 210, fontSize: 11.5 }}
              aria-label="Seed from Industry Brand"
              defaultValue=""
              onChange={(e) => applyIndustryPreset(e.target.value)}
            >
              <option value="" disabled>Seed 12-Industry Kit...</option>
              {TWELVE_INDUSTRY_BRANDS.map((b) => (
                <option key={b.id} value={b.id}>{b.brandName} ({b.industryLabel})</option>
              ))}
            </select>
          </div>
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
            <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Saved Brands ({brands.length})</h2>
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
                    gap: 8,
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
            <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Deterministic Consistency Checker</h2>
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
  const [rightTab, setRightTab] = useState<"docs" | "providers">("docs");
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
      <WorkspaceHeaderBar
        title="Writing Studio — Document Authoring & AI Provider Governance"
        paradigm="6. Writing Studio"
        subtitle="Document-first Markdown authoring (`marked`), brand compliance checks, and transparent AI routing."
        exportLabel="Export .MD"
        onOpenExport={() => downloadTextArtifact("creator_document.md", editorMarkdown, "text/markdown")}
      />

      <StudioThreeColumnDock
        leftSize="27%"
        rightSize="28%"
        left={
          <form className="ce-card" onSubmit={handleGenerate} style={{ display: "grid", gap: 11 }}>
            <strong style={{ fontSize: 13 }}>Brief &amp; Copy Synthesizer</strong>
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
              <label className="ce-label">Provider Mode</label>
              <select className="ce-select" value={mode} onChange={(e) => setMode(e.target.value)}>
                <option value="deterministic">Deterministic Template (PKR 0, Offline)</option>
                <option value="auto">Unified Vault Auto-Route (Recommended)</option>
                <option value="groq">Groq Cloud API (Vault)</option>
                <option value="gemini">Google Gemini API (Vault / Session)</option>
                <option value="openrouter">OpenRouter Free/Configured (Vault)</option>
                <option value="huggingface">Hugging Face Inference (Vault)</option>
                <option value="ollama">Local Ollama LLM (11434)</option>
                <option value="byok">BYOK OpenAI-Compatible API</option>
              </select>
            </div>
            <div style={{ display: "grid", gap: 6 }}>
              <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
                Generate &amp; Persist Copy
              </button>
              <div style={{ display: "flex", gap: 6 }}>
                <button className="ce-btn" style={{ flex: 1 }} type="button" disabled={busy} onClick={handleGenBrief}>
                  Brief JSON
                </button>
                <button className="ce-btn" style={{ flex: 1 }} type="button" disabled={busy} onClick={handleTestProvider}>
                  Test Provider
                </button>
              </div>
            </div>
            {testResult && <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>{testResult}</div>}
            {briefOut && (
              <pre style={{ fontSize: 10.5, background: "var(--ce-elevated)", padding: 8, borderRadius: 8, overflowX: "auto", margin: 0 }}>
                {JSON.stringify(briefOut, null, 2)}
              </pre>
            )}
          </form>
        }
        center={
          <div className="ce-card" style={{ display: "grid", gap: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <strong style={{ fontSize: 13.5 }}>Document Manuscript &amp; Live Render</strong>
              <div style={{ display: "flex", gap: 4 }}>
                <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 11 }} onClick={() => setEditorMarkdown((m) => `${m}\n\n## Key Section`)}>+ H2</button>
                <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 11 }} onClick={() => setEditorMarkdown((m) => `${m}\n**Highlight:** `)}>+ Bold</button>
                <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 11 }} onClick={() => setEditorMarkdown((m) => `${m}\n- Action point`)}>+ List</button>
                <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 11 }} onClick={() => setEditorTab(editorTab === "split" ? "preview" : "split")}>
                  {editorTab === "split" ? "Preview Only" : "Split View"}
                </button>
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: editorTab === "split" ? "1fr 1fr" : "1fr", gap: 10 }}>
              {editorTab === "split" && (
                <textarea
                  className="ce-textarea"
                  rows={16}
                  aria-label="Markdown Source Editor"
                  value={editorMarkdown}
                  onChange={(e) => setEditorMarkdown(e.target.value)}
                />
              )}
              <div
                data-testid="markdown-live-preview"
                style={{
                  padding: 14,
                  borderRadius: 8,
                  background: "var(--ce-chrome)",
                  border: "1px solid var(--ce-border)",
                  fontSize: 13,
                  lineHeight: 1.55,
                  minHeight: 300,
                  maxHeight: 420,
                  overflowY: "auto",
                }}
                dangerouslySetInnerHTML={{ __html: renderSafeMarkdownHtml(editorMarkdown) }}
              />
            </div>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              <button type="button" className="ce-btn" style={{ fontSize: 11.5 }} onClick={() => downloadTextArtifact("creator_document.md", editorMarkdown, "text/markdown")}>
                Export Document (.MD)
              </button>
              <button
                type="button"
                className="ce-btn"
                style={{ fontSize: 11.5 }}
                onClick={() =>
                  downloadTextArtifact(
                    "creator_document.html",
                    `<!doctype html><html><body style="font-family:Georgia,serif;max-width:740px;margin:40px auto;line-height:1.6;">${renderSafeMarkdownHtml(editorMarkdown)}</body></html>`,
                    "text/html"
                  )
                }
              >
                Export HTML Proof (.HTML)
              </button>
            </div>
          </div>
        }
        right={
          <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
            <InspectorTabs
              tabs={[
                { id: "docs", label: `Documents (${docs.length})` },
                { id: "providers", label: "AI Providers" },
              ]}
              active={rightTab}
              onChange={setRightTab}
            />
            {rightTab === "docs" ? (
              <div style={{ display: "grid", gap: 10, maxHeight: 440, overflowY: "auto" }}>
                {docs.map((d) => (
                  <div key={d.id} style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", fontSize: 12, display: "grid", gap: 6 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
                      <strong>{d.title}</strong>
                      <span className="ce-badge">{d.generation_mode}</span>
                    </div>
                    <p style={{ margin: 0, fontSize: 11.5, color: "var(--ce-muted)", whiteSpace: "pre-wrap" }}>{d.body.slice(0, 140)}{d.body.length > 140 ? "..." : ""}</p>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 4 }}>
                      <span style={{ fontSize: 10.5, color: d.compliance?.compliant === false ? "var(--ce-danger)" : "var(--ce-ok)" }}>
                        {d.compliance?.brand_checked ? (d.compliance?.compliant ? "BrandDNA Pass" : "Violations") : "Unchecked"}
                      </span>
                      <div style={{ display: "flex", gap: 4 }}>
                        <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => setEditorMarkdown(`# ${d.title}\n\n${d.body}`)}>
                          Open
                        </button>
                        <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => downloadTextArtifact(`${d.doc_type}_${d.id.slice(0, 6)}.md`, `# ${d.title}\n\n${d.body}\n`, "text/markdown")}>
                          .MD
                        </button>
                        <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => downloadTextArtifact(`${d.doc_type}_${d.id.slice(0, 6)}.txt`, `${d.title}\n\n${d.body}\n`, "text/plain")}>
                          .TXT
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ display: "grid", gap: 10 }}>
                <div className="ce-banner-info" style={{ fontSize: 11.5 }}>
                  Encrypted API credentials for Gemini, Groq, OpenRouter, Hugging Face &amp; Ollama are managed centrally in <strong>16. Providers &amp; Vault</strong>. Fields below apply temporary in-memory session overrides only.
                </div>
                <div>
                  <label className="ce-label">Ollama Base URL</label>
                  <input className="ce-input" placeholder="http://127.0.0.1:11434" value={ollamaUrl} onChange={(e) => setOllamaUrl(e.target.value)} />
                </div>
                <div>
                  <label className="ce-label">Google Gemini Model</label>
                  <input className="ce-input" placeholder="gemini-2.5-flash" value={geminiModel} onChange={(e) => setGeminiModel(e.target.value)} />
                </div>
                <div>
                  <label className="ce-label">Session GEMINI_API_KEY</label>
                  <input className="ce-input" type="password" placeholder="Optional GEMINI_API_KEY" value={geminiKey} onChange={(e) => setGeminiKey(e.target.value)} />
                </div>
                <div>
                  <label className="ce-label">Session BYOK API Key</label>
                  <input className="ce-input" type="password" placeholder="Optional OpenAI-Compatible Key" value={byokKey} onChange={(e) => setByokKey(e.target.value)} />
                </div>
                <div>
                  <label className="ce-label">BYOK Base URL</label>
                  <input className="ce-input" placeholder="https://api.openai.com/v1" value={byokUrl} onChange={(e) => setByokUrl(e.target.value)} />
                </div>
                <button type="button" className="ce-btn ce-btn-primary" disabled={busy} onClick={handleSaveProviders}>
                  Apply Session Provider Config
                </button>
              </div>
            )}
          </div>
        }
      />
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
  const [name, setName] = useState("Maison Autumn Elixir Launch");
  const [offer, setOffer] = useState("Restorative lipid rituals, distilled in glass.");
  const [objective, setObjective] = useState("Ship consistent multi-format campaign assets across all channels");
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
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Campaign Factory — Synchronized Multi-Format Production"
        paradigm="9. Campaign Factory"
        subtitle="Generate BrandDNA-checked 1:1, 4:5, 9:16 & 16:9 deliverables in one click and export signed ZIP packs."
      />
      <div style={{ display: "grid", gridTemplateColumns: "minmax(290px, 380px) 1fr", gap: 16, alignItems: "start" }}>
        <form className="ce-card" onSubmit={handleGenerate} style={{ display: "grid", gap: 12 }}>
          <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Campaign Brief</h2>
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
            <label className="ce-label">Target Formats &amp; Channels</label>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
              {["instagram_feed", "instagram_story", "tiktok", "youtube_shorts", "linkedin", "facebook_feed"].map((ch) => (
                <label key={ch} style={{ fontSize: 11.5, padding: "4px 8px", borderRadius: 6, background: "var(--ce-elevated)" }}>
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
          <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Campaign Wall ({campaigns.length})</h2>
          <div style={{ display: "grid", gap: 12, maxHeight: 520, overflowY: "auto" }}>
            {campaigns.map((c) => (
              <div key={c.id} style={{ padding: 14, borderRadius: 10, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", display: "grid", gap: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                  <div>
                    <strong className="ce-serif" style={{ fontSize: 16 }}>{c.name}</strong>
                    <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
                      {c.deliverables.length} synchronized channel deliverables · status: {c.status}
                    </div>
                  </div>
                  <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "5px 11px", fontSize: 11.5 }} disabled={busy} onClick={() => handleExportZip(c.id)}>
                    Export Campaign ZIP
                  </button>
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(210px, 1fr))", gap: 8 }}>
                  {c.deliverables.map((d) => (
                    <div key={d.id} style={{ padding: 10, borderRadius: 8, background: "var(--ce-surface)", border: "1px solid var(--ce-border)", display: "grid", gap: 6 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11 }}>
                        <strong>{d.channel}</strong>
                        <span className="ce-badge ce-badge-ok">{d.aspect_ratio} · QG {d.quality_score}</span>
                      </div>
                      <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>{d.headline}</div>
                      {d.scene_id && (
                        <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11, justifySelf: "start" }} onClick={() => onOpenScene(d.scene_id!)}>
                          Edit Scene
                        </button>
                      )}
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

/** Studio 5: Audio Studio (Waveform-First) */
export function AudioStudioPanel({
  client,
  workspaceId,
  projectId,
  assets,
  initialAssetId,
  onRefreshAssets,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  assets: Array<{ id: string; file_name: string; mime_type: string; file_size_bytes: number; status: string }>;
  initialAssetId?: string;
  onRefreshAssets: () => Promise<void>;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [selectedAssetId, setSelectedAssetId] = useState(initialAssetId || "");
  const [gainDb, setGainDb] = useState(3);
  const [highpassHz, setHighpassHz] = useState(80);
  const [fadeInSec, setFadeInSec] = useState(0.5);
  const [fadeOutSec, setFadeOutSec] = useState(0.5);
  const [waveformPeaks, setWaveformPeaks] = useState<number[]>([]);
  const [waveformMeta, setWaveformMeta] = useState<{ duration: number; peakDb: number } | null>(null);
  const [audioPreviewUrl, setAudioPreviewUrl] = useState<string>("");
  const [trimStart, setTrimStart] = useState(0);
  const [trimEnd, setTrimEnd] = useState(3);
  const [busy, setBusy] = useState(false);
  const [audioDragHover, setAudioDragHover] = useState(false);

  const uploadDroppedAudio = async (file: File) => {
    if (!file || !workspaceId) return;
    setBusy(true);
    try {
      const up = await client.uploadCreativeAsset(workspaceId, file, projectId || undefined);
      await onRefreshAssets();
      setSelectedAssetId(up.data.id);
      onNotify(`Loaded audio stem "${file.name}" into WaveSurfer Deck.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    if (initialAssetId) setSelectedAssetId(initialAssetId);
  }, [initialAssetId]);

  const audioCompatible = assets.filter(
    (a) => a.mime_type.startsWith("audio/") || a.mime_type.startsWith("video/") || /\.(wav|mp3|ogg|mp4|webm|mov)$/i.test(a.file_name)
  );
  const selectedAssetObj = assets.find((a) => a.id === selectedAssetId);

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
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Audio Studio — WaveSurfer Region Mastering & PCM WAV"
        paradigm="5. Audio Studio"
        subtitle="Browser waveform playback, draggable region trims, high-pass noise filtering, and uncompressed WAV export."
        exportLabel="Process & Export WAV"
        onOpenExport={selectedAssetId ? handleAudioProcess : undefined}
      />

      <div className="ce-studio-split">
        <div
          className={`ce-card ${audioDragHover ? "ce-dropzone-active" : ""}`}
          style={{ display: "grid", gap: 14 }}
          onDragOver={(e) => {
            e.preventDefault();
            setAudioDragHover(true);
          }}
          onDragLeave={() => setAudioDragHover(false)}
          onDrop={(e) => {
            e.preventDefault();
            setAudioDragHover(false);
            const f = e.dataTransfer.files?.[0];
            if (f) void uploadDroppedAudio(f);
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <strong style={{ fontSize: 13.5 }}>Waveform Deck &amp; Microphone Capture</strong>
            <select className="ce-select" style={{ maxWidth: 280 }} value={selectedAssetId} onChange={(e) => setSelectedAssetId(e.target.value)}>
              <option value="">-- Select Audio / Video Stem --</option>
              {audioCompatible.map((a) => (
                <option key={a.id} value={a.id}>{a.file_name} ({a.mime_type})</option>
              ))}
            </select>
          </div>

          <WaveSurferPanel
            client={client}
            workspaceId={workspaceId}
            projectId={projectId}
            assetId={selectedAssetId}
            assetName={selectedAssetObj?.file_name}
            trimStart={trimStart}
            trimEnd={trimEnd}
            onRegionChange={(s, e) => {
              setTrimStart(s);
              setTrimEnd(e);
            }}
            onUploadedVoiceAsset={async (newId) => {
              await onRefreshAssets();
              setSelectedAssetId(newId);
            }}
            onNotify={onNotify}
          />

          {waveformPeaks.length > 0 && (
            <div style={{ padding: 12, borderRadius: 8, background: "var(--ce-chrome)", border: "1px solid var(--ce-border)", display: "grid", gap: 6 }}>
              <div style={{ fontSize: 11, color: "var(--ce-muted)", display: "flex", justifyContent: "space-between" }}>
                <span>Backend 96-Bin PCM Envelope</span>
                {waveformMeta && <span className="ce-mono">{waveformMeta.duration}s · Peak {waveformMeta.peakDb} dBFS</span>}
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 2, height: 64 }}>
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
        </div>

        <div className="ce-card" style={{ display: "grid", gap: 12 }}>
          <strong style={{ fontSize: 13.5 }}>Mastering &amp; Dynamics Chain</strong>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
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
                style={{ padding: "4px 9px", fontSize: 11 }}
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
              Analyze PCM Waveform
            </button>
            <button className="ce-btn ce-btn-primary" type="button" disabled={busy || !selectedAssetId} onClick={handleAudioProcess}>
              Render &amp; Download WAV
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

/** Studio 3: Video Studio (Timeline-First Multi-Clip NLE) */
export function VideoStudioPanel({
  client,
  workspaceId,
  projectId,
  assets,
  initialAssetId,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  assets: Array<{ id: string; file_name: string; mime_type: string; file_size_bytes: number; status: string }>;
  initialAssetId?: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [selectedAssetId, setSelectedAssetId] = useState(initialAssetId || "");
  const [videoAspectRatio, setVideoAspectRatio] = useState("9:16");
  const [videoTrimStart, setVideoTrimStart] = useState(0);
  const [videoTrimEnd, setVideoTrimEnd] = useState(3);
  const [videoOverlayText, setVideoOverlayText] = useState("Creator Engine Master");
  const [videoOverlayImageAssetId, setVideoOverlayImageAssetId] = useState("");
  const [videoAudioAssetId, setVideoAudioAssetId] = useState("");
  const [videoContainer, setVideoContainer] = useState("webm");
  const [transitionStyle, setTransitionStyle] = useState("fade");
  const [timelineClips, setTimelineClips] = useState<TimelineClipItem[]>([]);
  const [videoPreviewUrl, setVideoPreviewUrl] = useState<string>("");
  const [videoOutputName, setVideoOutputName] = useState<string>("");
  const [fullscreen, setFullscreen] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (initialAssetId) setSelectedAssetId(initialAssetId);
  }, [initialAssetId]);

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
        ? [{ media_asset_id: selectedAssetId, start_sec: videoTrimStart, end_sec: videoTrimEnd > videoTrimStart ? videoTrimEnd : undefined, speed: 1.0 }]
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

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Video Studio — Multi-Clip NLE Timeline & Active Reframe"
        paradigm="3. Video Studio"
        subtitle="Timeline-first multi-track cutting, speed ramps, FFmpeg xfade transitions & royalty-free WebM VP9 export."
        onFullscreen={videoPreviewUrl ? () => setFullscreen(true) : undefined}
        exportLabel="Render Timeline"
        onOpenExport={!busy && (selectedAssetId || timelineClips.length > 0) ? handleComposeVideo : undefined}
      />

      <div style={{ display: "grid", gridTemplateColumns: "1.45fr 1fr", gap: 16, alignItems: "start" }}>
        <div className="ce-card" style={{ display: "grid", gap: 12 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <strong style={{ fontSize: 13.5 }}>Program Monitor &amp; Multi-Clip Track</strong>
            <select className="ce-select" style={{ maxWidth: 260 }} value={selectedAssetId} onChange={(e) => setSelectedAssetId(e.target.value)}>
              <option value="">-- Select Video / Visual Media --</option>
              {assets.map((a) => (
                <option key={a.id} value={a.id}>{a.file_name} ({a.mime_type})</option>
              ))}
            </select>
          </div>

          <div className="ce-artgrid" style={{ backgroundColor: "#111110", borderRadius: 10, padding: 14, minHeight: 230, display: "grid", placeItems: "center", border: "1px solid var(--ce-border)" }}>
            {videoPreviewUrl ? (
              <div style={{ width: "100%", display: "grid", gap: 8 }}>
                <video controls src={videoPreviewUrl} style={{ width: "100%", maxHeight: 280, borderRadius: 8 }} />
                <a className="ce-btn ce-btn-primary" href={videoPreviewUrl} download={videoOutputName || "timeline.webm"}>
                  Download {videoOutputName || "Composed Video"}
                </a>
              </div>
            ) : (
              <div style={{ textAlign: "center", color: "var(--ce-muted)", fontSize: 12.5 }}>
                Select media, queue timeline clips below, and click <strong>Render Timeline</strong> to preview VP9 WebM output.
              </div>
            )}
          </div>

          {/* Multi-Track Timeline Strip */}
          <div style={{ padding: 12, borderRadius: 8, background: "var(--ce-chrome)", border: "1px solid var(--ce-border)", display: "grid", gap: 8 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <span className="ce-mono" style={{ fontSize: 11.5 }}>
                V1 SEQUENCE ({timelineClips.length} clip(s) · {computeTimelineDurationSec(timelineClips)}s)
              </span>
              <div style={{ display: "flex", gap: 6 }}>
                <button type="button" className="ce-btn" style={{ padding: "4px 10px", fontSize: 11 }} disabled={!selectedAssetId} onClick={addClipToTimeline}>
                  + Append Clip
                </button>
                {timelineClips.length > 0 && (
                  <button type="button" className="ce-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => setTimelineClips([])}>
                    Clear Track
                  </button>
                )}
              </div>
            </div>

            {timelineClips.length === 0 ? (
              <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>Track empty — single selected clip uses Trim In/Out directly, or append multiple clips to chain transitions.</div>
            ) : (
              timelineClips.map((c, idx) => (
                <div key={c.id} style={{ display: "flex", gap: 6, alignItems: "center", fontSize: 11, flexWrap: "wrap", padding: 6, borderRadius: 6, background: "var(--ce-surface)" }}>
                  <span className="ce-badge ce-badge-cobalt">#{idx + 1}</span>
                  <strong style={{ minWidth: 90 }}>{c.label}</strong>
                  <span className="ce-mono">{c.start_sec}s–{c.end_sec}s</span>
                  <select
                    className="ce-select"
                    style={{ width: 78, padding: "2px 6px", fontSize: 11 }}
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
                  <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => setTimelineClips((prev) => splitClipAtPlayhead(prev, c.id, (c.start_sec + c.end_sec) / 2))}>
                    Split
                  </button>
                  <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => setTimelineClips((prev) => prev.filter((item) => item.id !== c.id))}>
                    Remove
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="ce-card" style={{ display: "grid", gap: 12 }}>
          <strong style={{ fontSize: 13.5 }}>Reframe, Transition &amp; Mux Controls</strong>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            <div>
              <label className="ce-label">Aspect Ratio</label>
              <select className="ce-select" value={videoAspectRatio} onChange={(e) => setVideoAspectRatio(e.target.value)}>
                <option value="9:16">9:16 Vertical (720×1280)</option>
                <option value="16:9">16:9 Landscape (1280×720)</option>
                <option value="1:1">1:1 Square (720×720)</option>
                <option value="4:5">4:5 Portrait (720×900)</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Container Format</label>
              <select className="ce-select" value={videoContainer} onChange={(e) => setVideoContainer(e.target.value)}>
                <option value="webm">WebM (VP9, Royalty-Free)</option>
                <option value="mp4">MP4 (Configured Codec)</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Trim In (s)</label>
              <input className="ce-input" type="number" step="0.5" min={0} value={videoTrimStart} onChange={(e) => setVideoTrimStart(Number(e.target.value))} />
            </div>
            <div>
              <label className="ce-label">Trim Out (s)</label>
              <input className="ce-input" type="number" step="0.5" min={0.5} value={videoTrimEnd} onChange={(e) => setVideoTrimEnd(Number(e.target.value))} />
            </div>
          </div>

          <div>
            <label className="ce-label">FFmpeg xfade Transition</label>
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
            <label className="ce-label">Title / Watermark Overlay Text</label>
            <input className="ce-input" value={videoOverlayText} onChange={(e) => setVideoOverlayText(e.target.value)} />
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            <div>
              <label className="ce-label">Image Bug Overlay</label>
              <select className="ce-select" value={videoOverlayImageAssetId} onChange={(e) => setVideoOverlayImageAssetId(e.target.value)}>
                <option value="">-- None --</option>
                {assets.filter((a) => a.mime_type.startsWith("image/")).map((a) => (
                  <option key={a.id} value={a.id}>{a.file_name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="ce-label">Audio Track Mux</label>
              <select className="ce-select" value={videoAudioAssetId} onChange={(e) => setVideoAudioAssetId(e.target.value)}>
                <option value="">-- Muted (-an) --</option>
                {assets.filter((a) => a.mime_type.startsWith("audio/")).map((a) => (
                  <option key={a.id} value={a.id}>{a.file_name}</option>
                ))}
              </select>
            </div>
          </div>

          <button className="ce-btn ce-btn-primary" type="button" disabled={busy || (!selectedAssetId && timelineClips.length === 0)} onClick={handleComposeVideo}>
            {busy ? "Rendering Timeline..." : "Render Video Timeline Export"}
          </button>
        </div>
      </div>

      {fullscreen && videoPreviewUrl && (
        <div className="ce-modal-backdrop" onClick={() => setFullscreen(false)}>
          <div className="ce-modal-card" style={{ width: "min(960px, 95vw)" }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong className="ce-serif" style={{ fontSize: 18 }}>Fullscreen Video Proof</strong>
              <button type="button" className="ce-btn" onClick={() => setFullscreen(false)}>Close</button>
            </div>
            <video controls autoPlay src={videoPreviewUrl} style={{ width: "100%", maxHeight: "72vh", borderRadius: 8, background: "#000" }} />
          </div>
        </div>
      )}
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
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Review & Collaboration Studio — Version-Locked Approvals"
        paradigm="15. Review & Collaboration"
        subtitle="Audit-first stakeholder reviews bound to SHA-256 token prefixes with threaded comments and final sign-off."
      />
      <div style={{ display: "grid", gridTemplateColumns: "minmax(280px, 360px) 1fr", gap: 16, alignItems: "start" }}>
        <form className="ce-card" onSubmit={handleCreate} style={{ display: "grid", gap: 12, alignContent: "start" }}>
          <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Issue Review Token</h2>
          <input className="ce-input" value={title} onChange={(e) => setTitle(e.target.value)} required />
          <button className="ce-btn ce-btn-primary" type="submit" disabled={busy}>
            + Create Review Request (Hashed Token)
          </button>
        </form>

        <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
          <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Approval Queue ({reviews.length})</h2>
          {reviews.length === 0 && (
            <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>No review requests created yet. Submit a scene or campaign review on the left.</div>
          )}
          {reviews.map((r) => (
            <div key={r.id} style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", display: "grid", gap: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong>{r.title}</strong>
                <span className={`ce-badge ${r.decision === "approved" ? "ce-badge-ok" : r.decision ? "ce-badge-warn" : ""}`}>
                  {r.decision || "pending_review"}
                </span>
              </div>
              <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>Token prefix: {r.token_prefix}</div>
              {r.comments.map((c) => (
                <div key={c.id} style={{ fontSize: 12, padding: 8, borderRadius: 6, background: "var(--ce-surface)" }}>
                  <strong>{c.author_name}:</strong> {c.body}
                </div>
              ))}
              {!r.decision && (
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  <input
                    className="ce-input"
                    style={{ flex: "1 1 200px", minWidth: 0 }}
                    placeholder="Add stakeholder review note..."
                    value={commentText[r.id] || ""}
                    onChange={(e) => setCommentText((p) => ({ ...p, [r.id]: e.target.value }))}
                  />
                  <button
                    type="button"
                    className="ce-btn"
                    onClick={() => client.addReviewComment(r.id, commentText[r.id] || "Approved for campaign rollout.").then(() => load())}
                  >
                    Comment
                  </button>
                  <button
                    type="button"
                    className="ce-btn ce-btn-primary"
                    onClick={() => client.decideReview(r.id, "approved").then(() => load())}
                  >
                    Approve Sign-Off
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
