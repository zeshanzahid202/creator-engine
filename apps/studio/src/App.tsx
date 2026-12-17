import React, { Suspense, lazy, useEffect, useMemo, useState } from "react";
import {
  BarChart3,
  Bot,
  CheckSquare,
  ChevronLeft,
  ChevronRight,
  Film,
  FolderKanban,
  Image as ImageIcon,
  Layers,
  LayoutGrid,
  Palette,
  PenTool,
  Rocket,
  Scissors,
  Sparkles,
  SunMoon,
  Workflow,
} from "lucide-react";
import { DEFAULT_WHITE_LABEL_CONFIG } from "@creator-engine/shared-contracts";
import { SCENE_ENGINE_SCHEMA_VERSION } from "@creator-engine/scene-engine";
import { BRAND_ENGINE_SCHEMA_VERSION, type BrandDNAV1 } from "@creator-engine/brand-engine";
import { CreatorEngineClient } from "@creator-engine/sdk";
import { getDesktopBridge } from "./desktopBridge";
import { GlobalCommandPalette } from "./components/GlobalCommandPalette";
import { RenderQueueDrawer, type RenderQueueEntry } from "./components/RenderQueueDrawer";

const ProjectLauncherHome = lazy(() =>
  import("./components/ProjectLauncherHome").then((m) => ({ default: m.ProjectLauncherHome }))
);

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

const _desktopApiParam =
  typeof window !== "undefined" ? new URLSearchParams(window.location.search).get("apiBase") : null;

const API_BASE =
  _desktopApiParam ||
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
  const [projectSearch, setProjectSearch] = useState("");
  const [hydrating, setHydrating] = useState(Boolean(token));
  const [authVerified, setAuthVerified] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [assistantOpen, setAssistantOpen] = useState(false);
  const [renderQueueOpen, setRenderQueueOpen] = useState(false);
  const [renderQueue, setRenderQueue] = useState<RenderQueueEntry[]>([]);
  const [desktopExportDir, setDesktopExportDir] = useState("");
  const desktopBridge = useMemo(() => getDesktopBridge(), []);

  const recordExport = (entry: { label: string; format: string; sizeBytes: number; downloadUrl: string }) => {
    setRenderQueue((prev) => [
      {
        id: `rq_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
        label: entry.label,
        format: entry.format,
        status: "completed",
        sizeBytes: entry.sizeBytes,
        downloadUrl: entry.downloadUrl,
        createdAt: new Date().toLocaleTimeString(),
      },
      ...prev.slice(0, 24),
    ]);
  };

  const handleDesktopOpenProject = async () => {
    if (!desktopBridge) return;
    try {
      const res = await desktopBridge.selectOpenProject();
      if (res.canceled || !res.data) return;
      if (typeof res.data.activeProjectId === "string") setActiveProjectId(res.data.activeProjectId);
      if (typeof res.data.activeBrandId === "string") setActiveBrandId(res.data.activeBrandId);
      if (typeof res.data.tab === "string") selectTab(res.data.tab as StudioTab);
      notify(`Loaded project snapshot from ${res.filePath || "disk"}.`);
    } catch (err) {
      notify((err as Error).message, true);
    }
  };

  const handleDesktopSaveProject = async (saveAs = false) => {
    if (!desktopBridge) return;
    const payload = {
      schema: "creator-engine-desktop-snapshot-v1",
      savedAt: new Date().toISOString(),
      workspaceId: activeWorkspaceId,
      activeProjectId,
      activeBrandId,
      targetSceneId,
      tab,
    };
    try {
      if (saveAs) {
        const res = await desktopBridge.saveProjectAs(payload);
        if (!res.canceled) notify(`Saved snapshot to ${res.filePath}.`);
      } else {
        await desktopBridge.writeRecoverySnapshot(payload);
        notify("Workspace recovery snapshot saved locally.");
      }
    } catch (err) {
      notify((err as Error).message, true);
    }
  };

  const handleSelectExportFolder = async () => {
    if (!desktopBridge) return;
    const res = await desktopBridge.selectExportDirectory();
    if (!res.canceled && res.exportDirectory) {
      setDesktopExportDir(res.exportDirectory);
      notify(`Desktop export directory set to ${res.exportDirectory}`);
    }
  };

  useEffect(() => {
    if (!desktopBridge) return;
    desktopBridge.getDesktopInfo().then((info) => {
      if (info.exportDirectory) setDesktopExportDir(info.exportDirectory);
    }).catch(() => {});
    const unsub = desktopBridge.onMenuAction((action) => {
      if (action === "toggle-theme") setTheme((t) => (t === "dark" ? "light" : "dark"));
      else if (action === "command-palette") { setPaletteOpen(true); }
      else if (action === "toggle-assistant") setAssistantOpen((v) => !v);
      else if (action === "new-project") selectTab("overview");
      else if (action === "open-project") handleDesktopOpenProject();
      else if (action === "save-project") handleDesktopSaveProject(false);
      else if (action === "save-project-as") handleDesktopSaveProject(true);
      else if (action === "select-export-folder") handleSelectExportFolder();
      else if (action.startsWith("tab:")) selectTab(action.slice(4) as StudioTab);
    });
    return unsub;
  }, [desktopBridge, activeWorkspaceId, activeProjectId, activeBrandId, targetSceneId, tab]);

  useEffect(() => {
    if (!desktopBridge || !authVerified || !activeWorkspaceId) return;
    desktopBridge.readRecoverySnapshot().then((snap) => {
      if (!snap || snap.workspaceId !== activeWorkspaceId) return;
      if (typeof snap.activeProjectId === "string" && snap.activeProjectId) setActiveProjectId(snap.activeProjectId);
      if (typeof snap.activeBrandId === "string" && snap.activeBrandId) setActiveBrandId(snap.activeBrandId);
      if (typeof snap.targetSceneId === "string" && snap.targetSceneId) setTargetSceneId(snap.targetSceneId);
    }).catch(() => {});
  }, [desktopBridge, authVerified, activeWorkspaceId]);

  useEffect(() => {
    if (!desktopBridge || !authVerified || !activeWorkspaceId) return;
    desktopBridge.writeRecoverySnapshot({
      workspaceId: activeWorkspaceId,
      activeProjectId,
      activeBrandId,
      targetSceneId,
      tab,
    }).catch(() => {});
  }, [desktopBridge, authVerified, activeWorkspaceId, activeProjectId, activeBrandId, targetSceneId, tab]);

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
      } else if (e.key === "Escape") {
        setPaletteOpen(false);
        setRenderQueueOpen(false);
        setAssistantOpen(false);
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
      const [pRes, bRes, aRes] = await Promise.all([
        client.listProjects(wsId),
        client.listBrands(wsId),
        client.listMedia(wsId),
      ]);
      setProjects(pRes.data || []);
      setBrands(bRes.data || []);
      setAssets(aRes.data || []);
      if (!activeProjectId && pRes.data?.length) setActiveProjectId(pRes.data[0].id);
      if (!activeBrandId && bRes.data?.length) setActiveBrandId(bRes.data[0].id);
    } finally {
      setHydrating(false);
    }
    client
      .getAiProviderStatus()
      .then((aiRes) => setAiStatus(aiRes.data || null))
      .catch(() => {});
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
    <div className={`ce-shell ${sidebarCollapsed ? "sidebar-collapsed" : ""}`}>
      <aside className="ce-sidebar">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
          {!sidebarCollapsed && (
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <svg width="24" height="24" viewBox="0 0 32 32" aria-hidden="true">
                <rect x="2" y="2" width="28" height="28" rx="7" fill="#0057FF" />
                <path d="M9 11h14v3.2H12.4v3.6H21v3.1h-8.6v3.1H9V11z" fill="#FFFFFF" />
                <circle cx="22.5" cy="21.5" r="2.8" fill="#00C8E8" />
              </svg>
              <div>
                <strong style={{ fontSize: 14.5 }}>{DEFAULT_WHITE_LABEL_CONFIG.productName}</strong>
                <div style={{ fontSize: 10, color: "var(--ce-muted)" }}>
                  SG {SCENE_ENGINE_SCHEMA_VERSION} · BD {BRAND_ENGINE_SCHEMA_VERSION}
                </div>
              </div>
            </div>
          )}
          <div style={{ display: "flex", gap: 4 }}>
            <button
              type="button"
              className="ce-btn"
              style={{ padding: "4px 7px" }}
              title={sidebarCollapsed ? "Expand Studio Rail" : "Collapse Studio Rail"}
              onClick={() => setSidebarCollapsed((v) => !v)}
              aria-label="Toggle studio sidebar"
            >
              {sidebarCollapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
            </button>
            <button
              type="button"
              className="ce-btn ce-mobile-toggle"
              aria-expanded={mobileMenuOpen}
              onClick={() => setMobileMenuOpen((v) => !v)}
            >
              {mobileMenuOpen ? "Close" : "Studios"}
            </button>
          </div>
        </div>

        <nav className={`ce-sidebar-nav ${mobileMenuOpen ? "" : "mobile-collapsed"}`}>
          {(
            [
              ["overview", "Workspace Overview", <LayoutGrid size={15} />],
              ["brands", "BrandDNA Studio", <Palette size={15} />],
              ["images", "Image Studio", <ImageIcon size={15} />],
              ["design", "Design Studio", <PenTool size={15} />],
              ["animation", "Animation Studio", <Sparkles size={15} />],
              ["campaigns", "Campaign Factory", <Rocket size={15} />],
              ["workflows", "Workflow DAG", <Workflow size={15} />],
              ["batch", "Batch Automation", <FolderKanban size={15} />],
              ["writing", "Writing & AI Hub", <Bot size={15} />],
              ["assets", "Assets, Audio & Video", <Film size={15} />],
              ["clipping", "Clipping & AI Video", <Scissors size={15} />],
              ["analytics", "Analytics & Publishing", <BarChart3 size={15} />],
              ["reviews", "Review & Approvals", <CheckSquare size={15} />],
            ] as const
          ).map(([id, label, icon]) => (
            <button
              key={id}
              type="button"
              className={`ce-nav-btn ${tab === id ? "active" : ""}`}
              title={label}
              onClick={() => selectTab(id)}
            >
              <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                {icon}
                {!sidebarCollapsed && <span>{label}</span>}
              </span>
            </button>
          ))}
        </nav>

        <div className={`ce-sidebar-nav ${mobileMenuOpen ? "" : "mobile-collapsed"}`} style={{ marginTop: "auto", fontSize: 11, color: "var(--ce-muted)", borderTop: "1px solid var(--ce-border)", paddingTop: 10 }}>
          {!sidebarCollapsed && (
            <>
              <div style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>Account: {userEmail}</div>
              <div style={{ marginTop: 4 }}>API: {health ? String(health.status) : "offline"}</div>
              {desktopBridge && <div style={{ marginTop: 4, color: "var(--ce-teal)" }}>Desktop Sidecar Managed</div>}
            </>
          )}
        </div>
      </aside>

      <div className="ce-main">
        <header className="ce-topbar">
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center", minWidth: 0 }}>
            <select
              className="ce-select"
              style={{ width: "clamp(150px, 16vw, 215px)" }}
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
              style={{ width: "clamp(150px, 16vw, 215px)" }}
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

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            <button
              type="button"
              className="ce-btn ce-btn-primary"
              onClick={() => {
                setAssistantOpen((v) => {
                  const next = !v;
                  if (next) setRenderQueueOpen(false);
                  return next;
                });
              }}
              style={{ gap: 7 }}
            >
              <span className="ce-ai-orb" style={{ width: 18, height: 18, fontSize: 9 }}>AI</span>
              AI Assistant
            </button>
            <button
              type="button"
              className="ce-btn"
              onClick={() => {
                setRenderQueueOpen((v) => {
                  const next = !v;
                  if (next) setAssistantOpen(false);
                  return next;
                });
              }}
            >
              <Layers size={14} /> Queue ({renderQueue.length})
            </button>
            <button type="button" className="ce-btn" onClick={() => setPaletteOpen(true)} title="Ctrl+K">
              Command (Ctrl+K)
            </button>
            <button type="button" className="ce-btn" onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}>
              <SunMoon size={14} /> {theme === "dark" ? "Light Theme" : "Dark Theme"}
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
            <ProjectLauncherHome
              hydrating={hydrating}
              userEmail={userEmail}
              workspaceName={workspaces.find((w) => w.id === activeWorkspaceId)?.name || "Creative Workspace"}
              projects={projects}
              activeProjectId={activeProjectId}
              onSelectProject={setActiveProjectId}
              newProjectTitle={newProjectTitle}
              onNewProjectTitleChange={setNewProjectTitle}
              onCreateProject={handleCreateProject}
              projectSearch={projectSearch}
              onProjectSearchChange={setProjectSearch}
              brands={brands}
              assetsCount={assets.length}
              aiStatus={aiStatus}
              health={health}
              hasDesktopBridge={Boolean(desktopBridge)}
              onOpenProjectFile={handleDesktopOpenProject}
              onSaveProjectSnapshot={() => handleDesktopSaveProject(true)}
              onLaunchTab={(t) => selectTab(t as StudioTab)}
              onOpenAssistant={() => setAssistantOpen(true)}
            />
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
              onRecordExport={recordExport}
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

          <GlobalCommandPalette
            open={paletteOpen}
            onClose={() => setPaletteOpen(false)}
            onSelectTab={(t) => selectTab(t as StudioTab)}
            onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
            onToggleAssistant={() => setAssistantOpen((v) => !v)}
            onOpenRenderQueue={() => setRenderQueueOpen(true)}
          />

          <RenderQueueDrawer
            open={renderQueueOpen}
            onClose={() => setRenderQueueOpen(false)}
            items={renderQueue}
            exportFolder={desktopExportDir}
            onSelectExportFolder={desktopBridge ? handleSelectExportFolder : undefined}
          />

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
