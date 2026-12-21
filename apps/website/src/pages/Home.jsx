import React, { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  CheckCircle2,
  Download,
  Film,
  Layers,
  Mic,
  PenTool,
  Rocket,
  ShieldCheck,
  Workflow,
} from "lucide-react";

const STUDIO_WEB_URL = "http://127.0.0.1:3002/";

export function Home() {
  const [activeStudio, setActiveStudio] = useState("design");
  const [activeBrand, setActiveBrand] = useState("maison");

  const brandCampaigns = {
    maison: {
      brand: "Maison",
      sector: "Luxury & Fashion",
      headline: "Restorative lipid rituals, distilled in glass.",
      kicker: "EDITION NO. 09 · BOTANICAL ELIXIR",
      ratio: "1:1 / 4:5 / 9:16 / 16:9",
      score: "QG 100/100 · Contrast 12.4:1",
    },
    forma: {
      brand: "Forma",
      sector: "Architecture",
      headline: "Daylight carved through raw limestone.",
      kicker: "MONOGRAPH IV · ZURICH PAVILION",
      ratio: "1:1 / 4:5 / 9:16 / 16:9",
      score: "QG 100/100 · Contrast 13.2:1",
    },
    orbit: {
      brand: "Orbit",
      sector: "Technology",
      headline: "Zero coloration. Pure reference acoustic path.",
      kicker: "REFERENT-01 · ANODIZED SERIES",
      ratio: "1:1 / 4:5 / 9:16 / 16:9",
      score: "QG 100/100 · Contrast 14.1:1",
    },
    horizon: {
      brand: "Horizon",
      sector: "Travel & Cinema",
      headline: "Three vessels across winter latitudes.",
      kicker: "DOCUMENTARY FEATURE · 4K MASTER",
      ratio: "2.39:1 / 9:16 / 16:9",
      score: "QG 99/100 · Contrast 13.5:1",
    },
  };

  const studioSpecs = {
    design: {
      title: "Interactive Konva Stage & SceneGraph v1.0",
      detail:
        "Multi-layer interactive canvas with smart snapping, BrandDNA contrast enforcement, safe-zone reticles, and simultaneous SVG, PNG, JPEG, PDF & ZIP exports.",
      badges: ["QualityGate v1.0", "Deterministic Reflow", "Konva + SVG"],
    },
    video: {
      title: "Multi-Clip Timeline & Active Reframe Engine",
      detail:
        "Trim, split at playhead, tune per-clip speed (0.5x–2.0x), apply FFmpeg xfade transitions, mux audio stems, and render WebM VP9/Opus locally.",
      badges: ["9 FFmpeg Transitions", "Audio Track Mux", "Local Timeline"],
    },
    audio: {
      title: "WaveSurfer Region Editor & PCM WAV Mastering",
      detail:
        "Interactive browser waveform playback, draggable trim regions, microphone voice-over capture, high-pass filtering, and uncompressed WAV export.",
      badges: ["96-Bin PCM Peaks", "Browser Mic Capture", "Lossless WAV"],
    },
    campaign: {
      title: "One-Click Brand-Governed Campaign Factory",
      detail:
        "Turn a single structured creative brief into synchronized multi-format deliverables, compliant Markdown copy, and signed campaign ZIP archives.",
      badges: ["3–6 Channel Matrix", "CSV Batch Automation", "PKR 0 Deterministic Mode"],
    },
  };

  const selectedBrand = brandCampaigns[activeBrand];

  return (
    <div className="space-y-20 pb-20">
      {/* Editorial Hero Split */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-14 pb-4 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
        <div className="lg:col-span-6 space-y-6 ce-reveal">
          <div className="flex flex-wrap gap-2">
            <span className="px-3 py-1 rounded-md text-xs font-mono font-semibold bg-pearl-accent/12 text-pearl-accent dark:text-obsidian-sand border border-pearl-accent/30 dark:border-obsidian-sienna/50">
              DARKROOM EDITORIAL · v1.1.0-RC.3
            </span>
            <span className="px-3 py-1 rounded-md text-xs font-mono font-semibold bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted border border-pearl-border dark:border-obsidian-border">
              15 Creative Studios + Providers &amp; Vault · Windows Desktop + Web
            </span>
          </div>

          <h1 className="font-serif text-4xl sm:text-5xl font-bold tracking-tight leading-[1.08] text-pearl-text dark:text-obsidian-text">
            Brand-Governed Creative Production. Engineered to Own.
          </h1>

          <p className="text-base sm:text-lg text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Creator Engine unites an interactive SceneGraph canvas, BrandDNA governance, WaveSurfer WAV mastering, multi-clip video timelines, TypeVault offline fonts, and Campaign Factory automation inside one transferable platform.
          </p>

          <div className="flex flex-wrap gap-3">
            <Link
              to="/download"
              className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-3 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-obsidian-text"
            >
              <Download className="w-4 h-4" />
              <span>Download Desktop Software</span>
            </Link>
            <a
              href={STUDIO_WEB_URL}
              className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-3 rounded-lg text-sm font-semibold border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface text-pearl-text dark:text-obsidian-text"
            >
              <span>Launch Web Workspace</span>
              <ArrowRight className="w-4 h-4" />
            </a>
          </div>

          <div className="grid grid-cols-3 gap-3 pt-2">
            {[
              ["SceneGraph v1.0", "Python ↔ TS Parity"],
              ["BrandDNA v1.0", "WCAG & Lexicon Rules"],
              ["Local-First", "FastAPI + SQLite + Electron"],
            ].map(([k, v]) => (
              <div
                key={k}
                className="p-3 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface"
              >
                <div className="font-bold text-xs sm:text-sm text-pearl-text dark:text-obsidian-text">{k}</div>
                <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted mt-0.5">{v}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Interactive Multi-Brand Specimen Showcase */}
        <div className="lg:col-span-6 rounded-2xl p-6 border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface shadow-xl space-y-4 ce-reveal ce-stagger-1">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <span className="font-mono text-xs text-pearl-accent dark:text-obsidian-sand">
              SPECIMEN PROOF · {selectedBrand.kicker}
            </span>
            <span className="px-2.5 py-0.5 rounded-md text-[11px] font-mono bg-obsidian-sienna/15 text-pearl-sienna dark:text-obsidian-sand border border-obsidian-sienna/40">
              {selectedBrand.score}
            </span>
          </div>

          {/* Interactive 4-brand selector */}
          <div className="flex gap-2 flex-wrap">
            {Object.entries(brandCampaigns).map(([key, item]) => (
              <button
                key={key}
                type="button"
                onClick={() => setActiveBrand(key)}
                className={`px-3 py-1 rounded-md text-xs font-semibold transition-colors ${
                  activeBrand === key
                    ? "bg-pearl-accent dark:bg-obsidian-accent text-obsidian-text"
                    : "border border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted"
                }`}
              >
                {item.brand}
              </button>
            ))}
          </div>

          {/* Multi-Format Synchronized Proof Grid */}
          <div className="ce-artgrid rounded-xl p-5 bg-obsidian-bg border border-obsidian-border grid grid-cols-3 gap-3 items-end">
            <div className="rounded-lg p-3 bg-obsidian-surface border border-obsidian-accent h-36 flex flex-col justify-between">
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-obsidian-accent/25 text-obsidian-sand w-fit">1:1 Feed</span>
              <div>
                <div className="font-serif font-bold text-xs text-obsidian-text line-clamp-2">{selectedBrand.headline}</div>
                <div className="text-[10px] text-obsidian-muted mt-1">{selectedBrand.brand} · 1080×1080</div>
              </div>
            </div>
            <div className="rounded-lg p-3 bg-obsidian-surface border border-obsidian-sienna h-44 flex flex-col justify-between">
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-obsidian-sienna/25 text-obsidian-sand w-fit">9:16 SafeZone</span>
              <div>
                <div className="font-serif font-bold text-xs text-obsidian-text line-clamp-3">{selectedBrand.headline}</div>
                <div className="text-[10px] text-obsidian-muted mt-1">{selectedBrand.sector} · 1080×1920</div>
              </div>
            </div>
            <div className="rounded-lg p-3 bg-obsidian-surface border border-obsidian-border h-28 flex flex-col justify-between">
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-obsidian-elevated text-obsidian-muted w-fit">16:9 Master</span>
              <div>
                <div className="font-serif font-bold text-xs text-obsidian-text">{selectedBrand.brand} Pack</div>
                <div className="text-[10px] text-obsidian-muted mt-1">{selectedBrand.ratio}</div>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {["design", "video", "audio", "campaign"].map((key) => (
              <button
                key={key}
                type="button"
                onClick={() => setActiveStudio(key)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold capitalize transition-colors ${
                  activeStudio === key
                    ? "bg-pearl-accent dark:bg-obsidian-accent text-obsidian-text"
                    : "border border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted"
                }`}
              >
                {key} Studio
              </button>
            ))}
          </div>

          <div className="p-3.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-bg border border-pearl-border dark:border-obsidian-border space-y-2">
            <div className="font-bold text-sm text-pearl-text dark:text-obsidian-text">{studioSpecs[activeStudio].title}</div>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">{studioSpecs[activeStudio].detail}</p>
            <div className="flex flex-wrap gap-1.5">
              {studioSpecs[activeStudio].badges.map((b) => (
                <span key={b} className="px-2 py-0.5 rounded text-[11px] font-mono bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted">
                  {b}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Studio Ecosystem Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8 ce-reveal ce-stagger-2">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div>
            <h2 className="font-serif text-2xl sm:text-3xl font-bold text-pearl-text dark:text-obsidian-text">
              Fifteen Purpose-Built Studios on One Shared Graph
            </h2>
            <p className="text-sm text-pearl-muted dark:text-obsidian-muted mt-1">
              Every module reads and writes validated SceneGraph, BrandDNA, TypeVault, and local SQLite workspace records.
            </p>
          </div>
          <div className="flex gap-4">
            <Link to="/showcase" className="text-sm font-semibold text-pearl-accent dark:text-obsidian-sand hover:underline">
              Explore Templates &amp; Assets →
            </Link>
            <Link to="/features" className="text-sm font-semibold text-pearl-accent dark:text-obsidian-sand hover:underline">
              All 15 Studios →
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[
            { icon: PenTool, title: "Design Studio (Konva)", desc: "Interactive transform handles, smart snap guides, safe-zone overlays, and vector/raster export." },
            { icon: Film, title: "Multi-Clip Video Studio", desc: "Split clips at playhead, tune speed (0.5x–2.0x), apply 9 FFmpeg xfade transitions & WebM VP9 renders." },
            { icon: Mic, title: "WaveSurfer Audio Studio", desc: "Interactive waveform playback, draggable trim regions, mic voice capture & PCM WAV mastering." },
            { icon: Rocket, title: "Campaign Factory", desc: "One-click generation of 1:1, 9:16 & 16:9 SceneGraphs, governed Markdown copy & signed ZIPs." },
            { icon: Layers, title: "15-Category Asset & TypeVault", desc: "Openverse, Unsplash, Pixabay, Iconify discovery plus TypeVault 65+ offline curated Google Fonts." },
            { icon: Workflow, title: "Automation DAG & CSV Batch", desc: "Stateful 7-step workflow execution with step retry/cancel plus CSV/JSON batch rendering." },
          ].map((card) => {
            const Icon = card.icon;
            return (
              <div
                key={card.title}
                className="p-5 rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-3"
              >
                <div className="w-9 h-9 rounded-lg bg-pearl-accent/15 dark:bg-obsidian-accent/20 text-pearl-accent dark:text-obsidian-sand flex items-center justify-center">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-bold text-base text-pearl-text dark:text-obsidian-text">{card.title}</h3>
                <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">{card.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Bottom Desktop + Documentation CTA */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 ce-reveal ce-stagger-3">
        <div className="rounded-2xl p-8 border border-pearl-accent/35 dark:border-obsidian-accent/45 bg-pearl-surface dark:bg-obsidian-surface flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 text-xs font-mono text-pearl-sienna dark:text-obsidian-sand">
              <ShieldCheck className="w-4 h-4" /> Windows x64 Electron Desktop + Local FastAPI Sidecar
            </div>
            <h2 className="font-serif text-2xl font-bold text-pearl-text dark:text-obsidian-text">
              Inspect Documentation, Hardware Specs, or Launch Live Studio
            </h2>
            <p className="text-sm text-pearl-muted dark:text-obsidian-muted">
              Verified offline on Intel i5-8350U / 8 GB RAM with zero mandatory paid cloud APIs.
            </p>
          </div>
          <div className="flex flex-wrap gap-3 shrink-0">
            <Link to="/docs" className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-2.5 rounded-lg text-sm font-semibold border border-pearl-border dark:border-obsidian-border">
              Documentation &amp; Requirements
            </Link>
            <a href={STUDIO_WEB_URL} className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-2.5 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-obsidian-text">
              <CheckCircle2 className="w-4 h-4" /> Launch Online Studio
            </a>
          </div>
        </div>
      </section>
    </div>
  );
}
