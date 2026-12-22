import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Download, ExternalLink } from "lucide-react";
import {
  HONEST_LIMITS,
  REAL_METRICS,
  SAMPLE_CAMPAIGN_WALL,
  SHOWCASE_GROUPS,
  STUDIO_MODULES,
  STUDIO_WEB_URL,
  WORKFLOW_CHECKPOINTS,
} from "../data/productFacts.js";

const RAIL_ITEMS_LEFT = [
  "SCENEGRAPH v1.0",
  "BRANDDNA v1.0",
  "QUALITYGATE",
  "LOCAL SQLITE",
  "PORTABLE .CEPROJ",
  "FASTAPI v1",
  "ELECTRON x64",
];

const RAIL_ITEMS_RIGHT = [
  "224 ENDPOINTS",
  "16 MODULES + LAUNCHER",
  "TYPESCRIPT SDK",
  "PYTHON SDK",
  "WAVESURFER WAV",
  "FFMPEG TIMELINE",
  "ZERO FAKE METRICS",
];

export function Home() {
  const [activeGroup, setActiveGroup] = useState(0);
  const stepRefs = useRef([]);

  useEffect(() => {
    if (typeof IntersectionObserver === "undefined") return;
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            const idx = Number(entry.target.getAttribute("data-group-idx"));
            if (!Number.isNaN(idx)) setActiveGroup(idx);
          }
        }
      },
      { rootMargin: "-35% 0px -45% 0px", threshold: 0.1 }
    );
    stepRefs.current.forEach((el) => {
      if (el) observer.observe(el);
    });
    return () => observer.disconnect();
  }, []);

  const currentStage = SHOWCASE_GROUPS[activeGroup] || SHOWCASE_GROUPS[0];
  const progressPct = ((activeGroup + 1) / SHOWCASE_GROUPS.length) * 100;

  return (
    <div className="dw-page">
      {/* ===== 1. BLACK-GRADIENT STRIKING HERO WITH VERTICAL RAILS ===== */}
      <section className="dw-hero" aria-label="Creator Engine Hero">
        <div className="dw-hero-grain" aria-hidden="true" />

        {/* Left vertical scrolling rail (UP) */}
        <div className="dw-rail dw-rail-up" aria-hidden="true">
          <div className="dw-rail-track">
            {[...RAIL_ITEMS_LEFT, ...RAIL_ITEMS_LEFT].map((txt, idx) => (
              <span key={idx}>
                {txt} <span className="dw-rail-dot">◆</span>
              </span>
            ))}
          </div>
        </div>

        {/* Center Hero */}
        <div className="dw-hero-main">
          <div>
            <div className="dw-eyebrow-row">
              <span className="dw-tag dw-tag-accent">Local-First Creative OS</span>
              <span className="dw-tag">v1.1.0-RC.3 · Unsigned RC</span>
              <span className="dw-tag">13 Working · 4 Partial · 0 Broken</span>
            </div>

            <h1 className="dw-hero-h1">
              <span>CREATOR </span>
              <br />
              <span className="dw-outline">EDITORIAL </span>
              <br />
              <span>BUILT TO </span>
              <span className="dw-vermilion">OWN.</span>
            </h1>

            <p className="dw-hero-lead">
              A local-first studio uniting Project Launcher and 16 creative modules over FastAPI,
              SQLite, React, and Electron. Portable <code className="font-mono">.ceproj</code>{" "}
              bundles, QualityGate governance, TypeScript &amp; Python SDKs — zero mandatory cloud
              lock-in.
            </p>

            <div className="dw-cta-row">
              <Link to="/download" className="dw-btn dw-btn-primary">
                <Download className="w-4 h-4" />
                <span>Desktop Package (RC)</span>
              </Link>
              <a href={STUDIO_WEB_URL} className="dw-btn dw-btn-dark-ghost">
                <span>Launch Local Studio</span>
                <ArrowRight className="w-4 h-4" />
              </a>
            </div>

            <div className="dw-fact-strip">
              {REAL_METRICS.map((m) => (
                <div key={m.label}>
                  <div className="dw-fact-num">{m.value}</div>
                  <div className="dw-fact-lbl">{m.label}</div>
                  <div className="dw-fact-sub">{m.detail}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Arch-shaped hero imagery + REC / timecode */}
          <div className="dw-arch-col">
            <div className="dw-arch-shell">
              <div className="dw-arch-graphic">
                <svg width="160" height="160" viewBox="0 0 160 160" aria-hidden="true">
                  <circle cx="80" cy="80" r="68" fill="none" stroke="#3A322A" strokeWidth="1" />
                  <circle cx="80" cy="80" r="48" fill="none" stroke="#FF4A1F" strokeWidth="1.5" strokeDasharray="6 6" />
                  <circle cx="80" cy="80" r="18" fill="#FF4A1F" />
                  <line x1="80" y1="6" x2="80" y2="154" stroke="#3A322A" strokeWidth="1" />
                  <line x1="6" y1="80" x2="154" y2="80" stroke="#3A322A" strokeWidth="1" />
                </svg>
                <div style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, letterSpacing: "0.14em", color: "#E7DCC8", textTransform: "uppercase" }}>
                  FRAME 00A · SCENEGRAPH + BRANDDNA
                </div>
                <div style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 22, fontWeight: 700, color: "#F4EEE3", lineHeight: 1.08 }}>
                  One Local Graph.<br />Every Output Audited.
                </div>
              </div>
            </div>
            <div className="dw-arch-foot">
              <span className="dw-rec">
                <span className="dw-rec-dot" aria-hidden="true" />
                REC
              </span>
              <span>00:00:24:12 · 24FPS</span>
            </div>
          </div>
        </div>

        {/* Right vertical scrolling rail (DOWN) */}
        <div className="dw-rail dw-rail-right dw-rail-down" aria-hidden="true">
          <div className="dw-rail-track">
            {[...RAIL_ITEMS_RIGHT, ...RAIL_ITEMS_RIGHT].map((txt, idx) => (
              <span key={idx}>
                {txt} <span className="dw-rail-dot">◆</span>
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* ===== 2. HORIZONTAL MARQUEE AFTER HERO ===== */}
      <div className="dw-marquee" aria-label="Studio Modules Ticker">
        <div className="dw-marquee-track">
          {[...STUDIO_MODULES, ...STUDIO_MODULES].map((m, i) => (
            <span key={`${m.id}-${i}`} className="dw-marquee-item">
              <span>
                <span style={{ color: "#A89B8A", marginRight: 8, fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 12 }}>
                  {m.num}
                </span>
                {m.name}
              </span>
              <span className="dw-marquee-sep" aria-hidden="true">◆</span>
            </span>
          ))}
        </div>
      </div>

      {/* Dedicated gradient fade completing BEFORE next content starts */}
      <div className="dw-fade-dark-to-bg" aria-hidden="true" />

      {/* ===== 3. STICKY SCROLL SHOWCASE (16 MODULES IN 8 GROUPS) ===== */}
      <section className="dw-band" aria-label="16 Modules Showcase">
        <div className="dw-container">
          <div className="dw-section-head">
            <div>
              <div className="dw-kicker">Scroll Showcase · 8 Groups · 16 Modules</div>
              <h2 className="dw-h2">Every Module Mapped Honestly.</h2>
            </div>
            <Link to="/features" className="dw-btn">
              Full Module Index <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="dw-showcase-grid">
            {/* Sticky Stage */}
            <aside className="dw-sticky-stage" aria-live="polite">
              <div className="dw-stage-top">
                <span>
                  GROUP {currentStage.code} / 08
                </span>
                <span>{currentStage.ratio}</span>
              </div>
              <div className="dw-progress-bar" aria-hidden="true">
                <div className="dw-progress-fill" style={{ width: `${progressPct}%` }} />
              </div>

              <div className="dw-stage-arch">
                <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, letterSpacing: "0.14em", color: "#FF4A1F", textTransform: "uppercase" }}>
                  {currentStage.modules.map((m) => `${m.num} ${m.name}`).join("  ·  ")}
                </span>
                <h3 className="dw-stage-title">{currentStage.title}</h3>
                <p style={{ margin: 0, fontSize: 13.5, lineHeight: 1.6, color: "#E7DCC8" }}>
                  {currentStage.subtitle}
                </p>
                <div style={{ marginTop: 8, paddingTop: 14, borderTop: "1px solid #3A322A", display: "flex", justifyContent: "space-between", fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, color: "#A89B8A" }}>
                  <span>{currentStage.modules.map((m) => m.status).join(" / ")}</span>
                  <span>TC {currentStage.timecode}</span>
                </div>
              </div>

              <div className="dw-stage-pills">
                {SHOWCASE_GROUPS.map((g, idx) => (
                  <button
                    key={g.code}
                    type="button"
                    className={`dw-stage-pill ${activeGroup === idx ? "active" : ""}`}
                    onClick={() => {
                      setActiveGroup(idx);
                      stepRefs.current[idx]?.scrollIntoView({ behavior: "smooth", block: "center" });
                    }}
                  >
                    {g.code}
                  </button>
                ))}
              </div>
            </aside>

            {/* Scrolling 8 Groups */}
            <div className="dw-showcase-steps">
              {SHOWCASE_GROUPS.map((grp, idx) => (
                <article
                  key={grp.code}
                  ref={(el) => {
                    stepRefs.current[idx] = el;
                  }}
                  data-group-idx={idx}
                  className={`dw-showcase-step ${activeGroup === idx ? "active" : ""}`}
                  onClick={() => setActiveGroup(idx)}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 12 }}>
                    <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-accent)", fontWeight: 700 }}>
                      GROUP {grp.code} / 08
                    </span>
                    <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, color: "var(--dw-muted)" }}>
                      {grp.ratio}
                    </span>
                  </div>
                  <h3 style={{ margin: 0, fontFamily: "Clash Display, system-ui, sans-serif", fontSize: "clamp(1.45rem, 2.4vw, 2rem)", fontWeight: 700, color: "var(--dw-text)" }}>
                    {grp.title}
                  </h3>
                  <p style={{ margin: 0, fontSize: 13.5, color: "var(--dw-muted)", lineHeight: 1.6 }}>
                    {grp.subtitle}
                  </p>

                  <div className="dw-mod-pair">
                    {grp.modules.map((mod) => (
                      <div key={mod.id} className="dw-mod-line">
                        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                          <span style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontWeight: 600, fontSize: 15, color: "var(--dw-text)" }}>
                            <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-accent)", marginRight: 6 }}>
                              {mod.num}
                            </span>
                            {mod.name}
                          </span>
                          <span className={`dw-status-tag ${mod.status === "PARTIAL" ? "dw-status-partial" : ""}`}>
                            {mod.status}
                          </span>
                        </div>
                        <p style={{ margin: 0, fontSize: 12, lineHeight: 1.55, color: "var(--dw-muted)" }}>
                          {mod.summary}
                        </p>
                      </div>
                    ))}
                  </div>
                </article>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Dedicated gradient fade */}
      <div className="dw-fade-bg-to-surface" aria-hidden="true" />

      {/* ===== 4. CAMPAIGN WALL (ORIGINAL SAMPLE SPECIMENS) ===== */}
      <section className="dw-band dw-band-surface" aria-label="Sample Campaign Wall">
        <div className="dw-container">
          <div className="dw-section-head">
            <div>
              <div className="dw-kicker">Campaign Wall · Original Sample Specimens</div>
              <h2 className="dw-h2">Built-In Starter Families.</h2>
              <p style={{ margin: "10px 0 0", fontSize: 13.5, color: "var(--dw-muted)", maxWidth: 640 }}>
                These are original clean-room sample starter kits bundled in Studio — not client
                logos, endorsements, or paid case studies.
              </p>
            </div>
            <Link to="/showcase" className="dw-btn">
              Browse 12 Starter Kits <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="dw-wall-grid">
            {SAMPLE_CAMPAIGN_WALL.map((item) => (
              <div key={item.code} className="dw-wall-cell">
                <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, color: "var(--dw-muted)" }}>
                  <span>{item.code}</span>
                  <span style={{ color: "var(--dw-accent)", fontWeight: 700 }}>SAMPLE</span>
                </div>
                <div style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 20, fontWeight: 600, color: "var(--dw-text)", lineHeight: 1.15 }}>
                  {item.title}
                </div>
                <div style={{ fontSize: 12, color: "var(--dw-muted)" }}>{item.sector}</div>
                <div style={{ marginTop: "auto", paddingTop: 12, borderTop: "1px solid var(--dw-border)", fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, color: "var(--dw-muted)" }}>
                  {item.ratios}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Dedicated gradient fade */}
      <div className="dw-fade-surface-to-bg" aria-hidden="true" />

      {/* ===== 5. 11-CHECKPOINT WORKFLOW ===== */}
      <section className="dw-band" aria-label="11-Checkpoint Production Workflow">
        <div className="dw-container">
          <div className="dw-section-head">
            <div>
              <div className="dw-kicker">End-to-End Local Pipeline</div>
              <h2 className="dw-h2">11-Checkpoint Workflow.</h2>
            </div>
            <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-muted)" }}>
              From workspace login to portable .ceproj export
            </span>
          </div>

          <div>
            {WORKFLOW_CHECKPOINTS.map((cp) => (
              <div key={cp.step} className="dw-wf-row">
                <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 12, fontWeight: 700, color: "var(--dw-accent)" }}>
                  {cp.step}
                </span>
                <strong style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 17, color: "var(--dw-text)" }}>
                  {cp.title}
                </strong>
                <span className="dw-wf-detail" style={{ fontSize: 13.5, color: "var(--dw-muted)", lineHeight: 1.55 }}>
                  {cp.detail}
                </span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Dedicated gradient fade */}
      <div className="dw-fade-bg-to-surface" aria-hidden="true" />

      {/* ===== 6. HONEST STATUS & KNOWN LIMITS ===== */}
      <section className="dw-band dw-band-surface" aria-label="Honest Product Status">
        <div className="dw-container">
          <div className="dw-section-head">
            <div>
              <div className="dw-kicker">Evidence-Based Readiness Report</div>
              <h2 className="dw-h2">Honest Status. Zero Hype.</h2>
              <p style={{ margin: "10px 0 0", fontSize: 13.5, color: "var(--dw-muted)", maxWidth: 680 }}>
                Counts reflect real end-to-end code inspection (Project Launcher + 16 studio
                modules = 17 items total).
              </p>
            </div>
            <Link to="/docs" className="dw-btn">
              Read Technical Docs <ExternalLink className="w-4 h-4" />
            </Link>
          </div>

          <div className="dw-status-counts">
            <div className="dw-count-cell">
              <div className="dw-count-num" style={{ color: "var(--dw-text)" }}>13</div>
              <div style={{ marginTop: 8, fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-muted)", textTransform: "uppercase", letterSpacing: "0.08em" }}>
                Working End-to-End
              </div>
            </div>
            <div className="dw-count-cell">
              <div className="dw-count-num" style={{ color: "var(--dw-accent)" }}>4</div>
              <div style={{ marginTop: 8, fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-muted)", textTransform: "uppercase", letterSpacing: "0.08em" }}>
                Partial (External Deps)
              </div>
            </div>
            <div className="dw-count-cell">
              <div className="dw-count-num" style={{ color: "var(--dw-muted)" }}>0</div>
              <div style={{ marginTop: 8, fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-muted)", textTransform: "uppercase", letterSpacing: "0.08em" }}>
                Broken Modules
              </div>
            </div>
          </div>

          <div>
            {HONEST_LIMITS.map((lim) => (
              <div key={lim.area} className="dw-wf-row" style={{ gridTemplateColumns: "110px minmax(0, 0.9fr) minmax(0, 1.8fr)" }}>
                <span className="dw-status-tag dw-status-partial">{lim.state}</span>
                <strong style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 16, color: "var(--dw-text)" }}>
                  {lim.area}
                </strong>
                <span className="dw-wf-detail" style={{ fontSize: 13.5, color: "var(--dw-muted)", lineHeight: 1.55 }}>
                  {lim.note}
                </span>
              </div>
            ))}
          </div>

          <div className="dw-cta-row" style={{ marginTop: 36 }}>
            <Link to="/download" className="dw-btn dw-btn-primary">
              <Download className="w-4 h-4" />
              <span>Inspect RC Download Status</span>
            </Link>
            <a href={STUDIO_WEB_URL} className="dw-btn">
              Open Local Studio <ArrowRight className="w-4 h-4" />
            </a>
          </div>
        </div>
      </section>
    </div>
  );
}
