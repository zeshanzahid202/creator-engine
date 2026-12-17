import React from "react";
import { Link } from "react-router-dom";
import { ShieldCheck } from "lucide-react";

const STUDIO_WEB_URL = "http://127.0.0.1:3002/";

export function Footer() {
  return (
    <footer className="border-t border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface pt-14 pb-10 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-10 pb-10 border-b border-pearl-border dark:border-obsidian-border">
          <div className="md:col-span-2 space-y-4">
            <Link to="/" className="flex items-center gap-2.5">
              <svg width="28" height="28" viewBox="0 0 32 32" aria-hidden="true">
                <rect x="2" y="2" width="28" height="28" rx="7" fill="#0057FF" />
                <path d="M9 11h14v3.2H12.4v3.6H21v3.1h-8.6v3.1H9V11z" fill="#FFFFFF" />
                <circle cx="22.5" cy="21.5" r="2.8" fill="#00C8E8" />
              </svg>
              <span className="font-heading font-bold text-lg tracking-tight text-pearl-text dark:text-white">
                Creator Engine
              </span>
            </Link>
            <p className="text-sm text-pearl-muted dark:text-obsidian-muted max-w-sm leading-relaxed">
              Brand-governed creative production infrastructure combining SceneGraph v1.0, BrandDNA enforcement, WaveSurfer audio mastering, and Campaign Factory automation.
            </p>
            <div>
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-mono bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/25">
                <ShieldCheck className="w-3.5 h-3.5" />
                Local-First Clean-Room Architecture
              </span>
            </div>
          </div>

          <div className="space-y-3">
            <h4 className="font-heading text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Studio Suite
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><Link to="/features" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Design &amp; SceneGraph</Link></li>
              <li><Link to="/editor" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Video &amp; Audio Timeline</Link></li>
              <li><Link to="/clipping" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Smart Clipping</Link></li>
              <li><Link to="/download" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Desktop Download</Link></li>
            </ul>
          </div>

          <div className="space-y-3">
            <h4 className="font-heading text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Platform
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><a href={STUDIO_WEB_URL} className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Launch Online Studio</a></li>
              <li><Link to="/solutions/creators" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">For Creators</Link></li>
              <li><Link to="/solutions/agencies" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">For Creative Agencies</Link></li>
              <li><Link to="/pricing" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Deployment Tiers</Link></li>
            </ul>
          </div>

          <div className="space-y-3">
            <h4 className="font-heading text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Documentation &amp; Legal
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><Link to="/about" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Architecture</Link></li>
              <li><Link to="/contact" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Support &amp; Contact</Link></li>
              <li><Link to="/privacy" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Privacy Policy</Link></li>
              <li><Link to="/terms" className="hover:text-pearl-accent dark:hover:text-obsidian-ai">Terms of Service</Link></li>
            </ul>
          </div>
        </div>

        <div className="pt-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-pearl-muted dark:text-obsidian-muted">
          <div>© {new Date().getFullYear()} UniEraX Creator Engine. Independently Transferable Clean-Room Asset.</div>
          <div className="flex items-center gap-3 font-mono">
            <span>FastAPI + React + Electron</span>
            <span>•</span>
            <span className="text-pearl-accent dark:text-obsidian-ai">v1.1.0-RC.3</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
