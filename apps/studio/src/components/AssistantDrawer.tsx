/**
 * Creator Engine — Centralized Creative AI Assistant Drawer
 * Connects Writing, Design SceneGraph Reflow, Campaign Factory, and BrandDNA checks
 * with strict confirmation gates for workspace mutations.
 */

import React, { useEffect, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";

interface Props {
  open: boolean;
  onClose: () => void;
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  brandVersionId: string;
  targetSceneId?: string;
  studioContext?: string;
  onActionCompleted: (tabHint?: string, newSceneId?: string) => Promise<void>;
  onNotify: (msg: string, isError?: boolean) => void;
}

interface MessageEntry {
  id: string;
  role: "user" | "assistant";
  text: string;
  intent?: string;
  requiresConfirmation?: boolean;
  pendingPrompt?: string;
  warnings?: string[];
  details?: Record<string, unknown>;
}

const QUICK_PROMPTS = [
  "Check BrandDNA & QualityGate status",
  "Reflow active scene to 9:16 portrait",
  "Create multi-channel launch campaign deliverables",
  "Write product launch social caption",
];

export function AssistantDrawer({
  open,
  onClose,
  client,
  workspaceId,
  projectId,
  brandVersionId,
  targetSceneId,
  studioContext = "design",
  onActionCompleted,
  onNotify,
}: Props): React.ReactElement | null {
  const [prompt, setPrompt] = useState("");
  const [busy, setBusy] = useState(false);
  const [useLiveAi, setUseLiveAi] = useState(false);
  const [providerId, setProviderId] = useState("");
  const WELCOME_MSG: MessageEntry = {
    id: "welcome",
    role: "assistant",
    text: "Ask me to audit BrandDNA/QualityGate, reflow a scene aspect ratio, assemble Campaign Factory deliverables, or draft governed copy. Mutating actions ask for confirmation first.",
  };
  const threadKey = workspaceId ? `ce_copilot_thread_${workspaceId}` : "ce_copilot_thread_default";
  const [messages, setMessages] = useState<MessageEntry[]>(() => {
    try {
      const raw = localStorage.getItem(threadKey);
      if (raw) {
        const parsed = JSON.parse(raw) as MessageEntry[];
        if (Array.isArray(parsed) && parsed.length > 0) return parsed;
      }
    } catch {
      // ignore
    }
    return [WELCOME_MSG];
  });

  useEffect(() => {
    try {
      localStorage.setItem(threadKey, JSON.stringify(messages.slice(-30)));
    } catch {
      // ignore
    }
  }, [messages, threadKey]);

  if (!open) return null;

  const submitCommand = async (rawPrompt: string, confirmed: boolean) => {
    const clean = rawPrompt.trim();
    if (!clean || !workspaceId) return;
    setBusy(true);
    if (!confirmed) {
      setMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: "user", text: clean }]);
    }
    try {
      const historyPayload = messages
        .filter((m) => m.id !== "welcome")
        .slice(-10)
        .map((m) => ({ role: m.role, content: m.text }));
      const res = await client.askAssistant({
        workspace_id: workspaceId,
        prompt: clean,
        project_id: projectId || undefined,
        brand_version_id: brandVersionId || undefined,
        scene_id: targetSceneId || undefined,
        confirmed,
        studio_context: studioContext || "design",
        use_live_ai: useLiveAi,
        provider_id: useLiveAi && providerId ? providerId : undefined,
        messages: historyPayload,
      });
      const d = res.data;
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          text: d.summary,
          intent: d.intent,
          requiresConfirmation: d.requires_confirmation,
          pendingPrompt: d.requires_confirmation ? clean : undefined,
          warnings: d.warnings,
          details: d.result,
        },
      ]);
      if (d.status === "executed") {
        const createdScene = d.result && typeof d.result.scene_id === "string" ? d.result.scene_id : undefined;
        const tabHint = d.intent === "create_campaign" ? "campaigns" : d.intent === "generate_copy" ? "writing" : createdScene ? "design" : undefined;
        await onActionCompleted(tabHint, createdScene);
        onNotify(`Assistant executed "${d.intent}".`);
      }
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <aside
      aria-label="Creative AI Assistant"
      style={{
        position: "fixed",
        top: 0,
        right: 0,
        bottom: 0,
        width: 410,
        maxWidth: "96vw",
        background: "var(--ce-surface)",
        borderLeft: "1px solid var(--ce-border)",
        zIndex: 80,
        display: "grid",
        gridTemplateRows: "auto auto 1fr auto",
        padding: 16,
        gap: 12,
        boxShadow: "-12px 0 36px rgba(0,0,0,0.45)",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span className="ce-ai-orb">AI</span>
          <div>
            <strong style={{ fontSize: 15 }}>Creative AI Assistant</strong>
            <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>Rule-Bounded · Confirmed Mutations</div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 6 }}>
          <button
            type="button"
            className="ce-btn"
            style={{ padding: "4px 8px", fontSize: 11 }}
            onClick={() => {
              const blob = new Blob([JSON.stringify({ workspaceId, studioContext, messages }, null, 2)], { type: "application/json" });
              const url = URL.createObjectURL(blob);
              const a = document.createElement("a");
              a.href = url;
              a.download = `copilot-${studioContext || "studio"}.json`;
              a.click();
              URL.revokeObjectURL(url);
            }}
          >
            Export
          </button>
          <button
            type="button"
            className="ce-btn"
            style={{ padding: "4px 8px", fontSize: 11 }}
            onClick={() => setMessages([WELCOME_MSG])}
          >
            Clear
          </button>
          <button type="button" className="ce-btn" style={{ padding: "4px 10px" }} onClick={onClose}>
            Close
          </button>
        </div>
      </div>

      <div style={{ display: "grid", gap: 8 }}>
        <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: 8, fontSize: 11 }}>
          <label style={{ display: "inline-flex", alignItems: "center", gap: 6, cursor: "pointer" }}>
            <input
              type="checkbox"
              checked={useLiveAi}
              onChange={(e) => setUseLiveAi(e.target.checked)}
            />
            <span>Live AI</span>
          </label>
          {useLiveAi && (
            <select
              className="ce-input"
              aria-label="Assistant AI Provider"
              value={providerId}
              onChange={(e) => setProviderId(e.target.value)}
              style={{ fontSize: 11, padding: "2px 6px", width: "auto" }}
            >
              <option value="">Auto (Configured / Local)</option>
              <option value="ollama">Ollama (Local)</option>
              <option value="gemini">Google Gemini</option>
              <option value="groq">Groq</option>
              <option value="openrouter">OpenRouter</option>
              <option value="huggingface">Hugging Face</option>
            </select>
          )}
          <span className="ce-badge" style={{ fontSize: 10, marginLeft: "auto" }}>
            Context: {studioContext}
          </span>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
          {QUICK_PROMPTS.map((qp) => (
            <button
              key={qp}
              type="button"
              className="ce-btn"
              style={{ fontSize: 11, padding: "4px 8px" }}
              disabled={busy}
              onClick={() => submitCommand(qp, false)}
            >
              {qp}
            </button>
          ))}
        </div>
      </div>

      <div style={{ overflowY: "auto", display: "grid", gap: 10, alignContent: "start", paddingRight: 4 }}>
        {messages.map((m) => (
          <div
            key={m.id}
            style={{
              padding: 10,
              borderRadius: 8,
              background: m.role === "user" ? "rgba(255, 74, 31, 0.16)" : "var(--ce-elevated)",
              border: m.role === "user" ? "1px solid rgba(255, 74, 31, 0.45)" : "1px solid var(--ce-border)",
              fontSize: 12,
              display: "grid",
              gap: 6,
            }}
          >
            <div style={{ fontWeight: 700, fontSize: 11, color: "var(--ce-muted)" }}>
              {m.role === "user" ? "YOU" : `ASSISTANT${m.intent ? ` · ${m.intent}` : ""}`}
            </div>
            <div style={{ whiteSpace: "pre-wrap" }}>{m.text}</div>
            {m.warnings && m.warnings.length > 0 && (
              <div style={{ fontSize: 11, color: "var(--ce-warn)" }}>{m.warnings.join(" | ")}</div>
            )}
            {m.requiresConfirmation && m.pendingPrompt && (
              <button
                type="button"
                className="ce-btn ce-btn-primary"
                style={{ fontSize: 11, justifySelf: "start" }}
                disabled={busy}
                onClick={() => submitCommand(m.pendingPrompt!, true)}
              >
                Confirm & Execute Action
              </button>
            )}
          </div>
        ))}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          const cur = prompt;
          setPrompt("");
          submitCommand(cur, false);
        }}
        style={{ display: "flex", gap: 8 }}
      >
        <input
          className="ce-input"
          placeholder="Ask Assistant to reflow, audit, or write..."
          value={prompt}
          disabled={busy}
          onChange={(e) => setPrompt(e.target.value)}
        />
        <button type="submit" className="ce-btn ce-btn-primary" disabled={busy || !prompt.trim()}>
          Send
        </button>
      </form>
    </aside>
  );
}
