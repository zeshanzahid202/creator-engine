import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  Activity,
  AlertCircle,
  ArrowDown,
  ArrowUp,
  CheckCircle2,
  Coins,
  Cpu,
  ExternalLink,
  KeyRound,
  Lock,
  Plug,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Square,
  Trash2,
  Volume2,
  WifiOff,
} from "lucide-react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import { WorkspaceHeaderBar } from "./WorkspaceFramework";

interface DiscoveredModel {
  id: string;
  name: string;
  is_free: boolean;
  pricing_label: string;
  capabilities?: string[];
  context_length?: number;
  size_mb?: number;
}

interface ProviderTelemetry {
  requests: number;
  successes: number;
  errors: number;
  rate_limited: number;
  last_latency_ms?: number;
  last_model?: string;
  last_error_class?: string;
}

interface ProviderEntry {
  id: string;
  name: string;
  category: string;
  description: string;
  license: string;
  env_var?: string;
  requires_key: boolean;
  configured: boolean;
  secret_source?: string;
  secret_preview?: string;
  local: boolean;
  optional: boolean;
  disabled: boolean;
  policy_disabled: boolean;
  disabled_reason?: string;
  status: string;
  docs_url?: string;
  base_url?: string;
  selected_model?: string;
  discovered_models: DiscoveredModel[];
  total_discovered_models: number;
  free_only_filtered: boolean;
  capabilities?: string[];
  model_capabilities?: string[];
  commercial_use: boolean;
  attribution_required: boolean;
  key_placeholder?: string;
  latency_ms?: number;
  error?: string;
  error_class?: string;
  recommendation?: string;
  quota?: { label: string; used: string; limit: string; cost: string };
  telemetry?: ProviderTelemetry;
}

export function ProviderControlPanel({
  client,
  workspaceId,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [providers, setProviders] = useState<ProviderEntry[]>([]);
  const [settings, setSettings] = useState<{
    offline_mode: boolean;
    free_only_mode: boolean;
    ollama_base_url?: string;
    active_ai_provider?: string;
    ai_fallback_order: string[];
    selected_models: Record<string, string>;
  }>({
    offline_mode: false,
    free_only_mode: true,
    ollama_base_url: "http://127.0.0.1:11434",
    active_ai_provider: "auto",
    ai_fallback_order: ["ollama", "groq", "gemini", "openrouter", "huggingface"],
    selected_models: {},
  });
  const [loading, setLoading] = useState(true);
  const [testingId, setTestingId] = useState<string | null>(null);
  const [diagBusy, setDiagBusy] = useState(false);
  const [diagSummary, setDiagSummary] = useState<{ healthy_count: number; total_providers: number; checked_at: string } | null>(null);
  const [savingId, setSavingId] = useState<string | null>(null);
  const [keyDrafts, setKeyDrafts] = useState<Record<string, string>>({});
  const [ollamaUrlDraft, setOllamaUrlDraft] = useState("http://127.0.0.1:11434");
  const [prompt, setPrompt] = useState("Write one crisp 10-word launch headline for a creative desktop studio.");
  const [selectedAiProvider, setSelectedAiProvider] = useState("auto");
  const [requiredCap, setRequiredCap] = useState("");
  const [genBusy, setGenBusy] = useState(false);
  const [activeRequestId, setActiveRequestId] = useState<string | null>(null);
  const genAbortRef = useRef<AbortController | null>(null);
  const [genOutput, setGenOutput] = useState<{
    provider_name: string;
    model: string;
    local: boolean;
    latency_ms: number;
    retries_used?: number;
    text: string;
  } | null>(null);
  const [genError, setGenError] = useState<string | null>(null);
  const [ttsText, setTtsText] = useState("Welcome to Creator Engine — precision local and cloud studio.");
  const [voices, setVoices] = useState<Array<{ voice_id: string; name: string }>>([]);
  const [selectedVoice, setSelectedVoice] = useState("");
  const [ttsBusy, setTtsBusy] = useState(false);
  const [ttsAudioUrl, setTtsAudioUrl] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setLoading(true);
    try {
      const res = await client.listExternalProviders(workspaceId || undefined);
      setProviders((res.data.providers || []) as unknown as ProviderEntry[]);
      if (res.data.settings) {
        setSettings(res.data.settings);
        if (res.data.settings.ollama_base_url) setOllamaUrlDraft(res.data.settings.ollama_base_url);
        if (res.data.settings.active_ai_provider) setSelectedAiProvider(res.data.settings.active_ai_provider);
      }
    } catch (err) {
      onNotify(`Failed to load ProviderRegistry: ${(err as Error).message}`, true);
    } finally {
      setLoading(false);
    }
  }, [client, workspaceId]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const toggleSetting = async (field: "offline_mode" | "free_only_mode", value: boolean) => {
    if (!workspaceId) return;
    try {
      const res = await client.updateExternalProviderSettings({ workspace_id: workspaceId, [field]: value });
      if (res.data.settings) setSettings(res.data.settings as typeof settings);
      await loadAll();
      onNotify(`Updated ${field.replace(/_/g, " ")}.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const moveFallback = async (index: number, delta: number) => {
    const order = [...settings.ai_fallback_order];
    const target = index + delta;
    if (target < 0 || target >= order.length) return;
    [order[index], order[target]] = [order[target], order[index]];
    try {
      const res = await client.updateExternalProviderSettings({ workspace_id: workspaceId, ai_fallback_order: order });
      if (res.data.settings) setSettings(res.data.settings as typeof settings);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const handleSelectModel = async (providerId: string, modelId: string) => {
    try {
      await client.updateExternalProviderSettings({
        workspace_id: workspaceId,
        selected_models: { [providerId]: modelId },
      });
      setProviders((prev) => prev.map((p) => (p.id === providerId ? { ...p, selected_model: modelId } : p)));
      onNotify(`Selected model "${modelId}" for ${providerId}.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const handleSaveKey = async (providerId: string) => {
    const key = (keyDrafts[providerId] || "").trim();
    if (!key) return;
    setSavingId(providerId);
    try {
      const res = await client.saveExternalCredential(providerId, workspaceId, key);
      setKeyDrafts((prev) => ({ ...prev, [providerId]: "" }));
      setProviders((prev) => prev.map((p) => (p.id === providerId ? (res.data as unknown as ProviderEntry) : p)));
      onNotify(`Encrypted credential stored in local vault for ${providerId} and probed live.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setSavingId(null);
    }
  };

  const handleDeleteKey = async (providerId: string) => {
    setSavingId(providerId);
    try {
      const res = await client.deleteExternalCredential(providerId, workspaceId);
      setProviders((prev) => prev.map((p) => (p.id === providerId ? (res.data as unknown as ProviderEntry) : p)));
      onNotify(`Removed stored credential for ${providerId}.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setSavingId(null);
    }
  };

  const handleTest = async (providerId: string) => {
    setTestingId(providerId);
    try {
      const res = await client.testExternalProvider(providerId, workspaceId);
      setProviders((prev) => prev.map((p) => (p.id === providerId ? (res.data as unknown as ProviderEntry) : p)));
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setTestingId(null);
    }
  };

  const handleSaveOllamaUrl = async () => {
    if (!workspaceId || !ollamaUrlDraft.trim()) return;
    try {
      await client.updateExternalProviderSettings({ workspace_id: workspaceId, ollama_base_url: ollamaUrlDraft.trim() });
      await loadAll();
      onNotify(`Saved local Ollama URL: ${ollamaUrlDraft.trim()}`);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  const handleSetActiveProvider = async (next: string) => {
    setSelectedAiProvider(next);
    if (!workspaceId) return;
    try {
      await client.updateExternalProviderSettings({ workspace_id: workspaceId, active_ai_provider: next });
    } catch {
      // Ignore silent failure on dropdown preview
    }
  };

  const handleDiagnoseAll = async () => {
    if (!workspaceId) return;
    setDiagBusy(true);
    try {
      const res = await client.runProviderDiagnostics(workspaceId);
      const data = res.data as { healthy_count: number; total_providers: number; checked_at: string; reports?: ProviderEntry[] };
      if (Array.isArray(data.reports)) setProviders(data.reports);
      setDiagSummary({ healthy_count: data.healthy_count, total_providers: data.total_providers, checked_at: data.checked_at });
      onNotify(`Diagnostics completed: ${data.healthy_count}/${data.total_providers} providers ready.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setDiagBusy(false);
    }
  };

  const handleGenerate = async () => {
    const reqId = `ui_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
    const ctrl = new AbortController();
    genAbortRef.current = ctrl;
    setActiveRequestId(reqId);
    setGenBusy(true);
    setGenOutput(null);
    setGenError(null);
    try {
      const res = await client.generateLiveAI(
        {
          workspace_id: workspaceId,
          prompt,
          provider_id: selectedAiProvider === "auto" ? null : selectedAiProvider,
          required_capability: requiredCap || null,
          max_tokens: 140,
          request_id: reqId,
        },
        ctrl.signal
      );
      setGenOutput(res.data);
      void loadAll();
    } catch (err) {
      const msg = (err as Error).name === "AbortError" ? "Request cancelled by user." : (err as Error).message;
      setGenError(msg);
    } finally {
      genAbortRef.current = null;
      setActiveRequestId(null);
      setGenBusy(false);
    }
  };

  const handleCancelGenerate = async () => {
    genAbortRef.current?.abort();
    if (activeRequestId) {
      try {
        await client.cancelProviderRequest(activeRequestId);
      } catch {
        // Already aborted client side
      }
    }
    onNotify("Cancelled active AI request.");
  };

  const handleLoadVoices = async () => {
    if (!workspaceId) return;
    setTtsBusy(true);
    try {
      const res = await client.listElevenLabsVoices(workspaceId);
      setVoices(res.data.voices || []);
      if (res.data.voices?.[0]?.voice_id) setSelectedVoice(res.data.voices[0].voice_id);
      onNotify(`Loaded ${res.data.count} ElevenLabs voice(s).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setTtsBusy(false);
    }
  };

  const handleTestElevenLabsTts = async () => {
    if (!workspaceId || !selectedVoice || !ttsText.trim()) return;
    setTtsBusy(true);
    try {
      const res = await client.synthesizeElevenLabsTts({ workspace_id: workspaceId, voice_id: selectedVoice, text: ttsText.trim() });
      const blob = await client.fetchBinary(res.data.stream_url);
      if (ttsAudioUrl) URL.revokeObjectURL(ttsAudioUrl);
      setTtsAudioUrl(URL.createObjectURL(blob));
      onNotify(`Synthesized ElevenLabs audio (${res.data.latency_ms} ms) and saved to workspace assets.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setTtsBusy(false);
    }
  };

  const badgeClass = (status: string) => {
    if (status === "connected" || status === "ready") return "ce-badge ce-badge-ok";
    if (status === "rate_limited" || status === "quota_exceeded") return "ce-badge ce-badge-warn";
    if (status === "disabled" || status === "error" || status === "auth_failed") return "ce-badge ce-badge-err";
    return "ce-badge";
  };

  const formatStatusLabel = (status?: string) => {
    switch ((status || "").toLowerCase()) {
      case "connected":
      case "ready":
        return "CONNECTED";
      case "not_configured":
        return "NOT CONFIGURED";
      case "offline":
        return "OFFLINE";
      case "disabled":
        return "DISABLED";
      case "rate_limited":
        return "RATE LIMITED";
      case "quota_exceeded":
        return "QUOTA EXCEEDED";
      case "auth_failed":
        return "AUTH FAILED";
      case "error":
        return "ERROR";
      default:
        return loading ? "LOADING" : "NOT CONFIGURED";
    }
  };

  const activeCount = providers.filter((p) => p.status === "connected" || p.status === "ready").length;
  const awaitingCount = providers.filter((p) => p.status === "not_configured").length;

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="ATELIER Provider Registry & Live Discovery"
        paradigm="Integrations & Vault"
        subtitle="Encrypted local Fernet vault · Live model discovery (zero hardcoded presets) · Verified free-tier filtering · Pexels disabled by policy"
        extraControls={
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button
              type="button"
              className={settings.offline_mode ? "ce-btn ce-btn-primary" : "ce-btn"}
              onClick={() => void toggleSetting("offline_mode", !settings.offline_mode)}
            >
              <WifiOff size={13} /> Offline {settings.offline_mode ? "ON" : "OFF"}
            </button>
            <button
              type="button"
              className={settings.free_only_mode ? "ce-btn ce-btn-primary" : "ce-btn"}
              onClick={() => void toggleSetting("free_only_mode", !settings.free_only_mode)}
            >
              <Coins size={13} /> Free-Only {settings.free_only_mode ? "ON" : "OFF"}
            </button>
            <button type="button" className="ce-btn ce-btn-primary" disabled={diagBusy || loading} onClick={() => void handleDiagnoseAll()}>
              <Activity size={13} /> {diagBusy ? "Diagnosing 13 Providers..." : "Run Diagnostics (13)"}
            </button>
            <button type="button" className="ce-btn" disabled={loading} onClick={() => void loadAll()}>
              <RefreshCw size={13} /> Refresh
            </button>
          </div>
        }
      />

      {diagSummary && (
        <div className="ce-card" style={{ padding: 10, display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 11.5 }}>
          <span><strong>Connection Diagnostics ({diagSummary.checked_at}):</strong> {diagSummary.healthy_count} / {diagSummary.total_providers} healthy</span>
          <span className="ce-mono" style={{ color: "var(--ce-muted)" }}>Pexels locked by policy · Ollama optional local</span>
        </div>
      )}

      <div className="ce-card" style={{ padding: "10px 14px", fontSize: 11.5, color: "var(--ce-muted)", display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8 }}>
        <span>
          <strong style={{ color: "var(--ce-text)" }}>Privacy &amp; Cost Consent:</strong> Prompts and assets are never routed to external cloud providers unless you explicitly enter keys and opt in. Free-Only mode fails closed on unknown pricing (PKR 0).
        </span>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))", gap: 12 }}>
        <div className="ce-card" style={{ padding: 14 }}>
          <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>ACTIVE / READY</div>
          <div style={{ fontSize: 22, fontWeight: 700, marginTop: 4 }}>{loading && providers.length === 0 ? "…" : activeCount}</div>
          <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>
            {loading && providers.length === 0 ? "Loading..." : providers.length === 0 ? "Registry unavailable" : `of ${providers.length} registered`}
          </div>
        </div>
        <div className="ce-card" style={{ padding: 14 }}>
          <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>AWAITING KEYS</div>
          <div style={{ fontSize: 22, fontWeight: 700, marginTop: 4 }}>{loading && providers.length === 0 ? "…" : awaitingCount}</div>
          <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>vault-backed local config</div>
        </div>
        <div className="ce-card" style={{ padding: 14 }}>
          <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>PEXELS POLICY</div>
          <div style={{ fontSize: 22, fontWeight: 700, marginTop: 4 }}>LOCKED</div>
          <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>disabled until API access</div>
        </div>
        <div className="ce-card" style={{ padding: 14 }}>
          <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>OLLAMA (LOCAL)</div>
          <div style={{ fontSize: 22, fontWeight: 700, marginTop: 4 }}>
            {(providers.find((p) => p.id === "ollama")?.status || "optional").toUpperCase()}
          </div>
          <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>optional local runtime</div>
        </div>
      </div>

      {/* Fallback Chain + Live Inference Probe */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 14 }}>
        <div className="ce-card" style={{ display: "grid", gap: 8 }}>
          <strong style={{ fontSize: 13 }}>AI Fallback Chain (Top-to-Bottom)</strong>
          {settings.ai_fallback_order.map((pid, idx) => {
            const p = providers.find((x) => x.id === pid);
            return (
              <div
                key={pid}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  padding: "6px 10px",
                  borderRadius: 6,
                  border: "1px solid var(--ce-border)",
                  background: "var(--ce-bg)",
                  fontSize: 12,
                }}
              >
                <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>0{idx + 1}</span>
                  <span>{p?.name || pid}</span>
                  <span className={badgeClass(p?.status || (loading ? "loading" : "not_configured"))} style={{ fontSize: 9 }}>
                    {formatStatusLabel(p?.status)}
                  </span>
                </span>
                <span style={{ display: "flex", gap: 4 }}>
                  <button type="button" className="ce-btn" style={{ padding: "2px 5px" }} disabled={idx === 0} onClick={() => void moveFallback(idx, -1)}>
                    <ArrowUp size={12} />
                  </button>
                  <button type="button" className="ce-btn" style={{ padding: "2px 5px" }} disabled={idx === settings.ai_fallback_order.length - 1} onClick={() => void moveFallback(idx, 1)}>
                    <ArrowDown size={12} />
                  </button>
                </span>
              </div>
            );
          })}
        </div>

        <div className="ce-card" style={{ display: "grid", gap: 10 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6 }}>
              <Cpu size={14} /> Active AI Model &amp; Routing Probe
            </strong>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              <select className="ce-select" value={selectedAiProvider} onChange={(e) => void handleSetActiveProvider(e.target.value)} aria-label="Active AI Provider">
                <option value="auto">Auto Fallback Chain</option>
                <option value="ollama">Ollama (Optional Local)</option>
                <option value="groq">Groq</option>
                <option value="gemini">Google Gemini</option>
                <option value="openrouter">OpenRouter</option>
                <option value="huggingface">Hugging Face</option>
              </select>
              <select className="ce-select" value={requiredCap} onChange={(e) => setRequiredCap(e.target.value)} aria-label="Required Capability">
                <option value="">Any Capability</option>
                <option value="json_mode">JSON Mode</option>
                <option value="vision">Vision / Multimodal</option>
                <option value="reasoning">Reasoning</option>
                <option value="long_context">Long Context (64k+)</option>
              </select>
            </div>
          </div>
          <textarea className="ce-input" rows={2} value={prompt} onChange={(e) => setPrompt(e.target.value)} />
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
            <span className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>POST /api/v1/providers/ai/generate</span>
            <div style={{ display: "flex", gap: 6 }}>
              {genBusy && (
                <button type="button" className="ce-btn" onClick={() => void handleCancelGenerate()}>
                  <Square size={12} /> Cancel
                </button>
              )}
              <button type="button" className="ce-btn ce-btn-primary" disabled={genBusy} onClick={() => void handleGenerate()}>
                <Sparkles size={13} /> {genBusy ? "Running..." : "Run Real Request"}
              </button>
            </div>
          </div>
          {genOutput && (
            <div style={{ padding: 10, borderRadius: 6, border: "1px solid var(--ce-teal)", background: "var(--ce-bg)", fontSize: 12 }}>
              <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)", marginBottom: 4 }}>
                <CheckCircle2 size={11} style={{ verticalAlign: "middle" }} /> {genOutput.provider_name} · {genOutput.model} · {genOutput.latency_ms} ms{genOutput.retries_used ? ` · ${genOutput.retries_used} retry` : ""}
              </div>
              {genOutput.text}
            </div>
          )}
          {genError && (
            <div style={{ padding: 10, borderRadius: 6, border: "1px solid #dc2626", background: "var(--ce-bg)", fontSize: 11 }}>
              <AlertCircle size={12} style={{ verticalAlign: "middle" }} /> {genError}
            </div>
          )}

          {/* Optional Voiceover Test (ElevenLabs) */}
          {(() => {
            const el = providers.find((x) => x.id === "elevenlabs");
            const ready = Boolean(el && !el.disabled && el.configured);
            return (
              <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "grid", gap: 6 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 11.5 }}>
                  <span style={{ display: "inline-flex", alignItems: "center", gap: 5, fontWeight: 600 }}>
                    <Volume2 size={13} /> ElevenLabs Voiceover Probe
                  </span>
                  <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 10.5 }} disabled={!ready || ttsBusy} onClick={() => void handleLoadVoices()}>
                    Load Voices
                  </button>
                </div>
                {ready ? (
                  <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                    <select className="ce-select" style={{ flex: "1 1 130px" }} value={selectedVoice} onChange={(e) => setSelectedVoice(e.target.value)}>
                      {voices.length === 0 ? <option value="">Click Load Voices...</option> : voices.map((v) => <option key={v.voice_id} value={v.voice_id}>{v.name}</option>)}
                    </select>
                    <input className="ce-input" style={{ flex: "2 1 180px" }} value={ttsText} onChange={(e) => setTtsText(e.target.value)} />
                    <button type="button" className="ce-btn ce-btn-primary" style={{ fontSize: 11 }} disabled={ttsBusy || !selectedVoice} onClick={() => void handleTestElevenLabsTts()}>
                      Synthesize
                    </button>
                  </div>
                ) : (
                  <div style={{ fontSize: 10.5, color: "var(--ce-muted)" }}>
                    {settings.offline_mode ? "Paused in Offline Mode." : "Save ELEVENLABS_API_KEY below to enable voice discovery and TTS synthesis."}
                  </div>
                )}
                {ttsAudioUrl && <audio controls src={ttsAudioUrl} style={{ width: "100%", height: 32 }} />}
              </div>
            );
          })()}
        </div>
      </div>

      {/* Provider Cards */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(360px, 1fr))", gap: 14 }}>
        {providers.map((p) => (
          <div key={p.id} className="ce-card" style={{ padding: 15, display: "grid", gap: 10, opacity: p.policy_disabled ? 0.78 : 1 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 8 }}>
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
                  <strong style={{ fontSize: 13 }}>{p.name}</strong>
                  <span className={badgeClass(p.status)} style={{ fontSize: 9 }}>{formatStatusLabel(p.status)}</span>
                  {p.optional && <span className="ce-badge" style={{ fontSize: 9 }}>OPTIONAL</span>}
                </div>
                <div style={{ fontSize: 11, color: "var(--ce-muted)", marginTop: 4 }}>{p.description}</div>
              </div>
              {p.docs_url && (
                <a className="ce-btn" style={{ padding: "4px 7px" }} href={p.docs_url} target="_blank" rel="noreferrer" title="Docs">
                  <ExternalLink size={12} />
                </a>
              )}
            </div>

            <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)", display: "flex", gap: 10, flexWrap: "wrap" }}>
              <span>License: {p.license}</span>
              <span>Commercial: {p.commercial_use ? "Yes" : "Tier-bound"}</span>
              {p.latency_ms != null && <span>{p.latency_ms} ms</span>}
              {p.telemetry && p.telemetry.requests > 0 && (
                <span>Usage: {p.telemetry.successes}/{p.telemetry.requests} ok</span>
              )}
            </div>

            {p.model_capabilities && p.model_capabilities.length > 0 && (
              <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
                {p.model_capabilities.map((cap) => (
                  <span key={cap} className="ce-badge" style={{ fontSize: 9 }}>{cap}</span>
                ))}
              </div>
            )}

            {p.quota && (
              <div className="ce-mono" style={{ fontSize: 10, padding: "6px 8px", borderRadius: 6, background: "var(--ce-bg)", border: "1px solid var(--ce-border)" }}>
                {p.quota.label}: {p.quota.used} / {p.quota.limit} ({p.quota.cost})
              </div>
            )}

            {(p.disabled_reason || p.error) && (
              <div style={{ fontSize: 11, color: "var(--ce-muted)", padding: "6px 8px", borderRadius: 6, border: "1px solid var(--ce-border)", background: "var(--ce-bg)", display: "grid", gap: 3 }}>
                <div>
                  {p.policy_disabled ? <Lock size={11} style={{ verticalAlign: "middle", marginRight: 5 }} /> : <AlertCircle size={11} style={{ verticalAlign: "middle", marginRight: 5 }} />}
                  {p.error_class ? `[${p.error_class}] ` : ""}{p.disabled_reason || p.error}
                </div>
                {p.recommendation && <div style={{ fontSize: 10, color: "var(--ce-teal)" }}>{p.recommendation}</div>}
              </div>
            )}

            {/* Live Discovered Models */}
            {!p.policy_disabled && p.discovered_models.length > 0 && (
              <div style={{ display: "grid", gap: 4 }}>
                <span className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>
                  Live Discovered Models ({p.discovered_models.length}{p.free_only_filtered ? " free-verified" : ` / ${p.total_discovered_models}`})
                </span>
                <select
                  className="ce-select"
                  value={p.selected_model || p.discovered_models[0].id}
                  onChange={(e) => void handleSelectModel(p.id, e.target.value)}
                >
                  {p.discovered_models.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.id}{m.capabilities?.length ? ` [${m.capabilities.slice(0, 3).join(",")}]` : ""} — {m.pricing_label}
                    </option>
                  ))}
                </select>
              </div>
            )}

            {/* Optional Local Ollama URL */}
            {p.id === "ollama" && (
              <div style={{ display: "flex", gap: 6 }}>
                <input
                  className="ce-input"
                  value={ollamaUrlDraft}
                  onChange={(e) => setOllamaUrlDraft(e.target.value)}
                  placeholder="http://127.0.0.1:11434"
                />
                <button type="button" className="ce-btn" onClick={() => void handleSaveOllamaUrl()}>
                  Save Host
                </button>
              </div>
            )}

            {/* Vault Credential Entry */}
            {p.env_var && p.id !== "ollama" && !p.policy_disabled && (
              <div style={{ display: "grid", gap: 5 }}>
                <div className="ce-mono" style={{ fontSize: 10, display: "flex", justifyContent: "space-between", color: "var(--ce-muted)" }}>
                  <span><KeyRound size={10} style={{ verticalAlign: "middle" }} /> {p.env_var}</span>
                  {p.configured && p.secret_preview && (
                    <span><ShieldCheck size={10} style={{ verticalAlign: "middle" }} /> {p.secret_preview} ({p.secret_source})</span>
                  )}
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  <input
                    className="ce-input"
                    type="password"
                    autoComplete="off"
                    placeholder={p.configured ? "Replace encrypted key..." : p.key_placeholder || "Enter API key locally..."}
                    value={keyDrafts[p.id] || ""}
                    onChange={(e) => setKeyDrafts((prev) => ({ ...prev, [p.id]: e.target.value }))}
                  />
                  <button
                    type="button"
                    className="ce-btn ce-btn-primary"
                    disabled={savingId === p.id || !(keyDrafts[p.id] || "").trim()}
                    onClick={() => void handleSaveKey(p.id)}
                  >
                    Save
                  </button>
                  {p.configured && p.secret_source === "vault" && (
                    <button type="button" className="ce-btn" disabled={savingId === p.id} onClick={() => void handleDeleteKey(p.id)} title="Delete stored key">
                      <Trash2 size={13} />
                    </button>
                  )}
                </div>
              </div>
            )}

            <div style={{ display: "flex", justifyContent: "flex-end", paddingTop: 6, borderTop: "1px solid var(--ce-border)" }}>
              <button
                type="button"
                className="ce-btn"
                disabled={testingId === p.id || p.policy_disabled}
                onClick={() => void handleTest(p.id)}
              >
                <Plug size={12} /> {p.policy_disabled ? "Locked" : testingId === p.id ? "Testing..." : "Test & Discover"}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
