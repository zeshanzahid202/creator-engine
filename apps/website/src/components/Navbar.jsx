import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { ArrowRight, Download, Menu, X } from "lucide-react";
import { ThemeToggle } from "@unierax/ui";
import { STUDIO_WEB_URL } from "../data/productFacts.js";

export function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();

  const navLinks = [
    { label: "16 Modules", path: "/features" },
    { label: "Templates", path: "/showcase" },
    { label: "Docs", path: "/docs" },
    { label: "Download", path: "/download" },
    { label: "Pricing", path: "/pricing" },
    { label: "Account", path: "/login" },
  ];

  return (
    <header className="sticky top-0 z-50 backdrop-blur-xl bg-pearl-bg/95 dark:bg-obsidian-bg/95 border-b border-pearl-border dark:border-obsidian-border transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        <Link to="/" className="flex items-center gap-2.5 shrink-0">
          <svg width="28" height="28" viewBox="0 0 32 32" aria-hidden="true">
            <rect x="2" y="2" width="28" height="28" rx="7" fill="#E63E14" />
            <text x="16" y="22" textAnchor="middle" fill="#F4EEE3" fontFamily="system-ui, sans-serif" fontSize="16" fontWeight="700">C</text>
          </svg>
          <div className="flex flex-col">
            <span className="font-serif font-bold text-base tracking-tight text-pearl-text dark:text-obsidian-text">
              Creator Engine
            </span>
            <span className="text-[10px] font-mono tracking-wider uppercase text-pearl-muted dark:text-obsidian-muted -mt-1">
              Darkroom Editorial
            </span>
          </div>
        </Link>

        <nav className="hidden lg:flex items-center gap-1">
          {navLinks.map((item) => {
            const active = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`px-3 py-1.5 text-sm font-medium rounded-lg transition-colors ${
                  active
                    ? "text-pearl-accent dark:text-obsidian-sand bg-pearl-elevated dark:bg-obsidian-elevated font-semibold"
                    : "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-obsidian-text hover:bg-pearl-elevated/60 dark:hover:bg-obsidian-surface"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="hidden md:flex items-center gap-2.5 shrink-0">
          <ThemeToggle />
          <a
            href={STUDIO_WEB_URL}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-sm font-semibold border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface text-pearl-text dark:text-obsidian-text hover:border-obsidian-accent transition-colors"
          >
            <span>Launch Studio</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </a>
          <Link
            to="/download"
            className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-full text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-obsidian-text hover:bg-obsidian-accent-hover transition-colors"
          >
            <Download className="w-3.5 h-3.5" />
            <span>RC Package</span>
          </Link>
        </div>

        <div className="flex md:hidden items-center gap-2">
          <ThemeToggle />
          <button
            onClick={() => setMobileOpen(!mobileOpen)}
            className="p-2 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:bg-pearl-elevated dark:hover:bg-obsidian-surface"
            aria-label="Toggle Menu"
          >
            {mobileOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="md:hidden border-t border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface px-4 py-4 space-y-2">
          {navLinks.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              onClick={() => setMobileOpen(false)}
              className="block px-3 py-2 rounded-lg text-sm font-medium text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated"
            >
              {item.label}
            </Link>
          ))}
          <div className="pt-2 flex flex-col gap-2">
            <a href={STUDIO_WEB_URL} className="w-full text-center px-4 py-2 rounded-full text-sm font-semibold border border-pearl-border dark:border-obsidian-border">
              Launch Studio
            </a>
            <Link to="/download" onClick={() => setMobileOpen(false)} className="w-full text-center px-4 py-2 rounded-full text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-obsidian-text">
              RC Package
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}
