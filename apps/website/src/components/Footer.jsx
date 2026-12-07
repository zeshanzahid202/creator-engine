import React from "react";
import { Link } from "react-router-dom";
import { Sparkles, Github, Twitter, Youtube, ShieldCheck, Heart } from "lucide-react";

export function Footer() {
  return (
    <footer className="border-t border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface pt-16 pb-12 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-10 pb-12 border-b border-pearl-border/80 dark:border-obsidian-border/80">
          {/* Brand info */}
          <div className="md:col-span-2 space-y-4">
            <Link to="/" className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-pearl-accent to-pearl-ai dark:from-obsidian-accent dark:to-obsidian-ai p-0.5 shadow-md">
                <div className="w-full h-full bg-pearl-surface dark:bg-obsidian-bg rounded-[10px] flex items-center justify-center">
                  <Sparkles className="w-4 h-4 text-pearl-accent dark:text-obsidian-accent" />
                </div>
              </div>
              <span className="font-heading font-bold text-xl tracking-tight text-pearl-text dark:text-white">
                UniEraX Creator Engine
              </span>
            </Link>
            <p className="text-sm text-pearl-muted dark:text-obsidian-muted max-w-sm leading-relaxed">
              One Video. Endless Possibilities. The all-in-one AI-driven content operating system built for high-output solo creators, production studios, and multi-client growth agencies.
            </p>
            <div className="flex items-center gap-3 pt-2">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-mono bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                <ShieldCheck className="w-3.5 h-3.5" />
                Local AI Privacy Standard
              </span>
            </div>
          </div>

          {/* Product links */}
          <div className="space-y-3">
            <h4 className="font-heading text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Studio Suite
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><Link to="/clipping" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">AI Clipping Studio</Link></li>
              <li><Link to="/editor" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Creator Canvas Editor</Link></li>
              <li><Link to="/features" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Animated Captions</Link></li>
              <li><Link to="/features" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Smart Reframe 9:16</Link></li>
              <li><Link to="/features" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Enhancement Lab</Link></li>
              <li><Link to="/features" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Thumbnail Studio</Link></li>
            </ul>
          </div>

          {/* Solutions & Growth */}
          <div className="space-y-3">
            <h4 className="font-heading text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Workspaces
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><Link to="/solutions/creators" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">For Solo Creators</Link></li>
              <li><Link to="/solutions/agencies" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">For Creative Agencies</Link></li>
              <li><Link to="/pricing" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Pricing & Plans</Link></li>
              <li><a href="http://localhost:3001/automations" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Automation Builder</a></li>
              <li><a href="http://localhost:3001/trends" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Trend Intelligence</a></li>
            </ul>
          </div>

          {/* Legal & Governance */}
          <div className="space-y-3">
            <h4 className="font-heading text-xs font-semibold uppercase tracking-wider text-pearl-text dark:text-white">
              Trust & Legal
            </h4>
            <ul className="space-y-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              <li><Link to="/about" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">About Architecture</Link></li>
              <li><Link to="/contact" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Support & Contact</Link></li>
              <li><Link to="/privacy" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Privacy Policy</Link></li>
              <li><Link to="/terms" className="hover:text-pearl-accent dark:hover:text-obsidian-accent transition-colors">Terms of Service</Link></li>
              <li><span className="text-xs text-pearl-muted/70 dark:text-obsidian-muted/70">Open-Source Audit: Approved</span></li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="pt-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-pearl-muted dark:text-obsidian-muted">
          <div>
            © {new Date().getFullYear()} UniEraX Creator Engine. All rights reserved.
          </div>
          <div className="flex items-center gap-4">
            <span>Local AI Engineering Stack</span>
            <span>•</span>
            <span>FastAPI + Vite React</span>
            <span>•</span>
            <span className="font-mono text-pearl-accent dark:text-obsidian-accent">v1.0.0-phase1</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
