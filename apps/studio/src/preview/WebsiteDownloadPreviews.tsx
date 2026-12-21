import React, { useState } from "react";

export function BrandLogoMark({ size = 28 }: { size?: number }): React.ReactElement {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
      <rect x="2" y="2" width="28" height="28" rx="7" fill="#FF4A1F" />
      <path d="M9 11h14v3.2H12.4v3.6H21v3.1h-8.6v3.1H9V11z" fill="#FFFFFF" />
      <circle cx="22.5" cy="21.5" r="2.8" fill="#B44A22" />
    </svg>
  );
}

export function WebsiteHomePreview(): React.ReactElement {
  const [activeStudio, setActiveStudio] = useState<"design" | "video" | "audio" | "campaign">("design");

  const studioSpecs = {
    design: {
      title: "Interactive Konva Stage & Smart Snapping",
      detail: "Multi-layer SceneGraph v1.0 compositions with OpenReel MIT alignment guides, BrandDNA contrast locks, and simultaneous SVG/PNG/PDF exports.",
      metrics: ["QualityGate 100/100", "400-op Reflow: 630ms", "Zero Font Drift"],
    },
    video: {
      title: "Multi-Clip Timeline & Active Aspect Reframe",
      detail: "Split clips at playhead, tune per-clip speed (0.5x–2.0x), apply FFmpeg xfade transitions, and export royalty-free WebM VP9/Opus at 9:16, 16:9, or 1:1.",
      metrics: ["Multi-Clip + xfade", "Audio Track Mux", "LGPL Container Ready"],
    },
    audio: {
      title: "WaveSurfer Region Editor & WAV Mastering",
      detail: "Real-time browser waveform scrub, trim region sync, browser MediaRecorder mic voice-over capture, gain/high-pass filtering, and lossless PCM WAV export.",
      metrics: ["96-Bin PCM Analysis", "In-Browser Mic Capture", "0 Patent Encoders"],
    },
    campaign: {
      title: "One-Click Brand-Governed Campaign Factory",
      detail: "Transform a single product brief into multi-channel SceneGraph compositions, governed Markdown copy, and verified deliverable ZIP archives in seconds.",
      metrics: ["1:1 + 9:16 + 16:9 Pack", "CSV Batch Engine", "Deterministic PKR 0 Mode"],
    },
  };

  return (
    <div style={{ minHeight: "100vh", background: "var(--pv-bg)" }}>
      {/* Top Navbar */}
      <header
        style={{
          borderBottom: "1px solid var(--pv-border)",
          background: "rgba(11, 18, 32, 0.92)",
          backdropFilter: "blur(10px)",
          position: "sticky",
          top: 0,
          zIndex: 20,
        }}
      >
        <div
          style={{
            maxWidth: 1280,
            margin: "0 auto",
            padding: "14px 28px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 20,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <BrandLogoMark size={30} />
            <div>
              <div style={{ fontWeight: 700, fontSize: 15, letterSpacing: "-0.01em" }}>Creator Engine</div>
              <div style={{ fontSize: 10, color: "var(--pv-text-muted)" }}>A UniEraX Technology Asset</div>
            </div>
          </div>

          <nav style={{ display: "flex", gap: 22, fontSize: 13, color: "var(--pv-text-muted)" }}>
            <span style={{ color: "var(--pv-text)", fontWeight: 600 }}>Overview</span>
            <span>Studios</span>
            <span>Campaign Factory</span>
            <span>Automation</span>
            <span>Docs</span>
            <span>Release Notes</span>
            <span>Support</span>
          </nav>

          <div style={{ display: "flex", gap: 10 }}>
            <a className="ce-pv-btn" href="?preview=dashboard">
              Launch Online
            </a>
            <a className="ce-pv-btn ce-pv-btn-primary" href="?preview=download-center">
              Download Desktop
            </a>
          </div>
        </div>
      </header>

      {/* Hero Split */}
      <section style={{ maxWidth: 1280, margin: "0 auto", padding: "56px 28px 44px", display: "grid", gridTemplateColumns: "1.15fr 1fr", gap: 36, alignItems: "center" }}>
        <div className="ce-pv-reveal" style={{ display: "grid", gap: 20 }}>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <span className="ce-pv-badge ce-pv-badge-cobalt">v1.1.0-RC.3 Release Architecture</span>
            <span className="ce-pv-badge ce-pv-badge-cyan">Local-First · Electron Desktop + Web</span>
          </div>

          <h1 style={{ margin: 0, fontSize: 44, lineHeight: 1.08, letterSpacing: "-0.03em", fontWeight: 800 }}>
            Brand-Governed Creative Production. Built to Own.
          </h1>

          <p style={{ margin: 0, fontSize: 16, lineHeight: 1.55, color: "var(--pv-text-muted)", maxWidth: 580 }}>
            Unify interactive SceneGraph design, BrandDNA enforcement, WaveSurfer audio mastering, multi-clip WebM timeline assembly, and automated campaign generation in a single clean-room desktop and web workspace.
          </p>

          <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
            <a className="ce-pv-btn ce-pv-btn-primary" href="?preview=download-center" style={{ padding: "12px 20px", fontSize: 14 }}>
              Download Windows Desktop
            </a>
            <a className="ce-pv-btn" href="?preview=design-studio" style={{ padding: "12px 20px", fontSize: 14 }}>
              Launch Online Studio
            </a>
            <span className="ce-pv-btn ce-pv-btn-cyan" style={{ fontSize: 12 }}>
              PKR 0 Deterministic Mode Ready
            </span>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12, paddingTop: 10 }}>
            {[
              ["SceneGraph v1.0", "Python ↔ TS Parity Schema"],
              ["BrandDNA v1.0", "WCAG & Lexical Rules"],
              ["109 API Routes", "Local FastAPI + SQLite"],
            ].map(([k, v]) => (
              <div key={k} className="ce-pv-panel" style={{ padding: "12px 14px" }}>
                <div style={{ fontWeight: 700, fontSize: 13 }}>{k}</div>
                <div style={{ fontSize: 11, color: "var(--pv-text-muted)", marginTop: 2 }}>{v}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Hero Interactive Product Showcase Card */}
        <div className="ce-pv-panel ce-pv-reveal" style={{ padding: 16, boxShadow: "var(--pv-shadow)", display: "grid", gap: 12 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span className="ce-pv-mono" style={{ fontSize: 11, color: "var(--pv-cyan)" }}>
              CAMPAIGN FACTORY · LIVE OUTPUT PREVIEW
            </span>
            <span className="ce-pv-badge ce-pv-badge-ok">QualityGate 100/100</span>
          </div>

          {/* 3-Format Live SceneGraph Thumbnails */}
          <div className="ce-pv-artgrid" style={{ backgroundColor: "#14110F", borderRadius: 10, padding: 16, border: "1px solid var(--pv-border)", display: "grid", gridTemplateColumns: "1fr 0.72fr 1.2fr", gap: 12, alignItems: "end" }}>
            <div style={{ background: "#211B16", border: "1px solid #FF4A1F", borderRadius: 8, padding: 12, height: 150, display: "grid", alignContent: "space-between" }}>
              <span className="ce-pv-badge ce-pv-badge-cobalt" style={{ justifySelf: "start" }}>1:1 Feed</span>
              <div>
                <div style={{ fontWeight: 800, fontSize: 13 }}>NovaForge Aero</div>
                <div style={{ fontSize: 10, color: "#A89B8A" }}>1080 × 1080 · PNG/SVG</div>
              </div>
            </div>
            <div style={{ background: "#211B16", border: "1px solid #B44A22", borderRadius: 8, padding: 10, height: 196, display: "grid", alignContent: "space-between" }}>
              <span className="ce-pv-badge ce-pv-badge-cyan" style={{ justifySelf: "start", fontSize: 10 }}>9:16 Reel</span>
              <div>
                <div style={{ fontWeight: 800, fontSize: 12 }}>Autonomous Flight</div>
                <div style={{ fontSize: 9, color: "#A89B8A" }}>1080 × 1920 · SafeZone</div>
              </div>
            </div>
            <div style={{ background: "#211B16", border: "1px solid var(--pv-border-strong)", borderRadius: 8, padding: 12, height: 112, display: "grid", alignContent: "space-between" }}>
              <span className="ce-pv-badge" style={{ justifySelf: "start" }}>16:9 Web</span>
              <div>
                <div style={{ fontWeight: 800, fontSize: 13 }}>Enterprise Campaign Pack</div>
                <div style={{ fontSize: 10, color: "#A89B8A" }}>1920 × 1080 · Verified Export</div>
              </div>
            </div>
          </div>

          {/* Interactive Studio Strip */}
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            {(["design", "video", "audio", "campaign"] as const).map((key) => (
              <button
                key={key}
                type="button"
                className={activeStudio === key ? "ce-pv-btn ce-pv-btn-primary" : "ce-pv-btn"}
                style={{ padding: "5px 10px", fontSize: 11, textTransform: "capitalize" }}
                onClick={() => setActiveStudio(key)}
              >
                {key} Studio
              </button>
            ))}
          </div>
          <div style={{ padding: 12, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)" }}>
            <div style={{ fontWeight: 700, fontSize: 13 }}>{studioSpecs[activeStudio].title}</div>
            <div style={{ fontSize: 12, color: "var(--pv-text-muted)", marginTop: 4 }}>{studioSpecs[activeStudio].detail}</div>
            <div style={{ display: "flex", gap: 6, marginTop: 8, flexWrap: "wrap" }}>
              {studioSpecs[activeStudio].metrics.map((m) => (
                <span key={m} className="ce-pv-badge">{m}</span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Architecture Comparison Strip */}
      <section style={{ maxWidth: 1280, margin: "0 auto", padding: "0 28px 44px" }}>
        <div className="ce-pv-panel" style={{ padding: 20, display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16 }}>
          {[
            ["Clean-Room IP Boundary", "0 @hatch dependencies · Independently transferable Schedule A asset"],
            ["Hardware Disciplined", "Verified on i5-8350U 8 GB RAM · Offline local SQLite & deterministic copy"],
            ["Authentic Render Engine", "SVG 1.1, PNG, JPEG, WEBP, PDF 1.4, PCM WAV & VP9/Opus WebM exports"],
            ["Transparent AI Registry", "Local Ollama, BYOK OpenAI-compatible & Gemini with strict 503 fail-closed"],
          ].map(([title, desc]) => (
            <div key={title} style={{ borderLeft: "2px solid var(--pv-cobalt)", paddingLeft: 12 }}>
              <div style={{ fontWeight: 700, fontSize: 13 }}>{title}</div>
              <div style={{ fontSize: 12, color: "var(--pv-text-muted)", marginTop: 4, lineHeight: 1.45 }}>{desc}</div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

export function DownloadCenterPreview(): React.ReactElement {
  return (
    <div style={{ minHeight: "100vh", background: "var(--pv-bg)", padding: "36px 28px" }}>
      <div style={{ maxWidth: 1120, margin: "0 auto", display: "grid", gap: 24 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <BrandLogoMark size={34} />
            <div>
              <h1 style={{ margin: 0, fontSize: 26, letterSpacing: "-0.02em" }}>Creator Engine Download Center</h1>
              <div style={{ fontSize: 13, color: "var(--pv-text-muted)" }}>
                Release Architecture: Electron 45.7 (MIT) + Local FastAPI Sidecar + Clean-Room React Studio
              </div>
            </div>
          </div>
          <div style={{ display: "flex", gap: 10 }}>
            <a className="ce-pv-btn" href="?preview=desktop-welcome">Preview Desktop Shell</a>
            <a className="ce-pv-btn ce-pv-btn-primary" href="?preview=dashboard">Launch Online Web App</a>
          </div>
        </div>

        {/* Distribution Disclosure Alert */}
        <div style={{ padding: "12px 16px", borderRadius: 10, border: "1px solid rgba(245, 158, 11, 0.45)", background: "rgba(245, 158, 11, 0.1)", fontSize: 12.5 }}>
          <strong style={{ color: "#f59e0b" }}>Internal Evaluation Stage (`v1.1.0-RC.3`):</strong> External installer distribution remains gated until Commercial Blockers <span className="ce-pv-mono">CB-01..03</span> (LGPL FFmpeg CI container & native DLL counsel review) and <span className="ce-pv-mono">CB-05</span> (Founder IP Assignment Deed) are cleared.
        </div>

        {/* Platform Matrix */}
        <div style={{ display: "grid", gridTemplateColumns: "1.35fr 1fr 1fr", gap: 16 }}>
          <div className="ce-pv-panel" style={{ padding: 22, borderColor: "var(--pv-cobalt)", display: "grid", gap: 14 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span className="ce-pv-badge ce-pv-badge-cobalt">Primary Desktop Target</span>
              <span className="ce-pv-badge ce-pv-badge-ok">Windows 10/11 x64</span>
            </div>
            <div>
              <h2 style={{ margin: 0, fontSize: 20 }}>Creator Engine for Windows</h2>
              <p style={{ margin: "6px 0 0", fontSize: 12.5, color: "var(--pv-text-muted)" }}>
                Self-contained Electron wrapper with auto-managed FastAPI + SQLite sidecar, native Open/Save dialogs, full-screen editing, and offline deterministic workflows.
              </p>
            </div>
            <div className="ce-pv-mono" style={{ padding: 10, borderRadius: 8, background: "var(--pv-surface-2)", fontSize: 11, color: "var(--pv-text-muted)" }}>
              Target Installer: Creator-Engine-Setup-v1.1.0-RC.3-x64.exe<br />
              Engine Architecture: Electron 45.7 (contextIsolation + sandbox)<br />
              Min Hardware: Intel i5-8350U · 8 GB RAM · 2 GB Disk
            </div>
            <button type="button" className="ce-pv-btn ce-pv-btn-primary">
              Build Internal Windows Evaluation Installer (Gated on Approval)
            </button>
          </div>

          <div className="ce-pv-panel" style={{ padding: 22, display: "grid", gap: 12, alignContent: "space-between" }}>
            <div>
              <span className="ce-pv-badge">macOS Universal (Planned)</span>
              <h3 style={{ margin: "10px 0 6px", fontSize: 17 }}>macOS (.dmg / Notarized)</h3>
              <p style={{ margin: 0, fontSize: 12, color: "var(--pv-text-muted)", lineHeight: 1.5 }}>
                Requires macOS CI runner, Developer ID certificate, and hardened runtime notarization before verified release. Not claimed built on Windows host.
              </p>
            </div>
            <button type="button" className="ce-pv-btn" disabled style={{ opacity: 0.6 }}>
              Pending macOS CI Verification
            </button>
          </div>

          <div className="ce-pv-panel" style={{ padding: 22, display: "grid", gap: 12, alignContent: "space-between" }}>
            <div>
              <span className="ce-pv-badge">Linux x64 (Container / AppImage)</span>
              <h3 style={{ margin: "10px 0 6px", fontSize: 17 }}>Linux (.AppImage + LGPL Docker)</h3>
              <p style={{ margin: 0, fontSize: 12, color: "var(--pv-text-muted)", lineHeight: 1.5 }}>
                Companion LGPL FFmpeg blueprint ready (`docker/Dockerfile.lgpl-ffmpeg`); desktop `.AppImage` requires Linux CI verification.
              </p>
            </div>
            <button type="button" className="ce-pv-btn" disabled style={{ opacity: 0.6 }}>
              Pending Linux CI Verification
            </button>
          </div>
        </div>

        {/* Checksums & Release Notes */}
        <div className="ce-pv-panel" style={{ padding: 18, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 18 }}>
          <div>
            <strong style={{ fontSize: 13 }}>What&apos;s Included in v1.1.0-RC.3 Architecture</strong>
            <ul style={{ margin: "8px 0 0", paddingLeft: 18, fontSize: 12, color: "var(--pv-text-muted)", lineHeight: 1.65 }}>
              <li>Konva interactive Design Stage + OpenReel MIT Smart Snap guides</li>
              <li>WaveSurfer region trimming + browser mic voice-over capture</li>
              <li>Multi-clip split, clip speed (0.5x–2.0x) &amp; xfade transitions</li>
              <li>Marked Rich-Text Markdown editor &amp; Centralized Creative AI Assistant</li>
            </ul>
          </div>
          <div>
            <strong style={{ fontSize: 13 }}>Offline vs. Networked Capabilities</strong>
            <ul style={{ margin: "8px 0 0", paddingLeft: 18, fontSize: 12, color: "var(--pv-text-muted)", lineHeight: 1.65 }}>
              <li><strong>100% Offline:</strong> SceneGraph Design, BrandDNA audits, OpenCV Image filters, WAV/WebM rendering, Campaign Factory, SQLite persistence</li>
              <li><strong>Optional Local/Cloud:</strong> Local Ollama daemon (`11434`), BYOK OpenAI-compatible &amp; Google Gemini API (`503` fail-closed offline)</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
