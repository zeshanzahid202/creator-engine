import React, { useCallback, useEffect, useState } from "react";
import {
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
  Trash2,
  WifiOff,
} from "lucide-react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import { WorkspaceHeaderBar } from "./WorkspaceFramework";

interface DiscoveredModel {
  id: string;
  name: string;
  is_free: boolean;
  pricing_label: string;
  context_length?: number;
  size_mb?: number;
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
  selected_model?: string;
  discovered_models: DiscoveredModel[];
  total_discovered_models: number;
  free_only_filtered: boolean;
  commercial_use: boolean;
  attribution_required: boolean;
  key_placeholder?: string;
  latency_ms?: number;
  error?: string;
  quota?: { label: string; used: string; limit: string; cost: string };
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
    ai_fallback_order: string[];
    selected_models: Record<string, string>;
  }>({
    offline_mode: false,
    free_only_mode: true,
    ai_fallback_order: ["ollama", "groq", "gemini", "openrouter", "huggingface"],
    selected_models: {},
  });
  const [loading, setLoading] = useState(true);
  const [testingId, setTestingId] = useState<string | null>(null);
  const [savingId, setSavingId] = useState<string | null>(null);
  const [keyDrafts, setKeyDrafts] = useState<Record<string, string>>({});
  const [prompt, setPrompt] = useState("Write one crisp 10-word launch headline for a creative desktop studio.");
  const [selectedAiProvider, setSelectedAiProvider] = useState("auto");
  const [genBusy, setGenBusy] = useState(false);
  const [genOutput, setGenOutput] = useState<{ provider_name: string; model: string; local: boolean; latency_ms: number; text: string } | null>(null);
  const [genError, setGenError] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setLoading(true);
    try {
      const res = await client.listExternalProviders();
      setProviders((res.data.providers || []) as unknown as ProviderEntry[]);
      if (res.data.settings) setSettings(res.data.settings);
    } catch (err) {
      onNotify(`Failed to load ProviderRegistry: ${(err as Error).message}`, true);
    } finally {
      setLoading(false);
    }
  }, [client]);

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

  const handleGenerate = async () => {
    setGenBusy(true);
    setGenOutput(null);
    setGenError(null);
    try {
      const res = await client.generateLiveAI({
        workspace_id: workspaceId,
        prompt,
        provider_id: selectedAiProvider === "auto" ? null : selectedAiProvider,
        max_tokens: 120,
      });
      setGenOutput(res.data);
    } catch (err) {
      setGenError((err as Error).message);
    } finally {
      setGenBusy(false);
    }
  };

  const badgeClass = (status: string) => {
    if (status === "connected" || status === "ready") return "ce-badge ce-badge-ok";
    if (status === "disabled" || status === "error") return "ce-badge ce-badge-err";
    return "ce-badge";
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
            <button type="button" className="ce-btn" disabled={loading} onClick={() => void loadAll()}>
              <RefreshCw size={13} /> Refresh
            </button>
          </div>
        }
      />

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))", gap: 12 }}>
        <div className="ce-card" style={{ padding: 14 }}>
          <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>ACTIVE / READY</div>
          <div style={{ fontSize: 22, fontWeight: 700, marginTop: 4 }}>{activeCount}</div>
          <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>of {providers.length} registered</div>
        </div>
        <div className="ce-card" style={{ padding: 14 }}>
          <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>AWAITING KEYS</div>
          <div style={{ fontSize: 22, fontWeight: 700, marginTop: 4 }}>{awaitingCount}</div>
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
                  <span className={badgeClass(p?.status || "offline")} style={{ fontSize: 9 }}>
                    {(p?.status || "offline").toUpperCase()}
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
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
            <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6 }}>
              <Cpu size={14} /> Live Inference Verification
            </strong>
            <select className="ce-select" value={selectedAiProvider} onChange={(e) => setSelectedAiProvider(e.target.value)}>
              <option value="auto">Auto Fallback Chain</option>
              <option value="ollama">Ollama (Optional Local)</option>
              <option value="groq">Groq</option>
              <option value="gemini">Google Gemini</option>
              <option value="openrouter">OpenRouter</option>
              <option value="huggingface">Hugging Face</option>
            </select>
          </div>
          <textarea className="ce-input" rows={2} value={prompt} onChange={(e) => setPrompt(e.target.value)} />
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>POST /api/v1/providers/ai/generate</span>
            <button type="button" className="ce-btn ce-btn-primary" disabled={genBusy} onClick={() => void handleGenerate()}>
              <Sparkles size={13} /> {genBusy ? "Running..." : "Run Real Request"}
            </button>
          </div>
          {genOutput && (
            <div style={{ padding: 10, borderRadius: 6, border: "1px solid var(--ce-teal)", background: "var(--ce-bg)", fontSize: 12 }}>
              <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)", marginBottom: 4 }}>
                <CheckCircle2 size={11} style={{ verticalAlign: "middle" }} /> {genOutput.provider_name} · {genOutput.model} · {genOutput.latency_ms} ms
              </div>
              {genOutput.text}
            </div>
          )}
          {genError && (
            <div style={{ padding: 10, borderRadius: 6, border: "1px solid #dc2626", background: "var(--ce-bg)", fontSize: 11 }}>
              <AlertCircle size={12} style={{ verticalAlign: "middle" }} /> {genError}
            </div>
          )}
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
                  <span className={badgeClass(p.status)} style={{ fontSize: 9 }}>{p.status.toUpperCase()}</span>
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
            </div>

            {p.quota && (
              <div className="ce-mono" style={{ fontSize: 10, padding: "6px 8px", borderRadius: 6, background: "var(--ce-bg)", border: "1px solid var(--ce-border)" }}>
                {p.quota.label}: {p.quota.used} / {p.quota.limit} ({p.quota.cost})
              </div>
            )}

            {(p.disabled_reason || p.error) && (
              <div style={{ fontSize: 11, color: "var(--ce-muted)", padding: "6px 8px", borderRadius: 6, border: "1px solid var(--ce-border)", background: "var(--ce-bg)" }}>
                {p.policy_disabled ? <Lock size={11} style={{ verticalAlign: "middle", marginRight: 5 }} /> : <AlertCircle size={11} style={{ verticalAlign: "middle", marginRight: 5 }} />}
                {p.disabled_reason || p.error}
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
                      {m.id} — {m.pricing_label}
                    </option>
                  ))}
                </select>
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
