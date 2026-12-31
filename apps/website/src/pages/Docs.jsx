import React from "react";
import { Cpu, HardDrive, Monitor, ShieldCheck, Terminal } from "lucide-react";

export function DocsPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-14 space-y-12">
      <div className="space-y-2">
        <span className="px-3 py-1 rounded-md text-xs font-mono bg-pearl-accent/10 text-pearl-accent dark:text-obsidian-sand border border-pearl-accent/25">
          DOCUMENTATION · SYSTEM REQUIREMENTS · INSTALLATION
        </span>
        <h1 className="font-serif text-3xl sm:text-4xl font-bold text-pearl-text dark:text-white">
          Architecture Documentation &amp; Installation Guide
        </h1>
        <p className="text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
          Creator Engine runs locally as a Windows desktop software package (Electron + FastAPI SQLite sidecar) or as a browser workspace.
        </p>
      </div>

      {/* System Requirements */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="p-6 rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-3">
          <div className="flex items-center gap-2 font-bold text-base">
            <Cpu className="w-4 h-4 text-pearl-accent dark:text-obsidian-sand" />
            <span>Minimum &amp; Verified Baseline Hardware</span>
          </div>
          <ul className="space-y-2 text-xs text-pearl-muted dark:text-obsidian-muted font-mono">
            <li>OS: Windows 10 / 11 (x64)</li>
            <li>CPU: Intel Core i5-8350U (4C/8T) or equivalent</li>
            <li>RAM: 8 GB system memory (minimum)</li>
            <li>Storage: 2 GB free disk space (+ exports folder)</li>
            <li>Runtime: Node.js 20+ LTS, Python 3.11–3.14 &amp; host FFmpeg on PATH</li>
            <li>API / DB: 225 live operations · 205 paths · 24 endpoint files · 43 SQLite tables</li>
          </ul>
        </div>

        <div className="p-6 rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-3">
          <div className="flex items-center gap-2 font-bold text-base">
            <HardDrive className="w-4 h-4 text-pearl-accent dark:text-obsidian-sand" />
            <span>Optional AI &amp; Resource Connections</span>
          </div>
          <ul className="space-y-2 text-xs text-pearl-muted dark:text-obsidian-muted">
            <li><strong>Zero-Cost Offline Mode:</strong> Full SceneGraph design, OpenCV filtering, WaveSurfer WAV mastering, and multi-clip WebM timeline run with zero internet connection.</li>
            <li><strong>Local AI Daemon:</strong> Optional Ollama running on <code className="font-mono">http://127.0.0.1:11434</code>.</li>
            <li><strong>Cloud Providers (Optional Key Vault):</strong> Gemini, Groq, OpenRouter (verified $0 free filter), HuggingFace, Unsplash, Pixabay, Openverse (no key), Iconify SVG, and TypeVault OFL/Apache fonts.</li>
          </ul>
        </div>
      </div>

      {/* Installation Instructions */}
      <div className="p-6 rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-4">
        <div className="flex items-center gap-2 font-bold text-base">
          <Terminal className="w-4 h-4 text-pearl-accent dark:text-obsidian-sand" />
          <span>Local Developer &amp; Evaluator Launch Instructions</span>
        </div>
        <pre className="p-4 rounded-xl bg-obsidian-bg text-obsidian-text font-mono text-xs overflow-x-auto leading-relaxed">
{`# 1. Start Local FastAPI Engine + Web Studio UI
npm run dev:studio:full

# 2. Or start Public Website alongside API + Studio
npm run dev:website
npm run dev:studio

# 3. Launch Electron Desktop Wrapper (auto-spawns sidecar on free loopback port)
npm --prefix apps/desktop start`}
        </pre>
      </div>

      <div className="p-6 rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-3">
        <div className="flex items-center gap-2 font-bold text-base">
          <ShieldCheck className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" />
          <span>Desktop Security &amp; Transferability Architecture</span>
        </div>
        <div className="text-xs text-pearl-muted dark:text-obsidian-muted space-y-2 leading-relaxed">
          <p><Monitor className="w-3.5 h-3.5 inline mr-1" /><strong>Process Isolation:</strong> Electron runs with <code className="font-mono">contextIsolation: true</code>, <code className="font-mono">sandbox: true</code>, and strict preload IPC handlers (<code className="font-mono">window.creatorDesktop</code>).</p>
          <p><strong>Database Safety:</strong> Desktop mode stores workspace databases inside OS <code className="font-mono">userData/workspace_runtime/creator_desktop.db</code> and writes <code className="font-mono">recovery_snapshot.json</code> + <code className="font-mono">recent_projects.json</code> locally.</p>
        </div>
      </div>
    </div>
  );
}
