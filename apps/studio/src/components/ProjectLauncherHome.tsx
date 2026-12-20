import React, { useState } from "react";
import {
  Activity,
  Archive,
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
  Plus,
  Rocket,
  RotateCcw,
  Save,
  Scissors,
  Search,
  Settings,
  Sparkles,
  Trash2,
  Video,
  WifiOff,
  Workflow,
} from "lucide-react";
import { BrandPlateArtwork, TWELVE_INDUSTRY_BRANDS, type IndustryBrandKitSpec } from "./IndustryEcosystemData";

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

  const activeProj = projects.find((p) => p.id === activeProjectId) || projects.find((p) => p.status !== "archived") || projects[0];
  const filteredProjects = projects.filter((p) => {
    const matchesSearch = p.title.toLowerCase().includes(projectSearch.toLowerCase());
    if (!matchesSearch) return false;
    if (statusFilter === "archived") return p.status === "archived";
    if (statusFilter === "active") return p.status !== "archived";
    return true;
  });

  const studioGroups: Array<{ group: string; items: Array<{ id: string; title: string; desc: string; icon: React.ReactNode }> }> = [
    {
      group: "Visual & Motion Authoring",
      items: [
        { id: "design", title: "1. Design Studio", desc: "Konva Interactive + SceneGraph v1.0", icon: <PenTool size={16} /> },
        { id: "images", title: "2. Image Studio", desc: "OpenCV Grades, Matte & 2x Upscale", icon: <ImageIcon size={16} /> },
        { id: "video", title: "3. Video Studio", desc: "Multi-Clip Timeline, xfade & WebM", icon: <Film size={16} /> },
        { id: "video-gen", title: "4. AI Video Studio", desc: "ComfyUI / External Gen Registry", icon: <Video size={16} /> },
        { id: "audio", title: "5. Audio Studio", desc: "WaveSurfer Regions & WAV Mastering", icon: <Mic size={16} /> },
        { id: "writing", title: "6. Writing Studio", desc: "Brand Briefs & Markdown Governance", icon: <Bot size={16} /> },
        { id: "animation", title: "7. Animation Studio", desc: "Motion Keyframes & VP9 Export", icon: <Sparkles size={16} /> },
      ],
    },
    {
      group: "Brand Systems, Resources & Delivery",
      items: [
        { id: "brands", title: "8. BrandDNA Studio", desc: "WCAG Locks, Palette & Lexicon Rules", icon: <Palette size={16} /> },
        { id: "campaigns", title: "9. Campaign Factory", desc: "Multi-Format 1:1 / 9:16 / 16:9 Packs", icon: <Rocket size={16} /> },
        { id: "assets", title: "10. Asset Library", desc: "15-Category Unified Stock & Uploads", icon: <Download size={16} /> },
        { id: "clipping", title: "11. Clipping Studio", desc: "PySceneDetect + Vertical Clip ZIP", icon: <Scissors size={16} /> },
        { id: "publishing", title: "12. Publishing Studio", desc: "Channel Validation & .ICS Calendar", icon: <CalendarClock size={16} /> },
        { id: "analytics", title: "13. Analytics Studio", desc: "Live DB Production & Render Metrics", icon: <Activity size={16} /> },
        { id: "workflows", title: "14. Automation Studio", desc: "7-Step Workflow DAG & CSV Batch", icon: <Workflow size={16} /> },
        { id: "reviews", title: "15. Review & Collab", desc: "Version-Hash Approval & Comments", icon: <CheckSquare size={16} /> },
      ],
    },
  ];

  const industryFilterList = ["all", ...Array.from(new Set(TWELVE_INDUSTRY_BRANDS.map((b) => b.industryLabel)))];
  const visibleIndustryTemplates = TWELVE_INDUSTRY_BRANDS.filter(
    (b) => selectedIndustry === "all" || b.industryLabel === selectedIndustry
  );

  const isApiOnline = Boolean(health && String(health.status) === "healthy");

  return (
    <div style={{ display: "grid", gap: 20 }}>
      {/* Editorial + Expression Desktop Launcher Hero */}
      <section
        className="ce-card"
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(min(340px, 100%), 1fr))",
          gap: 20,
          alignItems: "stretch",
          borderColor: "var(--ce-border-strong)",
        }}
      >
        <div style={{ display: "grid", gap: 14, alignContent: "space-between" }}>
          <div style={{ display: "grid", gap: 10 }}>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
              <span className="ce-badge ce-badge-cobalt">ATELIER Launcher</span>
              <span className={`ce-badge ${isApiOnline ? "ce-badge-ok" : "ce-badge-warn"}`}>
                {isApiOnline ? "Local Engine Online" : (
                  <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                    <WifiOff size={11} /> Offline Fallback
                  </span>
                )}
              </span>
              {hasDesktopBridge && <span className="ce-badge ce-badge-cyan">Electron Native Window</span>}
            </div>

            <div>
              <h1 className="ce-serif" style={{ margin: 0, fontSize: 28, lineHeight: 1.12 }}>
                {workspaceName || "Creative Workspace"}
              </h1>
              <div style={{ fontSize: 12.5, color: "var(--ce-muted)", marginTop: 6 }}>
                Operator: <strong style={{ color: "var(--ce-text)" }}>{userEmail}</strong> · {projects.length} project(s) · {brands.length} BrandDNA kit(s) · {assetsCount} media asset(s)
              </div>
            </div>
          </div>

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button type="button" className="ce-btn ce-btn-primary" onClick={() => onLaunchTab("campaigns")}>
              <Rocket size={14} /> One-Click Campaign Factory
            </button>
            <button type="button" className="ce-btn ce-btn-cyan" onClick={onOpenAssistant}>
              <Bot size={14} /> AI Assistant
            </button>
            {onOpenRenderQueue && (
              <button type="button" className="ce-btn" onClick={onOpenRenderQueue}>
                <Layers size={14} /> Render Queue ({renderQueueCount})
              </button>
            )}
            {hasDesktopBridge && onOpenProjectFile ? (
              <button type="button" className="ce-btn" onClick={onOpenProjectFile}>
                <FolderOpen size={14} /> Open .ceproj
              </button>
            ) : onImportProjectFile ? (
              <label className="ce-btn" style={{ cursor: "pointer" }}>
                <FolderOpen size={14} /> Import .ceproj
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
            {onSaveProjectSnapshot ? (
              <button type="button" className="ce-btn" onClick={onSaveProjectSnapshot}>
                <Save size={14} /> {hasDesktopBridge ? "Save Snapshot" : "Export .ceproj"}
              </button>
            ) : null}
            {onOpenSettings && (
              <button type="button" className="ce-btn" onClick={onOpenSettings}>
                <Settings size={14} /> Settings
              </button>
            )}
            {onOpenShortcuts && (
              <button type="button" className="ce-btn" onClick={onOpenShortcuts} title="Ctrl+/">
                <Keyboard size={14} /> Shortcuts
              </button>
            )}
          </div>
        </div>

        {/* Continue Editing Spotlight */}
        <div
          className="ce-artgrid"
          style={{
            backgroundColor: "var(--ce-chrome)",
            border: "1px solid var(--ce-border)",
            borderRadius: 10,
            padding: 18,
            display: "grid",
            gap: 12,
            alignContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span className="ce-badge ce-badge-cyan">Active Folio</span>
            <span className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
              {activeProj ? activeProj.project_type.toUpperCase() : "NO PROJECT SELECTED"}
            </span>
          </div>
          {hydrating ? (
            <div className="ce-skeleton" style={{ height: 64 }} />
          ) : activeProj ? (
            <>
              <div>
                <div className="ce-serif" style={{ fontWeight: 700, fontSize: 20 }}>{activeProj.title}</div>
                <div style={{ fontSize: 12, color: "var(--ce-muted)", marginTop: 4 }}>
                  Active BrandDNA: {brands[0]?.brand_name || "Configure in BrandDNA Studio"} · Status: {activeProj.status}
                </div>
              </div>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "6px 12px", fontSize: 12 }} onClick={() => onLaunchTab("design")}>
                  <PenTool size={13} /> Open Design Canvas
                </button>
                <button type="button" className="ce-btn" style={{ padding: "6px 12px", fontSize: 12 }} onClick={() => onLaunchTab("video")}>
                  <Film size={13} /> Video Timeline
                </button>
                <button type="button" className="ce-btn" style={{ padding: "6px 12px", fontSize: 12 }} onClick={() => onLaunchTab("assets")}>
                  <Download size={13} /> Unified Assets
                </button>
              </div>
            </>
          ) : (
            <div style={{ fontSize: 12.5, color: "var(--ce-muted)" }}>
              Create a project below or load an industry BrandDNA kit to initialize multi-format scenes, copy, audio stems, and exports.
            </div>
          )}
        </div>
      </section>

      {recoveryCandidate && onRestoreRecovery && (
        <div
          className="ce-banner-ok"
          style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10, flexWrap: "wrap" }}
        >
          <span style={{ fontSize: 12.5 }}>
            <strong>Autosave Recovery Available:</strong> Resume previous session
            {recoveryCandidate.projectTitle ? ` "${recoveryCandidate.projectTitle}"` : ""}
            {recoveryCandidate.savedAt ? ` (saved ${new Date(recoveryCandidate.savedAt).toLocaleString()})` : ""}.
          </span>
          <div style={{ display: "flex", gap: 6 }}>
            <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "4px 10px", fontSize: 11.5 }} onClick={onRestoreRecovery}>
              <RotateCcw size={12} /> Restore Session
            </button>
            {onDismissRecovery && (
              <button type="button" className="ce-btn" style={{ padding: "4px 10px", fontSize: 11.5 }} onClick={onDismissRecovery}>
                Dismiss
              </button>
            )}
          </div>
        </div>
      )}

      {/* Projects, Recent Files & Runtime Connections */}
      <div className="ce-grid-2">
        <form className="ce-card" onSubmit={onCreateProject} style={{ display: "grid", gap: 10, alignContent: "start" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
            <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Projects &amp; Lifecycle ({filteredProjects.length})</h2>
            <div style={{ display: "flex", gap: 4 }}>
              {(["active", "archived", "all"] as const).map((st) => (
                <button
                  key={st}
                  type="button"
                  className={statusFilter === st ? "ce-btn ce-btn-primary" : "ce-btn"}
                  style={{ padding: "2px 8px", fontSize: 10.5, textTransform: "capitalize" }}
                  onClick={() => setStatusFilter(st)}
                >
                  {st}
                </button>
              ))}
            </div>
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            <input
              className="ce-input"
              placeholder="New project title (e.g. Autumn Capsule Campaign)"
              value={newProjectTitle}
              onChange={(e) => onNewProjectTitleChange(e.target.value)}
              required
            />
            <button className="ce-btn ce-btn-primary" type="submit" style={{ flexShrink: 0 }}>
              <Plus size={14} /> Create
            </button>
          </div>
          <div style={{ position: "relative" }}>
            <input
              className="ce-input"
              placeholder="Search workspace projects..."
              value={projectSearch}
              onChange={(e) => onProjectSearchChange(e.target.value)}
              style={{ paddingLeft: 32 }}
            />
            <Search size={14} style={{ position: "absolute", left: 10, top: 10, color: "var(--ce-muted)", pointerEvents: "none" }} />
          </div>
          <div style={{ display: "grid", gap: 6, maxHeight: 190, overflowY: "auto" }}>
            {filteredProjects.map((p) => (
              <div key={p.id} style={{ display: "grid", gap: 4 }}>
                <div style={{ display: "flex", gap: 4, alignItems: "center" }}>
                  <button
                    type="button"
                    className={`ce-nav-btn ${activeProjectId === p.id ? "active" : ""}`}
                    style={{ flex: 1 }}
                    onClick={() => onSelectProject(p.id)}
                  >
                    <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{p.title}</span>
                    <span className="ce-mono" style={{ fontSize: 11 }}>{p.status}</span>
                  </button>
                </div>
                {activeProjectId === p.id && (
                  <div style={{ display: "flex", gap: 4, flexWrap: "wrap", padding: "4px 6px", borderRadius: 6, background: "var(--ce-elevated)" }}>
                    {renamingId === p.id ? (
                      <div style={{ display: "flex", gap: 4, width: "100%" }}>
                        <input
                          className="ce-input"
                          style={{ flex: 1, padding: "3px 6px", fontSize: 11 }}
                          value={renameDraft}
                          onChange={(e) => setRenameDraft(e.target.value)}
                          aria-label="Rename project title"
                        />
                        <button
                          type="button"
                          className="ce-btn ce-btn-primary"
                          style={{ padding: "3px 8px", fontSize: 10.5 }}
                          onClick={async () => {
                            if (renameDraft.trim() && onRenameProject) {
                              await onRenameProject(p.id, renameDraft.trim());
                            }
                            setRenamingId("");
                          }}
                        >
                          Save
                        </button>
                        <button
                          type="button"
                          className="ce-btn"
                          style={{ padding: "3px 8px", fontSize: 10.5 }}
                          onClick={() => setRenamingId("")}
                        >
                          Cancel
                        </button>
                      </div>
                    ) : (
                      <>
                        {onRenameProject && (
                          <button
                            type="button"
                            className="ce-btn"
                            style={{ padding: "2px 7px", fontSize: 10.5 }}
                            onClick={() => {
                              setRenamingId(p.id);
                              setRenameDraft(p.title);
                              setConfirmDeleteId("");
                            }}
                          >
                            <Edit3 size={11} /> Rename
                          </button>
                        )}
                        {onDuplicateProject && (
                          <button
                            type="button"
                            className="ce-btn"
                            style={{ padding: "2px 7px", fontSize: 10.5 }}
                            onClick={() => void onDuplicateProject(p.id)}
                          >
                            <Copy size={11} /> Duplicate
                          </button>
                        )}
                        {p.status !== "archived" && onArchiveProject && (
                          <button
                            type="button"
                            className="ce-btn"
                            style={{ padding: "2px 7px", fontSize: 10.5 }}
                            onClick={() => void onArchiveProject(p.id)}
                          >
                            <Archive size={11} /> Archive
                          </button>
                        )}
                        {p.status === "archived" && onRestoreProject && (
                          <button
                            type="button"
                            className="ce-btn ce-btn-primary"
                            style={{ padding: "2px 7px", fontSize: 10.5 }}
                            onClick={() => void onRestoreProject(p.id)}
                          >
                            <RotateCcw size={11} /> Restore
                          </button>
                        )}
                        {onExportProject && (
                          <>
                            <button
                              type="button"
                              className="ce-btn"
                              style={{ padding: "2px 7px", fontSize: 10.5 }}
                              onClick={() => void onExportProject(p.id, "ceproj")}
                            >
                              <Download size={11} /> .ceproj
                            </button>
                            <button
                              type="button"
                              className="ce-btn"
                              style={{ padding: "2px 7px", fontSize: 10.5 }}
                              onClick={() => void onExportProject(p.id, "zip")}
                            >
                              <Download size={11} /> .zip
                            </button>
                          </>
                        )}
                        {onDeleteProject && (
                          confirmDeleteId === p.id ? (
                            <>
                              <button
                                type="button"
                                className="ce-btn ce-btn-danger"
                                style={{ padding: "2px 7px", fontSize: 10.5 }}
                                onClick={async () => {
                                  await onDeleteProject(p.id);
                                  setConfirmDeleteId("");
                                }}
                              >
                                Confirm Delete
                              </button>
                              <button
                                type="button"
                                className="ce-btn"
                                style={{ padding: "2px 7px", fontSize: 10.5 }}
                                onClick={() => setConfirmDeleteId("")}
                              >
                                Cancel
                              </button>
                            </>
                          ) : (
                            <button
                              type="button"
                              className="ce-btn"
                              style={{ padding: "2px 7px", fontSize: 10.5 }}
                              onClick={() => setConfirmDeleteId(p.id)}
                            >
                              <Trash2 size={11} /> Delete
                            </button>
                          )
                        )}
                      </>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>

          {recentFiles.length > 0 && (
            <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "grid", gap: 6 }}>
              <div style={{ fontSize: 11, fontWeight: 700, color: "var(--ce-muted)", textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Recent Local .ceproj Files
              </div>
              {recentFiles.slice(0, 4).map((rf) => (
                <button
                  key={rf.filePath}
                  type="button"
                  className="ce-nav-btn"
                  style={{ fontSize: 11.5, padding: "6px 8px" }}
                  onClick={() => onOpenRecentFile && onOpenRecentFile(rf.filePath)}
                  title={rf.filePath}
                >
                  <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{rf.title}</span>
                  <span className="ce-mono" style={{ fontSize: 10 }}>{new Date(rf.updatedAt).toLocaleDateString()}</span>
                </button>
              ))}
            </div>
          )}
        </form>

        <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
          <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>API Connections, Offline Mode &amp; Runtime</h2>
          <div style={{ display: "grid", gap: 8, fontSize: 12.5 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "8px 10px", borderRadius: 8, background: "var(--ce-elevated)" }}>
              <span>Deterministic Creative Core</span>
              <span className="ce-badge ce-badge-ok">100% Offline Ready · PKR 0</span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "8px 10px", borderRadius: 8, background: "var(--ce-elevated)" }}>
              <span>Local Ollama LLM Provider</span>
              <span className={`ce-badge ${aiStatus?.ollama_local?.available ? "ce-badge-ok" : "ce-badge-warn"}`}>
                {aiStatus?.ollama_local?.available ? "Online (11434)" : "Offline / Configure in Writing"}
              </span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "8px 10px", borderRadius: 8, background: "var(--ce-elevated)" }}>
              <span>Google Gemini &amp; BYOK REST</span>
              <span className={`ce-badge ${aiStatus?.gemini?.configured ? "ce-badge-ok" : "ce-badge"}`}>
                {aiStatus?.gemini?.configured ? `Configured (${String(aiStatus?.gemini?.model)})` : "Optional Session Key"}
              </span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "8px 10px", borderRadius: 8, background: "var(--ce-elevated)" }}>
              <span>Media Runtime &amp; Codec License</span>
              <span className="ce-badge">
                {String((health?.media_runtime as Record<string, unknown> | undefined)?.license_posture || "checking")}
              </span>
            </div>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", paddingTop: 4 }}>
            <button type="button" className="ce-btn" style={{ fontSize: 11.5 }} onClick={() => onLaunchTab("writing")}>
              Configure AI Providers
            </button>
            <button type="button" className="ce-btn" style={{ fontSize: 11.5 }} onClick={() => onLaunchTab("video-gen")}>
              Inspect Video Gen Registry
            </button>
          </div>
        </div>
      </div>

      {/* All 15 Purpose-Built Creative Studios Launcher */}
      {studioGroups.map((grp) => (
        <section key={grp.group} style={{ display: "grid", gap: 10 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <strong style={{ fontSize: 14, letterSpacing: "-0.01em" }}>{grp.group}</strong>
            <span className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>{grp.items.length} studios</span>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(215px, 1fr))", gap: 12 }}>
            {grp.items.map((st) => (
              <button
                key={st.id}
                type="button"
                className="ce-card ce-launcher-card"
                onClick={() => onLaunchTab(st.id)}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", color: "var(--ce-accent)" }}>
                  {st.icon}
                  <span style={{ fontSize: 10.5, color: "var(--ce-muted)" }}>Open →</span>
                </div>
                <div style={{ fontWeight: 700, fontSize: 13.5, color: "var(--ce-text)" }}>{st.title}</div>
                <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>{st.desc}</div>
              </button>
            ))}
          </div>
        </section>
      ))}

      {/* Original 12-Industry Campaign & BrandDNA Expression Gallery */}
      <section className="ce-card" style={{ display: "grid", gap: 14 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
          <div>
            <h2 className="ce-serif" style={{ margin: 0, fontSize: 20 }}>Original 12-Industry Campaign Starter Families</h2>
            <div style={{ fontSize: 12, color: "var(--ce-muted)", marginTop: 2 }}>
              Seed a real BrandDNA v1.0 kit and SceneGraph starter canvas directly into your active workspace.
            </div>
          </div>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            {industryFilterList.slice(0, 7).map((ind) => (
              <button
                key={ind}
                type="button"
                className={selectedIndustry === ind ? "ce-btn ce-btn-primary" : "ce-btn"}
                style={{ padding: "4px 9px", fontSize: 11 }}
                onClick={() => setSelectedIndustry(ind)}
              >
                {ind === "all" ? "All 12 Industries" : ind}
              </button>
            ))}
          </div>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(270px, 1fr))", gap: 14 }}>
          {visibleIndustryTemplates.map((spec) => (
            <div
              key={spec.id}
              style={{
                border: "1px solid var(--ce-border)",
                borderRadius: 10,
                padding: 12,
                background: "var(--ce-chrome)",
                display: "grid",
                gap: 10,
              }}
            >
              <BrandPlateArtwork spec={spec} compact />
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                <div style={{ minWidth: 0 }}>
                  <div style={{ fontWeight: 700, fontSize: 13 }}>{spec.brandName} — {spec.industryLabel}</div>
                  <div style={{ fontSize: 11, color: "var(--ce-muted)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {spec.campaignTitle}
                  </div>
                </div>
                {onLaunchIndustryTemplate && (
                  <button
                    type="button"
                    className="ce-btn ce-btn-primary"
                    style={{ padding: "5px 10px", fontSize: 11, flexShrink: 0 }}
                    onClick={() => onLaunchIndustryTemplate(spec)}
                  >
                    Use Kit
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
