import React from "react";
import {
  Bot,
  Film,
  FolderOpen,
  Image as ImageIcon,
  Layers,
  Mic,
  PenTool,
  Plus,
  Rocket,
  Save,
  Scissors,
  Sparkles,
  Workflow,
} from "lucide-react";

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
  aiStatus,
  health,
  hasDesktopBridge,
  onOpenProjectFile,
  onSaveProjectSnapshot,
  onLaunchTab,
  onOpenAssistant,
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
  aiStatus: Record<string, Record<string, unknown>> | null;
  health: Record<string, unknown> | null;
  hasDesktopBridge: boolean;
  onOpenProjectFile?: () => void;
  onSaveProjectSnapshot?: () => void;
  onLaunchTab: (tab: string) => void;
  onOpenAssistant: () => void;
}): React.ReactElement {
  const activeProj = projects.find((p) => p.id === activeProjectId) || projects[0];
  const filteredProjects = projects.filter((p) => p.title.toLowerCase().includes(projectSearch.toLowerCase()));

  const studioCards = [
    { id: "design", title: "Design Studio", desc: "Konva Interactive + SceneGraph v1.0", icon: <PenTool size={17} /> },
    { id: "assets", title: "Video & Audio", desc: "Multi-Clip Timeline + WaveSurfer", icon: <Film size={17} /> },
    { id: "campaigns", title: "Campaign Factory", desc: "One-Click Multi-Format Packs", icon: <Rocket size={17} /> },
    { id: "writing", title: "Writing & Markdown", desc: "Rich-Text Preview + AI Briefs", icon: <Bot size={17} /> },
    { id: "images", title: "Image Studio", desc: "OpenCV Filters, Resize & Matte", icon: <ImageIcon size={17} /> },
    { id: "animation", title: "Animation Studio", desc: "Motion Keyframes & VP9 WebM", icon: <Sparkles size={17} /> },
    { id: "clipping", title: "Smart Clipping", desc: "Scene Cut + Batch Vertical ZIP", icon: <Scissors size={17} /> },
    { id: "workflows", title: "Automation DAG", desc: "7-Step Pipeline & CSV Batch", icon: <Workflow size={17} /> },
  ];

  return (
    <div style={{ display: "grid", gap: 18 }}>
      {/* Creative Welcome Launcher Hero */}
      <div
        className="ce-card"
        style={{
          display: "grid",
          gridTemplateColumns: "1.2fr 1fr",
          gap: 20,
          alignItems: "center",
          borderColor: "var(--ce-border-strong)",
        }}
      >
        <div style={{ display: "grid", gap: 12 }}>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            <span className="ce-badge ce-badge-cobalt">Creative Project Launcher</span>
            <span className="ce-badge ce-badge-ok">
              API: {health ? String(health.status) : "offline"}
            </span>
            {hasDesktopBridge && <span className="ce-badge ce-badge-cyan">Desktop Native Active</span>}
          </div>

          <div>
            <h1 style={{ margin: 0, fontSize: 22, letterSpacing: "-0.02em" }}>
              {workspaceName || "Creative Workspace"}
            </h1>
            <div style={{ fontSize: 12.5, color: "var(--ce-muted)", marginTop: 3 }}>
              Signed in as <strong style={{ color: "var(--ce-text)" }}>{userEmail}</strong> · {projects.length} project(s) · {brands.length} BrandDNA kit(s) · {assetsCount} asset(s)
            </div>
          </div>

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button type="button" className="ce-btn ce-btn-primary" onClick={() => onLaunchTab("campaigns")}>
              <Rocket size={14} /> One-Click Campaign Factory
            </button>
            <button type="button" className="ce-btn ce-btn-cyan" onClick={onOpenAssistant}>
              <Bot size={14} /> Create with AI Assistant
            </button>
            {hasDesktopBridge && onOpenProjectFile && (
              <button type="button" className="ce-btn" onClick={onOpenProjectFile}>
                <FolderOpen size={14} /> Open .ceproj
              </button>
            )}
            {hasDesktopBridge && onSaveProjectSnapshot && (
              <button type="button" className="ce-btn" onClick={onSaveProjectSnapshot}>
                <Save size={14} /> Save Snapshot
              </button>
            )}
          </div>
        </div>

        {/* Continue Editing Spotlight (Real Selected Project) */}
        <div
          className="ce-artgrid"
          style={{
            backgroundColor: "var(--ce-chrome)",
            border: "1px solid var(--ce-border)",
            borderRadius: 10,
            padding: 16,
            display: "grid",
            gap: 10,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span className="ce-badge ce-badge-cyan">Continue Editing</span>
            <span className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
              {activeProj ? activeProj.project_type.toUpperCase() : "NO PROJECT"}
            </span>
          </div>
          {hydrating ? (
            <div className="ce-skeleton" style={{ height: 54 }} />
          ) : activeProj ? (
            <>
              <div style={{ fontWeight: 700, fontSize: 16 }}>{activeProj.title}</div>
              <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>
                BrandDNA: {brands[0]?.brand_name || "No Brand Yet"} · Status: {activeProj.status}
              </div>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "6px 12px", fontSize: 12 }} onClick={() => onLaunchTab("design")}>
                  <Layers size={13} /> Open Design Canvas
                </button>
                <button type="button" className="ce-btn" style={{ padding: "6px 12px", fontSize: 12 }} onClick={() => onLaunchTab("assets")}>
                  <Mic size={13} /> Video &amp; Audio Timeline
                </button>
              </div>
            </>
          ) : (
            <div style={{ fontSize: 12.5, color: "var(--ce-muted)" }}>
              Create your first project below to begin composing scenes, copy, audio, and multi-format campaigns.
            </div>
          )}
        </div>
      </div>

      {/* Quick Studio Launcher Grid */}
      <div style={{ display: "grid", gap: 10 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <strong style={{ fontSize: 14 }}>Studio Launcher</strong>
          <span style={{ fontSize: 12, color: "var(--ce-muted)" }}>Purpose-built creative environments</span>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: 12 }}>
          {studioCards.map((st) => (
            <button
              key={st.id}
              type="button"
              className="ce-card"
              onClick={() => onLaunchTab(st.id)}
              style={{
                textAlign: "left",
                cursor: "pointer",
                padding: 14,
                display: "grid",
                gap: 6,
                transition: "border-color 140ms ease, transform 140ms ease",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", color: "var(--ce-teal)" }}>
                {st.icon}
                <span style={{ fontSize: 10.5, color: "var(--ce-muted)" }}>Open →</span>
              </div>
              <div style={{ fontWeight: 700, fontSize: 13.5, color: "var(--ce-text)" }}>{st.title}</div>
              <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>{st.desc}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Projects & Runtime Transparency Split */}
      <div className="ce-grid-2">
        <form className="ce-card" onSubmit={onCreateProject} style={{ display: "grid", gap: 10 }}>
          <h2 style={{ margin: 0, fontSize: 15 }}>Recent &amp; New Projects ({projects.length})</h2>
          <div style={{ display: "flex", gap: 8 }}>
            <input
              className="ce-input"
              placeholder="New project title (e.g. Q2 Product Launch)"
              value={newProjectTitle}
              onChange={(e) => onNewProjectTitleChange(e.target.value)}
              required
            />
            <button className="ce-btn ce-btn-primary" type="submit" style={{ flexShrink: 0 }}>
              <Plus size={14} /> Create
            </button>
          </div>
          <input
            className="ce-input"
            placeholder="Filter workspace projects..."
            value={projectSearch}
            onChange={(e) => onProjectSearchChange(e.target.value)}
          />
          <div style={{ display: "grid", gap: 6, maxHeight: 190, overflowY: "auto" }}>
            {filteredProjects.map((p) => (
              <button
                key={p.id}
                type="button"
                className={`ce-nav-btn ${activeProjectId === p.id ? "active" : ""}`}
                onClick={() => onSelectProject(p.id)}
              >
                <span>{p.title}</span>
                <span className="ce-mono" style={{ fontSize: 11 }}>{p.status}</span>
              </button>
            ))}
          </div>
        </form>

        <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
          <h2 style={{ margin: 0, fontSize: 15 }}>AI, Media &amp; Runtime Transparency</h2>
          <div style={{ display: "grid", gap: 8, fontSize: 12.5 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "7px 10px", borderRadius: 8, background: "var(--ce-elevated)" }}>
              <span>Deterministic Creative Engine</span>
              <span className="ce-badge ce-badge-ok">Active (PKR 0 · Offline Safe)</span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "7px 10px", borderRadius: 8, background: "var(--ce-elevated)" }}>
              <span>Local Ollama LLM</span>
              <span className={`ce-badge ${aiStatus?.ollama_local?.available ? "ce-badge-ok" : "ce-badge-warn"}`}>
                {aiStatus?.ollama_local?.available ? "Online" : "Offline / Not Pulled"}
              </span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "7px 10px", borderRadius: 8, background: "var(--ce-elevated)" }}>
              <span>Google Gemini REST API</span>
              <span className={`ce-badge ${aiStatus?.gemini?.configured ? "ce-badge-ok" : "ce-badge-warn"}`}>
                {aiStatus?.gemini?.configured ? `Configured (${String(aiStatus?.gemini?.model)})` : "Requires Session Key"}
              </span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "7px 10px", borderRadius: 8, background: "var(--ce-elevated)" }}>
              <span>Media Runtime Posture</span>
              <span className="ce-badge">
                {String((health?.media_runtime as Record<string, unknown> | undefined)?.license_posture || "checking")}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
