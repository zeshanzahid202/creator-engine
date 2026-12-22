import React from "react";
import { Link } from "react-router-dom";
import { ExternalLink, ShieldAlert } from "lucide-react";
import { STUDIO_WEB_URL } from "../data/productFacts.js";

export function DownloadCenter() {
  return (
    <div className="dw-page">
      <section className="dw-band" style={{ borderBottom: "1px solid var(--dw-border)" }}>
        <div className="dw-container">
          <div className="dw-kicker">Windows Desktop Package · v1.1.0-RC.3 (Unsigned RC)</div>
          <h1 className="dw-h2" style={{ fontSize: "clamp(2.4rem, 5vw, 4.2rem)", marginTop: 12 }}>
            Honest Release <span style={{ color: "var(--dw-accent)" }}>Status.</span>
          </h1>
          <p style={{ marginTop: 16, maxWidth: 680, fontSize: 15, lineHeight: 1.65, color: "var(--dw-muted)" }}>
            Creator Engine includes an Electron 40.10 desktop shell managing a local FastAPI +
            SQLite sidecar. This build is an internal, unsigned release candidate — not a signed
            public installer release.
          </p>

          <div className="dw-cta-row">
            <a href={STUDIO_WEB_URL} className="dw-btn dw-btn-primary">
              <span>Launch Local Web Studio</span>
              <ExternalLink className="w-4 h-4" />
            </a>
            <Link to="/docs" className="dw-btn">
              System Docs &amp; Setup Guide
            </Link>
          </div>
        </div>
      </section>

      <section className="dw-band dw-band-surface">
        <div className="dw-container" style={{ display: "grid", gap: 36 }}>
          {/* Honest gating notice */}
          <div
            style={{
              padding: "18px 22px",
              borderLeft: "3px solid var(--dw-accent)",
              background: "var(--dw-elevated)",
              borderTop: "1px solid var(--dw-border)",
              borderRight: "1px solid var(--dw-border)",
              borderBottom: "1px solid var(--dw-border)",
              display: "flex",
              gap: 14,
              alignItems: "flex-start",
            }}
          >
            <ShieldAlert className="w-5 h-5 shrink-0 mt-0.5" style={{ color: "var(--dw-accent)" }} />
            <div style={{ fontSize: 13.5, lineHeight: 1.6, color: "var(--dw-text)" }}>
              <strong>Unsigned Internal Release Candidate (v1.1.0-RC.3):</strong> External
              installer distribution is not open. This RC is <strong>unsigned</strong> (Windows
              SmartScreen will warn), requires <strong>host Python &amp; FFmpeg</strong> on the
              machine, and remains gated on LGPL FFmpeg redistribution verification (
              <code className="font-mono text-xs">CB-01..03</code>) and IP assignment documentation (
              <code className="font-mono text-xs">CB-05</code>).
            </div>
          </div>

          {/* Platform Table (flowing rows, not boxed) */}
          <div>
            <div className="dw-wf-row" style={{ gridTemplateColumns: "150px minmax(0, 1fr) minmax(0, 1.4fr)" }}>
              <span className="dw-status-tag dw-status-partial">Unsigned RC</span>
              <div>
                <strong style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 20, color: "var(--dw-text)" }}>
                  Windows 10/11 x64
                </strong>
                <div style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-muted)", marginTop: 4 }}>
                  Creator Engine-v1.1.0-RC.3-win-x64.exe
                </div>
              </div>
              <div className="dw-wf-detail" style={{ fontSize: 13.5, color: "var(--dw-muted)", lineHeight: 1.6 }}>
                Electron wrapper with <code className="font-mono">contextIsolation=true</code>,
                native dialogs, crash recovery snapshots &amp; local FastAPI sidecar. Requires host
                Python 3.x + FFmpeg on PATH. Not code-signed. Tested locally on Intel i5-8350U / 8 GB RAM.
              </div>
            </div>

            <div className="dw-wf-row" style={{ gridTemplateColumns: "150px minmax(0, 1fr) minmax(0, 1.4fr)" }}>
              <span className="dw-status-tag">Pending CI</span>
              <strong style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 20, color: "var(--dw-text)" }}>
                macOS (dmg)
              </strong>
              <span className="dw-wf-detail" style={{ fontSize: 13.5, color: "var(--dw-muted)", lineHeight: 1.6 }}>
                Not built or verified. Requires a macOS CI runner, Developer ID signing and Apple notarization.
              </span>
            </div>

            <div className="dw-wf-row" style={{ gridTemplateColumns: "150px minmax(0, 1fr) minmax(0, 1.4fr)" }}>
              <span className="dw-status-tag">Pending CI</span>
              <strong style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 20, color: "var(--dw-text)" }}>
                Linux x64 (AppImage)
              </strong>
              <span className="dw-wf-detail" style={{ fontSize: 13.5, color: "var(--dw-muted)", lineHeight: 1.6 }}>
                Draft <code className="font-mono">docker/Dockerfile.lgpl-ffmpeg</code> config exists; desktop AppImage is not built or verified yet.
              </span>
            </div>
          </div>

          {/* Requirements & Offline split */}
          <div className="dw-wall-grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))" }}>
            <div className="dw-wall-cell">
              <div className="dw-kicker">Host Prerequisites</div>
              <ul style={{ margin: 0, paddingLeft: 16, display: "grid", gap: 8, fontSize: 13, color: "var(--dw-muted)", lineHeight: 1.55 }}>
                <li>Python installed on host (with FastAPI &amp; SQLite dependencies)</li>
                <li>FFmpeg available on PATH for video composition &amp; clipping exports</li>
                <li>8 GB RAM minimum (tested on Intel i5-8350U)</li>
                <li>Optional: local Ollama daemon on port 11434 or BYOK API keys</li>
              </ul>
            </div>

            <div className="dw-wall-cell">
              <div className="dw-kicker">Offline vs. Optional Network</div>
              <ul style={{ margin: 0, paddingLeft: 16, display: "grid", gap: 8, fontSize: 13, color: "var(--dw-muted)", lineHeight: 1.55 }}>
                <li><strong>Offline:</strong> Design Canvas, Image grading, WaveSurfer WAV, local video timeline, BrandDNA, Campaign Factory, <code className="font-mono">.ceproj</code> bundles &amp; SQLite.</li>
                <li><strong>Optional / Gated:</strong> AI Video needs provider keys or ComfyUI; live Publishing needs OAuth; Analytics is SQLite-local only.</li>
                <li><strong>Media licensing:</strong> Local dev FFmpeg reports <code className="font-mono">gpl_v3</code> posture — verify LGPL before redistribution.</li>
              </ul>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
