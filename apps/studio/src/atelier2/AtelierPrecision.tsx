import React, { useState } from "react";
import {
  Bot,
  Cpu,
  Download,
  Film,
  FolderOpen,
  Grid,
  Home,
  Layers,
  LayoutGrid,
  Lock,
  Play,
  Rocket,
  Sliders,
  SunMoon,
  Terminal,
  Type,
} from "lucide-react";
import {
  ATELIER_SCREEN_ITEMS,
  AtelierScreen,
  BrandEditorialArtwork,
  BrandKey,
  FIFTEEN_STUDIOS,
  SHOWCASE_BRANDS,
} from "./atelier2Data";
import {
  AtelierActiveFontState,
  AtelierCanvasTypographyControls,
  AtelierResourceDiscovery,
  AtelierTemplateGallery,
} from "./AtelierSharedPanels";
import { FontLibraryPanel } from "../typography/FontLibraryPanel";
import type { useTypographyLibrary } from "../typography/useTypographyLibrary";
import type { CanvasTypographyApplyOptions, FontCatalogEntry } from "../typography/fontTypes";

/**
 * VARIATION 2: ATELIER — Precision
 * Architectural Signature: Compact desktop workstation chrome (52px icon rail + thin top menu bar +
 * high-density numeric telemetry inspectors + ruler-framed Design Studio + multi-track NLE Video deck).
 */
export function AtelierPrecision({
  screen,
  onSelectScreen,
  mode,
  onToggleMode,
  activeBrandKey,
  onSelectBrand,
  typography,
  activeFont,
  onChangeActiveFont,
  onApplyFontToCanvas,
  shellToast,
  onNotify,
}: {
  screen: AtelierScreen;
  onSelectScreen: (s: AtelierScreen) => void;
  mode: "light" | "dark";
  onToggleMode: () => void;
  activeBrandKey: BrandKey;
  onSelectBrand: (k: BrandKey) => void;
  typography: ReturnType<typeof useTypographyLibrary>;
  activeFont: AtelierActiveFontState;
  onChangeActiveFont: (next: AtelierActiveFontState) => void;
  onApplyFontToCanvas: (font: FontCatalogEntry, opts?: CanvasTypographyApplyOptions) => void | Promise<void>;
  shellToast?: string;
  onNotify: (msg: string) => void;
}): React.ReactElement {
  const brand = SHOWCASE_BRANDS.find((b) => b.key === activeBrandKey) || SHOWCASE_BRANDS[0];
  const [aspect, setAspect] = useState<"1:1" | "4:5" | "9:16" | "16:9">("1:1");
  const [posX, setPosX] = useState(64);
  const [posY, setPosY] = useState(64);
  const [safeReticle, setSafeReticle] = useState(true);
  const [frames, setFrames] = useState(124);
  const [xfade, setXfade] = useState("wipeleft");
  const [hash, setHash] = useState(brand.hash);
  const [notice, setNotice] = useState("");
  const [cmdInput, setCmdInput] = useState("");
  const [cmdLog, setCmdLog] = useState<Array<{ role: "op" | "sys"; text: string; confirm?: boolean }>>([
    { role: "sys", text: `PRECISION WORKBENCH READY · BRAND=${brand.name.toUpperCase()} · LOCAL ENGINE HEALTHY` },
  ]);

  const selectBrand = (k: BrandKey) => {
    const b = SHOWCASE_BRANDS.find((x) => x.key === k) || SHOWCASE_BRANDS[0];
    onSelectBrand(k);
    setHash(b.hash);
  };

  const tc = `00:00:${String(Math.floor(frames / 30)).padStart(2, "0")}:${String(frames % 30).padStart(2, "0")}`;

  const iconFor = (id: AtelierScreen) => {
    const map: Record<AtelierScreen, React.ReactElement> = {
      website: <Home size={15} />,
      launcher: <FolderOpen size={15} />,
      dashboard: <Grid size={15} />,
      design: <Layers size={15} />,
      video: <Film size={15} />,
      resources: <LayoutGrid size={15} />,
      typography: <Type size={15} />,
      templates: <Sliders size={15} />,
      factory: <Rocket size={15} />,
      assistant: <Bot size={15} />,
    };
    return map[id];
  };

  return (
    <div className="at2-root at2-precision" data-mode={mode}>
      {/* Compact Desktop Menu & Contextual Toolbar */}
      <header
        style={{
          background: "var(--a-surface)",
          borderBottom: "1px solid var(--a-line)",
          padding: "7px 14px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          gap: 10,
          flexWrap: "wrap",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <strong style={{ fontSize: 13, letterSpacing: "0.02em" }}>CREATOR ENGINE</strong>
          <span className="at2-mono" style={{ fontSize: 10, color: "var(--a-blue-tint)", background: "var(--a-blue-soft)", padding: "2px 7px" }}>
            ATELIER · PRECISION
          </span>
          <span className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-muted)" }}>
            WORKSPACE: {brand.name.toUpperCase()} · {aspect} · QG {brand.qualityScore}%
          </span>
        </div>

        <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
          <select
            value={activeBrandKey}
            onChange={(e) => selectBrand(e.target.value as BrandKey)}
            style={{ padding: "4px 8px", background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", fontSize: 11.5 }}
          >
            {SHOWCASE_BRANDS.map((b) => (
              <option key={b.key} value={b.key}>{b.name} — {b.sector}</option>
            ))}
          </select>
          <button type="button" className="at2-btn" style={{ padding: "4px 9px", fontSize: 11 }} onClick={onToggleMode}>
            <SunMoon size={12} /> {mode === "dark" ? "Light" : "Graphite"}
          </button>
          <button type="button" className="at2-btn at2-btn-primary" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => onSelectScreen("factory")}>
            Export Campaign Set
          </button>
        </div>
      </header>

      {/* Precision Pro Shell: Compact 56px Left Tool Rail + Maximized Studio Surface */}
      <div style={{ display: "grid", gridTemplateColumns: "56px 1fr", minHeight: "calc(100vh - 96px)" }}>
        <aside
          aria-label="Precision Studio Rail"
          style={{
            background: "var(--a-surface)",
            borderRight: "1px solid var(--a-line)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            padding: "10px 4px",
            gap: 6,
          }}
        >
          {ATELIER_SCREEN_ITEMS.map((item) => (
            <button
              key={item.id}
              type="button"
              title={item.label}
              onClick={() => onSelectScreen(item.id)}
              style={{
                width: 42,
                height: 38,
                borderRadius: 3,
                border: screen === item.id ? "1px solid var(--a-blue)" : "1px solid transparent",
                background: screen === item.id ? "var(--a-blue)" : "transparent",
                color: screen === item.id ? "#ffffff" : "var(--a-muted)",
                display: "grid",
                placeItems: "center",
                cursor: "pointer",
              }}
            >
              {iconFor(item.id)}
            </button>
          ))}
        </aside>

        <main className="at2-fade-in" style={{ padding: 14, display: "grid", gap: 12, alignContent: "start" }}>
          {(notice || shellToast) && (
            <div className="at2-mono" style={{ padding: "6px 10px", background: "var(--a-blue-soft)", border: "1px solid var(--a-blue)", fontSize: 11 }}>
              {notice || shellToast}
            </div>
          )}

          {/* 1. WEBSITE HOMEPAGE — Live Pro Workbench Hero */}
          {screen === "website" && (
            <div style={{ display: "grid", gap: 14 }}>
              <div style={{ display: "grid", gridTemplateColumns: "0.9fr 1.3fr", gap: 14 }}>
                <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 22, display: "grid", gap: 14, alignContent: "space-between" }}>
                  <div style={{ display: "grid", gap: 10 }}>
                    <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>
                      DESKTOP GRADE CREATIVE INFRASTRUCTURE · ZERO BLOAT
                    </div>
                    <h1 style={{ margin: 0, fontSize: 38, lineHeight: 1.05, fontWeight: 800, letterSpacing: "-0.025em" }}>
                      Calibrated Speed for Serious Campaign Production.
                    </h1>
                    <p style={{ margin: 0, fontSize: 13.5, lineHeight: 1.55, color: "var(--a-muted)" }}>
                      Compact Affinity-grade toolbars, SceneGraph pixel telemetry, WaveSurfer PCM trim regions, and deterministic FFmpeg exports inside one desktop + browser platform.
                    </p>
                  </div>
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    <button type="button" className="at2-btn at2-btn-primary" onClick={() => onSelectScreen("design")}>Launch Pro Workbench</button>
                    <button type="button" className="at2-btn" onClick={() => onSelectScreen("launcher")}><Download size={12} /> Windows Installer</button>
                  </div>
                </div>

                <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 14, display: "grid", gap: 10 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 10.5 }} className="at2-mono">
                    <span>LIVE CAMPAIGN MATRIX · {brand.name.toUpperCase()}</span>
                    <span style={{ color: "var(--a-blue-tint)" }}>LOCKED SHA #{brand.hash}</span>
                  </div>
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                    {brand.formats.map((f) => (
                      <BrandEditorialArtwork key={f.id} brand={brand} aspect={f.aspect} compact />
                    ))}
                  </div>
                </div>
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 8 }}>
                {FIFTEEN_STUDIOS.slice(0, 5).map((s) => (
                  <div key={s.id} style={{ background: "var(--a-card)", border: "1px solid var(--a-line)", padding: 10, fontSize: 11.5 }}>
                    <div className="at2-mono" style={{ fontSize: 9.5, color: "var(--a-blue-tint)" }}>{s.paradigm}</div>
                    <strong>{s.name}</strong>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* 2. DESKTOP WELCOME SCREEN — Compact Pro Workstation Launcher */}
          {screen === "launcher" && (
            <div style={{ display: "grid", gridTemplateColumns: "300px 1fr", gap: 12 }}>
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 14, display: "grid", gap: 10, alignContent: "start" }}>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>ELECTRON NATIVE RUNTIME</div>
                <strong style={{ fontSize: 15 }}>Creator Engine Desktop Shell</strong>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-muted)", display: "grid", gap: 4 }}>
                  <div>SIDECAR: http://127.0.0.1:18080</div>
                  <div>SQLITE: creator_desktop.db (WAL)</div>
                  <div>RENDERER: FFmpeg + OpenCV 5.1</div>
                </div>
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => onSelectScreen("design")}>+ New Precision Project</button>
                <button type="button" className="at2-btn" onClick={() => setNotice("Native OS File Dialog Triggered (.ceproj)")}>Open Project File...</button>
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 10 }}>
                {SHOWCASE_BRANDS.map((b) => (
                  <div key={b.key} style={{ background: "var(--a-card)", border: "1px solid var(--a-line)", padding: 10, display: "grid", gap: 8 }}>
                    <BrandEditorialArtwork brand={b} aspect="16:9" compact />
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 12 }}>
                      <strong>{b.name}</strong>
                      <button type="button" className="at2-btn" style={{ padding: "3px 8px", fontSize: 10.5 }} onClick={() => { selectBrand(b.key); onSelectScreen("design"); }}>
                        Load
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* 3. CREATIVE DASHBOARD */}
          {screen === "dashboard" && (
            <div style={{ display: "grid", gap: 12 }}>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10 }}>
                {[
                  { k: "STUDIOS ONLINE", v: "15 / 15" },
                  { k: "BRAND CONTRAST", v: brand.contrast },
                  { k: "VERSION LOCK", v: `#${hash}` },
                  { k: "ACTIVE TEMPLATES", v: "12 FAMILIES" },
                ].map((m) => (
                  <div key={m.k} style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 12 }}>
                    <div className="at2-mono" style={{ fontSize: 10, color: "var(--a-muted)" }}>{m.k}</div>
                    <div className="at2-mono" style={{ fontSize: 20, fontWeight: 800, color: "var(--a-blue-tint)", marginTop: 2 }}>{m.v}</div>
                  </div>
                ))}
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 10 }}>
                {SHOWCASE_BRANDS.slice(3, 6).map((b) => (
                  <BrandEditorialArtwork key={b.key} brand={b} aspect="1:1" compact />
                ))}
              </div>
            </div>
          )}

          {/* 4. DESIGN STUDIO — Compact Toolbars + Numerical Geometry Inspector */}
          {screen === "design" && (
            <div style={{ display: "grid", gridTemplateColumns: "210px 1fr 270px", gap: 10, alignItems: "start" }}>
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 10, display: "grid", gap: 6 }}>
                <div className="at2-mono" style={{ fontSize: 10, color: "var(--a-blue-tint)" }}>LAYERS (Z-ORDER)</div>
                {["z5 · CTA Button", "z4 · Display Headline", "z3 · Brand Subtext", "z2 · Kicker Rule", "z1 · Product Plate"].map((l) => (
                  <div key={l} className="at2-mono" style={{ padding: "5px 7px", fontSize: 10.5, background: "var(--a-card)", border: "1px solid var(--a-line)" }}>
                    {l}
                  </div>
                ))}
              </div>

              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 12, display: "grid", gap: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 6 }}>
                  <div style={{ display: "flex", gap: 4 }}>
                    {(["1:1", "4:5", "9:16", "16:9"] as const).map((r) => (
                      <button key={r} type="button" className={aspect === r ? "at2-btn at2-btn-primary" : "at2-btn"} style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setAspect(r)}>
                        {r}
                      </button>
                    ))}
                  </div>
                  <button type="button" className="at2-btn" style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setSafeReticle((v) => !v)}>
                    Guides: {safeReticle ? "ON" : "OFF"}
                  </button>
                </div>
                <div style={{ maxWidth: aspect === "9:16" ? 310 : 560, width: "100%", margin: "0 auto" }}>
                  <BrandEditorialArtwork brand={brand} aspect={aspect} showSafeZone={safeReticle} typography={activeFont} />
                </div>
              </div>

              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 12, display: "grid", gap: 8 }}>
                <div className="at2-mono" style={{ fontSize: 10, color: "var(--a-blue-tint)" }}>GEOMETRY &amp; GOVERNANCE</div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
                  <label className="at2-mono" style={{ fontSize: 10 }}>X <input type="number" value={posX} onChange={(e) => setPosX(Number(e.target.value))} style={{ width: "100%", padding: 4, background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)" }} /></label>
                  <label className="at2-mono" style={{ fontSize: 10 }}>Y <input type="number" value={posY} onChange={(e) => setPosY(Number(e.target.value))} style={{ width: "100%", padding: 4, background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)" }} /></label>
                </div>
                <AtelierCanvasTypographyControls
                  catalogFonts={typography.catalogFonts}
                  installedFonts={typography.installedFonts}
                  favorites={typography.favorites}
                  downloadingSet={typography.downloadingSet}
                  activeFont={activeFont}
                  onChangeActiveFont={onChangeActiveFont}
                  onQuickDownload={typography.quickDownload}
                  onOpenLibrary={() => onSelectScreen("typography")}
                />
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-muted)" }}>
                  SAFE MARGINS: 64px<br />CONTRAST: {brand.contrast}<br />SHA LOCK: #{hash}
                </div>
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => { setHash("e4a1290f"); setNotice("Precision Revision Committed (#e4a1290f)"); }}>
                  <Lock size={12} /> Commit &amp; Lock SHA
                </button>
              </div>
            </div>
          )}

          {/* 5. VIDEO STUDIO — Compact Multi-Track Timeline */}
          {screen === "video" && (
            <div style={{ display: "grid", gap: 10 }}>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 290px", gap: 10 }}>
                <div style={{ background: "#0e1013", color: "#F4EEE3", border: "1px solid var(--a-line)", padding: 12, display: "grid", gap: 8 }}>
                  <div className="at2-mono" style={{ fontSize: 10.5, display: "flex", justifyContent: "space-between" }}>
                    <span>PROGRAM · {brand.name.toUpperCase()}</span>
                    <span style={{ color: "#E7DCC8" }}>{tc} · xfade={xfade}</span>
                  </div>
                  <div style={{ maxWidth: 460, width: "100%", margin: "0 auto" }}>
                    <BrandEditorialArtwork brand={brand} aspect="16:9" showSafeZone />
                  </div>
                </div>
                <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 12, display: "grid", gap: 8, alignContent: "start" }}>
                  <div className="at2-mono" style={{ fontSize: 10, color: "var(--a-blue-tint)" }}>TIMELINE PARAMETERS</div>
                  <select value={xfade} onChange={(e) => setXfade(e.target.value)} style={{ padding: 6, background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", fontSize: 11.5 }}>
                    <option value="wipeleft">xfade: Wipe Left</option>
                    <option value="fade">xfade: Crossfade</option>
                    <option value="radial">xfade: Radial</option>
                  </select>
                  <label className="at2-mono" style={{ fontSize: 10 }}>Frame Scrub ({frames})</label>
                  <input type="range" min={0} max={900} value={frames} onChange={(e) => setFrames(Number(e.target.value))} />
                  <button type="button" className="at2-btn at2-btn-primary" onClick={() => setNotice("Rendered 1080p VP9 WebM cleanly")}>
                    <Play size={12} /> Render Sequence
                  </button>
                </div>
              </div>
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 10, display: "grid", gap: 5 }} className="at2-mono">
                <div style={{ padding: "5px 8px", background: "var(--a-card)", borderLeft: "3px solid var(--a-blue)", fontSize: 10.5 }}>V1 | {brand.name}_Clip_01 [00:00-00:08] ⟶ {xfade} ⟶ {brand.name}_Clip_02 [00:08-00:18]</div>
                <div style={{ padding: "5px 8px", background: "var(--a-card)", borderLeft: "3px solid #8A7B6B", fontSize: 10.5 }}>A1 | WaveSurfer 44.1kHz WAV (-16 LUFS Loudnorm) + .srt Caption Track</div>
              </div>
            </div>
          )}

          {screen === "resources" && (
            <AtelierResourceDiscovery
              variation="precision"
              onSelectBrandForStudio={(k, t) => { selectBrand(k); onSelectScreen(t); }}
              onOpenTypography={() => onSelectScreen("typography")}
              onNotify={setNotice}
            />
          )}

          {screen === "typography" && (
            <FontLibraryPanel
              compact
              heading="Precision Font Registry & Offline Vault"
              catalogFonts={typography.catalogFonts}
              installedFonts={typography.installedFonts}
              favorites={typography.favorites}
              diskBytes={typography.diskBytes}
              backendOnline={typography.backendOnline}
              downloadingSet={typography.downloadingSet}
              livePreviewEnabled={typography.livePreviewEnabled}
              onSetLivePreviewEnabled={typography.setLivePreviewEnabled}
              onToggleFavorite={typography.toggleFavorite}
              onQuickDownload={typography.quickDownload}
              onDownloadFiles={typography.downloadFontFiles}
              onDownloadAllFavorites={typography.downloadAllFavorites}
              onRemoveFont={typography.removeFont}
              onFetchLicense={typography.fetchLicense}
              onLookupFromGitHub={typography.lookupFromGitHub}
              onResolveFileUrl={typography.resolveFileUrl}
              onBuildManifestMarkdown={typography.buildManifestMarkdown}
              onApplyToCanvas={onApplyFontToCanvas}
              onNotify={onNotify}
            />
          )}

          {screen === "templates" && (
            <AtelierTemplateGallery variation="precision" onApplyTemplate={(k, t) => { selectBrand(k); onSelectScreen(t); }} />
          )}

          {screen === "factory" && (
            <div style={{ display: "grid", gap: 10 }}>
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 12, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong className="at2-mono" style={{ fontSize: 12.5 }}>OUTPUT MATRIX // {brand.campaignTitle}</strong>
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => setNotice(`ZIP Export Verified (${hash})`)}>Approve &amp; Build ZIP</button>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10 }}>
                {brand.formats.map((f) => (
                  <BrandEditorialArtwork key={f.id} brand={brand} aspect={f.aspect} compact showSafeZone />
                ))}
              </div>
            </div>
          )}

          {screen === "assistant" && (
            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 14, display: "grid", gap: 10 }}>
              <div className="at2-mono" style={{ fontSize: 11, color: "var(--a-blue-tint)" }}><Terminal size={12} style={{ verticalAlign: "middle", marginRight: 5 }} />PRECISION ASSISTANT CONSOLE · <Cpu size={11} style={{ verticalAlign: "middle" }} /> LOCAL RULE ENGINE</div>
              <div style={{ display: "grid", gap: 6, background: "#0d0f12", color: "#F4EEE3", padding: 10 }} className="at2-mono">
                {cmdLog.map((c, idx) => (
                  <div key={idx} style={{ fontSize: 11 }}>
                    <span>{c.text}</span>
                    {c.confirm && (
                      <button type="button" className="at2-btn at2-btn-primary" style={{ marginLeft: 10, padding: "2px 8px", fontSize: 10 }} onClick={() => setCmdLog((p) => [...p, { role: "sys", text: "COMMITTED: QualityGate 100/100" }])}>
                        Confirm
                      </button>
                    )}
                  </div>
                ))}
              </div>
              <div style={{ display: "flex", gap: 6 }}>
                <input value={cmdInput} onChange={(e) => setCmdInput(e.target.value)} placeholder="Command..." style={{ flex: 1, padding: 6, background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", fontSize: 12 }} />
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => { if (cmdInput.trim()) { setCmdLog((p) => [...p, { role: "op", text: `> ${cmdInput}` }, { role: "sys", text: "Confirmation required to execute workspace mutation.", confirm: true }]); setCmdInput(""); } }}>Run</button>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
