import React, { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Bot,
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

  const studioSpecs = {
    design: {
      title: "Interactive Konva Stage & Smart Snapping",
      detail:
        "Multi-layer SceneGraph v1.0 compositions with OpenReel MIT alignment guides, BrandDNA contrast locks, and simultaneous SVG/PNG/JPEG/PDF/ZIP exports.",
      badges: ["QualityGate 100/100", "400-op Reflow: 630ms", "Zero Font Drift"],
    },
    video: {
      title: "Multi-Clip Timeline & Active Aspect Reframe",
      detail:
        "Split clips at playhead, tune per-clip speed (0.5x–2.0x), apply FFmpeg xfade transitions, and export royalty-free WebM VP9/Opus at 9:16, 16:9, or 1:1.",
      badges: ["Multi-Clip + xfade", "Audio Track Mux", "LGPL Container Ready"],
    },
    audio: {
      title: "WaveSurfer Region Editor & WAV Mastering",
      detail:
        "Real-time browser waveform playback, draggable trim regions, in-browser mic voice-over capture, noise high-pass filtering, and lossless PCM WAV export.",
      badges: ["96-Bin PCM Peaks", "Browser Mic Recorder", "Zero Patent Encoders"],
    },
    campaign: {
      title: "One-Click Brand-Governed Campaign Factory",
      detail:
        "Transform a single creative brief into synchronized 1:1, 9:16, and 16:9 SceneGraph deliverables, Markdown copy, and verified SHA-256 export archives.",
      badges: ["3-Channel Pack", "CSV Batch Engine", "PKR 0 Deterministic Mode"],
    },
  };

  return (
    <div className="space-y-20 pb-20">
      {/* Hero Split */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-14 pb-4 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
        <div className="lg:col-span-6 space-y-6 ce-reveal">
          <div className="flex flex-wrap gap-2">
            <span className="px-3 py-1 rounded-full text-xs font-semibold bg-pearl-accent/15 text-pearl-accent dark:text-white border border-pearl-accent/35">
              v1.1.0-RC.3 Release Architecture
            </span>
            <span className="px-3 py-1 rounded-full text-xs font-semibold bg-cyan-500/15 text-cyan-600 dark:text-obsidian-ai border border-cyan-500/35">
              Electron Desktop + Browser Studio
            </span>
          </div>

          <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight leading-[1.08] text-pearl-text dark:text-white">
            Brand-Governed Creative Production. Built to Own.
          </h1>

          <p className="text-base sm:text-lg text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Unify interactive SceneGraph design, BrandDNA governance, WaveSurfer audio mastering, multi-clip WebM timelines, and Campaign Factory automation inside one clean-room platform.
          </p>

          <div className="flex flex-wrap gap-3">
            <Link
              to="/download"
              className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-3 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-white"
            >
              <Download className="w-4 h-4" />
              <span>Download Desktop</span>
            </Link>
            <a
              href={STUDIO_WEB_URL}
              className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-3 rounded-lg text-sm font-semibold border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface text-pearl-text dark:text-white"
            >
              <span>Launch Online</span>
              <ArrowRight className="w-4 h-4" />
            </a>
          </div>

          <div className="grid grid-cols-3 gap-3 pt-2">
            {[
              ["SceneGraph v1.0", "Python ↔ TS Parity"],
              ["BrandDNA v1.0", "WCAG & Lexicon Rules"],
              ["109 API Routes", "Local SQLite + FastAPI"],
            ].map(([k, v]) => (
              <div
                key={k}
                className="p-3 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface"
              >
                <div className="font-bold text-xs sm:text-sm text-pearl-text dark:text-white">{k}</div>
                <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted mt-0.5">{v}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Live Campaign Factory Multi-Format Showcase */}
        <div className="lg:col-span-6 rounded-2xl p-5 border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface shadow-xl space-y-4 ce-reveal ce-stagger-1">
          <div className="flex items-center justify-between">
            <span className="font-mono text-xs text-cyan-600 dark:text-obsidian-ai">
              CAMPAIGN FACTORY · LIVE OUTPUT SHOWCASE
            </span>
            <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30">
              QualityGate 100/100
            </span>
          </div>

          <div className="ce-artgrid rounded-xl p-4 bg-obsidian-bg border border-obsidian-border grid grid-cols-3 gap-3 items-end">
            <div className="rounded-lg p-3 bg-obsidian-surface border border-obsidian-accent h-36 flex flex-col justify-between">
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-obsidian-accent/20 text-blue-300 w-fit">1:1 Feed</span>
              <div>
                <div className="font-bold text-xs text-white">NovaForge Aero</div>
                <div className="text-[10px] text-obsidian-muted">1080×1080 PNG/SVG</div>
              </div>
            </div>
            <div className="rounded-lg p-3 bg-obsidian-surface border border-obsidian-ai h-44 flex flex-col justify-between">
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-cyan-500/20 text-obsidian-ai w-fit">9:16 Reel</span>
              <div>
                <div className="font-bold text-xs text-white">Autonomous Flight</div>
                <div className="text-[10px] text-obsidian-muted">1080×1920 SafeZone</div>
              </div>
            </div>
            <div className="rounded-lg p-3 bg-obsidian-surface border border-obsidian-border h-28 flex flex-col justify-between">
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-obsidian-elevated text-obsidian-muted w-fit">16:9 Web</span>
              <div>
                <div className="font-bold text-xs text-white">Campaign Pack</div>
                <div className="text-[10px] text-obsidian-muted">1920×1080 ZIP</div>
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
                    ? "bg-pearl-accent dark:bg-obsidian-accent text-white"
                    : "border border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted"
                }`}
              >
                {key} Studio
              </button>
            ))}
          </div>

          <div className="p-3.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-bg border border-pearl-border dark:border-obsidian-border space-y-2">
            <div className="font-bold text-sm text-pearl-text dark:text-white">{studioSpecs[activeStudio].title}</div>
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
            <h2 className="text-2xl sm:text-3xl font-bold text-pearl-text dark:text-white">
              Purpose-Built Studios on One Shared Graph
            </h2>
            <p className="text-sm text-pearl-muted dark:text-obsidian-muted mt-1">
              Every module reads and writes validated SceneGraph, BrandDNA, and workspace storage schemas.
            </p>
          </div>
          <Link to="/features" className="text-sm font-semibold text-pearl-accent dark:text-obsidian-ai hover:underline">
            Explore full architecture →
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[
            { icon: PenTool, title: "Design Studio (Konva)", desc: "Interactive transform handles, OpenReel smart snap guides, safe-zone overlays, and vector/raster export." },
            { icon: Film, title: "Multi-Clip Video Studio", desc: "Split clips at playhead, per-clip speed control (0.5x–2.0x), FFmpeg xfade transitions & WebM VP9 renders." },
            { icon: Mic, title: "WaveSurfer Audio Studio", desc: "Interactive waveform playback, draggable trim regions, browser mic capture & 96-bin PCM WAV mastering." },
            { icon: Rocket, title: "Campaign Factory", desc: "One-click generation of 1:1, 9:16 & 16:9 SceneGraphs, governed Markdown copy & SHA-256 export ZIPs." },
            { icon: Bot, title: "Creative AI Assistant", desc: "Rule-bounded assistant orchestrating BrandDNA audits, reflows & campaigns with explicit confirmation gates." },
            { icon: Workflow, title: "Automation DAG & Batch", desc: "Stateful 7-step workflow execution with step retry/cancel plus CSV/JSON batch asset generation." },
          ].map((card) => {
            const Icon = card.icon;
            return (
              <div
                key={card.title}
                className="p-5 rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-3"
              >
                <div className="w-9 h-9 rounded-lg bg-pearl-accent/15 dark:bg-obsidian-accent/20 text-pearl-accent dark:text-obsidian-ai flex items-center justify-center">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-bold text-base text-pearl-text dark:text-white">{card.title}</h3>
                <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">{card.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Bottom Desktop + Web CTA */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 ce-reveal ce-stagger-3">
        <div className="rounded-2xl p-8 border border-pearl-accent/35 dark:border-obsidian-accent/45 bg-pearl-surface dark:bg-obsidian-surface flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 text-xs font-mono text-emerald-600 dark:text-emerald-400">
              <ShieldCheck className="w-4 h-4" /> Verified on Windows 11 · Zero Required Paid Cloud APIs
            </div>
            <h2 className="text-2xl font-bold text-pearl-text dark:text-white">
              Ready to test Creator Engine in Web or Desktop?
            </h2>
            <p className="text-sm text-pearl-muted dark:text-obsidian-muted">
              Open the interactive Studio workspace online or review desktop installation specifications.
            </p>
          </div>
          <div className="flex flex-wrap gap-3 shrink-0">
            <a href={STUDIO_WEB_URL} className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-2.5 rounded-lg text-sm font-semibold border border-pearl-border dark:border-obsidian-border">
              <Layers className="w-4 h-4" /> Launch Online
            </a>
            <Link to="/download" className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-2.5 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-white">
              <CheckCircle2 className="w-4 h-4" /> Download Center
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
