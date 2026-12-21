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
                <rect x="2" y="2" width="28" height="28" rx="7" fill="#E63E14" />
                <text x="16" y="22" textAnchor="middle" fill="#F4EEE3" fontFamily="Georgia, serif" fontSize="16" fontWeight="700">A</text>
              </svg>
              <span className="font-serif font-bold text-lg tracking-tight text-pearl-text dark:text-white">
                Creator Engine
              </span>
            </Link>
            <p className="text-sm text-pearl-muted dark:text-obsidian-muted max-w-sm leading-relaxed">
              Brand-governed creative production infrastructure combining SceneGraph v1.0, BrandDNA enforcement, WaveSurfer audio mastering, TypeVault offline fonts, and Campaign Factory automation.
            </p>
            <div>
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-mono bg-obsidian-sienna/12 text-pearl-sienna dark:text-obsidian-sand border border-obsidian-sienna/35">
                <ShieldCheck className="w-3.5 h-3.5" />
                Local-First Clean-Room Architecture
              </span>
            </div>
          </div>

          <div className="space-y-3">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Studio Suite
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><Link to="/features" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">All 15 Studios</Link></li>
              <li><Link to="/showcase" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Templates &amp; Assets</Link></li>
              <li><Link to="/download" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Desktop Download</Link></li>
              <li><a href={STUDIO_WEB_URL} className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Launch Online Studio</a></li>
            </ul>
          </div>

          <div className="space-y-3">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Documentation
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><Link to="/docs" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">System Requirements</Link></li>
              <li><Link to="/docs" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Installation Guide</Link></li>
              <li><Link to="/login" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Account &amp; Auth</Link></li>
              <li><Link to="/pricing" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Deployment Tiers</Link></li>
            </ul>
          </div>

          <div className="space-y-3">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Company &amp; Legal
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><Link to="/about" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Engineering Architecture</Link></li>
              <li><Link to="/contact" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Support &amp; Contact</Link></li>
              <li><Link to="/privacy" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Privacy Policy</Link></li>
              <li><Link to="/terms" className="hover:text-pearl-accent dark:hover:text-obsidian-sand">Terms of Service</Link></li>
            </ul>
          </div>
        </div>

        <div className="pt-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-pearl-muted dark:text-obsidian-muted">
          <div>© {new Date().getFullYear()} UniEraX Creator Engine. Independently Transferable Clean-Room Asset.</div>
          <div className="flex items-center gap-3 font-mono">
            <span>ATELIER · FastAPI + React + Electron</span>
            <span>•</span>
            <span className="text-pearl-accent dark:text-obsidian-sand">v1.1.0-RC.3</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
