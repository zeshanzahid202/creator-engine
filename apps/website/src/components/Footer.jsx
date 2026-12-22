import React from "react";
import { Link } from "react-router-dom";
import { ShieldCheck } from "lucide-react";
import { STUDIO_WEB_URL } from "../data/productFacts.js";

export function Footer() {
  return (
    <footer className="border-t border-pearl-border dark:border-obsidian-border bg-obsidian-bg text-obsidian-text pt-16 pb-10">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Oversized Editorial Footer Masthead */}
        <div className="pb-12 mb-12 border-b border-obsidian-border flex flex-col lg:flex-row lg:items-end justify-between gap-6">
          <div>
            <div style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, letterSpacing: "0.14em", textTransform: "uppercase", color: "#FF4A1F" }}>
              Local-First Creative Automation · v1.1.0-RC.3
            </div>
            <div style={{ fontFamily: "Clash Display, system-ui, sans-serif", fontSize: "clamp(2.2rem, 5.4vw, 4.4rem)", fontWeight: 700, lineHeight: 0.96, color: "#F4EEE3", marginTop: 10 }}>
              CREATOR <span style={{ color: "transparent", WebkitTextStroke: "1.2px #F4EEE3" }}>ENGINE.</span>
            </div>
          </div>
          <div className="flex flex-wrap gap-3">
            <a href={STUDIO_WEB_URL} className="dw-btn dw-btn-primary">Launch Local Studio</a>
            <Link to="/download" className="dw-btn dw-btn-dark-ghost">Windows RC Status</Link>
          </div>
        </div>

        {/* Extensive 5-Column Directory */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-10 pb-12 border-b border-obsidian-border">
          <div className="lg:col-span-1 space-y-4">
            <p className="text-sm text-obsidian-muted leading-relaxed">
              Project Launcher + 16 studio modules over FastAPI (224 endpoints), SQLite (38 tables),
              TypeScript &amp; Python SDKs, and Electron.
            </p>
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm text-[11px] font-mono border border-obsidian-border text-obsidian-sand">
              <ShieldCheck className="w-3.5 h-3.5" style={{ color: "#FF4A1F" }} />
              13 Working · 4 Partial · 0 Broken
            </span>
          </div>

          <div className="space-y-3">
            <h4 className="text-[11px] font-mono uppercase tracking-widest text-obsidian-sand">Studios</h4>
            <ul className="space-y-2 text-sm text-obsidian-muted">
              <li><Link to="/features" className="hover:text-obsidian-text">All 16 Modules</Link></li>
              <li><Link to="/editor" className="hover:text-obsidian-text">Video &amp; Design Editor</Link></li>
              <li><Link to="/clipping" className="hover:text-obsidian-text">Clipping Studio</Link></li>
              <li><Link to="/showcase" className="hover:text-obsidian-text">Sample Starter Kits</Link></li>
            </ul>
          </div>

          <div className="space-y-3">
            <h4 className="text-[11px] font-mono uppercase tracking-widest text-obsidian-sand">Solutions</h4>
            <ul className="space-y-2 text-sm text-obsidian-muted">
              <li><Link to="/solutions/creators" className="hover:text-obsidian-text">For Creators</Link></li>
              <li><Link to="/solutions/agencies" className="hover:text-obsidian-text">For Agencies</Link></li>
              <li><Link to="/pricing" className="hover:text-obsidian-text">Proposed Plans (TBD)</Link></li>
              <li><Link to="/download" className="hover:text-obsidian-text">Desktop RC Package</Link></li>
            </ul>
          </div>

          <div className="space-y-3">
            <h4 className="text-[11px] font-mono uppercase tracking-widest text-obsidian-sand">Architecture</h4>
            <ul className="space-y-2 text-sm text-obsidian-muted">
              <li><Link to="/docs" className="hover:text-obsidian-text">Technical Docs</Link></li>
              <li><Link to="/about" className="hover:text-obsidian-text">System Overview</Link></li>
              <li><Link to="/login" className="hover:text-obsidian-text">Sign In</Link></li>
              <li><Link to="/signup" className="hover:text-obsidian-text">Create Account</Link></li>
            </ul>
          </div>

          <div className="space-y-3">
            <h4 className="text-[11px] font-mono uppercase tracking-widest text-obsidian-sand">Company &amp; Legal</h4>
            <ul className="space-y-2 text-sm text-obsidian-muted">
              <li><Link to="/contact" className="hover:text-obsidian-text">Contact</Link></li>
              <li><Link to="/privacy" className="hover:text-obsidian-text">Privacy Policy</Link></li>
              <li><Link to="/terms" className="hover:text-obsidian-text">Terms of Service</Link></li>
              <li className="text-xs font-mono text-obsidian-muted pt-1">Unsigned RC · Host Python/FFmpeg req.</li>
            </ul>
          </div>
        </div>

        <div className="pt-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-obsidian-muted font-mono">
          <div>© {new Date().getFullYear()} UniEraX Creator Engine · Local-First Architecture.</div>
          <div className="flex items-center gap-3">
            <span>FastAPI · SQLite · React · Electron</span>
            <span>·</span>
            <span className="text-obsidian-sand">v1.1.0-RC.3</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
