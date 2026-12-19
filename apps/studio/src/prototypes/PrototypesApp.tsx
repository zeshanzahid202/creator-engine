import React, { useState } from "react";
import "./prototypes.css";
import { AtelierPrototype } from "./AtelierPrototype";
import { NexusPrototype } from "./NexusPrototype";
import { SpectrumPrototype } from "./SpectrumPrototype";
import {
  PROTOTYPE_SCREEN_LIST,
  PrototypeDirection,
  PrototypeScreen,
} from "./prototypeArtwork";

const RECONCILIATION_NOTES: Array<{ area: string; pdf: string; repoReality: string }> = [
  {
    area: "Campaign Factory & Brief -> Set",
    pdf: "P0 TO BUILD",
    repoReality: "BUILT & TESTED (engines/campaign/factory.py + multi-format ZIP verified)",
  },
  {
    area: "Adaptive Layout Intelligence",
    pdf: "P0 TO BUILD",
    repoReality: "BUILT & TESTED (5-stage deterministic reflow_solver.py + QualityGate)",
  },
  {
    area: "Video Clipping, Timeline & Captions",
    pdf: "ROADMAP (Not built)",
    repoReality: "SUBSTANTIALLY BUILT (FFmpeg xfade, PySceneDetect, OpenReel timeline, faster-whisper hooks)",
  },
  {
    area: "Audio Studio & Mastering",
    pdf: "ROADMAP (Not built)",
    repoReality: "BUILT & TESTED (WaveSurfer 8.1.2, FFmpeg PCM WAV, mic capture, 4 mastering presets)",
  },
  {
    area: "Image Studio vs Generative AI Image",
    pdf: "ROADMAP (Not built)",
    repoReality: "SPLIT: OpenCV Image Studio & 11 LUTs BUILT; external neural gen stays fail-closed optional",
  },
  {
    area: "Creative Genome (Approved Learning)",
    pdf: "P0 TO BUILD",
    repoReality: "P0 EXPANSION TARGET (surfaced interactively in all 3 prototypes)",
  },
  {
    area: "SDK & Headless API Keys / Webhooks",
    pdf: "P0 TO BUILD",
    repoReality: "PARTIAL: @creator-engine/sdk BUILT; workspace API-key & webhook UI P0 gap",
  },
  {
    area: "UI Theme ('Studio Violet') & Stack",
    pdf: "Next.js + Node + Violet",
    repoReality: "REJECTED: Preserving React/Vite + FastAPI + SQLite + Electron; 3 new visual directions below",
  },
];

export function PrototypesApp(): React.ReactElement {
  const params = new URLSearchParams(window.location.search);
  const initialDir = (params.get("prototypes") as PrototypeDirection) || "atelier";
  const initialScreen = (params.get("screen") as PrototypeScreen) || "website";

  const [direction, setDirection] = useState<PrototypeDirection>(
    initialDir === "nexus" || initialDir === "spectrum" ? initialDir : "atelier"
  );
  const [screen, setScreen] = useState<PrototypeScreen>(
    PROTOTYPE_SCREEN_LIST.some((s) => s.id === initialScreen) ? initialScreen : "website"
  );
  const [showTruthMatrix, setShowTruthMatrix] = useState(false);

  return (
    <div>
      {/* Global Prototype Comparison & Checkpoint Switcher */}
      <div className="ce-proto-switcher">
        <div className="ce-proto-switcher-tabs">
          <button
            type="button"
            className={`ce-proto-switch-btn ${direction === "atelier" ? "active-atelier" : ""}`}
            onClick={() => setDirection("atelier")}
          >
            1. ATELIER (Editorial)
          </button>
          <button
            type="button"
            className={`ce-proto-switch-btn ${direction === "nexus" ? "active-nexus" : ""}`}
            onClick={() => setDirection("nexus")}
          >
            2. NEXUS (Cinematic NLE)
          </button>
          <button
            type="button"
            className={`ce-proto-switch-btn ${direction === "spectrum" ? "active-spectrum" : ""}`}
            onClick={() => setDirection("spectrum")}
          >
            3. SPECTRUM (Expressive Bento)
          </button>
        </div>

        <div className="ce-proto-viewbar">
          {PROTOTYPE_SCREEN_LIST.map((s) => (
            <button
              key={s.id}
              type="button"
              className={`ce-proto-view-pill ${screen === s.id ? "is-active" : ""}`}
              onClick={() => setScreen(s.id)}
            >
              {s.label}
            </button>
          ))}
        </div>

        <button
          type="button"
          className="ce-proto-switch-btn"
          onClick={() => setShowTruthMatrix((v) => !v)}
        >
          {showTruthMatrix ? "Close Truth Table" : "PDF Reconciliation Matrix"}
        </button>
      </div>

      {showTruthMatrix && (
        <div style={{ background: "#111827", color: "#F9FAFB", padding: 20, borderBottom: "1px solid #374151" }}>
          <div style={{ maxWidth: 1320, margin: "0 auto", display: "grid", gap: 10 }}>
            <strong>Blueprint PDF vs. Repository Reconciliation (v1.1.0-RC.4)</strong>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: 8, fontSize: 12 }}>
              {RECONCILIATION_NOTES.map((row) => (
                <div key={row.area} style={{ padding: 10, borderRadius: 6, background: "#1F2937", border: "1px solid #374151" }}>
                  <div style={{ fontWeight: 700 }}>{row.area}</div>
                  <div style={{ color: "#FCA5A5", fontSize: 11, marginTop: 2 }}>PDF: {row.pdf}</div>
                  <div style={{ color: "#6EE7B7", fontSize: 11, marginTop: 2 }}>Repo: {row.repoReality}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {direction === "atelier" && <AtelierPrototype screen={screen} onSelectScreen={setScreen} />}
      {direction === "nexus" && <NexusPrototype screen={screen} onSelectScreen={setScreen} />}
      {direction === "spectrum" && <SpectrumPrototype screen={screen} onSelectScreen={setScreen} />}
    </div>
  );
}
