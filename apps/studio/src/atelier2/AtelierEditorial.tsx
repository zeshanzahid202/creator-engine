import React, { useState } from "react";
import {
  Bot,
  Check,
  Download,
  Film,
  FolderOpen,
  Layers,
  Lock,
  Play,
  Sliders,
  Sparkles,
  SunMoon,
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
 * VARIATION 1: ATELIER — Editorial
 * Architectural Signature: Warm Ivory masthead & museum broadsheet spacing, Serif Display + crisp rules,
 * Folio Binder desktop welcome, Drafting Table + Specimen Sheet Inspector, Screening Room Video view.
 */
export function AtelierEditorial({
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
  const activeBrand = SHOWCASE_BRANDS.find((b) => b.key === activeBrandKey) || SHOWCASE_BRANDS[0];
  const [heroBrief, setHeroBrief] = useState(activeBrand.brief);
  const [aspect, setAspect] = useState<"1:1" | "4:5" | "9:16" | "16:9">("1:1");
  const [safeZones, setSafeZones] = useState(true);
  const [headlineEdit, setHeadlineEdit] = useState("");
  const [playheadSec, setPlayheadSec] = useState(2.4);
  const [xfade, setXfade] = useState("Editorial Wipe");
  const [toast, setToast] = useState("");
  const [lockedHash, setLockedHash] = useState(activeBrand.hash);
  const [aiMessages, setAiMessages] = useState<Array<{ role: "user" | "assistant"; text: string; confirm?: boolean }>>([
    { role: "assistant", text: `Editorial Co-Pilot ready for ${activeBrand.name}. Ask to check BrandDNA contrast, reflow layouts, or draft multi-channel copy.` },
  ]);
  const [aiInput, setAiInput] = useState("");

  const selectBrandClean = (k: BrandKey) => {
    const found = SHOWCASE_BRANDS.find((b) => b.key === k) || SHOWCASE_BRANDS[0];
    onSelectBrand(k);
    setHeroBrief(found.brief);
    setHeadlineEdit("");
    setLockedHash(found.hash);
  };

  return (
    <div className="at2-root at2-editorial" data-mode={mode}>
      {/* Editorial Top Masthead */}
      <header
        style={{
          borderBottom: "1px solid var(--a-line)",
          padding: "14px 32px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 12,
          background: "var(--a-bg)",
        }}
      >
        <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
          <span className="at2-serif" style={{ fontSize: 23, fontWeight: 700 }}>Creator Engine</span>
          <span className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)", letterSpacing: "0.08em" }}>
            ATELIER · EDITORIAL
          </span>
        </div>

        <nav style={{ display: "flex", gap: 16, flexWrap: "wrap" }}>
          {ATELIER_SCREEN_ITEMS.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelectScreen(item.id)}
              style={{
                background: "transparent",
                border: "none",
                borderBottom: screen === item.id ? "2px solid var(--a-blue)" : "2px solid transparent",
                padding: "4px 1px",
                color: screen === item.id ? "var(--a-ink)" : "var(--a-muted)",
                fontWeight: screen === item.id ? 700 : 500,
                fontSize: 12.5,
                cursor: "pointer",
              }}
            >
              {item.label}
            </button>
          ))}
        </nav>

        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <button type="button" className="at2-btn" onClick={onToggleMode}>
            <SunMoon size={13} /> {mode === "light" ? "Dark Mode" : "Warm Ivory"}
          </button>
          <button type="button" className="at2-btn at2-btn-primary" onClick={() => onSelectScreen("factory")}>
            Start a Campaign
          </button>
        </div>
      </header>

      <div className="at2-fade-in" style={{ maxWidth: 1360, margin: "0 auto", padding: "28px 32px 64px", display: "grid", gap: 20 }}>
        {/* Shared Brand Switcher Strip inside Workspace */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, paddingBottom: 12, borderBottom: "1px solid var(--a-line)" }}>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
            <span className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-muted)" }}>ACTIVE BRAND HOUSE:</span>
            {SHOWCASE_BRANDS.map((b) => (
              <button
                key={b.key}
                type="button"
                className={activeBrandKey === b.key ? "at2-btn at2-btn-primary" : "at2-btn"}
                style={{ padding: "4px 10px", fontSize: 11 }}
                onClick={() => selectBrandClean(b.key)}
              >
                {b.name}
              </button>
            ))}
          </div>
          {(toast || shellToast) && <span className="at2-stamp">{toast || shellToast}</span>}
        </div>

        {/* 1. WEBSITE HOMEPAGE */}
        {screen === "website" && (
          <div style={{ display: "grid", gap: 40 }}>
            <section style={{ display: "grid", gridTemplateColumns: "0.95fr 1.25fr", gap: 40, alignItems: "start" }}>
              <div style={{ display: "grid", gap: 18 }}>
                <div className="at2-mono" style={{ fontSize: 11, color: "var(--a-blue-tint)", letterSpacing: "0.08em" }}>
                  UNIERAX CREATIVE OPERATING SYSTEM · 15 PURPOSE-BUILT STUDIOS
                </div>
                <h1 className="at2-serif" style={{ margin: 0, fontSize: 54, lineHeight: 1.03 }}>
                  One brief.
                  <br />
                  Curated craft at scale.
                </h1>
                <p style={{ margin: 0, fontSize: 16, lineHeight: 1.65, color: "var(--a-muted)" }}>
                  Compose brand-governed campaigns across SceneGraph Design, OpenCV Image LUTs, Multi-Track Video,
                  WaveSurfer Audio, and deterministic ZIP manifests — on Web and Windows Desktop.
                </p>

                <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 16, display: "grid", gap: 10 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: "var(--a-muted)" }}>
                    <span>CAMPAIGN BRIEF FOLIO · {activeBrand.name.toUpperCase()}</span>
                    <span className="at2-mono">{activeBrand.sector}</span>
                  </div>
                  <textarea
                    value={heroBrief}
                    onChange={(e) => setHeroBrief(e.target.value)}
                    rows={2}
                    style={{ width: "100%", padding: 10, background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", fontSize: 13 }}
                  />
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
                    <button type="button" className="at2-btn at2-btn-primary" onClick={() => onSelectScreen("factory")}>
                      Assemble Campaign Wall
                    </button>
                    <button type="button" className="at2-btn" onClick={() => onSelectScreen("launcher")}>
                      <Download size={13} /> Download Desktop
                    </button>
                    <button type="button" className="at2-btn" onClick={() => onSelectScreen("design")}>
                      Launch Online Studio
                    </button>
                  </div>
                </div>
              </div>

              {/* Museum-Grade Campaign Wall Spread */}
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 24, display: "grid", gap: 14 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                  <div>
                    <strong className="at2-serif" style={{ fontSize: 20 }}>Signature Campaign Wall — {activeBrand.name}</strong>
                    <div style={{ fontSize: 12, color: "var(--a-muted)" }}>{activeBrand.campaignTitle}</div>
                  </div>
                  <span className="at2-stamp"><Lock size={11} /> #{activeBrand.hash}</span>
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
                  {SHOWCASE_BRANDS.slice(0, 4).map((b, i) => (
                    <BrandEditorialArtwork key={b.key} brand={b} aspect={activeBrand.formats[i]?.aspect || "1:1"} compact />
                  ))}
                </div>
              </div>
            </section>

            {/* 15-Studio Exhibition Index */}
            <section style={{ borderTop: "1px solid var(--a-line)", paddingTop: 28, display: "grid", gap: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                <h2 className="at2-serif" style={{ margin: 0, fontSize: 28 }}>Fifteen Dedicated Studio Disciplines</h2>
                <span className="at2-mono" style={{ fontSize: 11, color: "var(--a-muted)" }}>ONE SHARED SCENEGRAPH + BRANDDNA CORE</span>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 12 }}>
                {FIFTEEN_STUDIOS.map((st) => (
                  <div key={st.id} style={{ background: "var(--a-card)", border: "1px solid var(--a-line)", padding: 14, display: "grid", gap: 6 }}>
                    <span className="at2-mono" style={{ fontSize: 9.5, color: "var(--a-blue-tint)" }}>{st.paradigm.toUpperCase()}</span>
                    <strong style={{ fontSize: 13.5 }}>{st.name}</strong>
                    <div style={{ fontSize: 11.5, color: "var(--a-muted)", lineHeight: 1.4 }}>{st.summary}</div>
                  </div>
                ))}
              </div>
            </section>
          </div>
        )}

        {/* 2. DESKTOP WELCOME SCREEN */}
        {screen === "launcher" && (
          <div style={{ display: "grid", gridTemplateColumns: "330px 1fr", gap: 26 }}>
            <aside style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 22, display: "grid", gap: 14, alignContent: "start" }}>
              <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>CREATOR ENGINE DESKTOP · v1.1.0-RC.4</div>
              <h2 className="at2-serif" style={{ margin: 0, fontSize: 26 }}>Atelier Folio Binder</h2>
              <p style={{ margin: 0, fontSize: 12.5, lineHeight: 1.55, color: "var(--a-muted)" }}>
                Native Windows window with splash boot, managed local FastAPI sidecar, crash-recovery snapshots, and offline rendering.
              </p>
              <button type="button" className="at2-btn at2-btn-primary" onClick={() => onSelectScreen("design")}>
                + Create Editorial Project
              </button>
              <button type="button" className="at2-btn" onClick={() => setToast("Native OS Open .ceproj Dialog Ready")}>
                <FolderOpen size={13} /> Open Local `.ceproj`
              </button>
              <div style={{ borderTop: "1px solid var(--a-line)", paddingTop: 12, fontSize: 11.5, color: "var(--a-muted)", display: "grid", gap: 4 }}>
                <div>Sidecar Health: <strong>127.0.0.1:18080 (Verified)</strong></div>
                <div>Export Directory: <strong>~/Documents/CreatorEngine</strong></div>
                <div>Shortcuts: <span className="at2-mono">Ctrl+K · Ctrl+S · G</span></div>
              </div>
            </aside>

            <div style={{ display: "grid", gap: 16 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                <h2 className="at2-serif" style={{ margin: 0, fontSize: 24 }}>Six Editable Brand Projects</h2>
                <button type="button" className="at2-btn" onClick={() => onSelectScreen("templates")}>Explore Template Gallery →</button>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 14 }}>
                {SHOWCASE_BRANDS.map((b) => (
                  <div key={b.key} className="at2-gallery-card" style={{ padding: 14, display: "grid", gap: 10 }}>
                    <BrandEditorialArtwork brand={b} aspect="16:9" compact />
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <div>
                        <strong style={{ fontSize: 13.5 }}>{b.name}</strong>
                        <div style={{ fontSize: 11, color: "var(--a-muted)" }}>{b.sector}</div>
                      </div>
                      <button type="button" className="at2-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={() => { selectBrandClean(b.key); onSelectScreen("design"); }}>
                        Open
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* 3. CREATIVE DASHBOARD */}
        {screen === "dashboard" && (
          <div style={{ display: "grid", gap: 22 }}>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16 }}>
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 20 }}>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-muted)" }}>BRAND GOVERNANCE SCORE</div>
                <div className="at2-serif" style={{ fontSize: 34, fontWeight: 700, marginTop: 4 }}>{activeBrand.qualityScore} / 100</div>
                <div style={{ fontSize: 12, color: "var(--a-muted)", marginTop: 4 }}>Contrast {activeBrand.contrast} · Zero lexical violations</div>
              </div>
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 20 }}>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-muted)" }}>IMMUTABLE APPROVAL LOCK</div>
                <div className="at2-serif" style={{ fontSize: 34, fontWeight: 700, marginTop: 4 }}>#{lockedHash}</div>
                <div style={{ fontSize: 12, color: "var(--a-blue-tint)", marginTop: 4 }}>Version-bound manifest verified for ZIP</div>
              </div>
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 20, display: "grid", gap: 6 }}>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-muted)" }}>CREATIVE GENOME PATTERNS</div>
                {activeBrand.genomePatterns.map((g) => (
                  <span key={g} style={{ fontSize: 11.5, padding: "4px 8px", background: "var(--a-card)", border: "1px solid var(--a-line)" }}>{g}</span>
                ))}
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16 }}>
              {SHOWCASE_BRANDS.slice(0, 3).map((b) => (
                <BrandEditorialArtwork key={b.key} brand={b} aspect="1:1" compact />
              ))}
            </div>
          </div>
        )}

        {/* 4. CANVAS-FIRST DESIGN STUDIO */}
        {screen === "design" && (
          <div style={{ display: "grid", gridTemplateColumns: "235px 1fr 295px", gap: 18, alignItems: "start" }}>
            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 14, display: "grid", gap: 8 }}>
              <strong style={{ fontSize: 12 }}><Layers size={13} style={{ verticalAlign: "middle", marginRight: 5 }} />Composition Layers</strong>
              {["Brand Seal Slot", `Kicker · ${activeBrand.name}`, "Editorial Display Headline", "Primary Artwork Plate", "Action Pill CTA"].map((l) => (
                <div key={l} style={{ padding: "7px 9px", background: "var(--a-card)", border: "1px solid var(--a-line)", fontSize: 11.5 }}>
                  {l}
                </div>
              ))}
              <button type="button" className="at2-btn" onClick={() => onSelectScreen("resources")}>
                + Browse Resource Plates
              </button>
            </div>

            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 20, display: "grid", gap: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                <div style={{ display: "flex", gap: 6 }}>
                  {(["1:1", "4:5", "9:16", "16:9"] as const).map((ar) => (
                    <button key={ar} type="button" className={aspect === ar ? "at2-btn at2-btn-primary" : "at2-btn"} style={{ padding: "5px 10px" }} onClick={() => setAspect(ar)}>
                      Reflow {ar}
                    </button>
                  ))}
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  <button type="button" className="at2-btn" onClick={() => setSafeZones((s) => !s)}>Safe Zones: {safeZones ? "ON" : "OFF"}</button>
                  <span className="at2-stamp">QG {activeBrand.qualityScore}/100</span>
                </div>
              </div>
              <div style={{ maxWidth: aspect === "9:16" ? 320 : 540, width: "100%", margin: "0 auto" }}>
                <BrandEditorialArtwork
                  brand={activeBrand}
                  aspect={aspect}
                  headlineOverride={headlineEdit}
                  showSafeZone={safeZones}
                  typography={activeFont}
                />
              </div>
            </div>

            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 16, display: "grid", gap: 12 }}>
              <strong style={{ fontSize: 13 }}><Sliders size={13} style={{ verticalAlign: "middle", marginRight: 5 }} />Specimen Sheet Inspector</strong>
              <label style={{ fontSize: 11, color: "var(--a-muted)" }}>Live Editable Display Copy</label>
              <input
                value={headlineEdit}
                onChange={(e) => setHeadlineEdit(e.target.value)}
                placeholder={activeBrand.tagline}
                style={{ padding: 8, background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", fontSize: 12.5 }}
              />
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
              <div className="at2-mono" style={{ fontSize: 11, color: "var(--a-muted)" }}>
                Aspect: {aspect} · Contrast {activeBrand.contrast}
              </div>
              <button
                type="button"
                className="at2-btn at2-btn-primary"
                onClick={() => {
                  setLockedHash("b81f49d0");
                  setToast("Revision Hash #b81f49d0 Locked");
                }}
              >
                <Lock size={12} /> Approve &amp; Lock Version
              </button>
            </div>
          </div>
        )}

        {/* 5. TIMELINE-FIRST VIDEO STUDIO */}
        {screen === "video" && (
          <div style={{ display: "grid", gap: 16 }}>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 320px", gap: 16 }}>
              <div style={{ background: "#14110F", color: "#F4EEE3", border: "1px solid var(--a-line)", padding: 18, display: "grid", gap: 12 }}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5 }} className="at2-mono">
                  <span>SCREENING ROOM · {activeBrand.name.toUpperCase()}</span>
                  <span style={{ color: "#E7DCC8" }}>{playheadSec.toFixed(1)}s / 18.0s · {xfade}</span>
                </div>
                <div style={{ maxWidth: 480, width: "100%", margin: "0 auto" }}>
                  <BrandEditorialArtwork brand={activeBrand} aspect="16:9" showSafeZone={false} />
                </div>
              </div>

              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 16, display: "grid", gap: 10, alignContent: "start" }}>
                <strong style={{ fontSize: 13.5 }}><Film size={14} style={{ verticalAlign: "middle", marginRight: 5 }} />FFmpeg xfade &amp; Captions</strong>
                {["Editorial Wipe", "Crossfade Dissolve", "Radial Iris"].map((fx) => (
                  <button key={fx} type="button" className={xfade === fx ? "at2-btn at2-btn-primary" : "at2-btn"} onClick={() => setXfade(fx)}>
                    {fx}
                  </button>
                ))}
                <label className="at2-mono" style={{ fontSize: 10.5, marginTop: 6 }}>Playhead: {playheadSec.toFixed(1)}s</label>
                <input type="range" min={0} max={18} step={0.2} value={playheadSec} onChange={(e) => setPlayheadSec(Number(e.target.value))} />
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => setToast("VP9 WebM + .srt Exported cleanly")}>
                  <Play size={12} /> Render Timeline WebM
                </button>
              </div>
            </div>

            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 14, display: "grid", gap: 6 }}>
              <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-muted)" }}>MULTI-TRACK CUT SHEET &amp; WAVESURFER AUDIO LANE</div>
              <div style={{ padding: "8px 10px", background: "var(--a-card)", borderLeft: "4px solid var(--a-blue)", fontSize: 12 }}>
                <strong>V1 Video:</strong> {activeBrand.name}_Opening_Plate (0.0–6.2s) ⟶ {xfade} ⟶ Detail_Macro_Cut (6.2–18.0s)
              </div>
              <div style={{ padding: "8px 10px", background: "var(--a-card)", borderLeft: "4px solid #78716c", fontSize: 12 }}>
                <strong>A1 WaveSurfer Master:</strong> Clean Analog Stem (44.1 kHz, 80 Hz HPF, -16 LUFS Loudnorm)
              </div>
            </div>
          </div>
        )}

        {/* 6. STOCK RESOURCE LIBRARY */}
        {screen === "resources" && (
          <AtelierResourceDiscovery
            variation="editorial"
            onSelectBrandForStudio={(k, tgt) => { selectBrandClean(k); onSelectScreen(tgt); }}
            onOpenTypography={() => onSelectScreen("typography")}
            onNotify={setToast}
          />
        )}

        {/* 6b. CURATED OFFLINE TYPOGRAPHY LIBRARY */}
        {screen === "typography" && (
          <FontLibraryPanel
            heading="Atelier Typography Foundry & Offline Vault"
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

        {/* 7. TEMPLATE GALLERY */}
        {screen === "templates" && (
          <AtelierTemplateGallery
            variation="editorial"
            onApplyTemplate={(k, tgt) => { selectBrandClean(k); onSelectScreen(tgt); }}
          />
        )}

        {/* 8. OUTPUT-FIRST CAMPAIGN FACTORY */}
        {screen === "factory" && (
          <div style={{ display: "grid", gap: 18 }}>
            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 18, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
              <div>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>SYNCHRONIZED 4-FORMAT OUTPUT WALL · {activeBrand.name.toUpperCase()}</div>
                <strong className="at2-serif" style={{ fontSize: 22 }}>{activeBrand.campaignTitle}</strong>
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                <button type="button" className="at2-btn" onClick={() => { setLockedHash("d402c91a"); setToast("All 4 Formats Approved"); }}>
                  <Check size={13} /> Approve Campaign Family
                </button>
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => setToast(`Manifest ZIP (${lockedHash}) Ready`)}>
                  Export ZIP Package
                </button>
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
              {activeBrand.formats.map((f) => (
                <div key={f.id} style={{ display: "grid", gap: 8 }}>
                  <BrandEditorialArtwork brand={activeBrand} aspect={f.aspect} showSafeZone />
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, color: "var(--a-muted)" }}>
                    <span>{f.label} ({f.size})</span>
                    <span className="at2-mono">Hash #{lockedHash} · PASS</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 9. AI ASSISTANT */}
        {screen === "assistant" && (
          <div style={{ maxWidth: 840, margin: "0 auto", background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 24, display: "grid", gap: 14 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>RULE-BOUNDED CREATIVE ASSISTANT · TRANSPARENT PROVIDER</div>
                <h2 className="at2-serif" style={{ margin: "4px 0 0", fontSize: 24 }}>Editorial Co-Pilot</h2>
              </div>
              <Bot size={20} />
            </div>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              {[`Audit ${activeBrand.name} contrast`, "Reflow specimen to 9:16", "Generate 4 launch hooks"].map((q) => (
                <button
                  key={q}
                  type="button"
                  className="at2-btn"
                  onClick={() => setAiMessages((p) => [...p, { role: "user", text: q }, { role: "assistant", text: `Confirm executing "${q}" on ${activeBrand.name}?`, confirm: true }])}
                >
                  <Sparkles size={12} /> {q}
                </button>
              ))}
            </div>
            <div style={{ display: "grid", gap: 10 }}>
              {aiMessages.map((m, i) => (
                <div key={i} style={{ padding: 12, background: "var(--a-card)", border: "1px solid var(--a-line)", borderLeft: m.role === "assistant" ? "3px solid var(--a-blue)" : "3px solid var(--a-ink)", fontSize: 13 }}>
                  <div>{m.text}</div>
                  {m.confirm && (
                    <button
                      type="button"
                      className="at2-btn at2-btn-primary"
                      style={{ marginTop: 8, padding: "5px 10px", fontSize: 11 }}
                      onClick={() => setAiMessages((p) => [...p, { role: "assistant", text: `Done cleanly. Revision saved (${activeBrand.qualityScore}/100 QualityGate).` }])}
                    >
                      Confirm Mutation
                    </button>
                  )}
                </div>
              ))}
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <input
                value={aiInput}
                onChange={(e) => setAiInput(e.target.value)}
                placeholder={`Instruct Co-Pilot for ${activeBrand.name}...`}
                style={{ flex: 1, padding: 9, background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", fontSize: 13 }}
              />
              <button
                type="button"
                className="at2-btn at2-btn-primary"
                onClick={() => {
                  if (!aiInput.trim()) return;
                  setAiMessages((p) => [...p, { role: "user", text: aiInput.trim() }, { role: "assistant", text: `Ready to apply "${aiInput.trim()}". Confirm?`, confirm: true }]);
                  setAiInput("");
                }}
              >
                Send
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
