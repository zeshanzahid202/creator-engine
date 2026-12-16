import React, { Suspense, lazy, useEffect, useMemo, useState } from "react";
import { DEFAULT_WHITE_LABEL_CONFIG } from "@creator-engine/shared-contracts";
import { SCENE_ENGINE_SCHEMA_VERSION } from "@creator-engine/scene-engine";
import { BRAND_ENGINE_SCHEMA_VERSION, type BrandDNAV1 } from "@creator-engine/brand-engine";
import { CreatorEngineClient } from "@creator-engine/sdk";

const DesignCanvasStudio = lazy(() =>
  import("./components/DesignCanvasStudio").then((m) => ({ default: m.DesignCanvasStudio }))
);
const BrandStudioPanel = lazy(() =>
  import("./components/ProductionPanels").then((m) => ({ default: m.BrandStudioPanel }))
);
const CampaignFactoryPanel = lazy(() =>
  import("./components/ProductionPanels").then((m) => ({ default: m.CampaignFactoryPanel }))
);
const WritingStudioPanel = lazy(() =>
  import("./components/ProductionPanels").then((m) => ({ default: m.WritingStudioPanel }))
);
const AssetsAudioVideoPanel = lazy(() =>
  import("./components/ProductionPanels").then((m) => ({ default: m.AssetsAudioVideoPanel }))
);
const ReviewApprovalPanel = lazy(() =>
  import("./components/ProductionPanels").then((m) => ({ default: m.ReviewApprovalPanel }))
);
const WorkflowOrchestratorPanel = lazy(() =>
  import("./components/WorkflowAndBatchPanel").then((m) => ({ default: m.WorkflowOrchestratorPanel }))
);
const BatchAutomationPanel = lazy(() =>
  import("./components/WorkflowAndBatchPanel").then((m) => ({ default: m.BatchAutomationPanel }))
);
const ImageStudioPanel = lazy(() =>
  import("./components/ImageAndAnimationPanel").then((m) => ({ default: m.ImageStudioPanel }))
);
const AnimationStudioPanel = lazy(() =>
  import("./components/ImageAndAnimationPanel").then((m) => ({ default: m.AnimationStudioPanel }))
);
const ClippingAndVideoGenPanel = lazy(() =>
  import("./components/ClippingAndVideoGenPanel").then((m) => ({ default: m.ClippingAndVideoGenPanel }))
);
const AnalyticsAndPublishingPanel = lazy(() =>
  import("./components/AnalyticsAndPublishingPanel").then((m) => ({ default: m.AnalyticsAndPublishingPanel }))
);
const AssistantDrawer = lazy(() =>
  import("./components/AssistantDrawer").then((m) => ({ default: m.AssistantDrawer }))
);

type StudioTab =
  | "overview"
  | "brands"
  | "images"
  | "design"
  | "animation"
  | "campaigns"
  | "workflows"
  | "batch"
  | "writing"
  | "assets"
  | "clipping"
  | "analytics"
  | "reviews";

const API_BASE =
  (typeof import.meta !== "undefined" && import.meta.env && import.meta.env.VITE_API_URL) ||
  "http://127.0.0.1:8000/api/v1";

const TOKEN_STORAGE_KEY = "ce_studio_access_token";

export function App(): React.ReactElement {
  const client = useMemo(() => new CreatorEngineClient({ baseUrl: API_BASE }), []);
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const [token, setToken] = useState<string>(() => localStorage.getItem(TOKEN_STORAGE_KEY) || "");
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [userEmail, setUserEmail] = useState("");

  const [tab, setTab] = useState<StudioTab>("overview");
  const [notice, setNotice] = useState<{ msg: string; isError: boolean } | null>(null);

  const [health, setHealth] = useState<Record<string, unknown> | null>(null);
  const [aiStatus, setAiStatus] = useState<Record<string, Record<string, unknown>> | null>(null);
  const [workspaces, setWorkspaces] = useState<Array<{ id: string; name: string; role: string; plan_tier: string }>>([]);
  const [activeWorkspaceId, setActiveWorkspaceId] = useState("");
  const [projects, setProjects] = useState<Array<{ id: string; title: string; project_type: string; status: string }>>([]);
  const [activeProjectId, setActiveProjectId] = useState("");
  const [newProjectTitle, setNewProjectTitle] = useState("");

  const [brands, setBrands] = useState<Array<{ id: string; brand_kit_id: string; brand_name: string; version_no: number; contrast_ratio: number; dna: BrandDNAV1 }>>([]);
  const [activeBrandId, setActiveBrandId] = useState("");
  const [assets, setAssets] = useState<Array<{ id: string; file_name: string; mime_type: string; file_size_bytes: number; status: string }>>([]);
  const [targetSceneId, setTargetSceneId] = useState<string>("");
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [paletteQuery, setPaletteQuery] = useState("");
  const [projectSearch, setProjectSearch] = useState("");
  const [hydrating, setHydrating] = useState(Boolean(token));
  const [authVerified, setAuthVerified] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [assistantOpen, setAssistantOpen] = useState(false);

  const selectTab = (nextTab: StudioTab) => {
    setTab(nextTab);
    setNotice(null);
    setMobileMenuOpen(false);
  };

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen((v) => !v);
        setPaletteQuery("");
      } else if (e.key === "Escape") {
        setPaletteOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const notify = (msg: string, isError = false) => {
    setNotice({ msg, isError });
  };

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  useEffect(() => {
    client.setAccessToken(token || undefined);
    client
      .getHealth()
      .then((h) => setHealth(h))
      .catch(() => setHealth(null));
  }, [token]);

  const hydrateWorkspaceData = async (wsId: string) => {
    if (!wsId) return;
    setHydrating(true);
    try {
      const [pRes, bRes, aRes, aiRes] = await Promise.all([
        client.listProjects(wsId),
        client.listBrands(wsId),
        client.listMedia(wsId),
        client.getAiProviderStatus(),
      ]);
      setProjects(pRes.data || []);
      setBrands(bRes.data || []);
      setAssets(aRes.data || []);
      setAiStatus(aiRes.data || null);
      if (!activeProjectId && pRes.data?.length) setActiveProjectId(pRes.data[0].id);
      if (!activeBrandId && bRes.data?.length) setActiveBrandId(bRes.data[0].id);
    } finally {
      setHydrating(false);
    }
  };

  useEffect(() => {
    if (!token) {
      setHydrating(false);
      setAuthVerified(false);
      return;
    }
    setHydrating(true);
    client.setAccessToken(token);
    client
      .me()
      .then(async (u) => {
        setUserEmail(u.data.email);
        setAuthVerified(true);
        const wsRes = await client.listWorkspaces();
        const wsList = wsRes.data || [];
        setWorkspaces(wsList);
        if (wsList.length > 0) {
          setActiveWorkspaceId(wsList[0].id);
          await hydrateWorkspaceData(wsList[0].id);
        } else {
          setHydrating(false);
        }
      })
      .catch(() => {
        localStorage.removeItem(TOKEN_STORAGE_KEY);
        setToken("");
        setAuthVerified(false);
        setHydrating(false);
      });
  }, [token]);

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res =
        authMode === "register"
          ? await client.register(email, password, fullName)
          : await client.login(email, password);
      const tok = res.data.access_token;
      localStorage.setItem(TOKEN_STORAGE_KEY, tok);
      client.setAccessToken(tok);
      setToken(tok);
      notify(`Authenticated as ${res.data.email}.`);
    } catch (err) {
      notify((err as Error).message, true);
    }
  };

  const handleLogout = async () => {
    try {
      await client.logout();
    } catch {
      // ignore if token already expired
    }
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    client.setAccessToken(undefined);
    setToken("");
    setUserEmail("");
    setWorkspaces([]);
  };

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeWorkspaceId || !newProjectTitle.trim()) return;
    try {
      const res = await client.createProject(activeWorkspaceId, newProjectTitle.trim());
      setNewProjectTitle("");
      await hydrateWorkspaceData(activeWorkspaceId);
      setActiveProjectId(res.data.id);
      notify(`Project "${res.data.title}" persisted.`);
    } catch (err) {
      notify((err as Error).message, true);
    }
  };

  const activeBrandDna = brands.find((b) => b.id === activeBrandId)?.dna;

  if (!token || !authVerified) {
    if (token && !authVerified) {
      return (
        <main style={{ maxWidth: 460, margin: "64px auto", padding: 20 }}>
          <div className="ce-card">Verifying workspace session...</div>
        </main>
      );
    }
    return (
      <main style={{ maxWidth: 460, margin: "64px auto", padding: 20 }}>
        <div className="ce-card" style={{ display: "grid", gap: 14 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h1 style={{ margin: 0, fontSize: 20 }}>{DEFAULT_WHITE_LABEL_CONFIG.productName}</h1>
            <button type="button" className="ce-btn" onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}>
              {theme === "dark" ? "Light Mode" : "Dark Mode"}
            </button>
          </div>
          <p style={{ margin: 0, fontSize: 13, color: "var(--ce-muted)" }}>
            Sign in with your Argon2id workspace credentials to unlock real BrandDNA, SceneGraph, Campaign Factory & Media pipelines.
          </p>
          {notice && <div className={notice.isError ? "ce-banner-err" : "ce-banner-ok"}>{notice.msg}</div>}
          <div style={{ display: "flex", gap: 8 }}>
            <button type="button" className={`ce-btn ${authMode === "login" ? "ce-btn-primary" : ""}`} onClick={() => setAuthMode("login")}>
              Sign In
            </button>
            <button type="button" className={`ce-btn ${authMode === "register" ? "ce-btn-primary" : ""}`} onClick={() => setAuthMode("register")}>
              Register
            </button>
          </div>
          <form onSubmit={handleAuthSubmit} style={{ display: "grid", gap: 10 }}>
            {authMode === "register" && (
              <div>
                <label className="ce-label">Full Name</label>
                <input className="ce-input" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
              </div>
            )}
            <div>
              <label className="ce-label">Email</label>
              <input className="ce-input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            </div>
            <div>
              <label className="ce-label">Password (min 8 chars)</label>
              <input className="ce-input" type="password" minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} required />
            </div>
            <button className="ce-btn ce-btn-primary" type="submit">
              {authMode === "login" ? "Sign In" : "Create Account"}
            </button>
          </form>
        </div>
      </main>
    );
  }

  return (
    <div className="ce-shell">
      <aside className="ce-sidebar">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
          <div>
            <strong style={{ fontSize: 16 }}>{DEFAULT_WHITE_LABEL_CONFIG.productName}</strong>
            <div style={{ fontSize: 11, color: "var(--ce-muted)", marginTop: 2 }}>
              SceneGraph {SCENE_ENGINE_SCHEMA_VERSION} · BrandDNA {BRAND_ENGINE_SCHEMA_VERSION}
            </div>
          </div>
          <button
            type="button"
            className="ce-btn ce-mobile-toggle"
            aria-expanded={mobileMenuOpen}
            onClick={() => setMobileMenuOpen((v) => !v)}
          >
            {mobileMenuOpen ? "Close" : "Studios"}
          </button>
        </div>

        <nav className={`ce-sidebar-nav ${mobileMenuOpen ? "" : "mobile-collapsed"}`}>
          {(
            [
              ["overview", "Workspace Overview"],
              ["brands", "BrandDNA Studio"],
              ["images", "Image Studio"],
              ["design", "Design Studio"],
              ["animation", "Animation Studio"],
              ["campaigns", "Campaign Factory"],
              ["workflows", "Workflow DAG"],
              ["batch", "Batch Automation"],
              ["writing", "Writing & AI Hub"],
              ["assets", "Assets, Audio & Video"],
              ["clipping", "Clipping & AI Video"],
              ["analytics", "Analytics & Publishing"],
              ["reviews", "Review & Approvals"],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              className={`ce-nav-btn ${tab === id ? "active" : ""}`}
              onClick={() => selectTab(id)}
            >
              <span>{label}</span>
            </button>
          ))}
        </nav>

        <div className={`ce-sidebar-nav ${mobileMenuOpen ? "" : "mobile-collapsed"}`} style={{ marginTop: "auto", fontSize: 11, color: "var(--ce-muted)", borderTop: "1px solid var(--ce-border)", paddingTop: 12 }}>
          <div>Account: {userEmail}</div>
          <div style={{ marginTop: 6 }}>API Status: {health ? String(health.status) : "offline"}</div>
        </div>
      </aside>

      <div className="ce-main">
        <header className="ce-topbar">
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center", minWidth: 0 }}>
            <select
              className="ce-select"
              style={{ width: "clamp(160px, 18vw, 225px)" }}
              aria-label="Active Workspace"
              value={activeWorkspaceId}
              onChange={(e) => {
                setActiveWorkspaceId(e.target.value);
                hydrateWorkspaceData(e.target.value);
              }}
            >
              {workspaces.map((w) => (
                <option key={w.id} value={w.id}>
                  {w.name} ({w.role})
                </option>
              ))}
            </select>

            <select
              className="ce-select"
              style={{ width: "clamp(160px, 18vw, 225px)" }}
              aria-label="Active Project"
              value={activeProjectId}
              onChange={(e) => setActiveProjectId(e.target.value)}
            >
              <option value="">-- Workspace Scope --</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                </option>
              ))}
            </select>
          </div>

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button type="button" className="ce-btn ce-btn-primary" onClick={() => setAssistantOpen((v) => !v)}>
              AI Assistant
            </button>
            <button type="button" className="ce-btn" onClick={() => setPaletteOpen(true)} title="Ctrl+K">
              Command (Ctrl+K)
            </button>
            <button type="button" className="ce-btn" onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}>
              {theme === "dark" ? "Light Theme" : "Dark Theme"}
            </button>
            <button type="button" className="ce-btn" onClick={handleLogout}>
              Logout
            </button>
          </div>
        </header>

        <main className="ce-content">
          {notice && (
            <div className={notice.isError ? "ce-banner-err" : "ce-banner-ok"} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
              <span>{notice.msg}</span>
              <button type="button" className="ce-btn" style={{ padding: "2px 8px", fontSize: 11 }} onClick={() => setNotice(null)} aria-label="Dismiss notification">
                ×
              </button>
            </div>
          )}
          <Suspense fallback={<div className="ce-card">Loading studio workspace module...</div>}>

          {tab === "overview" && (
            <div style={{ display: "grid", gap: 16 }}>
              <div className="ce-grid-3">
                <div className="ce-card">
                  <div className="ce-label">Persisted Projects</div>
                  <strong style={{ fontSize: 24 }}>{hydrating ? "…" : projects.length}</strong>
                </div>
                <div className="ce-card">
                  <div className="ce-label">BrandDNA Profiles</div>
                  <strong style={{ fontSize: 24 }}>{hydrating ? "…" : brands.length}</strong>
                </div>
                <div className="ce-card">
                  <div className="ce-label">Verified Media Assets</div>
                  <strong style={{ fontSize: 24 }}>{hydrating ? "…" : assets.length}</strong>
                </div>
              </div>

              <div className="ce-grid-2">
                <form className="ce-card" onSubmit={handleCreateProject} style={{ display: "grid", gap: 10 }}>
                  <h2 style={{ margin: 0, fontSize: 16 }}>Create & Search Projects</h2>
                  <input
                    className="ce-input"
                    placeholder="New project title (e.g. Q2 Product Launch)"
                    value={newProjectTitle}
                    onChange={(e) => setNewProjectTitle(e.target.value)}
                    required
                  />
                  <button className="ce-btn ce-btn-primary" type="submit">
                    + Create Project
                  </button>
                  <input
                    className="ce-input"
                    placeholder="Filter workspace projects..."
                    value={projectSearch}
                    onChange={(e) => setProjectSearch(e.target.value)}
                  />
                  <div style={{ display: "grid", gap: 6, maxHeight: 150, overflowY: "auto" }}>
                    {projects
                      .filter((p) => p.title.toLowerCase().includes(projectSearch.toLowerCase()))
                      .map((p) => (
                        <button
                          key={p.id}
                          type="button"
                          className={`ce-nav-btn ${activeProjectId === p.id ? "active" : ""}`}
                          onClick={() => setActiveProjectId(p.id)}
                        >
                          <span>{p.title}</span>
                          <span style={{ fontSize: 11 }}>{p.status}</span>
                        </button>
                      ))}
                  </div>
                </form>

                <div className="ce-card" style={{ display: "grid", gap: 8 }}>
                  <h2 style={{ margin: 0, fontSize: 16 }}>AI & Media Runtime Transparency</h2>
                  <div style={{ fontSize: 12 }}>
                    Deterministic Engine: <span className="ce-badge ce-badge-ok">Active (PKR 0)</span>
                  </div>
                  <div style={{ fontSize: 12 }}>
                    Ollama Local:{" "}
                    <span className={`ce-badge ${aiStatus?.ollama_local?.available ? "ce-badge-ok" : "ce-badge-warn"}`}>
                      {aiStatus?.ollama_local?.available ? "Online" : "Offline / Not Pulled"}
                    </span>
                  </div>
                  <div style={{ fontSize: 12 }}>
                    Google Gemini:{" "}
                    <span className={`ce-badge ${aiStatus?.gemini?.configured ? "ce-badge-ok" : "ce-badge-warn"}`}>
                      {aiStatus?.gemini?.configured ? `Configured (${String(aiStatus?.gemini?.model)})` : "Unconfigured (GEMINI_API_KEY)"}
                    </span>
                  </div>
                  <div style={{ fontSize: 12 }}>
                    Media Runtime:{" "}
                    <span className="ce-badge">
                      {String((health?.media_runtime as Record<string, unknown> | undefined)?.license_posture || "checking")}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {tab === "brands" && (
            <BrandStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              brands={brands}
              activeBrandId={activeBrandId}
              onSelectBrand={setActiveBrandId}
              onRefreshBrands={() => hydrateWorkspaceData(activeWorkspaceId)}
              onNotify={notify}
            />
          )}

          {tab === "design" && (
            <DesignCanvasStudio
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              activeBrandDna={activeBrandDna}
              initialSceneId={targetSceneId}
              assets={assets}
              onNotify={notify}
            />
          )}

          {tab === "images" && (
            <ImageStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              activeBrandHex={activeBrandDna?.deterministicRules?.palette?.accent}
              onRefreshAssets={() => hydrateWorkspaceData(activeWorkspaceId)}
              onOpenScene={(sid) => {
                setTargetSceneId(sid);
                selectTab("design");
              }}
              onNotify={notify}
            />
          )}

          {tab === "animation" && (
            <AnimationStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              onNotify={notify}
            />
          )}

          {tab === "campaigns" && (
            <CampaignFactoryPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              onOpenScene={(sid) => {
                setTargetSceneId(sid);
                setTab("design");
              }}
              onNotify={notify}
            />
          )}

          {tab === "workflows" && (
            <WorkflowOrchestratorPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              onOpenScene={(sid) => {
                setTargetSceneId(sid);
                setTab("design");
              }}
              onNotify={notify}
            />
          )}

          {tab === "batch" && (
            <BatchAutomationPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              onNotify={notify}
            />
          )}

          {tab === "writing" && (
            <WritingStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              onNotify={notify}
            />
          )}

          {tab === "assets" && (
            <AssetsAudioVideoPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              assets={assets}
              onRefreshAssets={() => hydrateWorkspaceData(activeWorkspaceId)}
              onNotify={notify}
            />
          )}

          {tab === "reviews" && (
            <ReviewApprovalPanel client={client} workspaceId={activeWorkspaceId} onNotify={notify} />
          )}

          {tab === "clipping" && (
            <ClippingAndVideoGenPanel
              client={client}
              workspaceId={activeWorkspaceId}
              assets={assets}
              onNotify={notify}
            />
          )}

          {tab === "analytics" && (
            <AnalyticsAndPublishingPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              onNotify={notify}
            />
          )}
          </Suspense>

          {paletteOpen && (
            <div
              style={{
                position: "fixed",
                inset: 0,
                background: "rgba(0,0,0,0.55)",
                display: "grid",
                placeItems: "start center",
                paddingTop: 90,
                zIndex: 50,
              }}
              onClick={() => setPaletteOpen(false)}
            >
              <div
                className="ce-card"
                role="dialog"
                aria-modal="true"
                aria-label="Studio Command Palette"
                style={{ width: "min(520px, 92vw)", maxHeight: "78vh", overflowY: "auto", paddingBottom: 20, display: "grid", gap: 10 }}
                onClick={(e) => e.stopPropagation()}
              >
                <input
                  className="ce-input"
                  autoFocus
                  placeholder="Jump to Studio tab or command..."
                  value={paletteQuery}
                  onChange={(e) => setPaletteQuery(e.target.value)}
                />
                {(
                  [
                    ["overview", "Workspace Overview"],
                    ["brands", "BrandDNA Studio"],
                    ["images", "Image Studio"],
                    ["design", "Design Studio (SceneGraph v1.0)"],
                    ["animation", "Animation Studio (Motion WebM)"],
                    ["campaigns", "One-Click Campaign Factory"],
                    ["workflows", "Production Workflow DAG"],
                    ["batch", "Batch CSV/JSON Automation"],
                    ["writing", "Writing Studio & AI Providers"],
                    ["assets", "Assets, Audio Waveform & Video Timeline"],
                    ["clipping", "Smart Clipping & AI Video Registry"],
                    ["analytics", "Creator Analytics & Social Publishing"],
                    ["reviews", "Review & Approvals"],
                  ] as const
                )
                  .filter(([, label]) => label.toLowerCase().includes(paletteQuery.toLowerCase()))
                  .map(([id, label]) => (
                    <button
                      key={id}
                      type="button"
                      className="ce-nav-btn"
                      onClick={() => {
                        selectTab(id);
                        setPaletteOpen(false);
                      }}
                    >
                      <span>{label}</span>
                      <span style={{ fontSize: 11, color: "var(--ce-muted)" }}>Switch</span>
                    </button>
                  ))}
              </div>
            </div>
          )}

          <Suspense fallback={null}>
            <AssistantDrawer
              open={assistantOpen}
              onClose={() => setAssistantOpen(false)}
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              targetSceneId={targetSceneId}
              onActionCompleted={async (tabHint, newSceneId) => {
                await hydrateWorkspaceData(activeWorkspaceId);
                if (newSceneId) setTargetSceneId(newSceneId);
                if (tabHint === "campaigns" || tabHint === "writing" || tabHint === "design") {
                  selectTab(tabHint);
                }
              }}
              onNotify={notify}
            />
          </Suspense>
        </main>
      </div>
    </div>
  );
}
