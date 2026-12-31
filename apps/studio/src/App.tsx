import React, { Suspense, lazy, useEffect, useMemo, useState } from "react";
import {
  BarChart3,
  Bot,
  CalendarClock,
  CheckSquare,
  ChevronLeft,
  ChevronRight,
  Download,
  Film,
  Image as ImageIcon,
  Keyboard,
  Layers,
  LayoutGrid,
  Mic,
  Palette,
  PenTool,
  Plug,
  Rocket,
  Scissors,
  Settings,
  Sparkles,
  SunMoon,
  Video,
  Workflow,
} from "lucide-react";
import { DEFAULT_WHITE_LABEL_CONFIG } from "@creator-engine/shared-contracts";
import { SCENE_ENGINE_SCHEMA_VERSION } from "@creator-engine/scene-engine";
import { BRAND_ENGINE_SCHEMA_VERSION, type BrandDNAV1 } from "@creator-engine/brand-engine";
import { CreatorEngineClient } from "@creator-engine/sdk";
import { getDesktopBridge } from "./desktopBridge";
import { GlobalCommandPalette } from "./components/GlobalCommandPalette";
import { RenderQueueDrawer, type RenderQueueEntry } from "./components/RenderQueueDrawer";
import {
  ContextualMenu,
  KeyboardShortcutsModal,
  LoadingSkeletonBlock,
  StudioSettingsModal,
} from "./components/WorkspaceFramework";
import type { IndustryBrandKitSpec } from "./components/IndustryEcosystemData";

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
const VideoStudioPanel = lazy(() =>
  import("./components/ProductionPanels").then((m) => ({ default: m.VideoStudioPanel }))
);
const AudioStudioPanel = lazy(() =>
  import("./components/ProductionPanels").then((m) => ({ default: m.AudioStudioPanel }))
);
const ReviewApprovalPanel = lazy(() =>
  import("./components/ProductionPanels").then((m) => ({ default: m.ReviewApprovalPanel }))
);
const AutomationStudioPanel = lazy(() =>
  import("./components/WorkflowAndBatchPanel").then((m) => ({ default: m.AutomationStudioPanel }))
);
const ImageStudioPanel = lazy(() =>
  import("./components/ImageAndAnimationPanel").then((m) => ({ default: m.ImageStudioPanel }))
);
const AnimationStudioPanel = lazy(() =>
  import("./components/ImageAndAnimationPanel").then((m) => ({ default: m.AnimationStudioPanel }))
);
const ClippingStudioPanel = lazy(() =>
  import("./components/ClippingAndVideoGenPanel").then((m) => ({ default: m.ClippingStudioPanel }))
);
const AIVideoStudioPanel = lazy(() =>
  import("./components/ClippingAndVideoGenPanel").then((m) => ({ default: m.AIVideoStudioPanel }))
);
const AnalyticsStudioPanel = lazy(() =>
  import("./components/AnalyticsAndPublishingPanel").then((m) => ({ default: m.AnalyticsStudioPanel }))
);
const PublishingStudioPanel = lazy(() =>
  import("./components/AnalyticsAndPublishingPanel").then((m) => ({ default: m.PublishingStudioPanel }))
);
const UnifiedAssetLibraryPanel = lazy(() =>
  import("./components/UnifiedAssetLibraryPanel").then((m) => ({ default: m.UnifiedAssetLibraryPanel }))
);
const AssistantDrawer = lazy(() =>
  import("./components/AssistantDrawer").then((m) => ({ default: m.AssistantDrawer }))
);
const ProviderControlPanel = lazy(() =>
  import("./components/ProviderControlPanel").then((m) => ({ default: m.ProviderControlPanel }))
);

export type StudioTab =
  | "overview"
  | "design"
  | "images"
  | "video"
  | "video-gen"
  | "audio"
  | "writing"
  | "animation"
  | "brands"
  | "campaigns"
  | "assets"
  | "clipping"
  | "publishing"
  | "analytics"
  | "workflows"
  | "reviews"
  | "integrations";

const _desktopApiParam =
  typeof window !== "undefined" ? new URLSearchParams(window.location.search).get("apiBase") : null;

const API_BASE =
  _desktopApiParam ||
  (typeof import.meta !== "undefined" && import.meta.env && import.meta.env.VITE_API_URL) ||
  "http://127.0.0.1:8000/api/v1";

const ALLOW_PUBLIC_REGISTRATION =
  typeof import.meta !== "undefined" &&
  Boolean(import.meta.env && import.meta.env.VITE_ALLOW_PUBLIC_REGISTRATION === "true");

const TOKEN_STORAGE_KEY = "ce_studio_access_token";

const VALID_STUDIO_TABS: readonly StudioTab[] = [
  "overview", "design", "images", "video", "video-gen", "audio", "writing",
  "animation", "brands", "campaigns", "assets", "clipping", "publishing",
  "analytics", "workflows", "reviews", "integrations",
];

function parseHashStudioTab(): StudioTab | null {
  if (typeof window === "undefined") return null;
  const m = window.location.hash.match(/^#\/studio\/([a-z-]+)$/i);
  if (m && VALID_STUDIO_TABS.includes(m[1] as StudioTab)) {
    return m[1] as StudioTab;
  }
  return null;
}

export function App(): React.ReactElement {
  const client = useMemo(() => new CreatorEngineClient({ baseUrl: API_BASE }), []);
  const [theme, setTheme] = useState<"dark" | "light">(() => {
    try {
      return localStorage.getItem("ce_atelier_theme") === "light" ? "light" : "dark";
    } catch {
      return "dark";
    }
  });
  const [reducedMotion, setReducedMotion] = useState<boolean>(() => {
    try {
      return localStorage.getItem("ce_reduced_motion") === "true";
    } catch {
      return false;
    }
  });
  const [autosaveEnabled, setAutosaveEnabled] = useState<boolean>(true);
  const [token, setToken] = useState<string>(() => localStorage.getItem(TOKEN_STORAGE_KEY) || "");
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [userEmail, setUserEmail] = useState("");

  const [tab, setTab] = useState<StudioTab>(() => {
    const fromHash = parseHashStudioTab();
    if (fromHash) return fromHash;
    try {
      const saved = localStorage.getItem("ce_last_studio_tab") as StudioTab | null;
      if (saved && VALID_STUDIO_TABS.includes(saved)) return saved;
    } catch {
      // ignore
    }
    return "overview";
  });
  const [notice, setNotice] = useState<{ msg: string; isError: boolean } | null>(null);
  const [toasts, setToasts] = useState<Array<{ id: string; msg: string; isError: boolean }>>([]);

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
  const [targetMediaAssetId, setTargetMediaAssetId] = useState<string>("");
  const [recentDesktopFiles, setRecentDesktopFiles] = useState<Array<{ filePath: string; title: string; updatedAt: string }>>([]);

  const [paletteOpen, setPaletteOpen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [shortcutsOpen, setShortcutsOpen] = useState(false);
  const [projectSearch, setProjectSearch] = useState("");
  const [hydrating, setHydrating] = useState(Boolean(token));
  const [authVerified, setAuthVerified] = useState(false);
  const [backendStatus, setBackendStatus] = useState<"checking" | "online" | "offline">("checking");

  useEffect(() => {
    let active = true;
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 4500);
    fetch(`${API_BASE.replace(/\/$/, "")}/health`, { signal: ctrl.signal })
      .then((r) => {
        if (!active) return;
        setBackendStatus(r.ok ? "online" : "offline");
      })
      .catch(() => {
        if (!active) return;
        setBackendStatus("offline");
      })
      .finally(() => clearTimeout(timer));
    return () => {
      active = false;
      ctrl.abort();
      clearTimeout(timer);
    };
  }, []);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [assistantOpen, setAssistantOpen] = useState(false);
  const [renderQueueOpen, setRenderQueueOpen] = useState(false);
  const [renderQueue, setRenderQueue] = useState<RenderQueueEntry[]>([]);
  const [desktopExportDir, setDesktopExportDir] = useState("");
  const desktopBridge = useMemo(() => getDesktopBridge(), []);

  const notify = (msg: string, isError = false) => {
    setNotice({ msg, isError });
    const toastId = `toast_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`;
    setToasts((prev) => [{ id: toastId, msg, isError }, ...prev.slice(0, 3)]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== toastId));
    }, 4800);
  };

  const selectTab = (nextTab: StudioTab) => {
    setTab(nextTab);
    setNotice(null);
    setMobileMenuOpen(false);
    try {
      localStorage.setItem("ce_last_studio_tab", nextTab);
      if (typeof window !== "undefined") {
        const nextHash = `#/studio/${nextTab}`;
        if (window.location.hash !== nextHash) {
          window.history.replaceState(null, "", `${window.location.pathname}${window.location.search}${nextHash}`);
        }
      }
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    const onHashChange = () => {
      const parsed = parseHashStudioTab();
      if (parsed) setTab(parsed);
    };
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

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

  const refreshRecentDesktopFiles = () => {
    if (!desktopBridge?.getRecentProjects) return;
    desktopBridge.getRecentProjects().then((list) => setRecentDesktopFiles(list || [])).catch(() => {});
  };

  const applyOpenedSnapshotData = (data: Record<string, unknown>, sourceLabel: string) => {
    if (typeof data.activeProjectId === "string") setActiveProjectId(data.activeProjectId);
    if (typeof data.activeBrandId === "string") setActiveBrandId(data.activeBrandId);
    if (typeof data.targetSceneId === "string") setTargetSceneId(data.targetSceneId);
    if (typeof data.tab === "string") selectTab(data.tab as StudioTab);
    refreshRecentDesktopFiles();
    notify(`Loaded project snapshot from ${sourceLabel}.`);
  };

  const handleDesktopOpenProject = async () => {
    if (!desktopBridge) return;
    try {
      const res = await desktopBridge.selectOpenProject();
      if (res.canceled || !res.data) return;
      applyOpenedSnapshotData(res.data, res.filePath || "disk");
    } catch (err) {
      notify((err as Error).message, true);
    }
  };

  const handleOpenRecentProject = async (filePath: string) => {
    if (!desktopBridge?.openRecentProject) return;
    try {
      const res = await desktopBridge.openRecentProject(filePath);
      if (res.canceled || !res.data) return;
      applyOpenedSnapshotData(res.data, res.filePath || filePath);
    } catch (err) {
      notify((err as Error).message, true);
    }
  };

  const handleDesktopSaveProject = async (saveAs = false) => {
    if (!desktopBridge) return;
    const activeProjObj = projects.find((p) => p.id === activeProjectId);
    const payload = {
      schema: "creator-engine-desktop-snapshot-v1",
      savedAt: new Date().toISOString(),
      workspaceId: activeWorkspaceId,
      activeProjectId,
      projectTitle: activeProjObj?.title,
      activeBrandId,
      targetSceneId,
      tab,
    };
    try {
      if (saveAs) {
        const res = await desktopBridge.saveProjectAs(payload);
        if (!res.canceled) {
          refreshRecentDesktopFiles();
          notify(`Saved snapshot to ${res.filePath}.`);
        }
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
    refreshRecentDesktopFiles();
    const unsub = desktopBridge.onMenuAction((action) => {
      if (action === "toggle-theme") setTheme((t) => (t === "dark" ? "light" : "dark"));
      else if (action === "command-palette") setPaletteOpen(true);
      else if (action === "open-shortcuts") setShortcutsOpen(true);
      else if (action === "open-settings") setSettingsOpen(true);
      else if (action === "toggle-assistant") setAssistantOpen((v) => !v);
      else if (action === "new-project") selectTab("overview");
      else if (action === "open-project") handleDesktopOpenProject();
      else if (action === "save-project") handleDesktopSaveProject(false);
      else if (action === "save-project-as") handleDesktopSaveProject(true);
      else if (action === "select-export-folder") handleSelectExportFolder();
      else if (action.startsWith("tab:")) selectTab(action.slice(4) as StudioTab);
    });
    return unsub;
  }, [desktopBridge, activeWorkspaceId, activeProjectId, activeBrandId, targetSceneId, tab, projects]);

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
    if (!desktopBridge || !autosaveEnabled || !authVerified || !activeWorkspaceId) return;
    desktopBridge.writeRecoverySnapshot({
      workspaceId: activeWorkspaceId,
      activeProjectId,
      activeBrandId,
      targetSceneId,
      tab,
    }).catch(() => {});
  }, [desktopBridge, autosaveEnabled, authVerified, activeWorkspaceId, activeProjectId, activeBrandId, targetSceneId, tab]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen((v) => !v);
      } else if ((e.ctrlKey || e.metaKey) && e.key === "/") {
        e.preventDefault();
        setShortcutsOpen((v) => !v);
      } else if (e.key === "Escape") {
        setPaletteOpen(false);
        setRenderQueueOpen(false);
        setAssistantOpen(false);
        setSettingsOpen(false);
        setShortcutsOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem("ce_atelier_theme", theme);
    } catch {
      // ignore storage errors
    }
  }, [theme]);

  useEffect(() => {
    document.documentElement.setAttribute("data-reduced-motion", String(reducedMotion));
    try {
      localStorage.setItem("ce_reduced_motion", String(reducedMotion));
    } catch {
      // ignore storage errors
    }
  }, [reducedMotion]);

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

  const handleRenameProject = async (projectId: string, nextTitle: string) => {
    const trimmed = nextTitle.trim();
    if (!trimmed) {
      notify("Project title cannot be empty.", true);
      return;
    }
    try {
      const res = await client.updateProject(projectId, { title: trimmed });
      await hydrateWorkspaceData(activeWorkspaceId);
      notify(`Renamed project to "${res.data.title}".`);
    } catch (err) {
      notify(`Rename failed: ${(err as Error).message}`, true);
    }
  };

  const handleDuplicateProject = async (projectId: string) => {
    try {
      const res = await client.duplicateProject(projectId);
      await hydrateWorkspaceData(activeWorkspaceId);
      setActiveProjectId(res.data.id);
      notify(`Duplicated project as "${res.data.title}".`);
    } catch (err) {
      notify(`Duplicate failed: ${(err as Error).message}`, true);
    }
  };

  const handleArchiveProject = async (projectId: string) => {
    try {
      const res = await client.archiveProject(projectId);
      await hydrateWorkspaceData(activeWorkspaceId);
      notify(`Archived project "${res.data.title}".`);
    } catch (err) {
      notify(`Archive failed: ${(err as Error).message}`, true);
    }
  };

  const handleRestoreProject = async (projectId: string) => {
    try {
      const res = await client.restoreProject(projectId);
      await hydrateWorkspaceData(activeWorkspaceId);
      setActiveProjectId(res.data.id);
      notify(`Restored project "${res.data.title}" to active drafts.`);
    } catch (err) {
      notify(`Restore failed: ${(err as Error).message}`, true);
    }
  };

  const handleDeleteProject = async (projectId: string) => {
    const targetTitle = projects.find((p) => p.id === projectId)?.title || projectId;
    try {
      await client.deleteProject(projectId);
      await hydrateWorkspaceData(activeWorkspaceId);
      if (activeProjectId === projectId) {
        setActiveProjectId("");
      }
      notify(`Deleted project "${targetTitle}".`);
    } catch (err) {
      notify(`Delete failed: ${(err as Error).message}`, true);
    }
  };

  const handleExportProject = async (projectId: string, format: "ceproj" | "zip" = "ceproj") => {
    const projTitle = projects.find((p) => p.id === projectId)?.title || "project";
    try {
      const blob = await client.exportProjectBundle(projectId, format);
      const safeSlug = projTitle.replace(/[^a-zA-Z0-9_-]+/g, "_").slice(0, 48) || "project";
      const fileName = format === "zip" ? `${safeSlug}.ceproj.zip` : `${safeSlug}.ceproj`;
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = fileName;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
      notify(`Exported "${projTitle}" (${fileName}).`);
    } catch (err) {
      notify(`Export failed: ${(err as Error).message}`, true);
    }
  };

  const handleImportProjectFile = async (file: File) => {
    if (!activeWorkspaceId) {
      notify("Select an active workspace before importing a .ceproj file.", true);
      return;
    }
    try {
      const rawText = await file.text();
      let parsed: unknown;
      try {
        parsed = JSON.parse(rawText);
      } catch {
        throw new Error(`"${file.name}" is not valid JSON.`);
      }
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
        throw new Error(`"${file.name}" must contain a JSON object bundle.`);
      }
      const bundle = parsed as Record<string, unknown>;
      const bProj = bundle.project;
      if (!bProj || typeof bProj !== "object" || Array.isArray(bProj)) {
        throw new Error('Invalid .ceproj bundle: missing "project" metadata object.');
      }
      const projTitle = String((bProj as Record<string, unknown>).title || "").trim();
      if (!projTitle) {
        throw new Error('Invalid .ceproj bundle: missing non-empty "project.title".');
      }

      // Inspect referenced assets and font families honestly before/after import
      const workspaceAssetIds = new Set(assets.map((a) => a.id));
      const missingAssets = new Set<string>();
      const externalFonts = new Set<string>();
      const knownLocalFonts = new Set([
        "inter",
        "clash display",
        "jetbrains mono",
        "georgia",
        "arial",
        "helvetica",
        "times new roman",
        "consolas",
        "system-ui",
        "sans-serif",
        "serif",
        "monospace",
      ]);

      const scenesArr = Array.isArray(bundle.scenes) ? bundle.scenes : [];
      for (const sItem of scenesArr) {
        if (!sItem || typeof sItem !== "object") continue;
        const sg = (sItem as Record<string, unknown>).scene_graph;
        if (!sg || typeof sg !== "object") continue;
        const layers = Array.isArray((sg as Record<string, unknown>).layers)
          ? ((sg as Record<string, unknown>).layers as Array<Record<string, unknown>>)
          : [];
        for (const lyr of layers) {
          const content = (lyr?.content && typeof lyr.content === "object"
            ? lyr.content
            : {}) as Record<string, unknown>;
          const style = (lyr?.style && typeof lyr.style === "object"
            ? lyr.style
            : {}) as Record<string, unknown>;
          const refAssetId = content.assetId ?? content.mediaAssetId ?? content.source_asset_id;
          if (typeof refAssetId === "string" && refAssetId && !workspaceAssetIds.has(refAssetId)) {
            missingAssets.add(refAssetId);
          }
          const rawFont = style.fontFamily ?? content.fontFamily;
          if (typeof rawFont === "string" && rawFont.trim()) {
            const primaryFamily = rawFont.split(",")[0].replace(/['"]/g, "").trim();
            if (primaryFamily && !knownLocalFonts.has(primaryFamily.toLowerCase())) {
              externalFonts.add(primaryFamily);
            }
          }
        }
      }

      const res = await client.importProjectBundle(activeWorkspaceId, bundle);
      await hydrateWorkspaceData(activeWorkspaceId);
      setActiveProjectId(res.data.id);

      const warnings: string[] = [];
      if (missingAssets.size > 0) {
        warnings.push(`${missingAssets.size} referenced asset(s) not found in this workspace`);
      }
      if (externalFonts.size > 0) {
        warnings.push(`unverified font(s): ${Array.from(externalFonts).slice(0, 4).join(", ")}`);
      }
      if (warnings.length > 0) {
        notify(`Imported "${res.data.title}" (${scenesArr.length} scene(s)) — note: ${warnings.join("; ")}.`, false);
      } else {
        notify(`Imported "${res.data.title}" (${scenesArr.length} scene(s)).`);
      }
    } catch (err) {
      notify(`Import failed: ${(err as Error).message}`, true);
    }
  };

  const handleSeedIndustryTemplate = async (spec: IndustryBrandKitSpec) => {
    if (!activeWorkspaceId) return;
    try {
      const brandRes = await client.createBrand({
        workspace_id: activeWorkspaceId,
        brand_name: `${spec.brandName} (${spec.industryLabel})`,
        palette: spec.palette,
        restricted_words: spec.restrictedWords,
        max_headline_words: 14,
        voice_tone: spec.voiceTone,
      });
      const sceneRes = await client.createScene({
        workspace_id: activeWorkspaceId,
        project_id: activeProjectId || undefined,
        brand_version_id: brandRes.data.id,
        title: spec.campaignTitle,
        template_id: spec.recommendedTemplateId,
      });
      await hydrateWorkspaceData(activeWorkspaceId);
      setActiveBrandId(brandRes.data.id);
      setTargetSceneId(sceneRes.data.id);
      selectTab("design");
      notify(`Seeded ${spec.industryLabel} kit "${spec.brandName}" + starter SceneGraph.`);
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
      <main style={{ maxWidth: 480, margin: "64px auto", padding: 20 }}>
        <div className="ce-card" style={{ display: "grid", gap: 16 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <svg width="28" height="28" viewBox="0 0 32 32" aria-hidden="true">
                <rect x="2" y="2" width="28" height="28" rx="7" fill="#FF4A1F" />
                <text x="16" y="22" textAnchor="middle" fill="#F4EEE3" fontFamily="system-ui, sans-serif" fontSize="16" fontWeight="700">A</text>
              </svg>
              <div>
                <h1 className="ce-serif" style={{ margin: 0, fontSize: 22 }}>{DEFAULT_WHITE_LABEL_CONFIG.productName}</h1>
                <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>ATELIER EDITION · LOCAL &amp; WEB WORKSPACE</div>
              </div>
            </div>
            <button type="button" className="ce-btn" onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}>
              {theme === "dark" ? "Light Mode" : "Dark Mode"}
            </button>
          </div>
          <p style={{ margin: 0, fontSize: 13, color: "var(--ce-muted)", lineHeight: 1.5 }}>
            Private demo / operator sign-in. Public self-registration is disabled by default —
            provision an operator locally via <code className="ce-mono">scripts/create_operator.py</code>.
          </p>
          <div
            className={backendStatus === "online" ? "ce-banner-ok" : "ce-banner-err"}
            style={{ fontSize: 12, padding: "8px 10px" }}
          >
            {backendStatus === "checking"
              ? "Checking backend API health..."
              : backendStatus === "online"
                ? `Backend Online (${API_BASE})`
                : `Backend Offline — no live FastAPI server reachable at ${API_BASE}. Run local 'npm run dev:full' for full persistence.`}
          </div>
          {notice && <div className={notice.isError ? "ce-banner-err" : "ce-banner-ok"}>{notice.msg}</div>}
          {ALLOW_PUBLIC_REGISTRATION && (
            <div style={{ display: "flex", gap: 8 }}>
              <button type="button" className={`ce-btn ${authMode === "login" ? "ce-btn-primary" : ""}`} onClick={() => setAuthMode("login")}>
                Sign In
              </button>
              <button type="button" className={`ce-btn ${authMode === "register" ? "ce-btn-primary" : ""}`} onClick={() => setAuthMode("register")}>
                Register Workspace
              </button>
            </div>
          )}
          <form onSubmit={handleAuthSubmit} style={{ display: "grid", gap: 10 }}>
            {ALLOW_PUBLIC_REGISTRATION && authMode === "register" && (
              <div>
                <label className="ce-label" htmlFor="ce-auth-fullname">Full Name</label>
                <input id="ce-auth-fullname" className="ce-input" type="text" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
              </div>
            )}
            <div>
              <label className="ce-label" htmlFor="ce-auth-email">Email</label>
              <input id="ce-auth-email" className="ce-input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            </div>
            <div>
              <label className="ce-label" htmlFor="ce-auth-password">Password (min 8 chars)</label>
              <input id="ce-auth-password" className="ce-input" type="password" minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} required />
            </div>
            <button className="ce-btn ce-btn-primary" type="submit">
              {authMode === "login" ? "Sign In" : "Create Account"}
            </button>
          </form>
        </div>
      </main>
    );
  }

  const navGroups: Array<{ group?: string; items: ReadonlyArray<readonly [StudioTab, string, React.ReactNode]> }> = [
    {
      items: [["overview", "Project Launcher", <LayoutGrid size={15} />]],
    },
    {
      group: "Authoring Studios",
      items: [
        ["design", "1. Design Studio", <PenTool size={15} />],
        ["images", "2. Image Studio", <ImageIcon size={15} />],
        ["video", "3. Video Studio", <Film size={15} />],
        ["video-gen", "4. AI Video Studio", <Video size={15} />],
        ["audio", "5. Audio Studio", <Mic size={15} />],
        ["writing", "6. Writing Studio", <Bot size={15} />],
        ["animation", "7. Animation Studio", <Sparkles size={15} />],
      ],
    },
    {
      group: "Brand, Assets & Ops",
      items: [
        ["brands", "8. BrandDNA Studio", <Palette size={15} />],
        ["campaigns", "9. Campaign Factory", <Rocket size={15} />],
        ["assets", "10. Asset Library", <Download size={15} />],
        ["clipping", "11. Clipping Studio", <Scissors size={15} />],
        ["publishing", "12. Publishing Studio", <CalendarClock size={15} />],
        ["analytics", "13. Analytics Studio", <BarChart3 size={15} />],
        ["workflows", "14. Automation Studio", <Workflow size={15} />],
        ["reviews", "15. Review & Collab", <CheckSquare size={15} />],
        ["integrations", "16. Providers & Vault", <Plug size={15} />],
      ],
    },
  ];

  const atelierSurface = tab === "overview" || tab === "assets" ? "expression" : "precision";

  return (
    <div
      className={`ce-shell ${sidebarCollapsed ? "sidebar-collapsed" : ""}`}
      data-atelier-surface={atelierSurface}
    >
      <aside className="ce-sidebar">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
          {!sidebarCollapsed && (
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <svg width="24" height="24" viewBox="0 0 32 32" aria-hidden="true">
                <rect x="2" y="2" width="28" height="28" rx="7" fill="#FF4A1F" />
                <text x="16" y="22" textAnchor="middle" fill="#F4EEE3" fontFamily="system-ui, sans-serif" fontSize="16" fontWeight="700">A</text>
              </svg>
              <div>
                <strong className="ce-serif" style={{ fontSize: 15.5 }}>{DEFAULT_WHITE_LABEL_CONFIG.productName}</strong>
                <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)" }}>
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

        <nav className={`ce-sidebar-nav ${mobileMenuOpen ? "" : "mobile-collapsed"}`} style={{ overflowY: "auto" }}>
          {navGroups.map((grp, gIdx) => (
            <div key={gIdx} style={{ display: "grid", gap: 3 }}>
              {grp.group && !sidebarCollapsed && <div className="ce-studio-group">{grp.group}</div>}
              {grp.items.map(([id, label, icon]) => (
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
            </div>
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
              style={{ width: "clamp(145px, 15vw, 205px)" }}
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
              style={{ width: "clamp(145px, 15vw, 205px)" }}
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

          <div style={{ display: "flex", gap: 7, flexWrap: "wrap", alignItems: "center" }}>
            <span className="ce-badge ce-mono" title="Active ATELIER structural surface mode">
              {atelierSurface === "expression" ? "ATELIER · Expression" : "ATELIER · Precision"}
            </span>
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
            <button type="button" className="ce-btn" onClick={() => setPaletteOpen(true)} title="Command Palette (Ctrl+K)" aria-label="Open Command Palette">
              Command (Ctrl+K)
            </button>
            <ContextualMenu
              label="Actions"
              items={[
                { id: "refresh", label: "Refresh Active Workspace", onSelect: () => { void hydrateWorkspaceData(activeWorkspaceId); notify("Workspace refreshed."); } },
                { id: "shortcuts", label: "Keyboard Shortcuts", shortcut: "Ctrl+/", onSelect: () => setShortcutsOpen(true) },
                { id: "settings", label: "Studio & Desktop Settings", onSelect: () => setSettingsOpen(true) },
                { id: "motion", label: reducedMotion ? "Enable Standard Motion" : "Enable Reduced Motion", onSelect: () => setReducedMotion((v) => !v) },
                ...(desktopBridge ? [{ id: "save-snap", label: "Save Local .ceproj Snapshot", shortcut: "Ctrl+S", onSelect: () => { void handleDesktopSaveProject(true); } }] : []),
                { id: "logout", label: "Sign Out Workspace", danger: true, onSelect: handleLogout },
              ]}
            />
            <button type="button" className="ce-btn" onClick={() => setShortcutsOpen(true)} title="Keyboard Shortcuts (Ctrl+/)" aria-label="Keyboard Shortcuts">
              <Keyboard size={14} />
            </button>
            <button type="button" className="ce-btn" onClick={() => setSettingsOpen(true)} title="Studio Settings" aria-label="Studio Settings">
              <Settings size={14} />
            </button>
            <button type="button" className="ce-btn" onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))} aria-label="Toggle Theme">
              <SunMoon size={14} /> {theme === "dark" ? "Light Theme" : "Dark Theme"}
            </button>
          </div>
        </header>

        <main className="ce-content">
          {tab !== "overview" && tab !== "integrations" && tab !== "assets" && !activeProjectId && authVerified && activeWorkspaceId && (
            <div
              className="ce-card"
              style={{
                padding: "10px 14px",
                marginBottom: 14,
                display: "flex",
                flexWrap: "wrap",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 10,
                borderColor: "var(--ce-accent)",
              }}
            >
              <span style={{ fontSize: 12.5 }}>
                <strong>No active project selected.</strong> You can work independently here or create a project inline without leaving this studio.
              </span>
              <button
                type="button"
                className="ce-btn ce-btn-primary"
                style={{ padding: "5px 12px", fontSize: 12 }}
                onClick={async () => {
                  try {
                    const res = await client.createProject(activeWorkspaceId, `${tab.toUpperCase()} Studio Project`, "campaign");
                    await hydrateWorkspaceData(activeWorkspaceId);
                    setActiveProjectId(res.data.id);
                    notify(`Created inline project "${res.data.title}".`);
                  } catch (err) {
                    notify((err as Error).message, true);
                  }
                }}
              >
                Create Project Inline
              </button>
            </div>
          )}
          <Suspense fallback={<LoadingSkeletonBlock lines={4} height={180} />}>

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
              renderQueueCount={renderQueue.length}
              aiStatus={aiStatus}
              health={health}
              hasDesktopBridge={Boolean(desktopBridge)}
              recentFiles={recentDesktopFiles}
              onOpenRecentFile={handleOpenRecentProject}
              onOpenProjectFile={handleDesktopOpenProject}
              onImportProjectFile={handleImportProjectFile}
              onSaveProjectSnapshot={() => {
                if (desktopBridge) {
                  void handleDesktopSaveProject(true);
                } else if (activeProjectId) {
                  void handleExportProject(activeProjectId, "ceproj");
                } else {
                  notify("Select a project first to export a .ceproj bundle.", true);
                }
              }}
              onRenameProject={handleRenameProject}
              onDuplicateProject={handleDuplicateProject}
              onArchiveProject={handleArchiveProject}
              onRestoreProject={handleRestoreProject}
              onDeleteProject={handleDeleteProject}
              onExportProject={handleExportProject}
              onLaunchTab={(t) => selectTab(t as StudioTab)}
              onOpenAssistant={() => setAssistantOpen(true)}
              onOpenRenderQueue={() => setRenderQueueOpen(true)}
              onOpenSettings={() => setSettingsOpen(true)}
              onOpenShortcuts={() => setShortcutsOpen(true)}
              onLaunchIndustryTemplate={handleSeedIndustryTemplate}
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

          {tab === "video" && (
            <VideoStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              assets={assets}
              initialAssetId={targetMediaAssetId}
              onNotify={notify}
            />
          )}

          {tab === "video-gen" && (
            <AIVideoStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              onNotify={notify}
            />
          )}

          {tab === "audio" && (
            <AudioStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              assets={assets}
              initialAssetId={targetMediaAssetId}
              onRefreshAssets={() => hydrateWorkspaceData(activeWorkspaceId)}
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

          {tab === "animation" && (
            <AnimationStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              onNotify={notify}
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

          {tab === "campaigns" && (
            <CampaignFactoryPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              onOpenScene={(sid) => {
                setTargetSceneId(sid);
                selectTab("design");
              }}
              onNotify={notify}
            />
          )}

          {tab === "assets" && (
            <UnifiedAssetLibraryPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              assets={assets}
              selectedSceneId={targetSceneId}
              onRefreshAssets={() => hydrateWorkspaceData(activeWorkspaceId)}
              onUseInDesign={(aid) => {
                if (aid) setTargetMediaAssetId(aid);
                selectTab("design");
              }}
              onUseInVideo={(aid) => {
                setTargetMediaAssetId(aid);
                selectTab("video");
              }}
              onUseInAudio={(aid) => {
                setTargetMediaAssetId(aid);
                selectTab("audio");
              }}
              onNotify={notify}
            />
          )}

          {tab === "clipping" && (
            <ClippingStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              assets={assets}
              onNotify={notify}
            />
          )}

          {tab === "publishing" && (
            <PublishingStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              onNotify={notify}
            />
          )}

          {tab === "analytics" && (
            <AnalyticsStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              onNotify={notify}
            />
          )}

          {tab === "workflows" && (
            <AutomationStudioPanel
              client={client}
              workspaceId={activeWorkspaceId}
              projectId={activeProjectId}
              brandVersionId={activeBrandId}
              onOpenScene={(sid) => {
                setTargetSceneId(sid);
                selectTab("design");
              }}
              onNotify={notify}
            />
          )}

          {tab === "reviews" && (
            <ReviewApprovalPanel client={client} workspaceId={activeWorkspaceId} onNotify={notify} />
          )}

          {tab === "integrations" && (
            <ProviderControlPanel
              client={client}
              workspaceId={activeWorkspaceId}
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
            onOpenSettings={() => setSettingsOpen(true)}
            onOpenShortcuts={() => setShortcutsOpen(true)}
          />

          <RenderQueueDrawer
            open={renderQueueOpen}
            onClose={() => setRenderQueueOpen(false)}
            items={renderQueue}
            exportFolder={desktopExportDir}
            onSelectExportFolder={desktopBridge ? handleSelectExportFolder : undefined}
            onDownloadItem={async (item) => {
              if (!item.downloadUrl) return;
              try {
                const blob = await client.fetchBinary(item.downloadUrl);
                const href = URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = href;
                a.download = item.label || `export.${item.format || "bin"}`;
                a.click();
                setTimeout(() => URL.revokeObjectURL(href), 1000);
                notify(`Downloaded "${item.label}".`);
              } catch (err) {
                notify((err as Error).message, true);
              }
            }}
          />

          <StudioSettingsModal
            open={settingsOpen}
            onClose={() => setSettingsOpen(false)}
            theme={theme}
            onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
            reducedMotion={reducedMotion}
            onToggleReducedMotion={() => setReducedMotion((v) => !v)}
            autosaveEnabled={autosaveEnabled}
            onToggleAutosave={() => setAutosaveEnabled((v) => !v)}
            exportDirectory={desktopExportDir}
            onSelectExportDir={desktopBridge ? handleSelectExportFolder : undefined}
            onWindowAction={desktopBridge?.windowAction ? (a) => void desktopBridge.windowAction!(a) : undefined}
            client={client}
            workspaceId={activeWorkspaceId}
            onNotify={notify}
          />

          <KeyboardShortcutsModal
            open={shortcutsOpen}
            onClose={() => setShortcutsOpen(false)}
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
              studioContext={tab}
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

          {toasts.length > 0 && (
            <aside className="ce-toast-stack" role="status" aria-live="polite" aria-label="Workspace Notifications">
              {toasts.map((t) => (
                <div key={t.id} className={`ce-toast ${t.isError ? "ce-toast-err" : "ce-toast-ok"}`}>
                  <span style={{ lineHeight: 1.4 }}>{t.msg}</span>
                  <button
                    type="button"
                    className="ce-btn"
                    style={{ padding: "2px 7px", fontSize: 11, flexShrink: 0 }}
                    onClick={() => setToasts((prev) => prev.filter((x) => x.id !== t.id))}
                    aria-label="Dismiss notification"
                  >
                    ×
                  </button>
                </div>
              ))}
            </aside>
          )}
        </main>
      </div>
    </div>
  );
}
