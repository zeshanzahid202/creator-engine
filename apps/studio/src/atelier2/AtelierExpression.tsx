import React, { useState } from "react";
import {
  Bot,
  CheckCircle2,
  Compass,
  Download,
  Film,
  FolderOpen,
  Layers,
  LayoutGrid,
  Play,
  Rocket,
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
 * VARIATION 3: ATELIER — Expression
 * Architectural Signature: Visual-first large-bleed galleries, horizontal floating capsule switcher bar,
 * staggered 6-brand filmstrip showcase on Website, uncluttered Edge-to-Edge Studio views with floating action pills.
 */
export function AtelierExpression({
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
  const [aspect, setAspect] = useState<"1:1" | "4:5" | "9:16" | "16:9">("4:5");
  const [briefInput, setBriefInput] = useState(brand.brief);
  const [fxFilter, setFxFilter] = useState("Cinema LUT + Warm Paper");
  const [approvedLock, setApprovedLock] = useState(brand.hash);
  const [banner, setBanner] = useState("");
  const [chatText, setChatText] = useState("");
  const [chatList, setChatList] = useState<Array<{ who: string; text: string; confirm?: boolean }>>([
    { who: "Atelier AI", text: `Curated workspace ready for ${brand.name}. Select a creative direction prompt or type your own.` },
  ]);

  const switchBrand = (k: BrandKey) => {
    const found = SHOWCASE_BRANDS.find((x) => x.key === k) || SHOWCASE_BRANDS[0];
    onSelectBrand(k);
    setBriefInput(found.brief);
    setApprovedLock(found.hash);
  };

  return (
    <div className="at2-root at2-expression" data-mode={mode} style={{ paddingBottom: 88 }}>
      {/* Minimal Open Header */}
      <header style={{ maxWidth: 1380, margin: "0 auto", padding: "18px 28px 10px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <span style={{ width: 28, height: 28, borderRadius: 4, background: "var(--a-blue)", color: "#fff", display: "grid", placeItems: "center", fontWeight: 800, fontSize: 13 }}>A</span>
          <div>
            <strong className="at2-serif" style={{ fontSize: 20 }}>Creator Engine</strong>
            <span className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)", marginLeft: 10 }}>ATELIER · EXPRESSION</span>
          </div>
        </div>

        <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
          {SHOWCASE_BRANDS.map((b) => (
            <button key={b.key} type="button" className={activeBrandKey === b.key ? "at2-btn at2-btn-primary" : "at2-btn"} style={{ padding: "5px 10px", fontSize: 11 }} onClick={() => switchBrand(b.key)}>
              {b.name}
            </button>
          ))}
          <button type="button" className="at2-btn" onClick={onToggleMode}>
            <SunMoon size={13} /> {mode === "light" ? "Dark Gallery" : "Warm Light"}
          </button>
        </div>
      </header>

      <main className="at2-fade-in" style={{ maxWidth: 1380, margin: "0 auto", padding: "14px 28px 40px", display: "grid", gap: 24 }}>
        {(banner || shellToast) && <div className="at2-stamp">{banner || shellToast}</div>}

        {/* 1. WEBSITE HOMEPAGE — Full-Bleed Storytelling + 6-House Creative Wall */}
        {screen === "website" && (
          <div style={{ display: "grid", gap: 28 }}>
            <section style={{ textAlign: "center", maxWidth: 880, margin: "12px auto 0", display: "grid", gap: 16 }}>
              <span className="at2-mono" style={{ fontSize: 11, color: "var(--a-blue-tint)" }}>
                CREATOR ENGINE · ALL 15 CREATIVE STUDIOS IN ONE EDITORIAL SYSTEM
              </span>
              <h1 className="at2-serif" style={{ margin: 0, fontSize: 56, lineHeight: 1.04 }}>
                Your creative direction, expressed across every format.
              </h1>
              <p style={{ margin: 0, fontSize: 16, lineHeight: 1.6, color: "var(--a-muted)" }}>
                Write a brief, explore interactive multi-brand campaign films &amp; designs, and ship version-locked deliverables across web and desktop.
              </p>

              <div style={{ display: "flex", gap: 8, background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 8, borderRadius: 4, alignItems: "center", flexWrap: "wrap" }}>
                <input value={briefInput} onChange={(e) => setBriefInput(e.target.value)} style={{ flex: 1, minWidth: 240, padding: "8px 12px", background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", fontSize: 13 }} />
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => onSelectScreen("factory")}>
                  <Sparkles size={13} /> Compose Campaign Wall
                </button>
                <button type="button" className="at2-btn" onClick={() => onSelectScreen("launcher")}>
                  <Download size={13} /> Desktop App
                </button>
              </div>
            </section>

            {/* Staggered 6-Brand Visual Exhibition Wall */}
            <section style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 18 }}>
              {SHOWCASE_BRANDS.map((b, idx) => (
                <div
                  key={b.key}
                  className="at2-gallery-card"
                  style={{ padding: 14, display: "grid", gap: 10, cursor: "pointer", transform: idx % 3 === 1 ? "translateY(10px)" : "none" }}
                  onClick={() => { switchBrand(b.key); onSelectScreen("design"); }}
                >
                  <BrandEditorialArtwork brand={b} aspect="4:5" compact />
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                    <div>
                      <strong className="at2-serif" style={{ fontSize: 17 }}>{b.name}</strong>
                      <div style={{ fontSize: 11.5, color: "var(--a-muted)" }}>{b.campaignTitle}</div>
                    </div>
                    <span className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>Open →</span>
                  </div>
                </div>
              ))}
            </section>
          </div>
        )}

        {/* 2. DESKTOP WELCOME SCREEN — Expressive Portfolio Opener */}
        {screen === "launcher" && (
          <div style={{ display: "grid", gap: 20 }}>
            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 26, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 14 }}>
              <div>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>CREATOR ENGINE DESKTOP · MANAGED SIDECAR + LOCAL SQLITE</div>
                <h2 className="at2-serif" style={{ margin: "4px 0 0", fontSize: 30 }}>Open a Studio Showcase or Create New</h2>
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                <button type="button" className="at2-btn" onClick={() => setBanner("Native File Chooser: .ceproj Ready")}><FolderOpen size={13} /> Open `.ceproj`</button>
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => onSelectScreen("factory")}>+ New Multi-Format Project</button>
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16 }}>
              {SHOWCASE_BRANDS.map((b) => (
                <div key={b.key} className="at2-gallery-card" style={{ padding: 14, display: "grid", gap: 8 }} onClick={() => { switchBrand(b.key); onSelectScreen("design"); }}>
                  <BrandEditorialArtwork brand={b} aspect="16:9" compact />
                  <strong style={{ fontSize: 14 }}>{b.name} — {b.sector}</strong>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 3. CREATIVE DASHBOARD */}
        {screen === "dashboard" && (
          <div style={{ display: "grid", gap: 20 }}>
            <div style={{ display: "grid", gridTemplateColumns: "1.4fr 1fr", gap: 18 }}>
              <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 22, display: "grid", gap: 12 }}>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>CREATIVE GENOME · {brand.name.toUpperCase()}</div>
                <h2 className="at2-serif" style={{ margin: 0, fontSize: 28 }}>{brand.campaignTitle}</h2>
                <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                  {brand.genomePatterns.map((p) => (
                    <span key={p} className="at2-pill">{p}</span>
                  ))}
                </div>
                <div style={{ display: "flex", gap: 8 }}>
                  <button type="button" className="at2-btn at2-btn-primary" onClick={() => onSelectScreen("design")}>Open Visual Canvas</button>
                  <button type="button" className="at2-btn" onClick={() => onSelectScreen("video")}>Open Film Timeline</button>
                </div>
              </div>
              <BrandEditorialArtwork brand={brand} aspect="1:1" />
            </div>
          </div>
        )}

        {/* 4. CANVAS-FIRST DESIGN STUDIO */}
        {screen === "design" && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 310px", gap: 20, alignItems: "start" }}>
            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 24, display: "grid", gap: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                <div style={{ display: "flex", gap: 6 }}>
                  {(["4:5", "1:1", "9:16", "16:9"] as const).map((r) => (
                    <button key={r} type="button" className={aspect === r ? "at2-btn at2-btn-primary" : "at2-btn"} onClick={() => setAspect(r)}>
                      {r}
                    </button>
                  ))}
                </div>
                <span className="at2-stamp">QualityGate {brand.qualityScore}/100 · {brand.contrast}</span>
              </div>
              <div style={{ maxWidth: aspect === "9:16" ? 340 : 580, width: "100%", margin: "0 auto" }}>
                <BrandEditorialArtwork brand={brand} aspect={aspect} showSafeZone typography={activeFont} />
              </div>
            </div>

            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 18, display: "grid", gap: 12 }}>
              <strong className="at2-serif" style={{ fontSize: 18 }}><Layers size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />Color Grade &amp; Lock</strong>
              {["Cinema LUT + Warm Paper", "Cobalt Split Duotone", "Clarity Architectural"].map((fx) => (
                <button key={fx} type="button" className={fxFilter === fx ? "at2-btn at2-btn-primary" : "at2-btn"} onClick={() => setFxFilter(fx)}>
                  {fx}
                </button>
              ))}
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
              <button type="button" className="at2-btn at2-btn-primary" onClick={() => { setApprovedLock("c914d70a"); setBanner("Expression Revision Locked (#c914d70a)"); }}>
                Approve &amp; Stamp #{approvedLock}
              </button>
            </div>
          </div>
        )}

        {/* 5. VIDEO STUDIO */}
        {screen === "video" && (
          <div style={{ display: "grid", gap: 18 }}>
            <div style={{ background: "#141312", color: "#faf7f2", border: "1px solid var(--a-line)", padding: 22, display: "grid", gap: 16 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong className="at2-serif" style={{ fontSize: 22 }}><Film size={15} style={{ verticalAlign: "middle", marginRight: 6 }} />Storyline Filmstrip — {brand.name}</strong>
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => setBanner("Rendered VP9 Master Clip")}><Play size={12} /> Render Cut</button>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 14 }}>
                {brand.formats.slice(0, 3).map((f) => (
                  <BrandEditorialArtwork key={f.id} brand={brand} aspect={f.aspect} compact />
                ))}
              </div>
              <div className="at2-mono" style={{ padding: 10, background: "#1f1d1a", fontSize: 11, color: "#60a5fa" }}>
                WaveSurfer Audio Track: Analog Drone Bed (-16 LUFS) · Burned Editorial Subtitles + .srt
              </div>
            </div>
          </div>
        )}

        {screen === "resources" && (
          <AtelierResourceDiscovery
            variation="expression"
            onSelectBrandForStudio={(k, t) => { switchBrand(k); onSelectScreen(t); }}
            onOpenTypography={() => onSelectScreen("typography")}
            onNotify={setBanner}
          />
        )}

        {screen === "typography" && (
          <FontLibraryPanel
            heading="Expression Typography Gallery & Offline Vault"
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
          <AtelierTemplateGallery variation="expression" onApplyTemplate={(k, t) => { switchBrand(k); onSelectScreen(t); }} />
        )}

        {screen === "factory" && (
          <div style={{ display: "grid", gap: 18 }}>
            <div style={{ background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 20, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
              <div>
                <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>CAMPAIGN WALL · {brand.name.toUpperCase()}</div>
                <strong className="at2-serif" style={{ fontSize: 24 }}>{brand.campaignTitle}</strong>
              </div>
              <button type="button" className="at2-btn at2-btn-primary" onClick={() => { setApprovedLock("7e3a109c"); setBanner("Campaign Family Approved & Zipped (#7e3a109c)"); }}>
                <CheckCircle2 size={13} /> Approve All &amp; Export ZIP
              </button>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
              {brand.formats.map((f) => (
                <BrandEditorialArtwork key={f.id} brand={brand} aspect={f.aspect} showSafeZone />
              ))}
            </div>
          </div>
        )}

        {screen === "assistant" && (
          <div style={{ maxWidth: 840, margin: "0 auto", background: "var(--a-surface)", border: "1px solid var(--a-line)", padding: 24, display: "grid", gap: 14 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <Bot size={20} color="#2563eb" />
              <strong className="at2-serif" style={{ fontSize: 22 }}>Atelier Expressive Co-Pilot ({brand.name})</strong>
            </div>
            <div style={{ display: "grid", gap: 8 }}>
              {chatList.map((m, i) => (
                <div key={i} style={{ padding: 12, background: "var(--a-card)", border: "1px solid var(--a-line)", fontSize: 13 }}>
                  <strong>{m.who}:</strong> {m.text}
                  {m.confirm && (
                    <button type="button" className="at2-btn at2-btn-primary" style={{ marginLeft: 10, padding: "4px 9px", fontSize: 11 }} onClick={() => setChatList((p) => [...p, { who: "Atelier AI", text: "Executed cleanly. QualityGate 100/100." }])}>
                      Confirm Action
                    </button>
                  )}
                </div>
              ))}
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <input value={chatText} onChange={(e) => setChatText(e.target.value)} placeholder={`Create variation or reflow for ${brand.name}...`} style={{ flex: 1, padding: 10, background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)" }} />
              <button type="button" className="at2-btn at2-btn-primary" onClick={() => { if (chatText.trim()) { setChatList((p) => [...p, { who: "Creator", text: chatText }, { who: "Atelier AI", text: `Confirm executing "${chatText}"?`, confirm: true }]); setChatText(""); } }}>
                Send
              </button>
            </div>
          </div>
        )}
      </main>

      {/* Signature Floating Bottom Gallery Dock for EXPRESSION */}
      <nav
        aria-label="Expression Studio Dock"
        style={{
          position: "fixed",
          bottom: 14,
          left: "50%",
          transform: "translateX(-50%)",
          zIndex: 85,
          display: "flex",
          gap: 2,
          padding: "5px 8px",
          borderRadius: 999,
          background: "rgba(21, 20, 18, 0.94)",
          border: "1px solid #383530",
          boxShadow: "0 14px 36px rgba(0,0,0,0.28)",
          backdropFilter: "blur(10px)",
          flexWrap: "nowrap",
          maxWidth: "96vw",
          overflowX: "auto",
          whiteSpace: "nowrap",
        }}
      >
        {ATELIER_SCREEN_ITEMS.map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => onSelectScreen(item.id)}
            style={{
              padding: "6px 9px",
              whiteSpace: "nowrap",
              flexShrink: 0,
              borderRadius: 999,
              border: "none",
              background: screen === item.id ? "#1d4ed8" : "transparent",
              color: screen === item.id ? "#ffffff" : "#d6cfc4",
              fontSize: 11,
              fontWeight: 600,
              cursor: "pointer",
              display: "inline-flex",
              alignItems: "center",
              gap: 4,
            }}
          >
            {item.id === "website" && <Compass size={11} />}
            {item.id === "factory" && <Rocket size={11} />}
            {item.label}
          </button>
        ))}
      </nav>
    </div>
  );
}
