import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Sparkles, Menu, X, ArrowRight, Layers, Film, Scissors, Users, Shield, Cpu } from "lucide-react";
import { ThemeToggle } from "@unierax/ui";

export function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();

  const navLinks = [
    { label: "Features", path: "/features" },
    { label: "AI Clipping", path: "/clipping" },
    { label: "Video Editor", path: "/editor" },
    { label: "For Creators", path: "/solutions/creators" },
    { label: "For Agencies", path: "/solutions/agencies" },
    { label: "Pricing", path: "/pricing" }
  ];

  return (
    <header className="sticky top-0 z-50 backdrop-blur-xl bg-pearl-bg/80 dark:bg-obsidian-bg/85 border-b border-pearl-border/80 dark:border-obsidian-border/80 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand Logo */}
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-pearl-accent to-pearl-ai dark:from-obsidian-accent dark:to-obsidian-ai p-0.5 shadow-lg shadow-purple-500/20 group-hover:scale-105 transition-transform">
            <div className="w-full h-full bg-pearl-surface dark:bg-obsidian-bg rounded-[10px] flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-pearl-accent dark:text-obsidian-accent" />
            </div>
          </div>
          <div className="flex flex-col">
            <span className="font-heading font-bold text-lg tracking-tight bg-gradient-to-r from-pearl-text via-pearl-accent to-pearl-ai dark:from-white dark:via-obsidian-text dark:to-obsidian-accent bg-clip-text text-transparent">
              UniEraX
            </span>
            <span className="text-[10px] font-mono tracking-widest uppercase text-pearl-muted dark:text-obsidian-muted -mt-1">
              Creator Engine
            </span>
          </div>
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden lg:flex items-center gap-1">
          {navLinks.map((item) => {
            const active = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`px-3 py-1.5 text-sm font-medium rounded-lg transition-colors ${
                  active
                    ? "text-pearl-accent dark:text-obsidian-accent bg-pearl-elevated dark:bg-obsidian-elevated"
                    : "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-obsidian-text hover:bg-pearl-elevated/50 dark:hover:bg-obsidian-surface/60"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        {/* Actions */}
        <div className="hidden md:flex items-center gap-3">
          <ThemeToggle />
          <Link
            to="/login"
            className="px-3.5 py-1.5 text-sm font-medium text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-obsidian-text transition-colors"
          >
            Sign In
          </Link>
          <a
            href="http://localhost:3001"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-pearl-accent to-purple-700 dark:from-obsidian-accent dark:to-purple-500 text-white dark:text-obsidian-bg shadow-lg shadow-purple-500/20 hover:brightness-110 active:scale-95 transition-all"
          >
            <span>Launch Studio</span>
            <ArrowRight className="w-4 h-4" />
          </a>
        </div>

        {/* Mobile menu trigger */}
        <div className="flex md:hidden items-center gap-2">
          <ThemeToggle />
          <button
            onClick={() => setMobileOpen(!mobileOpen)}
            className="p-2 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:bg-pearl-elevated dark:hover:bg-obsidian-surface"
          >
            {mobileOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="md:hidden border-b border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface px-4 pt-3 pb-6 space-y-2">
          {navLinks.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              onClick={() => setMobileOpen(false)}
              className="block px-3 py-2 text-base font-medium rounded-lg text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated"
            >
              {item.label}
            </Link>
          ))}
          <div className="pt-4 border-t border-pearl-border dark:border-obsidian-border flex flex-col gap-2">
            <Link
              to="/login"
              onClick={() => setMobileOpen(false)}
              className="text-center py-2 text-sm font-medium text-pearl-muted dark:text-obsidian-muted"
            >
              Sign In
            </Link>
            <a
              href="http://localhost:3001"
              className="w-full text-center py-2.5 rounded-xl font-semibold bg-obsidian-accent text-obsidian-bg"
            >
              Launch Studio OS (Port 3001)
            </a>
          </div>
        </div>
      )}
    </header>
  );
}
