import React, { useEffect, useRef, useState } from "react";
import {
  Bot,
  ChevronDown,
  ChevronRight,
  Download,
  Grid,
  KeyRound,
  Keyboard,
  Maximize2,
  Minimize2,
  Redo2,
  Settings,
  SunMoon,
  Undo2,
  X,
  ZoomIn,
  ZoomOut,
} from "lucide-react";
import type { CreatorEngineClient } from "@creator-engine/sdk";

export function WorkspaceHeaderBar({
  title,
  paradigm,
  subtitle,
  badgeText,
  canUndo,
  canRedo,
  onUndo,
  onRedo,
  zoom,
  onZoomChange,
  showGrid,
  onToggleGrid,
  onFullscreen,
  exportLabel,
  onOpenExport,
  onOpenAssistant,
  extraControls,
}: {
  title: string;
  paradigm: string;
  subtitle?: string;
  badgeText?: string;
  canUndo?: boolean;
  canRedo?: boolean;
  onUndo?: () => void;
  onRedo?: () => void;
  zoom?: number;
  onZoomChange?: (z: number) => void;
  showGrid?: boolean;
  onToggleGrid?: () => void;
  onFullscreen?: () => void;
  exportLabel?: string;
  onOpenExport?: () => void;
  onOpenAssistant?: () => void;
  extraControls?: React.ReactNode;
}): React.ReactElement {
  return (
    <div className="ce-precision-bar">
      <div style={{ display: "flex", alignItems: "center", gap: 10, minWidth: 0, flexWrap: "wrap" }}>
        <span className="ce-badge ce-badge-cobalt">{badgeText || paradigm}</span>
        <div>
          <strong className="ce-serif" style={{ fontSize: 16.5 }}>{title}</strong>
          {subtitle && <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>{subtitle}</div>}
        </div>
      </div>

      <div style={{ display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
        {onUndo && (
          <button
            type="button"
            className="ce-btn"
            style={{ padding: "5px 9px" }}
            disabled={!canUndo}
            onClick={onUndo}
            title="Undo (Ctrl+Z)"
            aria-label="Undo"
          >
            <Undo2 size={13} />
          </button>
        )}
        {onRedo && (
          <button
            type="button"
            className="ce-btn"
            style={{ padding: "5px 9px" }}
            disabled={!canRedo}
            onClick={onRedo}
            title="Redo (Ctrl+Shift+Z)"
            aria-label="Redo"
          >
            <Redo2 size={13} />
          </button>
        )}
        {typeof zoom === "number" && onZoomChange && (
          <div style={{ display: "inline-flex", alignItems: "center", gap: 4, padding: "2px 6px", borderRadius: 8, border: "1px solid var(--ce-border)", background: "var(--ce-surface)" }}>
            <button
              type="button"
              className="ce-btn"
              style={{ padding: "3px 6px", border: "none", background: "transparent" }}
              onClick={() => onZoomChange(Math.max(0.4, Number((zoom - 0.1).toFixed(2))))}
              title="Zoom Out"
              aria-label="Zoom out"
            >
              <ZoomOut size={13} />
            </button>
            <span className="ce-mono" style={{ fontSize: 11, minWidth: 38, textAlign: "center" }}>
              {Math.round(zoom * 100)}%
            </span>
            <button
              type="button"
              className="ce-btn"
              style={{ padding: "3px 6px", border: "none", background: "transparent" }}
              onClick={() => onZoomChange(Math.min(2.0, Number((zoom + 0.1).toFixed(2))))}
              title="Zoom In"
              aria-label="Zoom in"
            >
              <ZoomIn size={13} />
            </button>
          </div>
        )}
        {onToggleGrid && (
          <button
            type="button"
            className={showGrid ? "ce-btn ce-btn-cyan" : "ce-btn"}
            style={{ padding: "5px 9px" }}
            onClick={onToggleGrid}
            title="Toggle Grid / Safe Zones"
          >
            <Grid size={13} /> Guides
          </button>
        )}
        {extraControls}
        {onFullscreen && (
          <button
            type="button"
            className="ce-btn"
            style={{ padding: "5px 9px" }}
            onClick={onFullscreen}
            title="Fullscreen Preview"
          >
            <Maximize2 size={13} /> Preview
          </button>
        )}
        {onOpenExport && (
          <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "5px 11px" }} onClick={onOpenExport}>
            <Download size={13} /> {exportLabel || "Export"}
          </button>
        )}
        {onOpenAssistant && (
          <button type="button" className="ce-btn" style={{ padding: "5px 9px" }} onClick={onOpenAssistant} title="Ask AI Assistant">
            <Bot size={13} />
          </button>
        )}
      </div>
    </div>
  );
}

export function CollapsibleSection({
  title,
  defaultOpen = true,
  rightTag,
  children,
}: {
  title: string;
  defaultOpen?: boolean;
  rightTag?: React.ReactNode;
  children: React.ReactNode;
}): React.ReactElement {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "grid", gap: 8 }}>
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        style={{
          background: "transparent",
          border: "none",
          padding: 0,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          width: "100%",
          cursor: "pointer",
          textAlign: "left",
        }}
      >
        <span style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 12, fontWeight: 700, color: "var(--ce-text)" }}>
          {open ? <ChevronDown size={13} /> : <ChevronRight size={13} />}
          {title}
        </span>
        {rightTag}
      </button>
      {open && children}
    </div>
  );
}

export function InspectorTabs<T extends string>({
  tabs,
  active,
  onChange,
}: {
  tabs: Array<{ id: T; label: string }>;
  active: T;
  onChange: (next: T) => void;
}): React.ReactElement {
  return (
    <div className="ce-inspector-tabs" role="tablist">
      {tabs.map((t) => (
        <button
          key={t.id}
          type="button"
          role="tab"
          aria-selected={active === t.id}
          className={`ce-tab-pill ${active === t.id ? "active" : ""}`}
          onClick={() => onChange(t.id)}
        >
          {t.label}
        </button>
      ))}
    </div>
  );
}

export function StudioSettingsModal({
  open,
  onClose,
  theme,
  onToggleTheme,
  reducedMotion,
  onToggleReducedMotion,
  autosaveEnabled,
  onToggleAutosave,
  defaultAspect = "1:1",
  onDefaultAspectChange,
  exportDirectory,
  onSelectExportDir,
  onWindowAction,
  client,
  workspaceId,
  onNotify,
}: {
  open: boolean;
  onClose: () => void;
  theme: "light" | "dark";
  onToggleTheme: () => void;
  reducedMotion: boolean;
  onToggleReducedMotion: () => void;
  autosaveEnabled: boolean;
  onToggleAutosave: () => void;
  defaultAspect?: string;
  onDefaultAspectChange?: (next: string) => void;
  exportDirectory: string;
  onSelectExportDir?: () => void;
  onWindowAction?: (action: "minimize" | "maximize" | "close") => void;
  client?: CreatorEngineClient;
  workspaceId?: string;
  onNotify?: (msg: string, isError?: boolean) => void;
}): React.ReactElement | null {
  const [settingsTab, setSettingsTab] = useState<"general" | "providers">("general");
  const [providers, setProviders] = useState<Array<Record<string, unknown>>>([]);
  const [loadingProviders, setLoadingProviders] = useState(false);
  const [providerError, setProviderError] = useState<string | null>(null);
  const [offlineMode, setOfflineMode] = useState(false);
  const [freeOnlyMode, setFreeOnlyMode] = useState(true);
  const [keyDrafts, setKeyDrafts] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);

  const loadProvidersRegistry = React.useCallback(() => {
    if (!client || !workspaceId) return;
    setLoadingProviders(true);
    setProviderError(null);
    client
      .listExternalProviders(workspaceId)
      .then((r) => {
        setProviders(r.data.providers || []);
        setOfflineMode(Boolean(r.data.settings?.offline_mode));
        setFreeOnlyMode(Boolean(r.data.settings?.free_only_mode));
      })
      .catch((err: unknown) => {
        setProviderError((err as Error)?.message || "Unable to load external provider registry.");
      })
      .finally(() => {
        setLoadingProviders(false);
      });
  }, [client, workspaceId]);

  React.useEffect(() => {
    if (!open || !client || !workspaceId) return;
    loadProvidersRegistry();
  }, [open, client, workspaceId, loadProvidersRegistry]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  const togglePolicy = async (field: "offline_mode" | "free_only_mode", val: boolean) => {
    if (!client || !workspaceId) return;
    setBusy(true);
    try {
      await client.updateExternalProviderSettings({
        workspace_id: workspaceId,
        [field]: val,
      });
      if (field === "offline_mode") setOfflineMode(val);
      else setFreeOnlyMode(val);
      onNotify?.(`Updated ${field} to ${String(val)}.`);
    } catch (err) {
      onNotify?.((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const saveProviderKey = async (providerId: string) => {
    const val = (keyDrafts[providerId] || "").trim();
    if (!val || !client || !workspaceId) return;
    setBusy(true);
    try {
      await client.saveExternalCredential(providerId, workspaceId, val);
      setKeyDrafts((p) => ({ ...p, [providerId]: "" }));
      const r = await client.listExternalProviders(workspaceId);
      setProviders(r.data.providers || []);
      onNotify?.(`Encrypted and verified ${providerId} credential in local vault.`);
    } catch (err) {
      onNotify?.((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="ce-modal-backdrop" onClick={onClose}>
      <div className="ce-modal-card" role="dialog" aria-modal="true" aria-label="Workspace Settings" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <Settings size={16} />
            <h2 className="ce-serif" style={{ margin: 0, fontSize: 20 }}>Studio &amp; Desktop Settings</h2>
          </div>
          <button type="button" className="ce-btn" style={{ padding: "4px 8px" }} onClick={onClose} aria-label="Close settings">
            <X size={14} />
          </button>
        </div>

        <InspectorTabs
          tabs={[
            { id: "general", label: "Workspace & Window" },
            {
              id: "providers",
              label: loadingProviders ? "API Vault & Offline (...)" : `API Vault & Offline (${providers.length})`,
            },
          ]}
          active={settingsTab}
          onChange={setSettingsTab}
        />

        {settingsTab === "general" ? (
          <div style={{ display: "grid", gap: 10 }}>
            <div style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <strong style={{ fontSize: 13 }}>Interface Theme</strong>
                <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>ATELIER Warm Ivory Light or Graphite Dark</div>
              </div>
              <button type="button" className="ce-btn" onClick={onToggleTheme}>
                <SunMoon size={14} /> {theme === "dark" ? "Dark Mode" : "Light Mode"}
              </button>
            </div>

            <div style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <strong style={{ fontSize: 13 }}>Reduced Motion Accessibility</strong>
                <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>Disable panel, orb, and shimmer transitions</div>
              </div>
              <button type="button" className={`ce-btn ${reducedMotion ? "ce-btn-primary" : ""}`} onClick={onToggleReducedMotion}>
                {reducedMotion ? "Enabled" : "Standard Motion"}
              </button>
            </div>

            <div style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <strong style={{ fontSize: 13 }}>Workspace Recovery Autosave</strong>
                <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>Persist active scene, project, and studio state in browser &amp; desktop</div>
              </div>
              <button type="button" className={`ce-btn ${autosaveEnabled ? "ce-btn-primary" : ""}`} onClick={onToggleAutosave}>
                {autosaveEnabled ? "Autosave On" : "Manual Only"}
              </button>
            </div>

            {onDefaultAspectChange && (
              <div style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10 }}>
                <div>
                  <strong style={{ fontSize: 13 }}>Default Canvas Aspect Ratio</strong>
                  <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>Persisted to workspace studio settings API</div>
                </div>
                <select
                  className="ce-select"
                  aria-label="Default Canvas Aspect Ratio"
                  style={{ width: 130 }}
                  value={defaultAspect}
                  onChange={(e) => onDefaultAspectChange(e.target.value)}
                >
                  <option value="1:1">1:1 Square</option>
                  <option value="4:5">4:5 Portrait</option>
                  <option value="9:16">9:16 Vertical</option>
                  <option value="16:9">16:9 Widescreen</option>
                  <option value="1.91:1">1.91:1 Ad Banner</option>
                </select>
              </div>
            )}

            {onSelectExportDir && (
              <div style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", display: "grid", gap: 8 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <strong style={{ fontSize: 13 }}>Desktop Default Export Directory</strong>
                  <button type="button" className="ce-btn" onClick={onSelectExportDir}>Choose Folder</button>
                </div>
                <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)", wordBreak: "break-all" }}>
                  {exportDirectory || "Default OS Documents / Sidecar Exports"}
                </div>
              </div>
            )}

            {onWindowAction && (
              <div style={{ padding: 12, borderRadius: 8, background: "var(--ce-elevated)", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                <strong style={{ fontSize: 13 }}>Desktop Window Controls</strong>
                <div style={{ display: "flex", gap: 6 }}>
                  <button type="button" className="ce-btn" onClick={() => onWindowAction("minimize")}>
                    <Minimize2 size={13} /> Minimize
                  </button>
                  <button type="button" className="ce-btn" onClick={() => onWindowAction("maximize")}>
                    <Maximize2 size={13} /> Maximize / Restore
                  </button>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div style={{ display: "grid", gap: 10 }}>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
              <div style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <strong style={{ fontSize: 12.5 }}>Strict Offline Mode</strong>
                  <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>Block external calls</div>
                </div>
                <button type="button" className={`ce-btn ${offlineMode ? "ce-btn-primary" : ""}`} disabled={busy || !workspaceId} onClick={() => void togglePolicy("offline_mode", !offlineMode)}>
                  {offlineMode ? "ON" : "OFF"}
                </button>
              </div>
              <div style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <strong style={{ fontSize: 12.5 }}>Verified Free Only</strong>
                  <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>$0 models &amp; CC0 only</div>
                </div>
                <button type="button" className={`ce-btn ${freeOnlyMode ? "ce-btn-primary" : ""}`} disabled={busy || !workspaceId} onClick={() => void togglePolicy("free_only_mode", !freeOnlyMode)}>
                  {freeOnlyMode ? "ON" : "OFF"}
                </button>
              </div>
            </div>

            <div style={{ display: "grid", gap: 8, maxHeight: 290, overflowY: "auto" }}>
              {loadingProviders && providers.length === 0 && (
                <div style={{ padding: 14, borderRadius: 8, background: "var(--ce-elevated)", fontSize: 12, color: "var(--ce-muted)" }}>
                  Loading registered AI &amp; creative resource providers...
                </div>
              )}
              {providerError && (
                <div style={{ padding: 12, borderRadius: 8, background: "rgba(220,38,38,0.12)", color: "#fca5a5", fontSize: 12, display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                  <span>{providerError}</span>
                  <button type="button" className="ce-btn" onClick={loadProvidersRegistry}>Retry</button>
                </div>
              )}
              {!loadingProviders && !providerError && providers.length === 0 && (
                <div style={{ padding: 14, borderRadius: 8, background: "var(--ce-elevated)", fontSize: 12, color: "var(--ce-muted)" }}>
                  No external providers returned yet. Open Studio 16 (Providers &amp; Vault) for full model discovery.
                </div>
              )}
              {providers.map((p) => {
                const pid = String(p.id);
                const requiresKey = Boolean(p.requires_key);
                const disabled = Boolean(p.disabled);
                return (
                  <div key={pid} style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", display: "grid", gap: 6 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
                      <div>
                        <strong style={{ fontSize: 12.5 }}>{String(p.name)}</strong>{" "}
                        <span className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>{String(p.category)}</span>
                      </div>
                      <span className={`ce-badge ${disabled ? "ce-badge-warn" : p.configured ? "ce-badge-ok" : ""}`}>
                        {String(p.status || (p.configured ? "ready" : "unconfigured"))}
                      </span>
                    </div>
                    {requiresKey && !disabled && (
                      <div style={{ display: "flex", gap: 6 }}>
                        <input
                          className="ce-input"
                          type="password"
                          placeholder={String(p.key_placeholder || `Enter ${String(p.name)} API key...`)}
                          value={keyDrafts[pid] || ""}
                          onChange={(e) => setKeyDrafts((prev) => ({ ...prev, [pid]: e.target.value }))}
                          style={{ padding: "5px 8px", fontSize: 11.5 }}
                        />
                        <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "5px 10px", fontSize: 11 }} disabled={busy || !keyDrafts[pid]} onClick={() => void saveProviderKey(pid)}>
                          <KeyRound size={12} /> Save
                        </button>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export function KeyboardShortcutsModal({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}): React.ReactElement | null {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;
  const rows: Array<[string, string]> = [
    ["Ctrl + K", "Open Global Command Palette (All 15 Studios)"],
    ["Ctrl + /", "Open Keyboard Shortcuts Reference"],
    ["Ctrl + N", "Jump to Project Launcher & New Project"],
    ["Ctrl + O", "Open .ceproj Desktop Project Snapshot"],
    ["Ctrl + S", "Write Local Workspace Recovery Snapshot"],
    ["Ctrl + Shift + S", "Save Project Snapshot As (.ceproj)"],
    ["F11", "Toggle Desktop Fullscreen Workspace"],
    ["Escape", "Close Drawers, Command Palette & Dialogs"],
  ];

  return (
    <div className="ce-modal-backdrop" onClick={onClose}>
      <div className="ce-modal-card" role="dialog" aria-modal="true" aria-label="Keyboard Shortcuts" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <Keyboard size={16} />
            <h2 className="ce-serif" style={{ margin: 0, fontSize: 20 }}>Keyboard Shortcuts</h2>
          </div>
          <button type="button" className="ce-btn" style={{ padding: "4px 8px" }} onClick={onClose} aria-label="Close shortcuts">
            <X size={14} />
          </button>
        </div>

        <div style={{ display: "grid", gap: 6 }}>
          {rows.map(([keys, desc]) => (
            <div
              key={keys}
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 12,
                padding: "9px 12px",
                borderRadius: 8,
                background: "var(--ce-elevated)",
              }}
            >
              <span style={{ fontSize: 12.5 }}>{desc}</span>
              <kbd className="ce-mono" style={{ padding: "3px 8px", borderRadius: 4, border: "1px solid var(--ce-border-strong)", fontSize: 11 }}>
                {keys}
              </kbd>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export interface ContextualMenuItem {
  id: string;
  label: string;
  shortcut?: string;
  danger?: boolean;
  onSelect: () => void;
}

export function ContextualMenu({
  label,
  icon,
  items,
}: {
  label: string;
  icon?: React.ReactNode;
  items: ContextualMenuItem[];
}): React.ReactElement {
  const [open, setOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!open) return;
    const onDocClick = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) setOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("mousedown", onDocClick);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("mousedown", onDocClick);
      window.removeEventListener("keydown", onKey);
    };
  }, [open]);

  return (
    <div className="ce-menu-wrap" ref={wrapRef}>
      <button
        type="button"
        className="ce-btn"
        aria-haspopup="menu"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
      >
        {icon}
        <span>{label}</span>
        <ChevronDown size={13} />
      </button>
      {open && (
        <div className="ce-menu-popover" role="menu" aria-label={label}>
          {items.map((it) => (
            <button
              key={it.id}
              type="button"
              role="menuitem"
              className="ce-menu-item"
              style={it.danger ? { color: "var(--ce-danger)" } : undefined}
              onClick={() => {
                setOpen(false);
                it.onSelect();
              }}
            >
              <span>{it.label}</span>
              {it.shortcut && <kbd className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>{it.shortcut}</kbd>}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export function LoadingSkeletonBlock({ lines = 3, height = 140 }: { lines?: number; height?: number }): React.ReactElement {
  return (
    <div className="ce-card" aria-busy="true" aria-label="Loading workspace studio" style={{ display: "grid", gap: 10 }}>
      <div className="ce-skeleton" style={{ height: Math.max(48, Math.round(height * 0.55)) }} />
      {Array.from({ length: lines }).map((_, idx) => (
        <div key={idx} className="ce-skeleton" style={{ height: 16, width: idx === lines - 1 ? "64%" : "100%" }} />
      ))}
    </div>
  );
}
