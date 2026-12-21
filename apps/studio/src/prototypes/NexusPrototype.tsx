import React, { useState } from "react";
import {
  Activity,
  Cpu,
  Film,
  FolderOpen,
  Layers,
  Lock,
  Monitor,
  Play,
  Sliders,
  Terminal,
} from "lucide-react";
import {
  PrototypeScreen,
  PROTOTYPE_SCREEN_LIST,
  SAMPLE_CAMPAIGNS,
  SampleCampaignVisual,
} from "./prototypeArtwork";

export function NexusPrototype({
  screen,
  onSelectScreen,
}: {
  screen: PrototypeScreen;
  onSelectScreen: (s: PrototypeScreen) => void;
}): React.ReactElement {
  const brand = SAMPLE_CAMPAIGNS.nexus;
  const [mode, setMode] = useState<"dark" | "light">("dark");
  const [briefInput, setBriefInput] = useState(brand.briefPrompt);
  const [aspect, setAspect] = useState<"16:9" | "9:16" | "1:1" | "4:5">("16:9");
  const [safeReticle, setSafeReticle] = useState(true);
  const [timecodeFrame, setTimecodeFrame] = useState(442);
  const [xfadeStyle, setXfadeStyle] = useState("Wipe Right");
  const [binTab, setBinTab] = useState<"Templates" | "LUTs & Effects" | "Stock Signals">("Templates");
  const [lockedSha, setLockedSha] = useState("e3b08419");
  const [consoleLog, setConsoleLog] = useState<Array<{ type: "cmd" | "sys"; text: string; confirm?: boolean }>>([
    { type: "sys", text: "NEXUS CO-PILOT READY · CALIBRATED VEKTOR WORKSPACE · LOCAL OLLAMA PROBE: STANDBY (RULE ENGINE ACTIVE)" },
  ]);
  const [cmdText, setCmdText] = useState("");

  const formatTC = (frames: number) => {
    const secs = Math.floor(frames / 30);
    const rem = frames % 30;
    return `00:00:${String(secs).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
  };

  const submitCmd = (val: string) => {
    const clean = val.trim();
    if (!clean) return;
    setConsoleLog((prev) => [
      ...prev,
      { type: "cmd", text: `> ${clean}` },
      {
        type: "sys",
        text: `INTENT PARSED: "${clean}" -> Requires operator confirmation before mutating SceneRevision.`,
        confirm: true,
      },
    ]);
    setCmdText("");
  };

  return (
    <div className="ce-proto-nexus" data-mode={mode}>
      {/* NEXUS TOP TRANSPORT BAR — Precision 1px Hardware Console Strip */}
      <header
        style={{
          background: "var(--nx-rack)",
          borderBottom: "1px solid var(--nx-line)",
          padding: "8px 16px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 10,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 6, fontWeight: 800, fontSize: 13.5, letterSpacing: "0.04em" }}>
            <Monitor size={15} color="#F59E0B" /> CREATOR ENGINE // NEXUS PRO
          </span>
          <span className="ce-nx-mono" style={{ fontSize: 11, color: "var(--nx-teal)", background: "rgba(180, 74, 34,0.12)", padding: "2px 8px", borderRadius: 2 }}>
            TC {formatTC(timecodeFrame)} · 30FPS · LGPL READY
          </span>
        </div>

        <nav style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
          {PROTOTYPE_SCREEN_LIST.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelectScreen(item.id)}
              style={{
                padding: "5px 10px",
                borderRadius: 3,
                border: screen === item.id ? "1px solid var(--nx-amber)" : "1px solid transparent",
                background: screen === item.id ? "rgba(245,158,11,0.14)" : "transparent",
                color: screen === item.id ? "var(--nx-amber)" : "var(--nx-muted)",
                fontSize: 11.5,
                fontWeight: 600,
                cursor: "pointer",
              }}
            >
              {item.label}
            </button>
          ))}
        </nav>

        <div style={{ display: "flex", gap: 6 }}>
          <button type="button" className="ce-nx-btn" onClick={() => setMode((m) => (m === "dark" ? "light" : "dark"))}>
            {mode === "dark" ? "Daylight Scope" : "Calibrated Dark"}
          </button>
          <button type="button" className="ce-nx-btn ce-nx-btn-amber" onClick={() => onSelectScreen("factory")}>
            BUILD CAMPAIGN SET
          </button>
        </div>
      </header>

      <div style={{ padding: 14, maxWidth: 1440, margin: "0 auto" }}>
        {/* 1. WEBSITE HOMEPAGE — SMPTE Dual Monitor Hero + Live Pipeline Strip */}
        {screen === "website" && (
          <div style={{ display: "grid", gap: 16 }}>
            <div style={{ display: "grid", gridTemplateColumns: "0.92fr 1.28fr", gap: 14 }}>
              <section className="ce-nx-pane" style={{ padding: 22, display: "grid", gap: 14, alignContent: "space-between" }}>
                <div style={{ display: "grid", gap: 10 }}>
                  <div className="ce-nx-mono" style={{ fontSize: 10.5, color: "var(--nx-amber)" }}>
                    SYSTEM SPEC v1.1 // FASTAPI + ELECTRON + SCENEGRAPH v1.0
                  </div>
                  <h1 style={{ margin: 0, fontSize: 40, lineHeight: 1.06, letterSpacing: "-0.025em", fontWeight: 800 }}>
                    One Brief.
                    <br />
                    Precision Campaign Engineering.
                  </h1>
                  <p style={{ margin: 0, fontSize: 14, lineHeight: 1.55, color: "var(--nx-muted)" }}>
                    Studio-grade creative suite uniting calibrated design composition, FFmpeg VP9 multi-track timelines,
                    WaveSurfer PCM mastering, and hash-locked Campaign Factory packs inside one local-first platform.
                  </p>
                </div>

                <div style={{ background: "var(--nx-elevated)", border: "1px solid var(--nx-line)", padding: 12, borderRadius: 3, display: "grid", gap: 8 }}>
                  <div className="ce-nx-mono" style={{ fontSize: 10, color: "var(--nx-teal)" }}>LIVE CAMPAIGN INPUT // VEKTOR AUDIO SAMPLE</div>
                  <input
                    value={briefInput}
                    onChange={(e) => setBriefInput(e.target.value)}
                    style={{
                      width: "100%",
                      padding: 8,
                      background: "var(--nx-bg)",
                      color: "var(--nx-text)",
                      border: "1px solid var(--nx-line)",
                      fontSize: 12,
                    }}
                  />
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    <button type="button" className="ce-nx-btn ce-nx-btn-amber" onClick={() => onSelectScreen("factory")}>
                      Execute Multi-Format Output
                    </button>
                    <button type="button" className="ce-nx-btn" onClick={() => onSelectScreen("video")}>
                      Inspect Video NLE
                    </button>
                  </div>
                </div>
              </section>

              <section className="ce-nx-pane" style={{ padding: 14, display: "grid", gap: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 11 }}>
                  <span className="ce-nx-mono" style={{ color: "var(--nx-teal)" }}>PROGRAM MONITOR · CAMPAIGN WALL MATRIX</span>
                  <span className="ce-nx-mono" style={{ color: "var(--nx-amber)" }}>SHA-256 LOCKED · #{lockedSha}</span>
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                  {brand.assets.map((a) => (
                    <SampleCampaignVisual key={a.id} direction="nexus" asset={a} compact />
                  ))}
                </div>
              </section>
            </div>
          </div>
        )}

        {/* 2. DESKTOP LAUNCHER — Hardware Rack & Local Node Diagnostics */}
        {screen === "launcher" && (
          <div style={{ display: "grid", gridTemplateColumns: "340px 1fr", gap: 14 }}>
            <div className="ce-nx-pane" style={{ padding: 14, display: "grid", gap: 12, alignContent: "start" }}>
              <div className="ce-nx-mono" style={{ fontSize: 10.5, color: "var(--nx-amber)" }}>LOCAL ENGINE TELEMETRY</div>
              {[
                { label: "FastAPI / Uvicorn Sidecar", val: "127.0.0.1:18080 · ONLINE" },
                { label: "SQLite Vault", val: "creator_desktop.db · WAL OK" },
                { label: "Rendering Core", val: "FFmpeg + OpenCV 5.1" },
                { label: "Electron IPC Guard", val: "contextIsolation + sandbox" },
              ].map((row) => (
                <div key={row.label} style={{ background: "var(--nx-elevated)", border: "1px solid var(--nx-line)", padding: 10, borderRadius: 3 }}>
                  <div style={{ fontSize: 10.5, color: "var(--nx-muted)" }}>{row.label}</div>
                  <div className="ce-nx-mono" style={{ fontSize: 11.5, color: "var(--nx-teal)", marginTop: 2 }}>{row.val}</div>
                </div>
              ))}
              <button type="button" className="ce-nx-btn ce-nx-btn-amber" onClick={() => onSelectScreen("design")}>
                <FolderOpen size={12} style={{ verticalAlign: "middle", marginRight: 6 }} />
                MOUNT `.ceproj` ARCHIVE
              </button>
            </div>

            <div className="ce-nx-pane" style={{ padding: 16, display: "grid", gap: 12 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong style={{ fontSize: 14 }}>PROJECT BAYS — LOCAL WORKSPACE</strong>
                <span className="ce-nx-mono" style={{ fontSize: 11, color: "var(--nx-muted)" }}>2 ACTIVE PROJECTS · AUTOSAVE RECOVERY ON</span>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                {brand.assets.slice(0, 2).map((a) => (
                  <div key={a.id} style={{ background: "var(--nx-elevated)", border: "1px solid var(--nx-line)", padding: 12, display: "grid", gap: 10 }}>
                    <SampleCampaignVisual direction="nexus" asset={a} compact />
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <span className="ce-nx-mono" style={{ fontSize: 11 }}>{a.formatLabel} · {a.dimensions}</span>
                      <button type="button" className="ce-nx-btn" onClick={() => onSelectScreen("video")}>Open in Suite →</button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* 3. DASHBOARD — Creative Genome Telemetry & Queue Matrix */}
        {screen === "dashboard" && (
          <div style={{ display: "grid", gap: 14 }}>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10 }}>
              {[
                { k: "PIPELINE STATUS", v: "15 STUDIOS READY", sub: "SceneGraph + BrandDNA + DAG" },
                { k: "CONTRAST TELEMETRY", v: "13.1 : 1 AAA", sub: "Amber #F59E0B / Carbon #14110F" },
                { k: "LOCKED ASSETS", v: "3 / 4 VERIFIED", sub: `SHA #${lockedSha}` },
                { k: "GENOME PATTERNS", v: "3 ACTIVE RULES", sub: "Telemetry Spec Strip Applied" },
              ].map((m) => (
                <div key={m.k} className="ce-nx-pane" style={{ padding: 14 }}>
                  <div className="ce-nx-mono" style={{ fontSize: 10, color: "var(--nx-muted)" }}>{m.k}</div>
                  <div style={{ fontSize: 20, fontWeight: 800, color: "var(--nx-amber)", marginTop: 4 }}>{m.v}</div>
                  <div style={{ fontSize: 11, color: "var(--nx-teal)", marginTop: 4 }}>{m.sub}</div>
                </div>
              ))}
            </div>
            <div className="ce-nx-pane" style={{ padding: 14, display: "grid", gap: 10 }}>
              <div className="ce-nx-mono" style={{ fontSize: 11 }}>CREATIVE GENOME LEARNED CONSTRAINTS</div>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                {brand.genomeChips.map((c) => (
                  <span key={c} className="ce-nx-mono" style={{ fontSize: 11, padding: "4px 10px", background: "var(--nx-elevated)", border: "1px solid var(--nx-line)" }}>
                    ◆ {c}
                  </span>
                ))}
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10, marginTop: 6 }}>
                {brand.assets.map((a) => (
                  <SampleCampaignVisual key={a.id} direction="nexus" asset={a} compact />
                ))}
              </div>
            </div>
          </div>
        )}

        {/* 4. DESIGN STUDIO — Quad-Pane Calibrated Canvas & Reticle Inspector */}
        {screen === "design" && (
          <div style={{ display: "grid", gridTemplateColumns: "230px 1fr 290px", gap: 10 }}>
            <div className="ce-nx-pane" style={{ padding: 10, display: "grid", gap: 6, alignContent: "start" }}>
              <div className="ce-nx-mono" style={{ fontSize: 10.5, color: "var(--nx-teal)" }}><Layers size={12} style={{ verticalAlign: "middle", marginRight: 4 }} />SCENE GRAPH NODES</div>
              {["01 · Background Plate", "02 · Acoustic Spectrum SVG", "03 · Headline Lockup", "04 · Tungsten CTA Pill", "05 · Safe-Zone Guide"].map((n) => (
                <div key={n} className="ce-nx-mono" style={{ padding: "6px 8px", fontSize: 11, background: "var(--nx-elevated)", border: "1px solid var(--nx-line)", borderRadius: 2 }}>
                  {n}
                </div>
              ))}
            </div>

            <div className="ce-nx-pane" style={{ padding: 14, display: "grid", gap: 10 }}>
              <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 6 }}>
                <div style={{ display: "flex", gap: 4 }}>
                  {(["16:9", "9:16", "1:1", "4:5"] as const).map((r) => (
                    <button key={r} type="button" className={aspect === r ? "ce-nx-btn ce-nx-btn-amber" : "ce-nx-btn"} onClick={() => setAspect(r)}>
                      {r}
                    </button>
                  ))}
                </div>
                <button type="button" className="ce-nx-btn" onClick={() => setSafeReticle((s) => !s)}>
                  Reticle: {safeReticle ? "ON" : "OFF"}
                </button>
              </div>
              <div style={{ padding: 14, background: "#14110F", border: safeReticle ? "1px dashed #FF4A1F" : "1px solid var(--nx-line)" }}>
                <div style={{ maxWidth: aspect === "9:16" ? 310 : 560, margin: "0 auto" }}>
                  <SampleCampaignVisual direction="nexus" asset={{ ...brand.assets[0], formatLabel: aspect }} />
                </div>
              </div>
            </div>

            <div className="ce-nx-pane" style={{ padding: 12, display: "grid", gap: 10, alignContent: "start" }}>
              <div className="ce-nx-mono" style={{ fontSize: 10.5, color: "var(--nx-amber)" }}><Sliders size={12} style={{ verticalAlign: "middle", marginRight: 4 }} />SIGNAL INSPECTOR</div>
              <div className="ce-nx-mono" style={{ fontSize: 11, display: "grid", gap: 5 }}>
                <div>ASPECT LOCK: {aspect}</div>
                <div>QUALITY GATE: 100 / 100 PASS</div>
                <div>BRAND CONTRAST: 13.1:1 AAA</div>
                <div>HASH: #{lockedSha}</div>
              </div>
              <button type="button" className="ce-nx-btn ce-nx-btn-amber" onClick={() => setLockedSha((s) => (s === "e3b08419" ? "f9a1034c" : "e3b08419"))}>
                <Lock size={11} style={{ verticalAlign: "middle", marginRight: 5 }} />COMMIT VERSION HASH
              </button>
            </div>
          </div>
        )}

        {/* 5. VIDEO STUDIO — 4-Track Pro NLE + Frame-Accurate Scrub + Transition Deck */}
        {screen === "video" && (
          <div style={{ display: "grid", gap: 10 }}>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 310px", gap: 10 }}>
              <div className="ce-nx-pane" style={{ padding: 14, display: "grid", gap: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11 }} className="ce-nx-mono">
                  <span><Film size={12} style={{ verticalAlign: "middle", marginRight: 5 }} />KEYNOTE SEQUENCE PREVIEW</span>
                  <span style={{ color: "var(--nx-amber)" }}>{formatTC(timecodeFrame)} · {xfadeStyle}</span>
                </div>
                <SampleCampaignVisual direction="nexus" asset={brand.assets[0]} />
              </div>

              <div className="ce-nx-pane" style={{ padding: 12, display: "grid", gap: 10, alignContent: "start" }}>
                <div className="ce-nx-mono" style={{ fontSize: 10.5, color: "var(--nx-teal)" }}>FFMPEG XFADE TRANSITIONS</div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
                  {["Crossfade", "Wipe Right", "Slide Left", "Radial Wipe"].map((t) => (
                    <button key={t} type="button" className={xfadeStyle === t ? "ce-nx-btn ce-nx-btn-amber" : "ce-nx-btn"} onClick={() => setXfadeStyle(t)}>
                      {t}
                    </button>
                  ))}
                </div>
                <div className="ce-nx-mono" style={{ fontSize: 10.5, marginTop: 6 }}>SCRUB PLAYHEAD (FRAMES: {timecodeFrame})</div>
                <input type="range" min={0} max={900} value={timecodeFrame} onChange={(e) => setTimecodeFrame(Number(e.target.value))} />
                <button type="button" className="ce-nx-btn ce-nx-btn-amber"><Play size={12} style={{ verticalAlign: "middle", marginRight: 5 }} />RENDER WEBM TIMELINE</button>
              </div>
            </div>

            <div className="ce-nx-pane" style={{ padding: 12, display: "grid", gap: 6 }}>
              <div className="ce-nx-mono" style={{ fontSize: 10.5, color: "var(--nx-muted)" }}>4-TRACK MULTI-CLIP DECK</div>
              {[
                { track: "V1", color: "#F59E0B", desc: "MK4_Chassis_Pan.webm [00:00 -> 00:12]  ⟶  xfade(" + xfadeStyle + ")  ⟶  DSP_Diagram.webm" },
                { track: "C1", color: "#FF4A1F", desc: "Burned-In Monospace Spec Captions + Exported .srt Sidecar" },
                { track: "A1", color: "#10B981", desc: "WaveSurfer 44.1kHz Stereo Stem: Sub-Bass Riser + Broadcast EQ (-16 LUFS)" },
                { track: "G1", color: "#A89B8A", desc: "Lower-Third Telemetry Overlay (SceneGraph RGBA)" },
              ].map((tr) => (
                <div key={tr.track} style={{ display: "flex", alignItems: "center", gap: 10, padding: "6px 10px", background: "var(--nx-elevated)", border: "1px solid var(--nx-line)" }}>
                  <span className="ce-nx-mono" style={{ fontWeight: 800, color: tr.color, minWidth: 28 }}>{tr.track}</span>
                  <span className="ce-nx-mono" style={{ fontSize: 11 }}>{tr.desc}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 6. RESOURCE LIBRARY — Technical LUT, Stock & Campaign Signal Bin */}
        {screen === "resources" && (
          <div className="ce-nx-pane" style={{ padding: 16, display: "grid", gap: 14 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
              <strong style={{ fontSize: 15 }}>MEDIA SIGNAL BIN &amp; ORIGINAL PRESETS</strong>
              <div style={{ display: "flex", gap: 6 }}>
                {(["Templates", "LUTs & Effects", "Stock Signals"] as const).map((t) => (
                  <button key={t} type="button" className={binTab === t ? "ce-nx-btn ce-nx-btn-amber" : "ce-nx-btn"} onClick={() => setBinTab(t)}>
                    {t}
                  </button>
                ))}
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 10 }}>
              {[
                { grp: "Templates", name: "Storytime YouTube Keynote", detail: "Dark Cinematic · 16:9 / 9:16 / 1:1" },
                { grp: "Templates", name: "Podcast Waveform Clip", detail: "Audiogram Reel + Square Spec" },
                { grp: "LUTs & Effects", name: "Cinema LUT + Radial Vignette", detail: "OpenCV 32-bit float transform" },
                { grp: "LUTs & Effects", name: "Clarity Micro-Contrast", detail: "Unsharp mask detail extraction" },
                { grp: "Stock Signals", name: "Midnight Contour Grid (CC0)", detail: "1080×1080 Deterministic PNG" },
                { grp: "Stock Signals", name: "Sub-Bass Transition Riser", detail: "44.1 kHz Stereo WAV Stem" },
              ]
                .filter((x) => x.grp === binTab)
                .map((it) => (
                  <div key={it.name} style={{ background: "var(--nx-elevated)", border: "1px solid var(--nx-line)", padding: 12, display: "grid", gap: 6 }}>
                    <span className="ce-nx-mono" style={{ fontSize: 10, color: "var(--nx-teal)" }}>{it.grp}</span>
                    <strong style={{ fontSize: 13 }}>{it.name}</strong>
                    <div className="ce-nx-mono" style={{ fontSize: 11, color: "var(--nx-muted)" }}>{it.detail}</div>
                    <button type="button" className="ce-nx-btn" onClick={() => onSelectScreen("design")}>Load Into Bin</button>
                  </div>
                ))}
            </div>
          </div>
        )}

        {/* 7. CAMPAIGN FACTORY — Telemetry Hash-Locked Matrix */}
        {screen === "factory" && (
          <div className="ce-nx-pane" style={{ padding: 16, display: "grid", gap: 14 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
              <div>
                <div className="ce-nx-mono" style={{ fontSize: 10.5, color: "var(--nx-amber)" }}>BATCH MATRIX // SHA-256 VERSION APPROVAL</div>
                <strong style={{ fontSize: 16 }}>{brand.campaignTitle}</strong>
              </div>
              <button type="button" className="ce-nx-btn ce-nx-btn-amber" onClick={() => setLockedSha("c7d82a10")}>
                <Activity size={12} style={{ verticalAlign: "middle", marginRight: 5 }} />APPROVE &amp; GENERATE MANIFEST ZIP
              </button>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10 }}>
              {brand.assets.map((a) => (
                <SampleCampaignVisual key={a.id} direction="nexus" asset={{ ...a, status: "approved", hash: lockedSha }} compact />
              ))}
            </div>
          </div>
        )}

        {/* 8. AI ASSISTANT — Operator Command Console */}
        {screen === "assistant" && (
          <div className="ce-nx-pane" style={{ maxWidth: 880, margin: "0 auto", padding: 16, display: "grid", gap: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong className="ce-nx-mono" style={{ fontSize: 13, color: "var(--nx-amber)" }}><Terminal size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />NEXUS AI COMMAND CONSOLE</strong>
              <span className="ce-nx-mono" style={{ fontSize: 10.5, color: "var(--nx-teal)" }}><Cpu size={11} style={{ verticalAlign: "middle", marginRight: 4 }} />DETERMINISTIC + OLLAMA BRIDGE</span>
            </div>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              {["audit scene qualitygate", "reflow 16:9 -> 9:16", "export vektor spec zip"].map((cmd) => (
                <button key={cmd} type="button" className="ce-nx-btn ce-nx-mono" onClick={() => submitCmd(cmd)}>
                  {cmd}
                </button>
              ))}
            </div>
            <div style={{ background: "#14110F", border: "1px solid var(--nx-line)", padding: 12, display: "grid", gap: 8, minHeight: 190 }}>
              {consoleLog.map((entry, i) => (
                <div key={i} className="ce-nx-mono" style={{ fontSize: 11.5, color: entry.type === "cmd" ? "#F59E0B" : "#A89B8A" }}>
                  <div>{entry.text}</div>
                  {entry.confirm && (
                    <button
                      type="button"
                      className="ce-nx-btn ce-nx-btn-amber"
                      style={{ marginTop: 6, padding: "4px 8px", fontSize: 10.5 }}
                      onClick={() => setConsoleLog((p) => [...p, { type: "sys", text: "OK: REVISION COMMITTED · QUALITYGATE 100/100" }])}
                    >
                      CONFIRM MUTATION
                    </button>
                  )}
                </div>
              ))}
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <input
                className="ce-nx-mono"
                value={cmdText}
                onChange={(e) => setCmdText(e.target.value)}
                placeholder="Enter pipeline instruction..."
                style={{ flex: 1, padding: 8, background: "var(--nx-bg)", color: "var(--nx-text)", border: "1px solid var(--nx-line)", fontSize: 12 }}
              />
              <button type="button" className="ce-nx-btn ce-nx-btn-amber" onClick={() => submitCmd(cmdText)}>RUN</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
