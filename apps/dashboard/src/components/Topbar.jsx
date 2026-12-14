import React, { useState } from "react";
import { useLocation, Link } from "react-router-dom";
import {
  Search,
  Bell,
  Sparkles,
  Plus,
  ChevronRight,
  ExternalLink,
  Shield,
  User,
  LogOut,
  Sliders,
  LogIn,
  RotateCcw
} from "lucide-react";
import { ThemeToggle, Button, Badge } from "@unierax/ui";
import { useDashboardStore } from "../stores/useDashboardStore.js";
import { useAuth } from "../contexts/AuthContext.jsx";

export function Topbar() {
  const location = useLocation();
  const { setCommandPaletteOpen, setNotificationPanelOpen } = useDashboardStore();
  const { user, profile, logout, setAuthModalOpen, setOnboardingOpen } = useAuth();
  const [profileOpen, setProfileOpen] = useState(false);

  // Generate clean breadcrumbs
  const pathParts = location.pathname.split("/").filter(Boolean);
  const pageTitle = pathParts.length === 0 ? "Overview" : pathParts[pathParts.length - 1].replace("-", " ").toUpperCase();

  const userDisplayName = profile?.full_name || user?.email?.split("@")[0] || "Creator";
  const userInitials = (profile?.full_name
    ? profile.full_name.split(" ").map((n) => n[0]).join("")
    : user?.email ? user.email.slice(0, 2).toUpperCase() : "UX").slice(0, 2);

  return (
    <header className="h-16 border-b border-pearl-border dark:border-obsidian-border bg-pearl-surface/80 dark:bg-obsidian-surface/85 backdrop-blur-xl px-4 sm:px-6 flex items-center justify-between sticky top-0 z-40">
      {/* 1. Breadcrumbs */}
      <div className="flex items-center gap-2 text-xs font-medium text-pearl-muted dark:text-obsidian-muted">
        <Link to="/" className="hover:text-pearl-text dark:hover:text-white transition-colors">
          UniEraX
        </Link>
        <ChevronRight className="w-3.5 h-3.5 text-pearl-border dark:text-obsidian-border" />
        <span className="font-semibold text-pearl-text dark:text-white capitalize">
          {pageTitle}
        </span>
      </div>

      {/* 2. Global Search / Command Palette Trigger */}
      <button
        onClick={() => setCommandPaletteOpen(true)}
        className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs text-pearl-muted dark:text-obsidian-muted hover:border-obsidian-accent/50 transition-all w-64 whitespace-nowrap justify-between shadow-inner"
      >
        <div className="flex items-center gap-2 whitespace-nowrap overflow-hidden">
          <Search className="w-3.5 h-3.5 shrink-0" />
          <span className="whitespace-nowrap truncate">Search studios & projects...</span>
        </div>
        <kbd className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-obsidian-text whitespace-nowrap shrink-0">
          Ctrl K
        </kbd>
      </button>

      {/* 3. Action Group */}
      <div className="flex items-center gap-3 shrink-0">
        {/* Marketing Website Link */}
        <a
          href="http://localhost:3000"
          target="_blank"
          rel="noreferrer"
          title="Open Public Marketing Site"
          className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated border border-transparent hover:border-pearl-border dark:hover:border-obsidian-border transition-all whitespace-nowrap shrink-0"
        >
          <span>Website</span>
          <ExternalLink className="w-3 h-3 shrink-0" />
        </a>

        {/* New Project Quick Action */}
        <Link to="/clipping" className="shrink-0">
          <Button size="sm" variant="ai" className="whitespace-nowrap">
            <Plus className="w-3.5 h-3.5 shrink-0" />
            <span className="hidden sm:inline whitespace-nowrap">New Project</span>
          </Button>
        </Link>

        {/* Theme Switcher */}
        <ThemeToggle />

        {/* Notification Bell */}
        <button
          onClick={() => setNotificationPanelOpen(true)}
          className="p-2 rounded-xl text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border relative transition-colors"
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-obsidian-ai ring-2 ring-obsidian-surface" />
        </button>

        {/* User Profile */}
        <div className="relative">
          <button
            onClick={() => setProfileOpen(!profileOpen)}
            className="flex items-center gap-2 p-1 rounded-xl hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated transition-colors"
          >
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-obsidian-accent to-obsidian-ai text-obsidian-bg font-bold flex items-center justify-center text-xs shadow-sm uppercase">
              {userInitials}
            </div>
          </button>

          {profileOpen && (
            <div className="absolute right-0 mt-2 w-56 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-2xl p-2 space-y-1 z-50 animate-in fade-in zoom-in-95 duration-150">
              <div className="px-3 py-2 border-b border-pearl-border/60 dark:border-obsidian-border/60">
                <div className="text-xs font-bold text-pearl-text dark:text-white truncate">{userDisplayName}</div>
                <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted truncate">{user?.email || "Guest Mode"}</div>
                <div className="mt-1 inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-obsidian-accent/10 text-obsidian-accent text-[9px] font-mono capitalize">
                  {profile?.creator_type?.replace("_", " ") || "Creator OS"}
                </div>
              </div>

              <button
                onClick={() => {
                  setProfileOpen(false);
                  setAuthModalOpen(true);
                }}
                className="w-full flex items-center gap-2 px-3 py-1.5 text-xs rounded-lg text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated text-left"
              >
                <LogIn className="w-3.5 h-3.5 text-obsidian-accent" />
                <span>Switch / Sign In</span>
              </button>

              <button
                onClick={() => {
                  setProfileOpen(false);
                  setOnboardingOpen(true);
                }}
                className="w-full flex items-center gap-2 px-3 py-1.5 text-xs rounded-lg text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated text-left"
              >
                <RotateCcw className="w-3.5 h-3.5 text-purple-400" />
                <span>Rerun Onboarding</span>
              </button>

              <Link
                to="/settings"
                onClick={() => setProfileOpen(false)}
                className="flex items-center gap-2 px-3 py-1.5 text-xs rounded-lg text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated"
              >
                <Sliders className="w-3.5 h-3.5" />
                <span>Account Settings</span>
              </Link>
              <Link
                to="/admin"
                onClick={() => setProfileOpen(false)}
                className="flex items-center gap-2 px-3 py-1.5 text-xs rounded-lg text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated"
              >
                <Shield className="w-3.5 h-3.5" />
                <span>Super Admin</span>
              </Link>
              <button
                onClick={() => {
                  setProfileOpen(false);
                  logout();
                }}
                className="w-full flex items-center gap-2 px-3 py-1.5 text-xs rounded-lg text-red-500 hover:bg-red-500/10 text-left"
              >
                <LogOut className="w-3.5 h-3.5" />
                <span>Sign Out</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
