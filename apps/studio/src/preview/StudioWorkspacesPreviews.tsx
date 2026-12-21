import React from "react";
import { DesktopShellFrame } from "./DesktopDashboardPreviews";

export function DesignStudioPreview(): React.ReactElement {
  return (
    <DesktopShellFrame activeView="Graphic Design Studio (Konva)" title="NovaForge Hero (1080×1920) — Design Studio">
      {/* Smart Contextual Toolbar */}
      <div
        style={{
          height: 44,
          background: "var(--pv-surface)",
          borderBottom: "1px solid var(--pv-border)",
          padding: "0 14px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 10,
          fontSize: 12,
        }}
      >
        <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
          <button type="button" className="ce-pv-btn ce-pv-btn-primary" style={{ padding: "5px 10px", fontSize: 11.5 }}>Select</button>
          <button type="button" className="ce-pv-btn" style={{ padding: "5px 10px", fontSize: 11.5 }}>+ Text</button>
          <button type="button" className="ce-pv-btn" style={{ padding: "5px 10px", fontSize: 11.5 }}>+ Shape</button>
          <button type="button" className="ce-pv-btn" style={{ padding: "5px 10px", fontSize: 11.5 }}>+ Image</button>
          <span style={{ borderLeft: "1px solid var(--pv-border)", height: 18, margin: "0 4px" }} />
          <span className="ce-pv-badge ce-pv-badge-cyan">Snap: ON</span>
          <span className="ce-pv-badge">Safe-Zones: ON</span>
          <span className="ce-pv-badge">Zoom 110%</span>
        </div>

        <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
          {(["1:1", "4:5", "9:16", "16:9"] as const).map((r) => (
            <span key={r} className={r === "9:16" ? "ce-pv-badge ce-pv-badge-cobalt" : "ce-pv-badge"} style={{ fontSize: 11 }}>
              {r}
            </span>
          ))}
          <button type="button" className="ce-pv-btn" style={{ padding: "5px 10px", fontSize: 11.5 }}>Save Revision</button>
          <button type="button" className="ce-pv-btn ce-pv-btn-primary" style={{ padding: "5px 10px", fontSize: 11.5 }}>Export PNG / SVG / ZIP</button>
        </div>
      </div>

      {/* 3-Zone Studio Dock */}
      <div style={{ flex: 1, display: "grid", gridTemplateColumns: "250px 1fr 295px", minHeight: 0 }}>
        {/* Left: Workspace Dock (Layers + Creative Asset Drawer) */}
        <aside style={{ background: "var(--pv-surface)", borderRight: "1px solid var(--pv-border)", padding: 14, display: "grid", gap: 16, alignContent: "start" }}>
          <div style={{ display: "grid", gap: 6 }}>
            <strong style={{ fontSize: 12 }}>SceneGraph Layers (4)</strong>
            {[
              { name: "badge_pill (shape)", z: "z4", sel: false },
              { name: "headline_main (text)", z: "z3", sel: true },
              { name: "hero_drone_mark (image)", z: "z2", sel: false },
              { name: "grid_accent (shape)", z: "z1", sel: false },
            ].map((l) => (
              <div
                key={l.name}
                style={{
                  padding: "7px 9px",
                  borderRadius: 7,
                  fontSize: 11.5,
                  display: "flex",
                  justifyContent: "space-between",
                  background: l.sel ? "rgba(255, 74, 31, 0.18)" : "var(--pv-surface-2)",
                  border: l.sel ? "1px solid var(--pv-cobalt)" : "1px solid var(--pv-border)",
                }}
              >
                <span>{l.name}</span>
                <span className="ce-pv-mono" style={{ fontSize: 10, color: "var(--pv-text-muted)" }}>{l.z}</span>
              </div>
            ))}
          </div>

          <div style={{ borderTop: "1px solid var(--pv-border)", paddingTop: 12, display: "grid", gap: 8 }}>
            <strong style={{ fontSize: 12 }}>Creative Asset Drawer</strong>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
              <div style={{ padding: 8, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", fontSize: 10.5 }}>
                <div style={{ height: 40, borderRadius: 5, background: "#14110F", border: "1px solid var(--pv-cyan)", display: "grid", placeItems: "center", fontWeight: 700, fontSize: 9 }}>LOGO</div>
                <div style={{ marginTop: 4 }}>novaforge.png</div>
              </div>
              <div style={{ padding: 8, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", fontSize: 10.5 }}>
                <div style={{ height: 40, borderRadius: 5, background: "#14110F", border: "1px solid var(--pv-cobalt)", display: "grid", placeItems: "center", fontWeight: 700, fontSize: 9 }}>CLIP</div>
                <div style={{ marginTop: 4 }}>demo.webm</div>
              </div>
            </div>
          </div>
        </aside>

        {/* Center: Konva Interactive Artboard with Smart Snap Guides */}
        <main className="ce-pv-artgrid" style={{ backgroundColor: "#14110F", display: "grid", placeItems: "center", padding: 24, position: "relative" }}>
          <div
            style={{
              width: 300,
              height: 520,
              borderRadius: 10,
              background: "#211B16",
              border: "1px solid var(--pv-border-strong)",
              boxShadow: "0 22px 60px rgba(0, 0, 0, 0.55)",
              position: "relative",
              padding: 22,
              display: "grid",
              alignContent: "space-between",
            }}
          >
            {/* Amber Safe-Zone Overlay */}
            <div
              style={{
                position: "absolute",
                inset: 22,
                border: "1.5px dashed rgba(245, 158, 11, 0.7)",
                pointerEvents: "none",
              }}
            />
            {/* Vertical Cyan Snap Alignment Guide */}
            <div
              style={{
                position: "absolute",
                left: "50%",
                top: 0,
                bottom: 0,
                width: 1.5,
                background: "rgba(180, 74, 34, 0.85)",
                pointerEvents: "none",
              }}
            />

            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span className="ce-pv-badge ce-pv-badge-cobalt">NOVAFORGE AERO</span>
              <span className="ce-pv-mono" style={{ fontSize: 10, color: "#B44A22" }}>X: 540 SNAP</span>
            </div>

            {/* Selected Layer with Transformer Handles */}
            <div style={{ border: "2px solid #B44A22", padding: 12, position: "relative", background: "rgba(255, 74, 31, 0.1)" }}>
              {["-5px -5px", "-5px auto", "auto -5px", "auto auto"].map((_, i) => (
                <span
                  key={i}
                  style={{
                    position: "absolute",
                    width: 8,
                    height: 8,
                    background: "#14110F",
                    border: "2px solid #B44A22",
                    top: i < 2 ? -5 : undefined,
                    bottom: i >= 2 ? -5 : undefined,
                    left: i % 2 === 0 ? -5 : undefined,
                    right: i % 2 === 1 ? -5 : undefined,
                  }}
                />
              ))}
              <div style={{ fontSize: 22, fontWeight: 800, lineHeight: 1.15 }}>Autonomous Creative Velocity</div>
              <div style={{ fontSize: 12, color: "#A89B8A", marginTop: 6 }}>Reflow-safe across 9:16 Reels, 1:1 &amp; 16:9</div>
            </div>

            <div style={{ padding: "10px 14px", borderRadius: 8, background: "#FF4A1F", textAlign: "center", fontWeight: 700, fontSize: 12 }}>
              Launch Mission Control
            </div>
          </div>
        </main>

        {/* Right: Universal Inspector (Properties + BrandDNA + QualityGate) */}
        <aside style={{ background: "var(--pv-surface)", borderLeft: "1px solid var(--pv-border)", padding: 14, display: "grid", gap: 14, alignContent: "start" }}>
          <div style={{ padding: 10, borderRadius: 8, background: "rgba(16, 185, 129, 0.12)", border: "1px solid rgba(16, 185, 129, 0.35)" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong style={{ fontSize: 12, color: "#10b981" }}>QualityGate Indicator</strong>
              <strong style={{ fontSize: 14, color: "#10b981" }}>100 / 100</strong>
            </div>
            <div style={{ fontSize: 11, color: "var(--pv-text-muted)", marginTop: 3 }}>
              0 Blocking Issues · Safe-Zone Clear · Contrast 14.8:1
            </div>
          </div>

          <div style={{ display: "grid", gap: 8 }}>
            <strong style={{ fontSize: 12 }}>Universal Geometry Inspector</strong>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6, fontSize: 11.5 }} className="ce-pv-mono">
              <div style={{ padding: 7, background: "var(--pv-surface-2)", borderRadius: 6 }}>X: 84 px</div>
              <div style={{ padding: 7, background: "var(--pv-surface-2)", borderRadius: 6 }}>Y: 412 px</div>
              <div style={{ padding: 7, background: "var(--pv-surface-2)", borderRadius: 6 }}>W: 912 px</div>
              <div style={{ padding: 7, background: "var(--pv-surface-2)", borderRadius: 6 }}>H: 340 px</div>
            </div>
          </div>

          <div style={{ borderTop: "1px solid var(--pv-border)", paddingTop: 12, display: "grid", gap: 8 }}>
            <strong style={{ fontSize: 12 }}>BrandDNA Inspector (Locked Tokens)</strong>
            <div style={{ display: "flex", gap: 6 }}>
              {["#FF4A1F", "#14110F", "#211B16", "#B44A22", "#F4EEE3"].map((hex) => (
                <div key={hex} style={{ flex: 1, textAlign: "center" }}>
                  <div style={{ height: 22, borderRadius: 5, background: hex, border: "1px solid var(--pv-border-strong)" }} />
                  <div className="ce-pv-mono" style={{ fontSize: 9, color: "var(--pv-text-muted)", marginTop: 3 }}>{hex}</div>
                </div>
              ))}
            </div>
          </div>
        </aside>
      </div>
    </DesktopShellFrame>
  );
}

export function VideoStudioPreview(): React.ReactElement {
  const waveformBars = [28, 45, 72, 61, 88, 94, 54, 42, 76, 84, 65, 39, 58, 90, 77, 46, 35, 68, 82, 51, 64, 73, 44, 31];
  return (
    <DesktopShellFrame activeView="Multi-Clip Video Studio" title="NovaForge Autonomy Reel (9:16 WebM) — Video Studio">
      <div style={{ flex: 1, display: "grid", gridTemplateRows: "1fr 228px", minHeight: 0 }}>
        {/* Top Row: Media Bin | Program Monitor | Clip Inspector */}
        <div style={{ display: "grid", gridTemplateColumns: "250px 1fr 290px", minHeight: 0 }}>
          <aside style={{ background: "var(--pv-surface)", borderRight: "1px solid var(--pv-border)", padding: 14, display: "grid", gap: 10, alignContent: "start" }}>
            <strong style={{ fontSize: 12.5 }}>Project Media Bin</strong>
            {[
              ["novaforge_demo.webm", "2.4s · VP9 + Opus"],
              ["novaforge_logo.png", "320×240 RGBA"],
              ["voiceover_take2.wav", "2.1s · PCM 22kHz"],
            ].map(([name, meta]) => (
              <div key={name} style={{ padding: 9, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", fontSize: 11.5 }}>
                <div style={{ fontWeight: 600 }}>{name}</div>
                <div style={{ fontSize: 10.5, color: "var(--pv-text-muted)" }}>{meta}</div>
              </div>
            ))}
          </aside>

          {/* Program Monitor */}
          <main style={{ background: "#14110F", display: "grid", gridTemplateRows: "1fr auto", padding: 16, justifyItems: "center", gap: 10 }}>
            <div style={{ width: 220, height: 340, borderRadius: 10, background: "linear-gradient(160deg, #211B16, #14110F)", border: "1px solid var(--pv-cyan)", display: "grid", placeItems: "center", position: "relative" }}>
              <span className="ce-pv-badge ce-pv-badge-cyan" style={{ position: "absolute", top: 10, left: 10 }}>9:16 Program</span>
              <div style={{ textAlign: "center", padding: 14 }}>
                <div style={{ fontWeight: 800, fontSize: 16 }}>NOVAFORGE 2026</div>
                <div style={{ fontSize: 11, color: "#B44A22", marginTop: 4 }}>Speed 1.5x · Wipe Left</div>
              </div>
            </div>

            <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
              <button type="button" className="ce-pv-btn" style={{ padding: "5px 10px", fontSize: 11 }}>◀◀ Prev</button>
              <button type="button" className="ce-pv-btn ce-pv-btn-primary" style={{ padding: "5px 14px", fontSize: 11 }}>▶ Play Timeline</button>
              <button type="button" className="ce-pv-btn" style={{ padding: "5px 10px", fontSize: 11 }}>Split at Playhead</button>
              <span className="ce-pv-mono" style={{ fontSize: 12, color: "var(--pv-cyan)" }}>00:01:08 / 00:02:02</span>
            </div>
          </main>

          {/* Clip Inspector */}
          <aside style={{ background: "var(--pv-surface)", borderLeft: "1px solid var(--pv-border)", padding: 14, display: "grid", gap: 12, alignContent: "start" }}>
            <strong style={{ fontSize: 12.5 }}>Selected Clip #2 Inspector</strong>
            <div style={{ display: "grid", gap: 8, fontSize: 12 }}>
              <div style={{ padding: 9, borderRadius: 8, background: "var(--pv-surface-2)" }}>
                Playback Speed: <strong className="ce-pv-mono" style={{ color: "var(--pv-cyan)" }}>1.5x</strong> (`setpts=PTS/1.5`)
              </div>
              <div style={{ padding: 9, borderRadius: 8, background: "var(--pv-surface-2)" }}>
                In / Out Trim: <strong className="ce-pv-mono">1.50s — 3.00s</strong>
              </div>
              <div style={{ padding: 9, borderRadius: 8, background: "var(--pv-surface-2)" }}>
                Transition Out: <strong>Wipe Left (xfade)</strong>
              </div>
              <div style={{ padding: 9, borderRadius: 8, background: "var(--pv-surface-2)" }}>
                Format: <strong>WebM VP9 (Royalty-Free)</strong>
              </div>
            </div>
            <button type="button" className="ce-pv-btn ce-pv-btn-primary">Render Multi-Clip WebM</button>
          </aside>
        </div>

        {/* Bottom Multi-Track Timeline */}
        <section style={{ background: "var(--pv-surface)", borderTop: "1px solid var(--pv-border)", padding: "10px 16px", display: "grid", gap: 8 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: "var(--pv-text-muted)" }} className="ce-pv-mono">
            <span>TIMELINE TRACKS · NON-OVERLAPPING MIT PLACEMENT</span>
            <span>0.0s -------- 0.5s -------- 1.0s -------- 1.5s -------- 2.0s</span>
          </div>

          {/* V1 Track */}
          <div style={{ display: "grid", gridTemplateColumns: "90px 1fr", gap: 10, alignItems: "center" }}>
            <span className="ce-pv-badge">V1 Video</span>
            <div style={{ display: "flex", gap: 6, height: 42, alignItems: "center", background: "var(--pv-surface-3)", borderRadius: 7, padding: "4px 6px", position: "relative" }}>
              <div style={{ flex: 1.5, height: "100%", borderRadius: 5, background: "rgba(255, 74, 31, 0.28)", border: "1px solid #FF4A1F", display: "flex", alignItems: "center", padding: "0 10px", fontSize: 11, fontWeight: 600 }}>
                #1 novaforge_demo (1.0x)
              </div>
              <span className="ce-pv-badge ce-pv-badge-cyan" style={{ fontSize: 10 }}>xfade: wipeleft</span>
              <div style={{ flex: 1, height: "100%", borderRadius: 5, background: "rgba(180, 74, 34, 0.22)", border: "1px solid #B44A22", display: "flex", alignItems: "center", padding: "0 10px", fontSize: 11, fontWeight: 600 }}>
                #2 novaforge_demo (1.5x)
              </div>
            </div>
          </div>

          {/* V2 Track */}
          <div style={{ display: "grid", gridTemplateColumns: "90px 1fr", gap: 10, alignItems: "center" }}>
            <span className="ce-pv-badge">V2 Overlay</span>
            <div style={{ height: 32, background: "var(--pv-surface-3)", borderRadius: 7, padding: "4px 6px", display: "flex", alignItems: "center" }}>
              <div style={{ width: "68%", height: "100%", borderRadius: 5, background: "rgba(138, 123, 107, 0.2)", border: "1px solid var(--pv-border-strong)", display: "flex", alignItems: "center", padding: "0 10px", fontSize: 11 }}>
                Overlay Badge: &quot;NovaForge Autonomy 2026&quot;
              </div>
            </div>
          </div>

          {/* A1 WaveSurfer Track */}
          <div style={{ display: "grid", gridTemplateColumns: "90px 1fr", gap: 10, alignItems: "center" }}>
            <span className="ce-pv-badge ce-pv-badge-cyan">A1 Audio</span>
            <div style={{ height: 42, background: "var(--pv-surface-3)", borderRadius: 7, padding: "4px 8px", display: "flex", alignItems: "center", gap: 4 }}>
              {waveformBars.map((h, i) => (
                <div key={i} style={{ flex: 1, height: `${h}%`, background: i < 12 ? "#B44A22" : "#FF4A1F", borderRadius: 2 }} />
              ))}
            </div>
          </div>
        </section>
      </div>
    </DesktopShellFrame>
  );
}

export function AssistantWorkspacePreview(): React.ReactElement {
  return (
    <DesktopShellFrame activeView="Creative AI Assistant Workspace" title="Campaign Production Map & Rule-Bounded AI Assistant">
      <div style={{ flex: 1, display: "grid", gridTemplateColumns: "1fr 410px", minHeight: 0 }}>
        {/* Left: Visual Campaign Production Map */}
        <main style={{ padding: 24, display: "grid", gap: 18, alignContent: "start" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div>
              <h2 style={{ margin: 0, fontSize: 20 }}>Campaign Production Map</h2>
              <div style={{ fontSize: 12.5, color: "var(--pv-text-muted)" }}>
                Connected One-Click Factory Pipeline (`POST /api/v1/writing/assistant`)
              </div>
            </div>
            <span className="ce-pv-badge ce-pv-badge-ok">3 Deliverables Synced</span>
          </div>

          <div className="ce-pv-panel" style={{ padding: 18, display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 10 }}>
            {[
              ["1. Creative Brief", "Goal & Audience Parsed"],
              ["2. BrandDNA Rules", "NovaForge Aero 14.8:1"],
              ["3. Markdown Copy", "Compliant Lexicon"],
              ["4. SceneGraph 3x", "1:1 + 9:16 + 16:9"],
              ["5. QualityGate", "100/100 Verified"],
            ].map(([title, sub]) => (
              <div key={title} style={{ padding: 12, borderRadius: 9, background: "var(--pv-surface-2)", border: "1px solid var(--pv-cobalt)" }}>
                <div style={{ fontSize: 11.5, fontWeight: 700 }}>{title}</div>
                <div style={{ fontSize: 10.5, color: "var(--pv-text-muted)", marginTop: 4 }}>{sub}</div>
              </div>
            ))}
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 14 }}>
            {[
              { ch: "instagram_feed", ratio: "1:1", size: "1080×1080", qg: "100/100" },
              { ch: "tiktok", ratio: "9:16", size: "1080×1920", qg: "100/100" },
              { ch: "linkedin", ratio: "16:9", size: "1920×1080", qg: "100/100" },
            ].map((d) => (
              <div key={d.ch} className="ce-pv-panel" style={{ padding: 16, display: "grid", gap: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span className="ce-pv-badge ce-pv-badge-cobalt">{d.ch}</span>
                  <span className="ce-pv-badge ce-pv-badge-ok">{d.qg}</span>
                </div>
                <div className="ce-pv-artgrid" style={{ height: 110, borderRadius: 8, backgroundColor: "#14110F", border: "1px solid var(--pv-border)", display: "grid", placeItems: "center" }}>
                  <span className="ce-pv-mono" style={{ fontSize: 13, fontWeight: 700 }}>{d.ratio} · {d.size}</span>
                </div>
                <div style={{ fontSize: 12, color: "var(--pv-text-muted)" }}>SceneGraph Linked &amp; Exportable</div>
              </div>
            ))}
          </div>
        </main>

        {/* Right: Docked Creative AI Assistant Workspace */}
        <aside style={{ background: "var(--pv-surface)", borderLeft: "1px solid var(--pv-border)", padding: 18, display: "grid", gridTemplateRows: "auto auto 1fr auto", gap: 14 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <span className="ce-pv-orb">AI</span>
            <div>
              <strong style={{ fontSize: 14 }}>Creative AI Assistant</strong>
              <div style={{ fontSize: 11, color: "var(--pv-text-muted)" }}>Deterministic Safe · Confirmation Gated</div>
            </div>
          </div>

          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            <span className="ce-pv-badge">Audit BrandDNA</span>
            <span className="ce-pv-badge">Reflow 9:16</span>
            <span className="ce-pv-badge ce-pv-badge-cobalt">Campaign 3x</span>
          </div>

          <div style={{ display: "grid", gap: 10, alignContent: "start" }}>
            <div style={{ padding: 11, borderRadius: 9, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", fontSize: 12 }}>
              <div style={{ fontSize: 10, fontWeight: 700, color: "var(--pv-cyan)" }}>ASSISTANT · AUDIT_WORKSPACE</div>
              <div style={{ marginTop: 4 }}>QualityGate evaluated &apos;NovaForge Hero&apos;: 100/100 (0 blocking violations).</div>
            </div>

            <div style={{ padding: 11, borderRadius: 9, background: "rgba(255, 74, 31, 0.16)", border: "1px solid rgba(255, 74, 31, 0.45)", fontSize: 12 }}>
              <div style={{ fontSize: 10, fontWeight: 700, color: "#E7DCC8" }}>YOU</div>
              <div style={{ marginTop: 4 }}>Create multi-channel launch campaign deliverables for NovaForge Aero</div>
            </div>

            <div style={{ padding: 12, borderRadius: 9, background: "var(--pv-surface-2)", border: "1px solid var(--pv-cobalt)", fontSize: 12, display: "grid", gap: 8 }}>
              <div style={{ fontSize: 10, fontWeight: 700, color: "var(--pv-cyan)" }}>MUTATION CONFIRMATION GATE</div>
              <div>Confirm creating 3 persistent BrandDNA-governed SceneGraph deliverables (`1:1`, `9:16`, `16:9`)?</div>
              <button type="button" className="ce-pv-btn ce-pv-btn-primary" style={{ justifySelf: "start", padding: "6px 12px", fontSize: 11.5 }}>
                Confirm &amp; Execute Action
              </button>
            </div>
          </div>

          <div style={{ display: "flex", gap: 8 }}>
            <input
              readOnly
              value="Ask Assistant to reflow, write, or audit..."
              style={{ flex: 1, padding: "8px 10px", borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", color: "var(--pv-text-muted)", fontSize: 12 }}
            />
            <button type="button" className="ce-pv-btn ce-pv-btn-primary">Send</button>
          </div>
        </aside>
      </div>
    </DesktopShellFrame>
  );
}

export function LightThemeStudioPreview(): React.ReactElement {
  return (
    <DesktopShellFrame activeView="Light Theme — Writing Studio" title="Arctic White (#F4EEE3) + Pure White (#FFFFFF) — Writing & Governance" theme="light">
      <div style={{ flex: 1, padding: "22px 28px", display: "grid", gridTemplateColumns: "320px 1fr 1fr", gap: 18 }}>
        <aside className="ce-pv-panel" style={{ padding: 16, display: "grid", gap: 12, alignContent: "start", boxShadow: "var(--pv-shadow)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <strong style={{ fontSize: 14 }}>Documents &amp; Briefs</strong>
            <span className="ce-pv-badge ce-pv-badge-cobalt">Light Theme</span>
          </div>
          <div style={{ padding: 10, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-cobalt)" }}>
            <div style={{ fontWeight: 700, fontSize: 12.5 }}>NovaForge Q2 Launch Narrative</div>
            <div style={{ fontSize: 11, color: "var(--pv-text-muted)", marginTop: 2 }}>Markdown · Brand Check: PASS</div>
          </div>
          <div style={{ padding: 10, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)" }}>
            <div style={{ fontWeight: 600, fontSize: 12.5 }}>LinkedIn Executive Announcement</div>
            <div style={{ fontSize: 11, color: "var(--pv-text-muted)", marginTop: 2 }}>Deterministic · 184 words</div>
          </div>
          <div style={{ borderTop: "1px solid var(--pv-border)", paddingTop: 12, fontSize: 12, display: "grid", gap: 6 }}>
            <strong>AI Provider Status</strong>
            <span className="ce-pv-badge ce-pv-badge-ok">Deterministic Engine: Active</span>
            <span className="ce-pv-badge">Ollama Local: Offline Safe</span>
          </div>
        </aside>

        <section className="ce-pv-panel" style={{ padding: 18, display: "grid", gridTemplateRows: "auto 1fr auto", gap: 12, boxShadow: "var(--pv-shadow)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <strong style={{ fontSize: 14 }}>Distraction-Free Markdown Source</strong>
            <div style={{ display: "flex", gap: 6 }}>
              <span className="ce-pv-badge">H2</span>
              <span className="ce-pv-badge">Bold</span>
              <span className="ce-pv-badge">List</span>
            </div>
          </div>
          <div className="ce-pv-mono" style={{ padding: 14, borderRadius: 8, background: "var(--pv-surface-2)", border: "1px solid var(--pv-border)", fontSize: 12, lineHeight: 1.65 }}>
            # NovaForge Aero Launch Narrative<br /><br />
            ## Autonomous Brand Governance<br />
            Produce multi-format campaigns with **zero contrast drift** and full SceneGraph schema verification.<br /><br />
            - 1:1 Social Feed Card (`1080×1080`)<br />
            - 9:16 Vertical Reel (`1080×1920`)<br />
            - Exportable Markdown &amp; HTML Artifacts
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            <button type="button" className="ce-pv-btn ce-pv-btn-primary">Export .MD</button>
            <button type="button" className="ce-pv-btn">Export .HTML</button>
          </div>
        </section>

        <section className="ce-pv-panel" style={{ padding: 18, display: "grid", alignContent: "start", gap: 10, boxShadow: "var(--pv-shadow)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <strong style={{ fontSize: 14 }}>Rendered Preview (`marked@18.4.2`)</strong>
            <span className="ce-pv-badge ce-pv-badge-ok">BrandDNA Compliant</span>
          </div>
          <h2 style={{ margin: "6px 0 0", fontSize: 21 }}>NovaForge Aero Launch Narrative</h2>
          <h3 style={{ margin: "4px 0 0", fontSize: 15, color: "var(--pv-cobalt)" }}>Autonomous Brand Governance</h3>
          <p style={{ margin: 0, fontSize: 13.5, lineHeight: 1.6, color: "var(--pv-text-muted)" }}>
            Produce multi-format campaigns with <strong style={{ color: "var(--pv-text)" }}>zero contrast drift</strong> and full SceneGraph schema verification.
          </p>
          <ul style={{ margin: 0, paddingLeft: 18, fontSize: 13, lineHeight: 1.7 }}>
            <li>1:1 Social Feed Card (`1080×1080`)</li>
            <li>9:16 Vertical Reel (`1080×1920`)</li>
            <li>Exportable Markdown &amp; HTML Artifacts</li>
          </ul>
        </section>
      </div>
    </DesktopShellFrame>
  );
}

export function DarkThemeAutomationPreview(): React.ReactElement {
  const steps = [
    { name: "1. Parse Brief", status: "COMPLETED", time: "14 ms" },
    { name: "2. Load BrandDNA", status: "COMPLETED", time: "22 ms" },
    { name: "3. Structured Copy", status: "COMPLETED", time: "31 ms" },
    { name: "4. 3x Scene Reflow", status: "COMPLETED", time: "145 ms" },
    { name: "5. QualityGate Check", status: "COMPLETED", time: "18 ms" },
    { name: "6. FFmpeg Render", status: "RUNNING", time: "68%" },
    { name: "7. ZIP Bundle", status: "QUEUED", time: "Pending" },
  ];
  return (
    <DesktopShellFrame activeView="Dark Theme — Automation & Audio" title="Midnight Ink (#14110F) + Deep Graphite (#211B16) — Automation DAG">
      <div style={{ flex: 1, padding: "22px 28px", display: "grid", gap: 18, alignContent: "start" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h2 style={{ margin: 0, fontSize: 20 }}>Visual Automation Workflow DAG</h2>
            <div style={{ fontSize: 12.5, color: "var(--pv-text-muted)" }}>
              7-Step Persistent Pipeline Execution &amp; Audio Mastering Diagnostics
            </div>
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            <span className="ce-pv-badge ce-pv-badge-cyan">Step 6 Active · FFmpeg VP9</span>
            <button type="button" className="ce-pv-btn ce-pv-btn-primary">Execute Batch Run</button>
          </div>
        </div>

        {/* 7-Node Connected Workflow Canvas */}
        <div className="ce-pv-panel ce-pv-artgrid" style={{ padding: 20, display: "grid", gridTemplateColumns: "repeat(7, 1fr)", gap: 10 }}>
          {steps.map((s) => (
            <div
              key={s.name}
              style={{
                padding: 12,
                borderRadius: 10,
                background: "var(--pv-surface)",
                border: s.status === "RUNNING" ? "1.5px solid #B44A22" : s.status === "COMPLETED" ? "1px solid #FF4A1F" : "1px solid var(--pv-border)",
                display: "grid",
                gap: 8,
              }}
            >
              <span
                className={s.status === "COMPLETED" ? "ce-pv-badge ce-pv-badge-ok" : s.status === "RUNNING" ? "ce-pv-badge ce-pv-badge-cyan" : "ce-pv-badge"}
                style={{ fontSize: 9.5, justifySelf: "start" }}
              >
                {s.status}
              </span>
              <div style={{ fontWeight: 700, fontSize: 12 }}>{s.name}</div>
              <div className="ce-pv-mono" style={{ fontSize: 10.5, color: "var(--pv-text-muted)" }}>{s.time}</div>
            </div>
          ))}
        </div>

        {/* Bottom WaveSurfer Audio + Batch Summary */}
        <div style={{ display: "grid", gridTemplateColumns: "1.2fr 1fr", gap: 18 }}>
          <div className="ce-pv-panel" style={{ padding: 18, display: "grid", gap: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong style={{ fontSize: 14 }}>Audio Studio (WaveSurfer + High-Pass 80Hz)</strong>
              <span className="ce-pv-mono" style={{ fontSize: 11.5, color: "var(--pv-cyan)" }}>-17.88 dBFS · 2.40s PCM</span>
            </div>
            <div style={{ height: 68, borderRadius: 8, background: "#14110F", border: "1px solid var(--pv-border)", padding: "10px 12px", display: "flex", alignItems: "center", gap: 4 }}>
              {[30, 52, 84, 62, 95, 71, 44, 88, 76, 38, 65, 91, 58, 42, 79, 86, 51, 33, 69, 80, 56, 37].map((h, i) => (
                <div key={i} style={{ flex: 1, height: `${h}%`, background: i > 4 && i < 16 ? "#B44A22" : "#FF4A1F", borderRadius: 2 }} />
              ))}
            </div>
          </div>

          <div className="ce-pv-panel" style={{ padding: 18, display: "grid", gap: 10 }}>
            <strong style={{ fontSize: 14 }}>CSV / JSON Batch Production Queue</strong>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, fontSize: 12 }}>
              <div style={{ padding: 10, borderRadius: 8, background: "var(--pv-surface-2)" }}>Batch Jobs: <strong>3 / 3 Succeeded</strong></div>
              <div style={{ padding: 10, borderRadius: 8, background: "var(--pv-surface-2)" }}>Retried Steps: <strong>0 Errors</strong></div>
            </div>
            <div style={{ fontSize: 12, color: "var(--pv-text-muted)" }}>
              All artifacts written with SHA-256 checksums inside isolated workspace storage.
            </div>
          </div>
        </div>
      </div>
    </DesktopShellFrame>
  );
}
