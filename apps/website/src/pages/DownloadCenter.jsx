import React from "react";
import { Link } from "react-router-dom";
import { CheckCircle2, Cpu, Download, ExternalLink, HardDrive, Monitor, ShieldAlert, Terminal } from "lucide-react";

const STUDIO_WEB_URL = "http://127.0.0.1:3002/";

export function DownloadCenter() {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 space-y-10">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-mono bg-pearl-accent/10 text-pearl-accent dark:bg-obsidian-accent/15 dark:text-obsidian-sand border border-pearl-accent/25 dark:border-obsidian-accent/35">
            Creator Engine Desktop · Electron 40.10 (MIT) + Local FastAPI Sidecar
          </div>
          <h1 className="font-serif text-3xl sm:text-4xl font-bold tracking-tight text-pearl-text dark:text-white">
            Download Center &amp; Runtime Releases
          </h1>
          <p className="text-sm sm:text-base text-pearl-muted dark:text-obsidian-muted max-w-2xl">
            Run Creator Engine natively on Windows with an automatically managed local FastAPI + SQLite core, or launch directly inside your browser.
          </p>
        </div>

        <div className="flex flex-wrap gap-3">
          <a
            href={STUDIO_WEB_URL}
            className="ce-magnetic-btn inline-flex items-center gap-2 px-5 py-2.5 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-white hover:brightness-110"
          >
            <span>Launch Online Workspace</span>
            <ExternalLink className="w-4 h-4" />
          </a>
          <Link
            to="/docs"
            className="ce-magnetic-btn inline-flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-semibold border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface text-pearl-text dark:text-obsidian-text"
          >
            System Docs &amp; Install Guide
          </Link>
        </div>
      </div>

      {/* Commercial Release Transparency */}
      <div className="p-4 rounded-xl border border-obsidian-warn/45 bg-obsidian-warn/10 flex items-start gap-3 text-sm text-pearl-text dark:text-obsidian-text">
        <ShieldAlert className="w-5 h-5 text-obsidian-warn shrink-0 mt-0.5" />
        <div>
          <strong className="text-obsidian-warn dark:text-obsidian-warn">Internal Evaluation Stage (v1.1.0-RC.3):</strong>{" "}
          External desktop installer distribution remains gated pending Commercial Blockers{" "}
          <code className="font-mono text-xs">CB-01..03</code> (LGPL FFmpeg CI verification &amp; wheel DLL legal review) and{" "}
          <code className="font-mono text-xs">CB-05</code> (signed Founder IP Assignment Deed).
        </div>
      </div>

      {/* Platform Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Primary Windows Card */}
        <div className="lg:col-span-1 rounded-2xl p-6 border-2 border-pearl-accent dark:border-obsidian-accent bg-pearl-surface dark:bg-obsidian-surface space-y-5 shadow-lg">
          <div className="flex items-center justify-between">
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-pearl-accent/15 text-pearl-accent dark:text-obsidian-sand">
              Primary Desktop Target
            </span>
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-obsidian-sienna/15 text-pearl-sienna dark:text-obsidian-sand">
              Windows 10/11 x64
            </span>
          </div>

          <div className="space-y-2">
            <div className="flex items-center gap-2.5">
              <Monitor className="w-5 h-5 text-pearl-accent dark:text-obsidian-sand" />
              <h2 className="text-xl font-bold text-pearl-text dark:text-white">Creator Engine for Windows</h2>
            </div>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
              Context-isolated Electron shell, native menus &amp; Open/Save dialogs, automatic crash recovery snapshots, full-screen editing, and managed local API sidecar.
            </p>
          </div>

          <div className="p-3 rounded-lg bg-pearl-elevated dark:bg-obsidian-bg border border-pearl-border dark:border-obsidian-border font-mono text-xs text-pearl-muted dark:text-obsidian-muted space-y-1">
            <div>Package: Creator-Engine-Setup-v1.1.0-RC.3-x64</div>
            <div>IPC Guard: contextIsolation=true · sandbox=true</div>
            <div>Spec: Intel i5-8350U · 8 GB RAM · 2 GB Disk</div>
          </div>

          <div className="flex flex-col gap-2">
            <a
              href={STUDIO_WEB_URL}
              className="ce-magnetic-btn w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-white"
            >
              <Download className="w-4 h-4" />
              <span>Internal Preview (v1.1.0-RC.3) — Launch Studio</span>
            </a>
          </div>
        </div>

        {/* macOS Card */}
        <div className="rounded-2xl p-6 border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface flex flex-col justify-between space-y-4">
          <div className="space-y-3">
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted">
              macOS (Apple Silicon / Intel)
            </span>
            <h3 className="text-lg font-bold text-pearl-text dark:text-white">macOS (.dmg / Notarized)</h3>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
              Requires dedicated macOS CI runner, Developer ID Application signing, and Apple notarization prior to release. Honestly held until native target verification.
            </p>
          </div>
          <div className="px-3 py-2 rounded-lg text-xs font-mono text-center border border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted">
            Pending Target macOS CI Verification
          </div>
        </div>

        {/* Linux Card */}
        <div className="rounded-2xl p-6 border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface flex flex-col justify-between space-y-4">
          <div className="space-y-3">
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted">
              Linux x64 (AppImage + Docker)
            </span>
            <h3 className="text-lg font-bold text-pearl-text dark:text-white">Linux Desktop &amp; LGPL Container</h3>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
              Clean-room LGPL FFmpeg Docker configuration (<code className="font-mono">docker/Dockerfile.lgpl-ffmpeg</code>) ready for Linux CI runners; desktop AppImage pending target verification.
            </p>
          </div>
          <div className="px-3 py-2 rounded-lg text-xs font-mono text-center border border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted">
            Pending Linux CI Verification
          </div>
        </div>
      </div>

      {/* Offline vs Cloud Matrix + Release Notes */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="rounded-2xl p-6 border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-3">
          <div className="flex items-center gap-2 font-bold text-sm text-pearl-text dark:text-white">
            <HardDrive className="w-4 h-4 text-pearl-accent dark:text-obsidian-sand" />
            <span>Offline vs. Networked Capabilities</span>
          </div>
          <ul className="space-y-2 text-xs text-pearl-muted dark:text-obsidian-muted">
            <li className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand shrink-0 mt-0.5" />
              <span><strong>100% Offline:</strong> SceneGraph Konva Design, BrandDNA audits, OpenCV Image transforms, WaveSurfer WAV mastering, multi-clip WebM timeline, Campaign Factory &amp; SQLite persistence.</span>
            </li>
            <li className="flex items-start gap-2">
              <Cpu className="w-4 h-4 text-pearl-accent dark:text-obsidian-sand shrink-0 mt-0.5" />
              <span><strong>Optional Network / Local Models:</strong> Local Ollama daemon (11434), BYOK OpenAI-compatible &amp; Google Gemini REST APIs (strict 503 fail-closed when offline).</span>
            </li>
          </ul>
        </div>

        <div className="rounded-2xl p-6 border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-3">
          <div className="flex items-center gap-2 font-bold text-sm text-pearl-text dark:text-white">
            <Terminal className="w-4 h-4 text-pearl-accent dark:text-obsidian-sand" />
            <span>v1.1.0-RC.3 Release Highlights</span>
          </div>
          <ul className="space-y-1.5 text-xs text-pearl-muted dark:text-obsidian-muted list-disc pl-4">
            <li>ATELIER Unified System (Warm Black #14110F, Bone #F4EEE3 &amp; Vermilion #FF4A1F)</li>
            <li>15 Purpose-Built Creative Studios + 12-Industry Starter Brand Kits</li>
            <li>WaveSurfer regions + Multi-Clip timeline + Openverse/Unsplash/Pixabay/Iconify/TypeVault</li>
            <li>Electron context-isolated desktop wrapper with recent files &amp; recovery snapshots</li>
          </ul>
        </div>
      </div>
    </div>
  );
}
