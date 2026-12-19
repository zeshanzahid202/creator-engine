import React, { useState } from "react";
import {
  Check,
  FileText,
  Film,
  FolderOpen,
  Layers,
  Lock,
  Palette,
  Play,
  Sparkles,
  SunMoon,
} from "lucide-react";
import {
  PrototypeScreen,
  PROTOTYPE_SCREEN_LIST,
  SAMPLE_CAMPAIGNS,
  SampleCampaignVisual,
} from "./prototypeArtwork";

export function AtelierPrototype({
  screen,
  onSelectScreen,
}: {
  screen: PrototypeScreen;
  onSelectScreen: (s: PrototypeScreen) => void;
}): React.ReactElement {
  const brand = SAMPLE_CAMPAIGNS.atelier;
  const [mode, setMode] = useState<"light" | "dark">("light");
  const [sampleBrief, setSampleBrief] = useState(brand.briefPrompt);
  const [generatedCount, setGeneratedCount] = useState(4);
  const [activeAspect, setActiveAspect] = useState<"1:1" | "4:5" | "9:16" | "16:9">("1:1");
  const [selectedLayer, setSelectedLayer] = useState("Headline · Serif Display");
  const [captionStyle, setCaptionStyle] = useState("Clean Editorial Pill");
  const [playheadSec, setPlayheadSec] = useState(1.4);
  const [resourceFilter, setResourceFilter] = useState<"All" | "Campaign Families" | "Stock Plates" | "Effects">("All");
  const [approvedHash, setApprovedHash] = useState("7c91f4a2");
  const [aiMessages, setAiMessages] = useState<Array<{ role: "user" | "assistant"; text: string; needsConfirm?: boolean }>>([
    {
      role: "assistant",
      text: "Editorial Desk ready. Active kit: Kinto Roast & Co. (WCAG 11.4:1). Ask for layout reflow, BrandDNA proofing, or rule-based variant drafting.",
    },
  ]);
  const [aiInput, setAiInput] = useState("");

  const handleAiSend = (prompt: string) => {
    const clean = prompt.trim();
    if (!clean) return;
    setAiMessages((prev) => [
      ...prev,
      { role: "user", text: clean },
      {
        role: "assistant",
        text: `Confirmation requested: apply "${clean}" to Specimen Scene v3 (${activeAspect}) and lock an updated version hash?`,
        needsConfirm: true,
      },
    ]);
    setAiInput("");
  };

  return (
    <div className="ce-proto-atelier" data-mode={mode}>
      {/* ATELIER MASTHEAD — Editorial Magazine Header + Single Hairline Rule */}
      <header
        style={{
          borderBottom: "1px solid var(--at-line)",
          background: "var(--at-bg)",
          padding: "14px 28px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 12,
        }}
      >
        <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
          <span className="ce-at-serif" style={{ fontSize: 22, fontWeight: 700 }}>
            Creator Engine
          </span>
          <span className="ce-at-mono" style={{ fontSize: 10.5, color: "var(--at-accent)", letterSpacing: "0.08em" }}>
            ATELIER EDITION · EDITION NO. 01
          </span>
        </div>

        <nav style={{ display: "flex", gap: 18, flexWrap: "wrap", alignItems: "center" }}>
          {PROTOTYPE_SCREEN_LIST.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelectScreen(item.id)}
              style={{
                background: "transparent",
                border: "none",
                borderBottom: screen === item.id ? "2px solid var(--at-accent)" : "2px solid transparent",
                padding: "4px 2px",
                color: screen === item.id ? "var(--at-ink)" : "var(--at-muted)",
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
          <button
            type="button"
            className="ce-at-btn"
            style={{ padding: "6px 10px", fontSize: 11.5 }}
            onClick={() => setMode((m) => (m === "light" ? "dark" : "light"))}
          >
            <SunMoon size={13} style={{ verticalAlign: "middle", marginRight: 5 }} />
            {mode === "light" ? "Drafting Dark" : "Alabaster Paper"}
          </button>
          <button type="button" className="ce-at-btn ce-at-btn-primary" onClick={() => onSelectScreen("factory")}>
            Start a Campaign
          </button>
        </div>
      </header>

      <div style={{ maxWidth: 1320, margin: "0 auto", padding: "28px 28px 64px" }}>
        {/* 1. WEBSITE HOMEPAGE — Broadsheet Split + Campaign Wall Contact Sheet */}
        {screen === "website" && (
          <div style={{ display: "grid", gap: 36 }}>
            <section style={{ display: "grid", gridTemplateColumns: "1.05fr 1.25fr", gap: 36, alignItems: "start" }}>
              <div style={{ display: "grid", gap: 18, paddingTop: 12 }}>
                <div className="ce-at-mono" style={{ fontSize: 11, color: "var(--at-accent)", letterSpacing: "0.08em" }}>
                  BRAND-GOVERNED CREATIVE INFRASTRUCTURE · BY UNIERAX
                </div>
                <h1 className="ce-at-serif" style={{ margin: 0, fontSize: 52, lineHeight: 1.04 }}>
                  One brief.
                  <br />
                  A whole campaign.
                </h1>
                <p style={{ margin: 0, fontSize: 16, lineHeight: 1.6, color: "var(--at-muted)" }}>
                  Compose campaigns across 15 specialized creative studios — copy, SceneGraph design, thumbnails,
                  audio mastering, and FFmpeg video — anchored by your Brand DNA and version-hash approvals before export.
                </p>

                <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 14, display: "grid", gap: 10 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: "var(--at-muted)" }}>
                    <span>INTERACTIVE BRIEF FOLIO (SAMPLE)</span>
                    <span className="ce-at-mono">{brand.brandName}</span>
                  </div>
                  <textarea
                    value={sampleBrief}
                    onChange={(e) => setSampleBrief(e.target.value)}
                    rows={2}
                    style={{
                      width: "100%",
                      background: "var(--at-card)",
                      color: "var(--at-ink)",
                      border: "1px solid var(--at-line)",
                      padding: 10,
                      fontSize: 13,
                      fontFamily: "inherit",
                    }}
                  />
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
                    <button
                      type="button"
                      className="ce-at-btn ce-at-btn-primary"
                      onClick={() => setGeneratedCount((c) => (c === 4 ? 3 : 4))}
                    >
                      Assemble {generatedCount === 4 ? "Campaign Set" : "Full 4-Format Set"}
                    </button>
                    <span className="ce-at-stamp">
                      <Lock size={11} /> APPROVED HASH #{approvedHash}
                    </span>
                  </div>
                </div>

                <div style={{ display: "flex", gap: 12, flexWrap: "wrap", fontSize: 12, color: "var(--at-muted)" }}>
                  <span>✓ SceneGraph v1.0</span>
                  <span>·</span>
                  <span>✓ Deterministic Reflow</span>
                  <span>·</span>
                  <span>✓ Windows Desktop &amp; Browser</span>
                </div>
              </div>

              {/* Signature Campaign Wall Contact Sheet */}
              <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 22, display: "grid", gap: 14 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <div>
                    <div className="ce-at-serif" style={{ fontSize: 18, fontWeight: 700 }}>The Campaign Wall — Folio #04</div>
                    <div style={{ fontSize: 11.5, color: "var(--at-muted)" }}>Single brief rendered synchronously across feed, story, and widescreen</div>
                  </div>
                  <span className="ce-at-mono" style={{ fontSize: 11, color: "var(--at-accent)" }}>4 FORMATS LOCKED</span>
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
                  {brand.assets.slice(0, generatedCount).map((a) => (
                    <div key={a.id} style={{ display: "grid", gap: 6 }}>
                      <SampleCampaignVisual direction="atelier" asset={a} compact />
                      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 10.5, color: "var(--at-muted)" }}>
                        <span>{a.formatLabel}</span>
                        <span className="ce-at-mono">{a.dimensions}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </section>
          </div>
        )}

        {/* 2. DESKTOP LAUNCHER — Archival Folio Binder */}
        {screen === "launcher" && (
          <div style={{ display: "grid", gridTemplateColumns: "320px 1fr", gap: 28 }}>
            <aside style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 20, display: "grid", gap: 14, alignContent: "start" }}>
              <div className="ce-at-mono" style={{ fontSize: 10.5, color: "var(--at-accent)" }}>DESKTOP FOLIO ARCHIVE · ELECTRON 40</div>
              <div className="ce-at-serif" style={{ fontSize: 22, fontWeight: 700 }}>Local Studio Library</div>
              <p style={{ margin: 0, fontSize: 12.5, lineHeight: 1.5, color: "var(--at-muted)" }}>
                Zero-terminal managed FastAPI sidecar + local SQLite recovery storage. Export deliverables offline cleanly.
              </p>
              <button type="button" className="ce-at-btn ce-at-btn-primary" onClick={() => onSelectScreen("factory")}>
                + New Folio Project
              </button>
              <button type="button" className="ce-at-btn" onClick={() => onSelectScreen("design")}>
                <FolderOpen size={13} style={{ verticalAlign: "middle", marginRight: 6 }} />
                Open `.ceproj` Snapshot
              </button>
              <div className="ce-at-rule" style={{ paddingTop: 12, fontSize: 11.5, color: "var(--at-muted)", display: "grid", gap: 4 }}>
                <div>API Sidecar: <strong>127.0.0.1:18080 (Healthy)</strong></div>
                <div>Storage: <strong>Local SQLite + Exports</strong></div>
                <div>AI Rule Engine: <strong>Active Offline</strong></div>
              </div>
            </aside>

            <section style={{ display: "grid", gap: 16 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                <h2 className="ce-at-serif" style={{ margin: 0, fontSize: 24 }}>Recent Client Folios</h2>
                <span style={{ fontSize: 12, color: "var(--at-muted)" }}>Click any folio to resume exact layer state</span>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
                {brand.assets.slice(0, 2).map((a, idx) => (
                  <div
                    key={a.id}
                    style={{
                      background: "var(--at-card)",
                      border: "1px solid var(--at-line)",
                      padding: 18,
                      display: "grid",
                      gap: 12,
                    }}
                  >
                    <SampleCampaignVisual direction="atelier" asset={a} compact />
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <div>
                        <strong style={{ fontSize: 14 }}>{idx === 0 ? brand.campaignTitle : "Winter Subscription Offer Drop"}</strong>
                        <div style={{ fontSize: 11.5, color: "var(--at-muted)" }}>{brand.brandName} · Updated today</div>
                      </div>
                      <button type="button" className="ce-at-btn" onClick={() => onSelectScreen("design")}>
                        Resume →
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </div>
        )}

        {/* 3. DASHBOARD — Creative Genome + Brand Governance Ledger */}
        {screen === "dashboard" && (
          <div style={{ display: "grid", gap: 24 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "end", flexWrap: "wrap", gap: 12, paddingBottom: 16, borderBottom: "1px solid var(--at-line)" }}>
              <div>
                <div className="ce-at-mono" style={{ fontSize: 11, color: "var(--at-accent)" }}>WORKSPACE: KINTO ROAST STUDIO</div>
                <h1 className="ce-at-serif" style={{ margin: "4px 0 0", fontSize: 32 }}>Creative Ledger &amp; Genome</h1>
              </div>
              <div style={{ display: "flex", gap: 10 }}>
                <button type="button" className="ce-at-btn" onClick={() => onSelectScreen("resources")}>Browse Template Families</button>
                <button type="button" className="ce-at-btn ce-at-btn-primary" onClick={() => onSelectScreen("factory")}>+ Draft New Brief</button>
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16 }}>
              <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 18 }}>
                <div style={{ fontSize: 11, color: "var(--at-muted)" }}>BRAND HEALTH &amp; CONTRAST</div>
                <div className="ce-at-serif" style={{ fontSize: 30, fontWeight: 700, marginTop: 4 }}>98 / 100</div>
                <div style={{ fontSize: 12, color: "var(--at-muted)", marginTop: 6 }}>Primary #C2410C · Ink #171614 (11.4:1 contrast)</div>
              </div>
              <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 18 }}>
                <div style={{ fontSize: 11, color: "var(--at-muted)" }}>VERSION-HASH APPROVALS</div>
                <div className="ce-at-serif" style={{ fontSize: 30, fontWeight: 700, marginTop: 4 }}>3 / 4 Locked</div>
                <div className="ce-at-mono" style={{ fontSize: 11, color: "var(--at-accent)", marginTop: 6 }}>Hash #{approvedHash} verified for ZIP export</div>
              </div>
              <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 18 }}>
                <div style={{ fontSize: 11, color: "var(--at-muted)" }}>CREATIVE GENOME MEMORY</div>
                <div style={{ display: "grid", gap: 4, marginTop: 8 }}>
                  {brand.genomeChips.map((g) => (
                    <span key={g} style={{ fontSize: 11.5, background: "var(--at-card)", border: "1px solid var(--at-line)", padding: "4px 8px" }}>
                      {g}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 14 }}>
              {brand.assets.map((a) => (
                <SampleCampaignVisual key={a.id} direction="atelier" asset={a} compact />
              ))}
            </div>
          </div>
        )}

        {/* 4. DESIGN STUDIO — Minimalist Drafting Board + Specimen Sheet Inspector */}
        {screen === "design" && (
          <div style={{ display: "grid", gridTemplateColumns: "230px 1fr 290px", gap: 18, alignItems: "start" }}>
            <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 14, display: "grid", gap: 8 }}>
              <strong style={{ fontSize: 12 }}><Layers size={13} style={{ verticalAlign: "middle", marginRight: 5 }} />Folio Layers (5)</strong>
              {[
                "Logo · Brand Crest",
                "Kicker · AUTUMN MICRO-LOT",
                "Headline · Serif Display",
                "Hero Plate · Ethiopian Beans",
                "CTA Stamp · Reserve Tin",
              ].map((lyr) => (
                <button
                  key={lyr}
                  type="button"
                  onClick={() => setSelectedLayer(lyr)}
                  style={{
                    textAlign: "left",
                    padding: "7px 9px",
                    border: "1px solid var(--at-line)",
                    background: selectedLayer === lyr ? "var(--at-accent)" : "var(--at-card)",
                    color: selectedLayer === lyr ? "#fff" : "var(--at-ink)",
                    fontSize: 11.5,
                    cursor: "pointer",
                  }}
                >
                  {lyr}
                </button>
              ))}
            </div>

            <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 20, display: "grid", gap: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                <div style={{ display: "flex", gap: 6 }}>
                  {(["1:1", "4:5", "9:16", "16:9"] as const).map((ar) => (
                    <button
                      key={ar}
                      type="button"
                      className={activeAspect === ar ? "ce-at-btn ce-at-btn-primary" : "ce-at-btn"}
                      style={{ padding: "5px 10px", fontSize: 11 }}
                      onClick={() => setActiveAspect(ar)}
                    >
                      Reflow {ar}
                    </button>
                  ))}
                </div>
                <span className="ce-at-stamp">QualityGate 100/100</span>
              </div>

              <div
                style={{
                  maxWidth: activeAspect === "9:16" ? 320 : activeAspect === "4:5" ? 390 : 540,
                  margin: "0 auto",
                  width: "100%",
                  border: "1px dashed var(--at-accent)",
                  padding: 16,
                  background: "var(--at-bg)",
                }}
              >
                <SampleCampaignVisual
                  direction="atelier"
                  asset={{
                    ...brand.assets[0],
                    formatLabel: `${activeAspect} Adaptive Canvas`,
                  }}
                />
              </div>
            </div>

            <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 16, display: "grid", gap: 12 }}>
              <div style={{ fontSize: 11, color: "var(--at-muted)" }}>SPECIMEN INSPECTOR</div>
              <strong style={{ fontSize: 13 }}>{selectedLayer}</strong>
              <div style={{ fontSize: 12, display: "grid", gap: 6 }}>
                <div>Canvas Aspect: <strong className="ce-at-mono">{activeAspect}</strong></div>
                <div>Typography Token: <strong>$dna.font.serifDisplay</strong></div>
                <div>Contrast Ratio: <strong className="ce-at-mono">11.4:1 (PASS)</strong></div>
              </div>
              <div className="ce-at-rule" style={{ paddingTop: 10, display: "grid", gap: 8 }}>
                <button
                  type="button"
                  className="ce-at-btn ce-at-btn-primary"
                  onClick={() => setApprovedHash((h) => (h === "7c91f4a2" ? "9e42b108" : "7c91f4a2"))}
                >
                  Approve &amp; Lock Version Hash
                </button>
                <div className="ce-at-mono" style={{ fontSize: 10.5, color: "var(--at-muted)" }}>
                  Locked SHA: #{approvedHash}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* 5. VIDEO STUDIO — Screening Room & Editorial Timeline */}
        {screen === "video" && (
          <div style={{ display: "grid", gap: 18 }}>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 320px", gap: 18 }}>
              <div style={{ background: "var(--at-studio-dark)", color: "#faf7f2", padding: 20, border: "1px solid var(--at-line)", display: "grid", gap: 12 }}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5 }}>
                  <span>SCREENING ROOM · 9:16 REEL PREVIEW</span>
                  <span className="ce-at-mono">t = {playheadSec.toFixed(1)}s / 15.0s · FFmpeg VP9</span>
                </div>
                <div style={{ maxWidth: 420, margin: "0 auto", width: "100%" }}>
                  <SampleCampaignVisual direction="atelier" asset={brand.assets[1]} />
                </div>
                <div style={{ padding: "6px 12px", background: "#2b2723", textAlign: "center", fontSize: 13 }}>
                  Caption Preview ({captionStyle}): <strong style={{ color: "#fb923c" }}>Washed Highland Arabica — Roasted Fresh</strong>
                </div>
              </div>

              <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 16, display: "grid", gap: 12, alignContent: "start" }}>
                <strong style={{ fontSize: 14 }}><Film size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />Caption &amp; Sound Controls</strong>
                <label style={{ fontSize: 11.5, color: "var(--at-muted)" }}>Caption Treatment</label>
                {["Clean Editorial Pill", "Word-by-Word Accent", "Lower-Third Monograph"].map((st) => (
                  <button
                    key={st}
                    type="button"
                    className={captionStyle === st ? "ce-at-btn ce-at-btn-primary" : "ce-at-btn"}
                    style={{ textAlign: "left", padding: "7px 10px" }}
                    onClick={() => setCaptionStyle(st)}
                  >
                    {st}
                  </button>
                ))}
                <label style={{ fontSize: 11.5, color: "var(--at-muted)", marginTop: 6 }}>Playhead Scrub ({playheadSec.toFixed(1)}s)</label>
                <input type="range" min={0} max={15} step={0.2} value={playheadSec} onChange={(e) => setPlayheadSec(Number(e.target.value))} />
                <button type="button" className="ce-at-btn"><Play size={12} style={{ verticalAlign: "middle", marginRight: 6 }} />Export WebM + `.srt`</button>
              </div>
            </div>

            <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 14, display: "grid", gap: 8 }}>
              <div className="ce-at-mono" style={{ fontSize: 11 }}>MULTI-TRACK CUT SHEET</div>
              <div style={{ display: "grid", gap: 6, fontSize: 11.5 }}>
                <div style={{ padding: "8px 10px", background: "var(--at-card)", borderLeft: "4px solid var(--at-accent)" }}>
                  V1 Video Track: Pour-Over Macro Cut 01 (0.0s–6.5s) · Crossfade · Roasting Drum Cut 02 (6.5s–15.0s)
                </div>
                <div style={{ padding: "8px 10px", background: "var(--at-card)", borderLeft: "4px solid #78716c" }}>
                  A1 Audio Stem (WaveSurfer WAV): Warm Ambient Pad Bed (-6 dB, 80 Hz HPF)
                </div>
              </div>
            </div>
          </div>
        )}

        {/* 6. RESOURCE LIBRARY — Curated Folio Plates, Campaign Families & Presets */}
        {screen === "resources" && (
          <div style={{ display: "grid", gap: 18 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
              <h2 className="ce-at-serif" style={{ margin: 0, fontSize: 28 }}>Campaign Families, Stock Plates &amp; Effects</h2>
              <div style={{ display: "flex", gap: 6 }}>
                {(["All", "Campaign Families", "Stock Plates", "Effects"] as const).map((f) => (
                  <button
                    key={f}
                    type="button"
                    className={resourceFilter === f ? "ce-at-btn ce-at-btn-primary" : "ce-at-btn"}
                    onClick={() => setResourceFilter(f)}
                  >
                    {f}
                  </button>
                ))}
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16 }}>
              {[
                { name: "Launch Week Family (4 Formats)", cat: "Campaign Families", meta: "Clean Editorial · 1:1 / 9:16 / 16:9 / 4:5" },
                { name: "Teach in 30 Seconds", cat: "Campaign Families", meta: "Education · Hook Reel + Carousel + Thumb" },
                { name: "Arctic Architectural Grid", cat: "Stock Plates", meta: "Clean-Room CC0 PNG · 1080×1080" },
                { name: "Warm Copper Editorial Horizon", cat: "Stock Plates", meta: "Clean-Room CC0 PNG · 1080×1350" },
                { name: "Warm Analog Pad Bed (WAV)", cat: "Stock Plates", meta: "44.1 kHz Stereo · Royalty-Free Stem" },
                { name: "Cinema LUT + Grain Preset", cat: "Effects", meta: "OpenCV Deterministic Grade" },
              ]
                .filter((x) => resourceFilter === "All" || x.cat === resourceFilter)
                .map((item) => (
                  <div key={item.name} style={{ background: "var(--at-card)", border: "1px solid var(--at-line)", padding: 16, display: "grid", gap: 8 }}>
                    <span className="ce-at-mono" style={{ fontSize: 10, color: "var(--at-accent)" }}>{item.cat}</span>
                    <strong className="ce-at-serif" style={{ fontSize: 17 }}>{item.name}</strong>
                    <div style={{ fontSize: 12, color: "var(--at-muted)" }}>{item.meta}</div>
                    <button type="button" className="ce-at-btn" onClick={() => onSelectScreen("design")}>
                      Apply with Brand DNA
                    </button>
                  </div>
                ))}
            </div>
          </div>
        )}

        {/* 7. CAMPAIGN FACTORY — Editorial Production Wall & Approval Manifest */}
        {screen === "factory" && (
          <div style={{ display: "grid", gap: 20 }}>
            <div style={{ background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 18, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
              <div>
                <div className="ce-at-mono" style={{ fontSize: 11, color: "var(--at-accent)" }}>ONE-CLICK CAMPAIGN FACTORY · VERSION LOCKED</div>
                <strong className="ce-at-serif" style={{ fontSize: 22 }}>{brand.campaignTitle}</strong>
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                <button type="button" className="ce-at-btn" onClick={() => setApprovedHash("a81d0f9c")}>
                  <Check size={13} style={{ verticalAlign: "middle", marginRight: 4 }} />Approve All Valid
                </button>
                <button type="button" className="ce-at-btn ce-at-btn-primary">Export Manifest ZIP</button>
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 14 }}>
              {brand.assets.map((a) => (
                <div key={a.id} style={{ display: "grid", gap: 8 }}>
                  <SampleCampaignVisual direction="atelier" asset={{ ...a, hash: approvedHash, status: "approved" }} compact />
                  <div style={{ fontSize: 11, color: "var(--at-muted)", display: "flex", justifyContent: "space-between" }}>
                    <span>{a.contrastScore}</span>
                    <button type="button" className="ce-at-btn" style={{ padding: "2px 8px", fontSize: 10.5 }} onClick={() => onSelectScreen("design")}>Edit</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 8. AI ASSISTANT — Editorial Desk Co-Pilot with Explicit Confirmation Gate */}
        {screen === "assistant" && (
          <div style={{ maxWidth: 820, margin: "0 auto", background: "var(--at-surface)", border: "1px solid var(--at-line)", padding: 24, display: "grid", gap: 16 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <div className="ce-at-mono" style={{ fontSize: 11, color: "var(--at-accent)" }}>RULE-BOUNDED CREATIVE ASSISTANT · OPTIONAL OLLAMA / GEMINI</div>
                <h2 className="ce-at-serif" style={{ margin: "4px 0 0", fontSize: 24 }}>Editorial Co-Pilot</h2>
              </div>
              <Palette size={18} />
            </div>

            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              {["Check BrandDNA contrast", "Reflow active folio to 9:16", "Draft 3 roast launch hooks"].map((q) => (
                <button key={q} type="button" className="ce-at-btn" style={{ fontSize: 11.5 }} onClick={() => handleAiSend(q)}>
                  <Sparkles size={11} style={{ verticalAlign: "middle", marginRight: 4 }} />{q}
                </button>
              ))}
            </div>

            <div style={{ display: "grid", gap: 10, maxHeight: 280, overflowY: "auto" }}>
              {aiMessages.map((m, idx) => (
                <div
                  key={idx}
                  style={{
                    padding: 12,
                    background: "var(--at-card)",
                    border: "1px solid var(--at-line)",
                    borderLeft: m.role === "assistant" ? "3px solid var(--at-accent)" : "3px solid var(--at-ink)",
                    fontSize: 13,
                  }}
                >
                  <div className="ce-at-mono" style={{ fontSize: 10, color: "var(--at-muted)", marginBottom: 4 }}>{m.role.toUpperCase()}</div>
                  <div>{m.text}</div>
                  {m.needsConfirm && (
                    <button
                      type="button"
                      className="ce-at-btn ce-at-btn-primary"
                      style={{ marginTop: 8, padding: "5px 10px", fontSize: 11 }}
                      onClick={() =>
                        setAiMessages((prev) => [
                          ...prev,
                          { role: "assistant", text: "Executed cleanly. New SceneRevision saved with BrandDNA validation PASS." },
                        ])
                      }
                    >
                      Confirm Workspace Mutation
                    </button>
                  )}
                </div>
              ))}
            </div>

            <div style={{ display: "flex", gap: 8 }}>
              <input
                value={aiInput}
                onChange={(e) => setAiInput(e.target.value)}
                placeholder="Ask Editorial Co-Pilot to reflow, check BrandDNA, or generate hooks..."
                style={{ flex: 1, padding: 10, background: "var(--at-card)", color: "var(--at-ink)", border: "1px solid var(--at-line)", fontSize: 13 }}
              />
              <button type="button" className="ce-at-btn ce-at-btn-primary" onClick={() => handleAiSend(aiInput)}>
                <FileText size={13} style={{ verticalAlign: "middle", marginRight: 4 }} />Send
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
