import React from "react";
import { BrandLogoMark } from "./WebsiteDownloadPreviews";

export function DesktopShellFrame({
  activeView,
  title = "NovaForge Autonomy Launch — Creator Engine Desktop",
  theme = "dark",
  children,
}: {
  activeView: string;
  title?: string;
  theme?: "dark" | "light";
  children: React.ReactNode;
}): React.ReactElement {
  return (
    <div
      style={{
        minHeight: "100vh",
        display: "grid",
        gridTemplateRows: "38px 1fr 28px",
        background: "var(--pv-bg)",
      }}
    >
      {/* Native Desktop Window Titlebar + Menu Strip */}
      <header
        style={{
          height: 38,
          background: "var(--pv-surface-3)",
          borderBottom: "1px solid var(--pv-border)",
          padding: "0 12px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 12,
          fontSize: 12,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 7, fontWeight: 700 }}>
            <BrandLogoMark size={18} />
            <span>Creator Engine</span>
          </div>
          <nav style={{ display: "flex", gap: 12, color: "var(--pv-text-muted)", fontSize: 11.5 }}>
            <span>File</span>
            <span>Edit</span>
            <span>View</span>
            <span>Studio</span>
            <span>Render</span>
            <span>Settings</span>
            <span>Help</span>
          </nav>
        </div>

        <div style={{ fontSize: 11.5, color: "var(--pv-text-muted)" }} className="ce-pv-mono">
          {title}
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span className="ce-pv-badge" style={{ fontSize: 10 }}>
            ⌘K Command
          </span>
          <span className="ce-pv-badge ce-pv-badge-ok" style={{ fontSize: 10 }}>
            Auto-Saved 12s ago
          </span>
          <span className="ce-pv-badge" style={{ fontSize: 10 }}>
            {theme === "light" ? "Light" : "Dark"}
          </span>
          <div style={{ display: "flex", gap: 4, paddingLeft: 6, borderLeft: "1px solid var(--pv-border)" }} aria-label="Window Controls">
            <span style={{ width: 24, height: 22, display: "grid", placeItems: "center", color: "var(--pv-text-muted)", fontSize: 11 }}>─</span>
            <span style={{ width: 24, height: 22, display: "grid", placeItems: "center", color: "var(--pv-text-muted)", fontSize: 11 }}>□</span>
            <span style={{ width: 24, height: 22, display: "grid", placeItems: "center", color: "#ef4444", fontSize: 12 }}>×</span>
          </div>
        </div>
      </header>

      <div style={{ minHeight: 0, display: "flex", flexDirection: "column" }}>{children}</div>

      {/* Desktop Lifecycle Status Footer */}
      <footer
        style={{
          height: 28,
          background: "var(--pv-surface-3)",
          borderTop: "1px solid var(--pv-border)",
          padding: "0 14px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          fontSize: 11,
          color: "var(--pv-text-muted)",
        }}
      >
        <div style={{ display: "flex", gap: 16 }}>
          <span>● Sidecar API: 127.0.0.1:8000 (Managed)</span>
          <span>Storage: Local SQLite + Workspace Folder</span>
          <span>View: {activeView}</span>
        </div>
        <div style={{ display: "flex", gap: 16 }}>
          <span>AI Mode: Deterministic Offline (PKR 0) · Ollama Ready</span>
          <span>Export Queue: 0 Failing · 1 Completed</span>
        </div>
      </footer>
    </div>
  );
}

export function DesktopWelcomePreview(): React.ReactElement {
  return (
    <DesktopShellFrame activeView="Desktop Welcome" title="Welcome — Creator Engine Desktop v1.1.0-RC.3">
      <div
        style={{
          flex: 1,
          display: "grid",
          gridTemplateColumns: "380px 1fr",
          gap: 24,
          padding: "28px 34px",
          maxWidth: 1320,
          width: "100%",
          margin: "0 auto",
          alignItems: "start",
        }}
      >
        {/* Left: Onboarding Identity + File Actions + Auto-Recovery */}
        <div className="ce-pv-panel ce-pv-reveal" style={{ padding: 24, display: "grid", gap: 18 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <BrandLogoMark size={40} />
            <div>
              <h1 style={{ margin: 0, fontSize: 21, letterSpacing: "-0.02em" }}>Creator Engine Desktop</h1>
              <div style={{ fontSize: 12, color: "var(--pv-text-muted)" }}>Offline-Capable Creative OS</div>
            </div>
          </div>

          <div style={{ display: "grid", gap: 8 }}>
            <a className="ce-pv-btn ce-pv-btn-primary" href="?preview=dashboard" style={{ justifyContent: "space-between" }}>
              <span>+ New Creative Project</span>
              <span className="ce-pv-mono" style={{ fontSize: 11 }}>Ctrl+N</span>
            </a>
            <button type="button" className="ce-pv-btn" style={{ justifyContent: "space-between" }}>
              <span>Open Project / .ceproj</span>
              <span className="ce-pv-mono" style={{ fontSize: 11 }}>Ctrl+O</span>
            </button>
            <button type="button" className="ce-pv-btn" style={{ justifyContent: "space-between" }}>
              <span>Import Local Media Folder</span>
              <span className="ce-pv-mono" style={{ fontSize: 11 }}>Ctrl+I</span>
            </button>
            <button type="button" className="ce-pv-btn" style={{ justifyContent: "space-between" }}>
              <span>Configure AI Providers &amp; Export Dir</span>
              <span className="ce-pv-mono" style={{ fontSize: 11 }}>Ctrl+,</span>
            </button>
          </div>

          {/* Crash-Safe Auto-Recovery Banner */}
          <div style={{ padding: 12, borderRadius: 10, background: "rgba(180, 74, 34, 0.1)", border: "1px solid rgba(180, 74, 34, 0.35)", display: "grid", gap: 6 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong style={{ fontSize: 12, color: "var(--pv-cyan)" }}>Automatic Recovery Snapshot Ready</strong>
              <span className="ce-pv-badge ce-pv-badge-cyan">SQLite WAL</span>
            </div>
            <div style={{ fontSize: 11.5, color: "var(--pv-text-muted)" }}>
              Project &quot;NovaForge Autonomy Launch&quot; · SceneGraph v3 + 2-clip WebM timeline preserved cleanly.
            </div>
            <a className="ce-pv-btn ce-pv-btn-cyan" href="?preview=design-studio" style={{ justifySelf: "start", padding: "5px 10px", fontSize: 11.5 }}>
              Restore Workspace Now
            </a>
          </div>

          <div style={{ borderTop: "1px solid var(--pv-border)", paddingTop: 12, fontSize: 11.5, color: "var(--pv-text-muted)", display: "grid", gap: 4 }}>
            <div>• Export Folder: <span className="ce-pv-mono">C:\Users\Creator\Exports</span></div>
            <div>• Media Engine: Local FFmpeg (VP9/Opus + PCM WAV)</div>
            <div>• External Sync: Optional Ollama / BYOK Keys (Strict Offline Default)</div>
          </div>
        </div>

        {/* Right: Recent Workspaces + Starter Templates */}
        <div style={{ display: "grid", gap: 20 }}>
          <div className="ce-pv-panel ce-pv-reveal" style={{ padding: 20, display: "grid", gap: 14 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong style={{ fontSize: 15 }}>Recent Local Projects</strong>
              <span style={{ fontSize: 12, color: "var(--pv-text-muted)" }}>Synced to Managed Local SQLite</span>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12 }}>
              {[
                { name: "NovaForge Autonomy Launch", meta: "Design + 9:16 Video · 3 deliverables", badge: "100/100 QG", accent: "#FF4A1F" },
                { name: "Helios Drone Campaign", meta: "Campaign Factory · PNG + WEBP + ZIP", badge: "Approved", accent: "#B44A22" },
                { name: "Executive Product Brief", meta: "Writing + WaveSurfer Voice-Over", badge: "Draft v2", accent: "#A89B8A" },
              ].map((p) => (
                <div key={p.name} style={{ padding: 14, borderRadius: 10, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", display: "grid", gap: 10 }}>
                  <div className="ce-pv-artgrid" style={{ height: 74, borderRadius: 8, backgroundColor: "#14110F", border: `1px solid ${p.accent}`, padding: 10, display: "flex", alignItems: "flex-end", justifyContent: "space-between" }}>
                    <span className="ce-pv-badge" style={{ fontSize: 10 }}>{p.badge}</span>
                  </div>
                  <div>
                    <div style={{ fontWeight: 700, fontSize: 13 }}>{p.name}</div>
                    <div style={{ fontSize: 11, color: "var(--pv-text-muted)", marginTop: 2 }}>{p.meta}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="ce-pv-panel ce-pv-reveal" style={{ padding: 20, display: "grid", gap: 12 }}>
            <strong style={{ fontSize: 15 }}>Quick-Start Studios &amp; Brand Templates</strong>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10 }}>
              {[
                ["Design Artboard", "Konva + Safe Zones", "design-studio"],
                ["Multi-Clip Reel", "V1/V2/A1 Timeline", "video-studio"],
                ["Campaign Factory", "3-Format Batch ZIP", "assistant-workspace"],
                ["Workflow DAG", "7-Step Automation", "theme-dark"],
              ].map(([title, sub, route]) => (
                <a key={title} className="ce-pv-btn" href={`?preview=${route}`} style={{ display: "grid", justifyItems: "start", padding: 12, gap: 3 }}>
                  <span style={{ fontWeight: 700, fontSize: 12.5 }}>{title}</span>
                  <span style={{ fontSize: 11, color: "var(--pv-text-muted)", fontWeight: 400 }}>{sub}</span>
                </a>
              ))}
            </div>
          </div>
        </div>
      </div>
    </DesktopShellFrame>
  );
}

export function ProjectLauncherDashboardPreview(): React.ReactElement {
  return (
    <DesktopShellFrame activeView="Creative Command Center" title="Creator Engine — Creative Project Launcher">
      <div style={{ flex: 1, display: "grid", gridTemplateColumns: "220px 1fr 290px", minHeight: 0 }}>
        {/* Left: Studio Launcher Rail */}
        <aside style={{ background: "var(--pv-surface)", borderRight: "1px solid var(--pv-border)", padding: 16, display: "grid", gap: 14, alignContent: "space-between" }}>
          <div style={{ display: "grid", gap: 6 }}>
            <div style={{ fontSize: 10.5, fontWeight: 700, color: "var(--pv-text-muted)", textTransform: "uppercase", letterSpacing: "0.08em", paddingBottom: 4 }}>
              Studio Launcher
            </div>
            {[
              ["Project Launcher", true],
              ["Design Studio (Konva)", false],
              ["Video Timeline", false],
              ["Audio & WaveSurfer", false],
              ["Writing & Markdown", false],
              ["Animation Keyframes", false],
              ["Campaign Factory", false],
              ["Automation DAG", false],
              ["BrandDNA Inspector", false],
              ["Asset Drawer", false],
            ].map(([label, active]) => (
              <div
                key={String(label)}
                style={{
                  padding: "8px 10px",
                  borderRadius: 8,
                  fontSize: 12.5,
                  fontWeight: active ? 700 : 500,
                  background: active ? "var(--pv-cobalt)" : "transparent",
                  color: active ? "#FFFFFF" : "var(--pv-text-muted)",
                }}
              >
                {label}
              </div>
            ))}
          </div>

          {/* Floating-style AI Orb Docked Card */}
          <div style={{ padding: 12, borderRadius: 10, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", display: "flex", alignItems: "center", gap: 10 }}>
            <span className="ce-pv-orb">AI</span>
            <div>
              <div style={{ fontSize: 12, fontWeight: 700 }}>Create with AI</div>
              <div style={{ fontSize: 10.5, color: "var(--pv-text-muted)" }}>Brief · Reflow · Audit</div>
            </div>
          </div>
        </aside>

        {/* Center: Creative Project Launcher */}
        <main style={{ padding: "22px 26px", display: "grid", gap: 18, alignContent: "start" }}>
          {/* Command Header */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
            <div>
              <h1 style={{ margin: 0, fontSize: 22, letterSpacing: "-0.02em" }}>Good Evening — NovaForge Workspace</h1>
              <div style={{ fontSize: 12.5, color: "var(--pv-text-muted)" }}>
                BrandDNA Active: <strong style={{ color: "var(--pv-text)" }}>NovaForge Aero</strong> (Contrast 14.8:1 PASS)
              </div>
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <button type="button" className="ce-pv-btn">+ New Project</button>
              <a className="ce-pv-btn ce-pv-btn-primary" href="?preview=assistant-workspace">
                One-Click Campaign Factory
              </a>
            </div>
          </div>

          {/* Continue Editing Spotlight */}
          <div className="ce-pv-panel" style={{ padding: 18, display: "grid", gridTemplateColumns: "220px 1fr", gap: 18, alignItems: "center" }}>
            <div className="ce-pv-artgrid" style={{ height: 132, borderRadius: 10, backgroundColor: "#14110F", border: "1px solid var(--pv-cobalt)", padding: 12, display: "grid", alignContent: "space-between" }}>
              <span className="ce-pv-badge ce-pv-badge-cyan" style={{ justifySelf: "start" }}>9:16 SceneGraph v3</span>
              <div style={{ fontWeight: 800, fontSize: 14 }}>NOVAFORGE AERO</div>
            </div>
            <div style={{ display: "grid", gap: 10 }}>
              <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                <span className="ce-pv-badge ce-pv-badge-cobalt">Continue Editing</span>
                <span className="ce-pv-badge ce-pv-badge-ok">QualityGate 100/100</span>
              </div>
              <div style={{ fontSize: 17, fontWeight: 700 }}>NovaForge Hero Composition &amp; Multi-Clip Launch Reel</div>
              <div style={{ fontSize: 12.5, color: "var(--pv-text-muted)" }}>
                Last modified 2m ago · 4 SceneLayers (Konva) · 2 Timeline Clips · 1 BrandDNA Lock
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                <a className="ce-pv-btn ce-pv-btn-primary" href="?preview=design-studio" style={{ padding: "7px 14px", fontSize: 12 }}>
                  Resume in Design Studio
                </a>
                <a className="ce-pv-btn" href="?preview=video-studio" style={{ padding: "7px 14px", fontSize: 12 }}>
                  Open Video Timeline
                </a>
              </div>
            </div>
          </div>

          {/* Recent Projects Grid with Genuine Previews */}
          <div style={{ display: "grid", gap: 10 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong style={{ fontSize: 14 }}>Recent Workspace Projects &amp; Templates</strong>
              <span style={{ fontSize: 12, color: "var(--pv-text-muted)" }}>Favorite Tools: Konva · WaveSurfer · Campaign DAG</span>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12 }}>
              {[
                { title: "Social Pack 3x", spec: "1:1 / 9:16 / 16:9", tool: "Campaign Factory", qg: "100/100" },
                { title: "Audio Voice Mastering", spec: "2.4s · -17.88 dBFS", tool: "WaveSurfer Studio", qg: "WAV Ready" },
                { title: "Enterprise Launch Copy", spec: "Markdown + HTML", tool: "Writing Studio", qg: "Compliant" },
              ].map((item) => (
                <div key={item.title} className="ce-pv-panel" style={{ padding: 14, display: "grid", gap: 8 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span className="ce-pv-badge" style={{ fontSize: 10 }}>{item.tool}</span>
                    <span className="ce-pv-badge ce-pv-badge-ok" style={{ fontSize: 10 }}>{item.qg}</span>
                  </div>
                  <div style={{ fontWeight: 700, fontSize: 13.5 }}>{item.title}</div>
                  <div style={{ fontSize: 11.5, color: "var(--pv-text-muted)" }}>{item.spec}</div>
                </div>
              ))}
            </div>
          </div>
        </main>

        {/* Right: Render Queue + Recent Verified Exports */}
        <aside style={{ background: "var(--pv-surface)", borderLeft: "1px solid var(--pv-border)", padding: 16, display: "grid", gap: 16, alignContent: "start" }}>
          <div>
            <strong style={{ fontSize: 13 }}>Render Queue</strong>
            <div style={{ marginTop: 10, padding: 10, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-cobalt)", display: "grid", gap: 6 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5 }}>
                <strong>timeline_9x16_wipe.webm</strong>
                <span style={{ color: "var(--pv-cyan)" }}>78%</span>
              </div>
              <div style={{ height: 5, borderRadius: 99, background: "var(--pv-surface-3)", overflow: "hidden" }}>
                <div style={{ width: "78%", height: "100%", background: "linear-gradient(90deg, #FF4A1F, #B44A22)" }} />
              </div>
              <div style={{ fontSize: 10.5, color: "var(--pv-text-muted)" }}>FFmpeg libvpx-vp9 · Clip #2 @ 1.5x</div>
            </div>
          </div>

          <div style={{ borderTop: "1px solid var(--pv-border)", paddingTop: 14, display: "grid", gap: 8 }}>
            <strong style={{ fontSize: 13 }}>Recent Verified Exports</strong>
            {[
              ["NovaForge_Hero_9x16.png", "57.7 KB · 1080×1920"],
              ["timeline_a27486a3ac.webm", "25.8 KB · VP9 9:16"],
              ["campaign_pack_3x.zip", "366.3 KB · SHA-256"],
              ["creator_document.md", "2.4 KB · Markdown"],
            ].map(([name, meta]) => (
              <div key={name} style={{ padding: 9, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", fontSize: 11.5 }}>
                <div style={{ fontWeight: 600 }} className="ce-pv-mono">{name}</div>
                <div style={{ fontSize: 10.5, color: "var(--pv-text-muted)", marginTop: 2 }}>{meta}</div>
              </div>
            ))}
          </div>
        </aside>
      </div>
    </DesktopShellFrame>
  );
}
