import React, { useEffect, useMemo, useState } from "react";
import {
  Activity,
  Archive,
  ArrowUpRight,
  Bot,
  CalendarClock,
  CheckSquare,
  Copy,
  Download,
  Edit3,
  Film,
  FolderOpen,
  Image as ImageIcon,
  Keyboard,
  Layers,
  Mic,
  Palette,
  PenTool,
  Plug,
  Plus,
  Rocket,
  RotateCcw,
  Save,
  Scissors,
  Search,
  Settings,
  Sparkles,
  Star,
  Trash2,
  Video,
  WifiOff,
  Workflow,
} from "lucide-react";
import { BrandPlateArtwork, TWELVE_INDUSTRY_BRANDS, type IndustryBrandKitSpec } from "./IndustryEcosystemData";
import "./darkroomLauncher.css";

interface ProjectItem {
  id: string;
  title: string;
  project_type: string;
  status: string;
}

interface BrandItem {
  id: string;
  brand_name: string;
  contrast_ratio: number;
}

interface RecentDesktopFile {
  filePath: string;
  title: string;
  updatedAt: string;
}

interface StudioModuleDef {
  num: string;
  id: string;
  title: string;
  shortTitle: string;
  desc: string;
  status: "WORKING" | "PARTIAL";
  statusNote?: string;
  icon: React.ReactNode;
}

const STARRED_STORAGE_KEY = "ce_launcher_starred_tools";
const DEFAULT_STARRED = ["design", "video", "campaigns", "assets"];

export function ProjectLauncherHome({
  hydrating,
  userEmail,
  workspaceName,
  projects,
  activeProjectId,
  onSelectProject,
  newProjectTitle,
  onNewProjectTitleChange,
  onCreateProject,
  projectSearch,
  onProjectSearchChange,
  brands,
  assetsCount,
  renderQueueCount = 0,
  aiStatus,
  health,
  hasDesktopBridge,
  recentFiles = [],
  onOpenRecentFile,
  onOpenProjectFile,
  onImportProjectFile,
  onSaveProjectSnapshot,
  onRenameProject,
  onDuplicateProject,
  onArchiveProject,
  onRestoreProject,
  onDeleteProject,
  onExportProject,
  recoveryCandidate,
  onRestoreRecovery,
  onDismissRecovery,
  onLaunchTab,
  onOpenAssistant,
  onOpenRenderQueue,
  onOpenSettings,
  onOpenShortcuts,
  onLaunchIndustryTemplate,
}: {
  hydrating: boolean;
  userEmail: string;
  workspaceName: string;
  projects: ProjectItem[];
  activeProjectId: string;
  onSelectProject: (id: string) => void;
  newProjectTitle: string;
  onNewProjectTitleChange: (val: string) => void;
  onCreateProject: (e: React.FormEvent) => Promise<void>;
  projectSearch: string;
  onProjectSearchChange: (val: string) => void;
  brands: BrandItem[];
  assetsCount: number;
  renderQueueCount?: number;
  aiStatus: Record<string, Record<string, unknown>> | null;
  health: Record<string, unknown> | null;
  hasDesktopBridge: boolean;
  recentFiles?: RecentDesktopFile[];
  onOpenRecentFile?: (filePath: string) => void;
  onOpenProjectFile?: () => void;
  onImportProjectFile?: (file: File) => Promise<void> | void;
  onSaveProjectSnapshot?: () => void;
  onRenameProject?: (projectId: string, nextTitle: string) => Promise<void> | void;
  onDuplicateProject?: (projectId: string) => Promise<void> | void;
  onArchiveProject?: (projectId: string) => Promise<void> | void;
  onRestoreProject?: (projectId: string) => Promise<void> | void;
  onDeleteProject?: (projectId: string) => Promise<void> | void;
  onExportProject?: (projectId: string, format: "ceproj" | "zip") => Promise<void> | void;
  recoveryCandidate?: { savedAt?: string; activeProjectId?: string; tab?: string; projectTitle?: string } | null;
  onRestoreRecovery?: () => void;
  onDismissRecovery?: () => void;
  onLaunchTab: (tab: string) => void;
  onOpenAssistant: () => void;
  onOpenRenderQueue?: () => void;
  onOpenSettings?: () => void;
  onOpenShortcuts?: () => void;
  onLaunchIndustryTemplate?: (spec: IndustryBrandKitSpec) => Promise<void> | void;
}): React.ReactElement {
  const [selectedIndustry, setSelectedIndustry] = useState<string>("all");
  const [statusFilter, setStatusFilter] = useState<"active" | "archived" | "all">("active");
  const [renamingId, setRenamingId] = useState<string>("");
  const [renameDraft, setRenameDraft] = useState<string>("");
  const [confirmDeleteId, setConfirmDeleteId] = useState<string>("");
  const [starredIds, setStarredIds] = useState<string[]>(() => {
    try {
      const raw = localStorage.getItem(STARRED_STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) return parsed.filter((x): x is string => typeof x === "string");
      }
    } catch {
      /* ignore storage errors */
    }
    return DEFAULT_STARRED;
  });

  useEffect(() => {
    try {
      localStorage.setItem(STARRED_STORAGE_KEY, JSON.stringify(starredIds));
    } catch {
      /* ignore storage errors */
    }
  }, [starredIds]);

  const toggleStar = (id: string) => {
    setStarredIds((prev) => (prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]));
  };

  const activeProj = projects.find((p) => p.id === activeProjectId) || projects.find((p) => p.status !== "archived") || projects[0];
  const filteredProjects = projects.filter((p) => {
    const matchesSearch = p.title.toLowerCase().includes(projectSearch.toLowerCase());
    if (!matchesSearch) return false;
    if (statusFilter === "archived") return p.status === "archived";
    if (statusFilter === "active") return p.status !== "archived";
    return true;
  });

  // Honest statuses per CREATOR_ENGINE_PROJECT_REPORT.md:
  // 16 studios: 12 WORKING + 4 PARTIAL (04, 12, 13, 15). Including Project Launcher: 13 WORKING / 4 PARTIAL.
  const studioGroups: Array<{ code: string; group: string; note: string; items: StudioModuleDef[] }> = useMemo(
    () => [
      {
        code: "SEC-A",
        group: "Visual & Motion Authoring",
        note: "01–07 · 6 working · 1 partial",
        items: [
          { num: "01", id: "design", title: "Design Studio", shortTitle: "Design", desc: "Konva Interactive + SceneGraph v1.0, Boolean ops & vector/raster export", status: "WORKING", icon: <PenTool size={15} /> },
          { num: "02", id: "images", title: "Image Studio", shortTitle: "Image", desc: "OpenCV Grades, histogram, matte strip & 2× upscale recipes", status: "WORKING", icon: <ImageIcon size={15} /> },
          { num: "03", id: "video", title: "Video Studio", shortTitle: "Video", desc: "Multi-clip timeline, xfade transitions, LUT presets & FFmpeg compose", status: "WORKING", icon: <Film size={15} /> },
          { num: "04", id: "video-gen", title: "AI Video Studio", shortTitle: "AI Video", desc: "Job queue & paid consent gate; fail-closed 503 without keys/ComfyUI", status: "PARTIAL", icon: <Video size={15} /> },
          { num: "05", id: "audio", title: "Audio Studio", shortTitle: "Audio", desc: "WaveSurfer regions, 6 DSP presets, 2-track WAV mix & local TTS", status: "WORKING", icon: <Mic size={15} /> },
          { num: "06", id: "writing", title: "Writing Studio", shortTitle: "Writing", desc: "Markdown editor, LTR/RTL toggle, revisions, DOCX/PPTX/PDF export", status: "WORKING", icon: <Bot size={15} /> },
          { num: "07", id: "animation", title: "Animation Studio", shortTitle: "Animation", desc: "Motion keyframes, easing curves, FPS selector & WebM VP9 export", status: "WORKING", icon: <Sparkles size={15} /> },
        ],
      },
      {
        code: "SEC-B",
        group: "Brand Systems, Resources & Operations",
        note: "08–16 · 6 working · 3 partial",
        items: [
          { num: "08", id: "brands", title: "BrandDNA Studio", shortTitle: "BrandDNA", desc: "Versioned WCAG locks, palette/lexicon rules & Creative Genome transfer", status: "WORKING", icon: <Palette size={15} /> },
          { num: "09", id: "campaigns", title: "Campaign Factory", shortTitle: "Campaigns", desc: "Multi-format 1:1 / 9:16 / 16:9 packs with provenance ZIP archives", status: "WORKING", icon: <Rocket size={15} /> },
          { num: "10", id: "assets", title: "Asset Library", shortTitle: "Assets", desc: "15-category stock, elements, starter packs & TypeVault font catalog", status: "WORKING", icon: <Download size={15} /> },
          { num: "11", id: "clipping", title: "Clipping Studio", shortTitle: "Clipping", desc: "Smart reframe, timed transcript editor, caption burn-in & batch export", status: "WORKING", icon: <Scissors size={15} /> },
          { num: "12", id: "publishing", title: "Publishing Studio", shortTitle: "Publishing", desc: "Calendar views, .ICS export & checklist; live OAuth publish gated (503)", status: "PARTIAL", icon: <CalendarClock size={15} /> },
          { num: "13", id: "analytics", title: "Analytics Studio", shortTitle: "Analytics", desc: "Real SQLite operational metrics & exports; external OAuth insights pending", status: "PARTIAL", icon: <Activity size={15} /> },
          { num: "14", id: "workflows", title: "Automation Studio", shortTitle: "Automation", desc: "Interactive WorkflowCanvas DAG, cycle checks & CSV batch ZIP renders", status: "WORKING", icon: <Workflow size={15} /> },
          { num: "15", id: "reviews", title: "Review & Collab", shortTitle: "Reviews", desc: "Pinned comments, RBAC & stale-approval guard; polling (no WebSockets)", status: "PARTIAL", icon: <CheckSquare size={15} /> },
          { num: "16", id: "integrations", title: "Providers & Vault", shortTitle: "Vault", desc: "Fernet encrypted keys, free-tier filter, Offline Mode & Developer SDK", status: "WORKING", icon: <Plug size={15} /> },
        ],
      },
    ],
    []
  );

  const allModules = useMemo(() => studioGroups.flatMap((g) => g.items), [studioGroups]);
  const starredModules = useMemo(
    () => allModules.filter((m) => starredIds.includes(m.id)),
    [allModules, starredIds]
  );

  const industryFilterList = ["all", ...Array.from(new Set(TWELVE_INDUSTRY_BRANDS.map((b) => b.industryLabel)))];
  const visibleIndustryTemplates = TWELVE_INDUSTRY_BRANDS.filter(
    (b) => selectedIndustry === "all" || b.industryLabel === selectedIndustry
  );

  const isApiOnline = Boolean(health && String(health.status) === "healthy");
  const licensePosture = String((health?.media_runtime as Record<string, unknown> | undefined)?.license_posture || "checking");
  const sampleHeroPlate = TWELVE_INDUSTRY_BRANDS[0];
  const activeProjIndex = activeProj ? Math.max(0, projects.findIndex((p) => p.id === activeProj.id)) : 0;
  const heroTimecode = activeProj ? `00:00:${String((activeProjIndex + 1) * 12).padStart(2, "0")}:08` : "00:00:24:12";

  return (
    <div className="dl-root">
      {/* ===== 1. FULL-BLEED CINEMATIC DARKROOM HEADER ===== */}
      <section className="dl-hero-band" aria-label="Darkroom Studio Launcher Header">
        <div className="dl-grain" aria-hidden="true" />
        <div className="dl-hero-inner">
          <div>
            <div className="dl-hero-meta">
              <span className="dl-pill dl-pill-accent">Darkroom Editorial · Launcher</span>
              <span className={`dl-pill ${isApiOnline ? "dl-pill-sienna" : "dl-pill-muted"}`}>
                {isApiOnline ? (
                  <>
                    <span className="dl-dot-accent" /> Local Engine Online
                  </>
                ) : (
                  <>
                    <WifiOff size={11} /> Offline Fallback
                  </>
                )}
              </span>
              <span className="dl-pill dl-pill-muted">13 Working · 4 Partial (incl. Launcher)</span>
              <span className="dl-pill dl-pill-muted">License: {licensePosture}</span>
              {hasDesktopBridge && <span className="dl-pill dl-pill-sienna">Electron Native</span>}
            </div>

            <h1 className="dl-display">
              <span>DARKROOM </span>
              <span className="dl-display-outline">STUDIO</span>
              <br />
              <span>MAKE IT </span>
              <span className="dl-display-accent">REAL.</span>
            </h1>

            <div className="dl-workspace-line">
              <h2 className="dl-workspace-title">{workspaceName || "Creative Workspace"}</h2>
              <div className="dl-workspace-stats">
                Operator: <strong>{userEmail}</strong> · <strong>{projects.length}</strong> project(s) ·{" "}
                <strong>{brands.length}</strong> BrandDNA kit(s) · <strong>{assetsCount}</strong> asset(s)
              </div>
            </div>
          </div>

          {/* Arch-shaped project imagery + REC/timecode strip */}
          <div className="dl-arch-wrap">
            <div className="dl-arch-frame">
              {activeProj ? (
                <div className="dl-arch-placeholder">
                  <div style={{ display: "grid", gap: 8, maxWidth: 260 }}>
                    <div className="ce-mono" style={{ fontSize: 10, letterSpacing: "0.12em", color: "#E7DCC8", textTransform: "uppercase" }}>
                      FRAME {String(activeProjIndex + 1).padStart(2, "0")}A · {activeProj.project_type}
                    </div>
                    <div style={{ fontFamily: "var(--ce-font-display)", fontSize: 22, fontWeight: 700, lineHeight: 1.08, color: "#F4EEE3" }}>
                      {activeProj.title}
                    </div>
                    <div className="ce-mono" style={{ fontSize: 10.5, color: "#A89B8A" }}>
                      Status: {activeProj.status.toUpperCase()} · {brands[0]?.brand_name || "No BrandDNA"}
                    </div>
                  </div>
                </div>
              ) : sampleHeroPlate ? (
                <div style={{ display: "grid", width: "100%", height: "100%", alignItems: "stretch", padding: "18px 14px 0" }}>
                  <BrandPlateArtwork spec={sampleHeroPlate} aspect="4:5" compact />
                </div>
              ) : null}
            </div>
            <div className="dl-arch-caption">
              <span className="dl-rec">
                <span className="dl-rec-dot" aria-hidden="true" />
                {activeProj ? "ACTIVE" : "SAMPLE"}
              </span>
              <span>{heroTimecode} · 24FPS</span>
            </div>
          </div>
        </div>
      </section>

      {/* Dedicated gradient fade completing BEFORE next content starts */}
      <div className="dl-fade-band" aria-hidden="true" />

      {/* ===== 2. COMPACT CREATE MENU, STARRED TOOLS & RECOVERY ===== */}
      <section className="dl-band" style={{ paddingTop: 10, paddingBottom: 18 }}>
        <div className="dl-inner" style={{ gap: 14 }}>
          {recoveryCandidate && onRestoreRecovery && (
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 12,
                flexWrap: "wrap",
                padding: "12px 16px",
                borderLeft: "3px solid var(--accent)",
                background: "var(--surface)",
                borderTop: "1px solid var(--border)",
                borderRight: "1px solid var(--border)",
                borderBottom: "1px solid var(--border)",
              }}
            >
              <span style={{ fontSize: 12.5 }}>
                <strong>Autosave Recovery Available:</strong> Resume previous session
                {recoveryCandidate.projectTitle ? ` "${recoveryCandidate.projectTitle}"` : ""}
                {recoveryCandidate.savedAt ? ` (saved ${new Date(recoveryCandidate.savedAt).toLocaleString()})` : ""}.
              </span>
              <div style={{ display: "flex", gap: 6 }}>
                <button type="button" className="dl-task-btn dl-task-btn-primary" onClick={onRestoreRecovery}>
                  <RotateCcw size={12} /> Restore Session
                </button>
                {onDismissRecovery && (
                  <button type="button" className="dl-task-btn" onClick={onDismissRecovery}>
                    Dismiss
                  </button>
                )}
              </div>
            </div>
          )}

          {/* Create by task strip */}
          <div className="dl-task-strip">
            <div className="dl-task-group">
              <span className="dl-task-label">Create by task</span>
              <button type="button" className="dl-task-btn dl-task-btn-primary" onClick={() => onLaunchTab("campaigns")}>
                <Rocket size={13} /> Campaign Pack
              </button>
              <button type="button" className="dl-task-btn" onClick={() => onLaunchTab("design")}>
                <PenTool size={13} /> Design Canvas
              </button>
              <button type="button" className="dl-task-btn" onClick={() => onLaunchTab("video")}>
                <Film size={13} /> Video Cut
              </button>
              <button type="button" className="dl-task-btn" onClick={() => onLaunchTab("audio")}>
                <Mic size={13} /> Audio Master
              </button>
              <button type="button" className="dl-task-btn" onClick={() => onLaunchTab("brands")}>
                <Palette size={13} /> BrandDNA
              </button>
              <button type="button" className="dl-task-btn" onClick={() => onLaunchTab("clipping")}>
                <Scissors size={13} /> Clip Batch
              </button>
            </div>

            <div className="dl-task-group">
              <button type="button" className="dl-task-btn" onClick={onOpenAssistant}>
                <Bot size={13} /> Copilot
              </button>
              {onOpenRenderQueue && (
                <button type="button" className="dl-task-btn" onClick={onOpenRenderQueue}>
                  <Layers size={13} /> Queue ({renderQueueCount})
                </button>
              )}
              {hasDesktopBridge && onOpenProjectFile ? (
                <button type="button" className="dl-task-btn" onClick={onOpenProjectFile}>
                  <FolderOpen size={13} /> Open .ceproj
                </button>
              ) : onImportProjectFile ? (
                <label className="dl-task-btn" style={{ cursor: "pointer" }}>
                  <FolderOpen size={13} /> Import .ceproj
                  <input
                    type="file"
                    accept=".ceproj,.json"
                    hidden
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) void onImportProjectFile(f);
                      e.target.value = "";
                    }}
                  />
                </label>
              ) : null}
              {onSaveProjectSnapshot && (
                <button type="button" className="dl-task-btn" onClick={onSaveProjectSnapshot}>
                  <Save size={13} /> {hasDesktopBridge ? "Save Snapshot" : "Export .ceproj"}
                </button>
              )}
              {onOpenSettings && (
                <button type="button" className="dl-task-btn" onClick={onOpenSettings} aria-label="Launcher Settings">
                  <Settings size={13} />
                </button>
              )}
              {onOpenShortcuts && (
                <button type="button" className="dl-task-btn" onClick={onOpenShortcuts} title="Ctrl+/" aria-label="Keyboard Shortcuts">
                  <Keyboard size={13} />
                </button>
              )}
            </div>
          </div>

          {/* Starred tools bookmark row */}
          <div className="dl-task-strip" style={{ paddingTop: 6, paddingBottom: 10 }}>
            <div className="dl-task-group">
              <span className="dl-task-label" style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                <Star size={11} style={{ color: "var(--accent)" }} /> Starred tools
              </span>
              {starredModules.length === 0 ? (
                <span style={{ fontSize: 12, color: "var(--muted)" }}>
                  Star any row in the 01–16 index below to pin it here.
                </span>
              ) : (
                starredModules.map((mod) => (
                  <button
                    key={mod.id}
                    type="button"
                    className="dl-task-btn"
                    onClick={() => onLaunchTab(mod.id)}
                  >
                    <span className="ce-mono" style={{ fontSize: 10, color: "var(--accent)" }}>{mod.num}</span>
                    {mod.shortTitle}
                  </button>
                ))
              )}
            </div>
            <span className="ce-mono" style={{ fontSize: 10.5, color: "var(--muted)" }}>
              Click ★ on rows 01–16 to customize
            </span>
          </div>

          {/* One prominent recent project spotlight */}
          <div className="dl-featured">
            <div>
              <div className="dl-eyebrow">
                {activeProj ? "Continue Editing · Featured Reel" : "Start Your First Reel"}
              </div>
              {hydrating ? (
                <div className="ce-skeleton" style={{ height: 54, marginTop: 10 }} />
              ) : activeProj ? (
                <>
                  <h2 className="dl-featured-title">{activeProj.title}</h2>
                  <div style={{ fontSize: 13, color: "var(--muted)" }}>
                    Type: <strong style={{ color: "var(--text)" }}>{activeProj.project_type}</strong> · BrandDNA:{" "}
                    <strong style={{ color: "var(--text)" }}>{brands[0]?.brand_name || "Unassigned"}</strong> · Status:{" "}
                    <strong style={{ color: "var(--text)" }}>{activeProj.status}</strong>
                  </div>
                </>
              ) : (
                <>
                  <h2 className="dl-featured-title">No Active Project Selected</h2>
                  <div style={{ fontSize: 13, color: "var(--muted)" }}>
                    Create a project in the contact sheet below or load one of the 12 sample starter kits.
                  </div>
                </>
              )}
            </div>

            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", justifyContent: "flex-start" }}>
              <button type="button" className="dl-task-btn dl-task-btn-primary" onClick={() => onLaunchTab("design")}>
                <PenTool size={13} /> Open Design Canvas
              </button>
              <button type="button" className="dl-task-btn" onClick={() => onLaunchTab("video")}>
                <Film size={13} /> Video Timeline
              </button>
              <button type="button" className="dl-task-btn" onClick={() => onLaunchTab("assets")}>
                <Download size={13} /> Asset Library
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* ===== 3. CONTACT-SHEET PROJECT FILMSTRIP + LIFECYCLE ===== */}
      <section className="dl-band" style={{ paddingTop: 6 }}>
        <div className="dl-inner" style={{ gap: 14 }}>
          <div className="dl-section-head">
            <div>
              <div className="dl-eyebrow">Contact Sheet · Projects &amp; Lifecycle</div>
              <h2 className="dl-section-title">Workspace Reels ({filteredProjects.length})</h2>
            </div>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              {(["active", "archived", "all"] as const).map((st) => (
                <button
                  key={st}
                  type="button"
                  className={`dl-task-btn ${statusFilter === st ? "dl-task-btn-primary" : ""}`}
                  style={{ padding: "4px 10px", fontSize: 11, textTransform: "capitalize" }}
                  onClick={() => setStatusFilter(st)}
                >
                  {st}
                </button>
              ))}
            </div>
          </div>

          <form onSubmit={onCreateProject} className="dl-project-controls">
            <input
              className="ce-input"
              placeholder="New project title (e.g. Autumn Capsule Campaign)"
              value={newProjectTitle}
              onChange={(e) => onNewProjectTitleChange(e.target.value)}
              required
            />
            <div style={{ position: "relative" }}>
              <input
                className="ce-input"
                placeholder="Search workspace projects..."
                value={projectSearch}
                onChange={(e) => onProjectSearchChange(e.target.value)}
                style={{ paddingLeft: 32 }}
              />
              <Search size={14} style={{ position: "absolute", left: 10, top: 10, color: "var(--muted)", pointerEvents: "none" }} />
            </div>
            <button className="dl-task-btn dl-task-btn-primary" type="submit" style={{ justifyContent: "center", padding: "9px 16px" }}>
              <Plus size={14} /> Create Project
            </button>
          </form>

          {/* Filmstrip Contact Sheet */}
          <div className="dl-filmstrip-shell" role="region" aria-label="Project Contact Sheet Filmstrip">
            <div className="dl-sprockets" aria-hidden="true" />
            <div className="dl-filmstrip-track">
              {filteredProjects.length === 0 ? (
                <div style={{ gridColumn: "1 / -1", padding: "18px 8px", color: "#A89B8A", fontFamily: "var(--ce-font-mono)", fontSize: 12 }}>
                  FRAME 00A — No projects match this filter. Create one above to expose your first frame.
                </div>
              ) : (
                filteredProjects.map((p, idx) => {
                  const isSel = activeProjectId === p.id;
                  return (
                    <button
                      key={p.id}
                      type="button"
                      className={`dl-frame ${isSel ? "active" : ""}`}
                      onClick={() => onSelectProject(p.id)}
                    >
                      <div className="dl-frame-num">
                        <span>{String(idx + 1).padStart(2, "0")}A</span>
                        <span>{isSel ? "● SELECTED" : p.status.toUpperCase()}</span>
                      </div>
                      <div className="dl-frame-title">{p.title}</div>
                      <div className="dl-frame-meta">
                        <span>{p.project_type}</span>
                        <span>{p.status}</span>
                      </div>
                    </button>
                  );
                })
              )}
            </div>
            <div className="dl-sprockets dl-sprockets-bottom" aria-hidden="true" />
          </div>

          {/* Selected project lifecycle toolbar */}
          {activeProj && filteredProjects.some((p) => p.id === activeProj.id) && (
            <div className="dl-lifecycle-bar">
              <div style={{ fontSize: 12, fontFamily: "var(--ce-font-mono)", color: "var(--muted)" }}>
                Active Frame: <strong style={{ color: "var(--text)" }}>{activeProj.title}</strong>
              </div>
              {renamingId === activeProj.id ? (
                <div style={{ display: "flex", gap: 6, flex: 1, maxWidth: 420 }}>
                  <input
                    className="ce-input"
                    style={{ flex: 1, padding: "4px 8px", fontSize: 12 }}
                    value={renameDraft}
                    onChange={(e) => setRenameDraft(e.target.value)}
                    aria-label="Rename project title"
                  />
                  <button
                    type="button"
                    className="dl-task-btn dl-task-btn-primary"
                    style={{ padding: "4px 10px" }}
                    onClick={async () => {
                      if (renameDraft.trim() && onRenameProject) {
                        await onRenameProject(activeProj.id, renameDraft.trim());
                      }
                      setRenamingId("");
                    }}
                  >
                    Save
                  </button>
                  <button type="button" className="dl-task-btn" style={{ padding: "4px 10px" }} onClick={() => setRenamingId("")}>
                    Cancel
                  </button>
                </div>
              ) : (
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {onRenameProject && (
                    <button
                      type="button"
                      className="dl-task-btn"
                      style={{ padding: "4px 10px", fontSize: 11 }}
                      onClick={() => {
                        setRenamingId(activeProj.id);
                        setRenameDraft(activeProj.title);
                        setConfirmDeleteId("");
                      }}
                    >
                      <Edit3 size={11} /> Rename
                    </button>
                  )}
                  {onDuplicateProject && (
                    <button type="button" className="dl-task-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => void onDuplicateProject(activeProj.id)}>
                      <Copy size={11} /> Duplicate
                    </button>
                  )}
                  {activeProj.status !== "archived" && onArchiveProject && (
                    <button type="button" className="dl-task-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => void onArchiveProject(activeProj.id)}>
                      <Archive size={11} /> Archive
                    </button>
                  )}
                  {activeProj.status === "archived" && onRestoreProject && (
                    <button type="button" className="dl-task-btn dl-task-btn-primary" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => void onRestoreProject(activeProj.id)}>
                      <RotateCcw size={11} /> Restore
                    </button>
                  )}
                  {onExportProject && (
                    <>
                      <button type="button" className="dl-task-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => void onExportProject(activeProj.id, "ceproj")}>
                        <Download size={11} /> .ceproj
                      </button>
                      <button type="button" className="dl-task-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => void onExportProject(activeProj.id, "zip")}>
                        <Download size={11} /> .zip
                      </button>
                    </>
                  )}
                  {onDeleteProject &&
                    (confirmDeleteId === activeProj.id ? (
                      <>
                        <button
                          type="button"
                          className="dl-task-btn dl-task-btn-primary"
                          style={{ padding: "4px 10px", fontSize: 11 }}
                          onClick={async () => {
                            await onDeleteProject(activeProj.id);
                            setConfirmDeleteId("");
                          }}
                        >
                          Confirm Delete
                        </button>
                        <button type="button" className="dl-task-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => setConfirmDeleteId("")}>
                          Cancel
                        </button>
                      </>
                    ) : (
                      <button type="button" className="dl-task-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => setConfirmDeleteId(activeProj.id)}>
                        <Trash2 size={11} /> Delete
                      </button>
                    ))}
                </div>
              )}
            </div>
          )}

          {recentFiles.length > 0 && (
            <div style={{ display: "grid", gap: 4 }}>
              <div className="dl-task-label" style={{ paddingTop: 4 }}>Recent Local .ceproj Files</div>
              {recentFiles.slice(0, 4).map((rf) => (
                <button
                  key={rf.filePath}
                  type="button"
                  className="dl-index-trigger"
                  style={{
                    gridTemplateColumns: "minmax(0, 1fr) auto",
                    padding: "8px 6px",
                    borderBottom: "1px solid var(--border)",
                  }}
                  onClick={() => onOpenRecentFile && onOpenRecentFile(rf.filePath)}
                  title={rf.filePath}
                >
                  <span style={{ fontSize: 12.5, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{rf.title}</span>
                  <span className="ce-mono" style={{ fontSize: 10.5, color: "var(--muted)" }}>{new Date(rf.updatedAt).toLocaleDateString()}</span>
                </button>
              ))}
            </div>
          )}

          {/* Runtime & License Telemetry Strip (no boxes, zero banned colors) */}
          <div className="dl-runtime-grid" style={{ marginTop: 8 }}>
            <div className="dl-runtime-cell">
              <span className="dl-runtime-key">Creative Core</span>
              <span className="dl-runtime-val">Deterministic Mode</span>
              <span className="dl-runtime-status">100% Offline Ready · PKR 0</span>
            </div>
            <div className="dl-runtime-cell">
              <span className="dl-runtime-key">Local Ollama LLM</span>
              <span className="dl-runtime-val">{aiStatus?.ollama_local?.available ? "Online (11434)" : "Not Running"}</span>
              <span className="dl-runtime-status">{aiStatus?.ollama_local?.available ? "Ready for Local AI" : "Configure in Writing"}</span>
            </div>
            <div className="dl-runtime-cell">
              <span className="dl-runtime-key">Cloud BYOK / Gemini</span>
              <span className="dl-runtime-val">{aiStatus?.gemini?.configured ? String(aiStatus?.gemini?.model) : "Optional Session Key"}</span>
              <button
                type="button"
                onClick={() => onLaunchTab("integrations")}
                style={{ background: "none", border: "none", padding: 0, textAlign: "left", cursor: "pointer", fontFamily: "var(--ce-font-mono)", fontSize: 11, color: "var(--accent)" }}
              >
                Providers &amp; Vault →
              </button>
            </div>
            <div className="dl-runtime-cell">
              <span className="dl-runtime-key">Media Runtime License</span>
              <span className="dl-runtime-val">{licensePosture}</span>
              <button
                type="button"
                onClick={() => onLaunchTab("video-gen")}
                style={{ background: "none", border: "none", padding: 0, textAlign: "left", cursor: "pointer", fontFamily: "var(--ce-font-mono)", fontSize: 11, color: "var(--muted)" }}
              >
                Video Gen Registry →
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* ===== 4. FULL-BLEED MODULES MARQUEE ===== */}
      <div className="dl-marquee" aria-label="Studio Modules Marquee">
        <div className="dl-marquee-track">
          {[...allModules, ...allModules].map((mod, idx) => (
            <span key={`${mod.id}-${idx}`} className="dl-marquee-item">
              <span>
                <span className="ce-mono" style={{ color: "var(--muted)", marginRight: 8 }}>{mod.num}</span>
                {mod.title}
              </span>
              <span className="dl-marquee-sep" aria-hidden="true">◆</span>
            </span>
          ))}
        </div>
      </div>

      {/* Dedicated gradient fade completing BEFORE index rows start */}
      <div className="dl-fade-band-surface" aria-hidden="true" />

      {/* ===== 5. EDITORIAL INDEX ROWS 01–16 ===== */}
      <section className="dl-band dl-band-surface" aria-label="All 16 Studio Modules Index">
        <div className="dl-inner">
          <div className="dl-section-head">
            <div>
              <div className="dl-eyebrow">Module Directory · Honest Audit Status</div>
              <h2 className="dl-section-title">Studio Index 01–16</h2>
              <div className="dl-section-sub">
                12 studios WORKING + 4 PARTIAL (04, 12, 13, 15). Including Project Launcher: 13 WORKING / 4 PARTIAL.
              </div>
            </div>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              <span className="dl-status-tag dl-status-working">Working · 12 (+Launcher = 13)</span>
              <span className="dl-status-tag dl-status-partial">Partial · 4</span>
            </div>
          </div>

          {studioGroups.map((grp) => (
            <div key={grp.code}>
              <div className="dl-index-group-head">
                <strong style={{ fontFamily: "var(--ce-font-display)", fontSize: 18 }}>
                  <span className="ce-mono" style={{ fontSize: 11, color: "var(--accent)", marginRight: 10 }}>{grp.code}</span>
                  {grp.group}
                </strong>
                <span className="ce-mono" style={{ fontSize: 11, color: "var(--muted)" }}>{grp.note}</span>
              </div>
              <div className="dl-index-list">
                {grp.items.map((st) => {
                  const isStarred = starredIds.includes(st.id);
                  return (
                    <div key={st.id} className="dl-index-row">
                      <button
                        type="button"
                        className="dl-index-trigger"
                        onClick={() => onLaunchTab(st.id)}
                      >
                        <span className="dl-index-num">{st.num}</span>
                        <span className="dl-index-name">
                          <span style={{ color: "var(--accent)", display: "inline-flex" }}>{st.icon}</span>
                          <span>{st.title}</span>
                        </span>
                        <span className="dl-index-desc">{st.desc}</span>
                        <span className={`dl-status-tag ${st.status === "WORKING" ? "dl-status-working" : "dl-status-partial"}`}>
                          {st.status}
                        </span>
                        <span className="dl-index-open">
                          Open <ArrowUpRight size={12} />
                        </span>
                      </button>
                      <button
                        type="button"
                        className={`dl-star-btn ${isStarred ? "starred" : ""}`}
                        onClick={() => toggleStar(st.id)}
                        aria-label={isStarred ? `Unstar ${st.title}` : `Star ${st.title}`}
                        title={isStarred ? "Remove from Starred Tools" : "Pin to Starred Tools"}
                      >
                        <Star size={14} fill={isStarred ? "currentColor" : "none"} />
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Dedicated gradient fade completing BEFORE gallery starts */}
      <div className="dl-fade-band-back" aria-hidden="true" />

      {/* ===== 6. CLIENT-WORK / SAMPLE STARTER GALLERY ===== */}
      <section className="dl-band" aria-label="Sample Industry Starter Kits">
        <div className="dl-inner">
          <div className="dl-section-head">
            <div>
              <div className="dl-eyebrow">Contact-Sheet Archive · Sample Data</div>
              <h2 className="dl-section-title">12-Industry Starter Families</h2>
              <div className="dl-section-sub">
                Sample BrandDNA v1.0 kits &amp; SceneGraph starter canvases (labelled as sample — seeds directly into your workspace).
              </div>
            </div>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              {industryFilterList.slice(0, 7).map((ind) => (
                <button
                  key={ind}
                  type="button"
                  className={`dl-task-btn ${selectedIndustry === ind ? "dl-task-btn-primary" : ""}`}
                  style={{ padding: "4px 10px", fontSize: 11 }}
                  onClick={() => setSelectedIndustry(ind)}
                >
                  {ind === "all" ? "All 12" : ind}
                </button>
              ))}
            </div>
          </div>

          <div className="dl-gallery-grid">
            {visibleIndustryTemplates.map((spec, idx) => (
              <article key={spec.id} className="dl-plate">
                <div className="dl-plate-top">
                  <span>KIT K-{String(idx + 1).padStart(2, "0")}</span>
                  <span style={{ color: "var(--accent)", fontWeight: 700 }}>Sample Starter</span>
                </div>
                <BrandPlateArtwork spec={spec} compact />
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10 }}>
                  <div style={{ minWidth: 0 }}>
                    <div style={{ fontFamily: "var(--ce-font-display)", fontWeight: 600, fontSize: 14.5 }}>
                      {spec.brandName} — {spec.industryLabel}
                    </div>
                    <div style={{ fontSize: 11.5, color: "var(--muted)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {spec.campaignTitle}
                    </div>
                  </div>
                  {onLaunchIndustryTemplate && (
                    <button
                      type="button"
                      className="dl-task-btn dl-task-btn-primary"
                      style={{ padding: "5px 11px", fontSize: 11, flexShrink: 0 }}
                      onClick={() => onLaunchIndustryTemplate(spec)}
                    >
                      Use Kit
                    </button>
                  )}
                </div>
              </article>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
