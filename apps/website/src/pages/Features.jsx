import React from "react";
import { ArrowRight } from "lucide-react";
import { STUDIO_MODULES, STUDIO_WEB_URL } from "../data/productFacts.js";

export function Features() {
  return (
    <div className="dw-page">
      <section className="dw-band" style={{ borderBottom: "1px solid var(--dw-border)" }}>
        <div className="dw-container">
          <div className="dw-kicker">Complete Module Directory · 16 Modules + Project Launcher</div>
          <h1 className="dw-h2" style={{ fontSize: "clamp(2.4rem, 5vw, 4.2rem)", marginTop: 12 }}>
            Honest Capabilities. <span style={{ color: "var(--dw-accent)" }}>One Local Graph.</span>
          </h1>
          <p style={{ marginTop: 16, maxWidth: 680, fontSize: 15, lineHeight: 1.65, color: "var(--dw-muted)" }}>
            Creator Engine ships a Project Launcher plus 16 modules connected to 225 live FastAPI v1
            operations across 24 endpoint files and 43 SQLite tables (42 app tables +{" "}
            <code className="font-mono">alembic_version</code>). Current audit totals: 13 working, 4
            partial (04 AI Video, 12 Publishing, 13 Analytics, 15 Review &amp; Collab), 0 broken.
          </p>
        </div>
      </section>

      <section className="dw-band dw-band-surface">
        <div className="dw-container">
          <div className="dw-section-head">
            <div>
              <div className="dw-kicker">Project Launcher (00) + Studios 01–16</div>
              <h2 className="dw-h2" style={{ fontSize: "clamp(1.6rem, 3vw, 2.4rem)" }}>Editorial Module Index</h2>
            </div>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              <span className="dw-status-tag">13 Working</span>
              <span className="dw-status-tag dw-status-partial">4 Partial</span>
              <span className="dw-status-tag">0 Broken</span>
            </div>
          </div>

          <div className="dw-wf-row">
            <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 12, fontWeight: 700, color: "var(--dw-accent)" }}>00</span>
            <div>
              <strong style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 18, color: "var(--dw-text)" }}>
                Project Launcher
              </strong>
              <div style={{ marginTop: 4 }}>
                <span className="dw-status-tag">WORKING</span>
              </div>
            </div>
            <span className="dw-wf-detail" style={{ fontSize: 13.5, color: "var(--dw-muted)", lineHeight: 1.6 }}>
              Workspace switcher, project CRUD (create, rename, duplicate, archive, restore,
              confirmed delete), portable <code className="font-mono">.ceproj</code> / <code className="font-mono">.zip</code> export &amp; validated import, starred tools, and runtime license indicators.
            </span>
          </div>

          {STUDIO_MODULES.map((m) => (
            <div key={m.id} className="dw-wf-row">
              <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 12, fontWeight: 700, color: "var(--dw-accent)" }}>
                {m.num}
              </span>
              <div>
                <strong style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 18, color: "var(--dw-text)" }}>
                  {m.name}
                </strong>
                <div style={{ marginTop: 6, display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
                  <span className={`dw-status-tag ${m.status === "PARTIAL" ? "dw-status-partial" : ""}`}>
                    {m.status}
                  </span>
                  <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, color: "var(--dw-muted)" }}>
                    {m.paradigm}
                  </span>
                </div>
              </div>
              <div className="dw-wf-detail" style={{ display: "grid", gap: 8 }}>
                <p style={{ margin: 0, fontSize: 13.5, color: "var(--dw-muted)", lineHeight: 1.6 }}>
                  {m.summary}
                </p>
                <a
                  href={STUDIO_WEB_URL}
                  style={{ display: "inline-flex", alignItems: "center", gap: 4, fontSize: 12, fontWeight: 600, color: "var(--dw-accent)", textDecoration: "none", width: "fit-content" }}
                >
                  Open in Local Studio <ArrowRight className="w-3.5 h-3.5" />
                </a>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
