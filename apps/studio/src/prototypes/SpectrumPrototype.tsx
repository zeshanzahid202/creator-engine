import React, { useState } from "react";
import {
  Bot,
  CheckCircle2,
  Compass,
  Film,
  Layers,
  LayoutGrid,
  Palette,
  Rocket,
  Sparkles,
  SunMoon,
  Wand2,
} from "lucide-react";
import {
  PrototypeScreen,
  PROTOTYPE_SCREEN_LIST,
  SAMPLE_CAMPAIGNS,
  SampleCampaignVisual,
} from "./prototypeArtwork";

export function SpectrumPrototype({
  screen,
  onSelectScreen,
}: {
  screen: PrototypeScreen;
  onSelectScreen: (s: PrototypeScreen) => void;
}): React.ReactElement {
  const brand = SAMPLE_CAMPAIGNS.spectrum;
  const [mode, setMode] = useState<"light" | "dark">("light");
  const [heroPrompt, setHeroPrompt] = useState(brand.briefPrompt);
  const [selectedAspect, setSelectedAspect] = useState<"9:16" | "1:1" | "4:5" | "16:9">("9:16");
  const [motionPreset, setMotionPreset] = useState("Spring Pop");
  const [captionTheme, setCaptionTheme] = useState("Coral Kinetic Word");
  const [approvedStamp, setApprovedStamp] = useState("9f2a604c");
  const [chatLog, setChatLog] = useState<Array<{ role: "user" | "assistant"; text: string; pending?: boolean }>>([
    {
      role: "assistant",
      text: "Hey! Ready to remix Solara Mobility across all 15 studios. Pick a quick spark or ask to reflow, generate copy, or validate BrandDNA.",
    },
  ]);
  const [chatInput, setChatInput] = useState("");

  const sendSpark = (txt: string) => {
    const clean = txt.trim();
    if (!clean) return;
    setChatLog((prev) => [
      ...prev,
      { role: "user", text: clean },
      {
        role: "assistant",
        text: `Planned "${clean}" across Solara Mobility (${selectedAspect}, ${motionPreset}). Approve mutation to lock SceneGraph revision?`,
        pending: true,
      },
    ]);
    setChatInput("");
  };

  return (
    <div className="ce-proto-spectrum" data-mode={mode}>
      {/* SPECTRUM FLOATING CAPSULE HEADER — Zero Fixed Left Sidebar */}
      <div style={{ maxWidth: 1360, margin: "0 auto", padding: "18px 24px 0" }}>
        <header
          className="ce-sp-card"
          style={{
            padding: "10px 18px",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: 10,
            borderRadius: 999,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <span
              style={{
                width: 30,
                height: 30,
                borderRadius: "50%",
                background: "linear-gradient(135deg, #FF4A1F, #FF5A36)",
                color: "#fff",
                display: "grid",
                placeItems: "center",
                fontWeight: 900,
                fontSize: 13,
              }}
            >
              S
            </span>
            <div>
              <strong style={{ fontSize: 14 }}>Creator Engine</strong>
              <span style={{ fontSize: 11, color: "var(--sp-blue)", fontWeight: 700, marginLeft: 8 }}>SPECTRUM ECOSYSTEM</span>
            </div>
          </div>

          <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
            <button type="button" className="ce-sp-btn" onClick={() => setMode((m) => (m === "light" ? "dark" : "light"))}>
              <SunMoon size={13} style={{ verticalAlign: "middle", marginRight: 5 }} />
              {mode === "light" ? "Obsidian" : "Daylight"}
            </button>
            <button type="button" className="ce-sp-btn ce-sp-btn-blue" onClick={() => onSelectScreen("factory")}>
              <Rocket size={13} style={{ verticalAlign: "middle", marginRight: 5 }} />Create Campaign Set
            </button>
          </div>
        </header>
      </div>

      {/* WORKSPACE BODY */}
      <main style={{ maxWidth: 1360, margin: "24px auto 0", padding: "0 24px" }}>
        {/* 1. WEBSITE HOMEPAGE — Centered Prompt Bar + Staggered Bento Campaign Wall */}
        {screen === "website" && (
          <div style={{ display: "grid", gap: 28 }}>
            <section style={{ textAlign: "center", maxWidth: 820, margin: "8px auto 0", display: "grid", gap: 16 }}>
              <div style={{ justifySelf: "center", padding: "5px 14px", borderRadius: 999, background: "rgba(255, 74, 31,0.1)", color: "var(--sp-blue)", fontSize: 12, fontWeight: 700 }}>
                15 Creative Studios · Brand DNA + Campaign Wall · Windows &amp; Web
              </div>
              <h1 style={{ margin: 0, fontSize: 50, lineHeight: 1.06, letterSpacing: "-0.03em", fontWeight: 900 }}>
                One brief. <span style={{ color: "var(--sp-blue)" }}>Every format,</span>{" "}
                <span style={{ color: "var(--sp-coral)" }}>instantly on-brand.</span>
              </h1>
              <p style={{ margin: 0, fontSize: 16, lineHeight: 1.55, color: "var(--sp-muted)" }}>
                Type one campaign goal, let Brand DNA govern every design layer, remix templates and audio stems, and ship
                a hash-approved multi-channel pack.
              </p>

              {/* Floating Capsule Prompt Bar */}
              <div
                className="ce-sp-card"
                style={{ padding: 10, borderRadius: 999, display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}
              >
                <input
                  value={heroPrompt}
                  onChange={(e) => setHeroPrompt(e.target.value)}
                  style={{
                    flex: 1,
                    minWidth: 240,
                    border: "none",
                    outline: "none",
                    background: "transparent",
                    color: "var(--sp-ink)",
                    padding: "8px 14px",
                    fontSize: 13.5,
                  }}
                />
                <button type="button" className="ce-sp-btn ce-sp-btn-coral" onClick={() => onSelectScreen("factory")}>
                  <Sparkles size={13} style={{ verticalAlign: "middle", marginRight: 5 }} />Generate Campaign Wall
                </button>
              </div>
            </section>

            {/* Asymmetric Bento Campaign Wall */}
            <section style={{ display: "grid", gridTemplateColumns: "1.25fr 1fr 1fr 1fr", gap: 16, alignItems: "stretch" }}>
              {brand.assets.map((a, idx) => (
                <div key={a.id} className="ce-sp-card" style={{ padding: 14, display: "grid", gap: 10, transform: idx % 2 === 1 ? "translateY(10px)" : "none" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, fontWeight: 700 }}>
                    <span>{a.formatLabel}</span>
                    <span style={{ color: "var(--sp-blue)" }}>{a.dimensions}</span>
                  </div>
                  <SampleCampaignVisual direction="spectrum" asset={a} compact />
                </div>
              ))}
            </section>
          </div>
        )}

        {/* 2. DESKTOP LAUNCHER — Spatial App Board */}
        {screen === "launcher" && (
          <div style={{ display: "grid", gap: 20 }}>
            <div className="ce-sp-card" style={{ padding: 24, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 16 }}>
              <div>
                <div style={{ fontSize: 12, fontWeight: 700, color: "var(--sp-coral)" }}>CREATOR ENGINE DESKTOP · LOCAL SQLITE SIDECAR ACTIVE</div>
                <h2 style={{ margin: "4px 0", fontSize: 28, fontWeight: 900 }}>Welcome back to Solara Studio</h2>
                <div style={{ fontSize: 13, color: "var(--sp-muted)" }}>Offline creative engines active · Instant crash recovery snapshots enabled</div>
              </div>
              <div style={{ display: "flex", gap: 10 }}>
                <button type="button" className="ce-sp-btn" onClick={() => onSelectScreen("design")}>Open `.ceproj`</button>
                <button type="button" className="ce-sp-btn ce-sp-btn-blue" onClick={() => onSelectScreen("factory")}>+ New Bento Campaign</button>
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16 }}>
              {brand.assets.map((a) => (
                <div key={a.id} className="ce-sp-card" style={{ padding: 14, display: "grid", gap: 10, cursor: "pointer" }} onClick={() => onSelectScreen("design")}>
                  <SampleCampaignVisual direction="spectrum" asset={a} compact />
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, fontWeight: 700 }}>
                    <span>{a.formatLabel}</span>
                    <span style={{ color: "var(--sp-blue)" }}>Launch →</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 3. DASHBOARD — Creative Genome Remix Hub */}
        {screen === "dashboard" && (
          <div style={{ display: "grid", gap: 20 }}>
            <div style={{ display: "grid", gridTemplateColumns: "1.4fr 1fr", gap: 18 }}>
              <div className="ce-sp-card" style={{ padding: 22, display: "grid", gap: 12 }}>
                <div style={{ fontSize: 12, fontWeight: 800, color: "var(--sp-blue)" }}>CREATIVE GENOME · LEARNED FROM APPROVED WORK</div>
                <h2 style={{ margin: 0, fontSize: 26, fontWeight: 900 }}>Solara Mobility Pattern Chips</h2>
                <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                  {brand.genomeChips.map((chip) => (
                    <span
                      key={chip}
                      style={{
                        padding: "7px 14px",
                        borderRadius: 999,
                        background: "rgba(255, 74, 31,0.1)",
                        color: "var(--sp-blue)",
                        fontSize: 12,
                        fontWeight: 700,
                      }}
                    >
                      ✦ {chip}
                    </span>
                  ))}
                </div>
                <div style={{ display: "flex", gap: 8, marginTop: 4 }}>
                  <button type="button" className="ce-sp-btn ce-sp-btn-coral" onClick={() => onSelectScreen("factory")}>Apply Genome to Brief</button>
                  <button type="button" className="ce-sp-btn" onClick={() => onSelectScreen("resources")}>Browse Stock &amp; Families</button>
                </div>
              </div>

              <div className="ce-sp-card" style={{ padding: 22, display: "grid", gap: 10 }}>
                <div style={{ fontSize: 12, fontWeight: 800, color: "var(--sp-coral)" }}>APPROVAL &amp; QUALITY METRICS</div>
                <div style={{ fontSize: 34, fontWeight: 900 }}>100 / 100</div>
                <div style={{ fontSize: 13, color: "var(--sp-muted)" }}>
                  Approved Lock: <strong>#{approvedStamp}</strong> · 3 of 4 campaign assets ready for instant ZIP export.
                </div>
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 14 }}>
              {brand.assets.map((a) => (
                <SampleCampaignVisual key={a.id} direction="spectrum" asset={a} compact />
              ))}
            </div>
          </div>
        )}

        {/* 4. DESIGN STUDIO — Edge-to-Edge Spatial Canvas + Floating Tool Pills */}
        {screen === "design" && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 320px", gap: 18, alignItems: "start" }}>
            <div className="ce-sp-card" style={{ padding: 22, display: "grid", gap: 16 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                <div style={{ display: "flex", gap: 6 }}>
                  {(["9:16", "1:1", "4:5", "16:9"] as const).map((r) => (
                    <button
                      key={r}
                      type="button"
                      className={selectedAspect === r ? "ce-sp-btn ce-sp-btn-blue" : "ce-sp-btn"}
                      style={{ padding: "6px 12px" }}
                      onClick={() => setSelectedAspect(r)}
                    >
                      {r}
                    </button>
                  ))}
                </div>
                <span style={{ padding: "5px 12px", borderRadius: 999, background: "rgba(16,185,129,0.14)", color: "#10B981", fontSize: 11.5, fontWeight: 800 }}>
                  QualityGate 100/100
                </span>
              </div>

              <div style={{ maxWidth: selectedAspect === "9:16" ? 330 : 520, margin: "0 auto", width: "100%" }}>
                <SampleCampaignVisual direction="spectrum" asset={{ ...brand.assets[0], formatLabel: selectedAspect }} />
              </div>
            </div>

            <div className="ce-sp-card" style={{ padding: 18, display: "grid", gap: 14 }}>
              <strong style={{ fontSize: 14 }}><Layers size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />Floating Remix Inspector</strong>
              <div style={{ display: "grid", gap: 6 }}>
                <span style={{ fontSize: 11.5, color: "var(--sp-muted)" }}>Active Format: <strong>{selectedAspect}</strong></span>
                <span style={{ fontSize: 11.5, color: "var(--sp-muted)" }}>Motion Curve: <strong>{motionPreset}</strong></span>
                <span style={{ fontSize: 11.5, color: "var(--sp-muted)" }}>Contrast Check: <strong>8.9:1 AAA</strong></span>
              </div>
              <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                {["Spring Pop", "Elastic CTA", "Slide Reveal"].map((m) => (
                  <button key={m} type="button" className={motionPreset === m ? "ce-sp-btn ce-sp-btn-coral" : "ce-sp-btn"} style={{ padding: "5px 10px", fontSize: 11 }} onClick={() => setMotionPreset(m)}>
                    {m}
                  </button>
                ))}
              </div>
              <button type="button" className="ce-sp-btn ce-sp-btn-blue" onClick={() => setApprovedStamp((s) => (s === "9f2a604c" ? "44d19be2" : "9f2a604c"))}>
                Approve &amp; Stamp #{approvedStamp}
              </button>
            </div>
          </div>
        )}

        {/* 5. VIDEO STUDIO — Card-Based Kinetic Reel & Caption Styles */}
        {screen === "video" && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: 18 }}>
            <div className="ce-sp-card" style={{ padding: 20, display: "grid", gap: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong><Film size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />Kinetic Scene Sequencer · {motionPreset}</strong>
                <span style={{ fontSize: 12, color: "var(--sp-coral)", fontWeight: 700 }}>{captionTheme}</span>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                <SampleCampaignVisual direction="spectrum" asset={brand.assets[0]} compact />
                <SampleCampaignVisual direction="spectrum" asset={brand.assets[2]} compact />
              </div>
              <div style={{ padding: 12, borderRadius: 12, background: "rgba(255, 74, 31,0.08)", fontSize: 12, fontWeight: 600 }}>
                WaveSurfer Beat Grid: Peak Sync 124 BPM · Sub-Bass Transition Riser + Crossfade Ready
              </div>
            </div>

            <div className="ce-sp-card" style={{ padding: 18, display: "grid", gap: 10, alignContent: "start" }}>
              <strong style={{ fontSize: 14 }}>Caption &amp; Animation Presets</strong>
              {["Coral Kinetic Word", "Ultramarine Pill", "Bold Outline Hook"].map((ct) => (
                <button key={ct} type="button" className={captionTheme === ct ? "ce-sp-btn ce-sp-btn-blue" : "ce-sp-btn"} style={{ textAlign: "left" }} onClick={() => setCaptionTheme(ct)}>
                  {ct}
                </button>
              ))}
              <button type="button" className="ce-sp-btn ce-sp-btn-coral" style={{ marginTop: 8 }}>Export Vertical MP4 / WebM</button>
            </div>
          </div>
        )}

        {/* 6. RESOURCE LIBRARY — Tactile Stacks, Stock & Effects */}
        {screen === "resources" && (
          <div style={{ display: "grid", gap: 18 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <h2 style={{ margin: 0, fontSize: 26, fontWeight: 900 }}>Tactile Template Families &amp; Stock Library</h2>
              <span style={{ fontSize: 12.5, color: "var(--sp-blue)", fontWeight: 700 }}>12 Campaign Families · 10 CC0 Stock Assets · Image LUTs</span>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16 }}>
              {[
                { badge: "FAMILY", title: "Before / After Drop", desc: "Fitness & mobility reel + square + story trio" },
                { badge: "FAMILY", title: "Product Spotlight Grid", desc: "E-commerce multi-slide carousel + CTA" },
                { badge: "STOCK PNG", title: "Electric Cobalt Mesh", desc: "1280×720 CC0 clean-room backdrop" },
                { badge: "STOCK SVG", title: "Cobalt Verified Seal", desc: "Resolution-independent vector stamp" },
                { badge: "LUT FX", title: "Cobalt Duotone Grade", desc: "Split-tone OpenCV filter preset" },
                { badge: "AUDIO STEM", title: "Brand Launch Chime", desc: "44.1kHz stereo intro SFX" },
              ].map((r) => (
                <div key={r.title} className="ce-sp-card" style={{ padding: 18, display: "grid", gap: 8 }}>
                  <span style={{ fontSize: 10.5, fontWeight: 800, color: "var(--sp-coral)" }}>{r.badge}</span>
                  <strong style={{ fontSize: 16 }}>{r.title}</strong>
                  <div style={{ fontSize: 12.5, color: "var(--sp-muted)" }}>{r.desc}</div>
                  <button type="button" className="ce-sp-btn ce-sp-btn-blue" onClick={() => onSelectScreen("design")}>
                    Use in Studio
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 7. CAMPAIGN FACTORY — Interactive Staggered Campaign Wall */}
        {screen === "factory" && (
          <div style={{ display: "grid", gap: 18 }}>
            <div className="ce-sp-card" style={{ padding: 20, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
              <div>
                <div style={{ fontSize: 11.5, fontWeight: 800, color: "var(--sp-blue)" }}>CAMPAIGN FACTORY WALL</div>
                <strong style={{ fontSize: 22 }}>{brand.campaignTitle}</strong>
              </div>
              <button type="button" className="ce-sp-btn ce-sp-btn-coral" onClick={() => setApprovedStamp("71fc3b88")}>
                <CheckCircle2 size={13} style={{ verticalAlign: "middle", marginRight: 5 }} />Approve Full Family &amp; Export ZIP
              </button>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 14 }}>
              {brand.assets.map((a) => (
                <SampleCampaignVisual key={a.id} direction="spectrum" asset={{ ...a, status: "approved", hash: approvedStamp }} compact />
              ))}
            </div>
          </div>
        )}

        {/* 8. AI ASSISTANT — Expressive Floating Co-Pilot */}
        {screen === "assistant" && (
          <div className="ce-sp-card" style={{ maxWidth: 840, margin: "0 auto", padding: 24, display: "grid", gap: 14 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <span style={{ padding: 8, borderRadius: "50%", background: "var(--sp-blue)", color: "#fff" }}><Bot size={18} /></span>
              <div>
                <strong style={{ fontSize: 17 }}>Spectrum Spatial Co-Pilot</strong>
                <div style={{ fontSize: 12, color: "var(--sp-muted)" }}>Rule-bounded workflow execution + optional Ollama / Gemini</div>
              </div>
            </div>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              {["Remix Solara to 4:5 carousel", "Audit contrast & CTA pill", "Draft spring commute captions"].map((sp) => (
                <button key={sp} type="button" className="ce-sp-btn" style={{ fontSize: 11.5 }} onClick={() => sendSpark(sp)}>
                  <Wand2 size={11} style={{ verticalAlign: "middle", marginRight: 4 }} />{sp}
                </button>
              ))}
            </div>
            <div style={{ display: "grid", gap: 8 }}>
              {chatLog.map((c, idx) => (
                <div
                  key={idx}
                  style={{
                    padding: 12,
                    borderRadius: 12,
                    background: c.role === "assistant" ? "rgba(255, 74, 31,0.08)" : "rgba(255,90,54,0.1)",
                    fontSize: 13,
                  }}
                >
                  <div>{c.text}</div>
                  {c.pending && (
                    <button
                      type="button"
                      className="ce-sp-btn ce-sp-btn-blue"
                      style={{ marginTop: 8, padding: "5px 12px", fontSize: 11 }}
                      onClick={() => setChatLog((p) => [...p, { role: "assistant", text: "Done! New revision & ZIP export pack ready." }])}
                    >
                      Approve Mutation
                    </button>
                  )}
                </div>
              ))}
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <input
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                placeholder="Ask Spectrum Co-Pilot to build, remix, or audit..."
                style={{ flex: 1, padding: "10px 14px", borderRadius: 999, border: "1px solid var(--sp-line)", background: "transparent", color: "var(--sp-ink)" }}
              />
              <button type="button" className="ce-sp-btn ce-sp-btn-coral" onClick={() => sendSpark(chatInput)}>Send</button>
            </div>
          </div>
        )}
      </main>

      {/* SIGNATURE FLOATING BOTTOM TOOL DOCK — Unique to SPECTRUM */}
      <nav aria-label="Spectrum Spatial Dock" className="ce-sp-dock">
        {PROTOTYPE_SCREEN_LIST.map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => onSelectScreen(item.id)}
            style={{
              padding: "7px 13px",
              borderRadius: 999,
              border: "none",
              background: screen === item.id ? "#FF4A1F" : "transparent",
              color: screen === item.id ? "#FFFFFF" : "#E7DCC8",
              fontSize: 11.5,
              fontWeight: 700,
              cursor: "pointer",
              display: "inline-flex",
              alignItems: "center",
              gap: 5,
            }}
          >
            {item.id === "website" && <Compass size={12} />}
            {item.id === "design" && <Palette size={12} />}
            {item.id === "video" && <Film size={12} />}
            {item.id === "resources" && <LayoutGrid size={12} />}
            {item.id === "factory" && <Rocket size={12} />}
            {item.label}
          </button>
        ))}
      </nav>
    </div>
  );
}
