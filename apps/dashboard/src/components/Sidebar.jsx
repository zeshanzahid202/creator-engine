import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import {
  LayoutDashboard,
  FolderKanban,
  Film,
  Palette,
  Scissors,
  Sparkles,
  Subtitles,
  Smartphone,
  Sliders,
  SunMedium,
  PenTool,
  Image,
  Calendar,
  TrendingUp,
  BarChart3,
  Share2,
  Cpu,
  Briefcase,
  Users,
  UserCheck,
  CheckSquare,
  CreditCard,
  Bell,
  ShieldAlert,
  Settings,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Activity,
  HardDrive
} from "lucide-react";
import { useDashboardStore } from "../stores/useDashboardStore.js";
import { useWorkspace } from "../contexts/WorkspaceContext.jsx";
import { NAVIGATION_SECTIONS } from "@unierax/shared";
import { Badge } from "@unierax/ui";

const ICON_MAP = {
  LayoutDashboard,
  FolderKanban,
  Film,
  Palette,
  Scissors,
  Sparkles,
  Subtitles,
  Smartphone,
  Sliders,
  SunMedium,
  PenTool,
  Image,
  Calendar,
  TrendingUp,
  BarChart3,
  Share2,
  Cpu,
  Briefcase,
  Users,
  UserCheck,
  CheckSquare,
  CreditCard,
  Bell,
  ShieldAlert,
  Settings
};

export function Sidebar() {
  const location = useLocation();
  const {
    sidebarCollapsed,
    toggleSidebar,
    localAiStatus
  } = useDashboardStore();
  const { workspaces, activeWorkspace, selectWorkspace, userRole } = useWorkspace();

  const [workspaceMenuOpen, setWorkspaceMenuOpen] = useState(false);

  const currentWs = activeWorkspace || {
    id: "default",
    name: "Apex Media Agency",
    plan_type: "agency_pro"
  };

  return (
    <aside
      className={`relative flex flex-col border-r border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface transition-all duration-200 select-none ${
        sidebarCollapsed ? "w-20" : "w-64"
      }`}
    >
      {/* 1. Brand & Workspace Header */}
      <div className="h-16 border-b border-pearl-border dark:border-obsidian-border px-4 flex items-center justify-between">
        {!sidebarCollapsed && (
          <Link to="/" className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-pearl-accent to-pearl-ai dark:from-obsidian-accent dark:to-obsidian-ai p-0.5 shadow-md">
              <div className="w-full h-full bg-pearl-surface dark:bg-obsidian-bg rounded-[10px] flex items-center justify-center">
                <Sparkles className="w-4 h-4 text-pearl-accent dark:text-obsidian-accent" />
              </div>
            </div>
            <div className="flex flex-col">
              <span className="font-heading font-bold text-sm tracking-tight text-pearl-text dark:text-white">
                UniEraX
              </span>
              <span className="text-[9px] font-mono tracking-widest uppercase text-pearl-muted dark:text-obsidian-muted -mt-0.5">
                Studio OS
              </span>
            </div>
          </Link>
        )}
        {sidebarCollapsed && (
          <Link to="/" className="mx-auto">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-obsidian-accent to-obsidian-ai p-0.5 flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-white" />
            </div>
          </Link>
        )}

        <button
          onClick={toggleSidebar}
          className="p-1.5 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated transition-colors"
          title={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {sidebarCollapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
      </div>

      {/* 2. Workspace Selector */}
      <div className="p-3 border-b border-pearl-border/60 dark:border-obsidian-border/60 relative">
        <button
          onClick={() => setWorkspaceMenuOpen(!workspaceMenuOpen)}
          className={`w-full flex items-center justify-between p-2 rounded-xl bg-pearl-elevated/70 dark:bg-obsidian-elevated/70 border border-pearl-border dark:border-obsidian-border text-left hover:border-obsidian-accent/40 transition-colors ${
            sidebarCollapsed ? "justify-center" : ""
          }`}
        >
          <div className="flex items-center gap-2 overflow-hidden">
            <span className="text-base">{currentWs.avatar || "🏢"}</span>
            {!sidebarCollapsed && (
              <div className="truncate">
                <div className="text-xs font-bold text-pearl-text dark:text-white truncate">
                  {currentWs.name}
                </div>
                <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted capitalize flex items-center gap-1.5">
                  <span>{currentWs.plan_type || currentWs.plan || "Agency Pro"}</span>
                  <span className="px-1 py-0.2 bg-obsidian-accent/15 text-obsidian-accent text-[8px] font-mono rounded">
                    {userRole}
                  </span>
                </div>
              </div>
            )}
          </div>
          {!sidebarCollapsed && <ChevronDown className="w-3.5 h-3.5 text-pearl-muted dark:text-obsidian-muted shrink-0" />}
        </button>

        {/* Workspace Dropdown */}
        {workspaceMenuOpen && (
          <div className="absolute top-full left-3 right-3 z-30 mt-1 rounded-xl bg-pearl-surface dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border shadow-xl p-1.5 space-y-1">
            {workspaces.map((ws) => (
              <button
                key={ws.id}
                onClick={() => {
                  selectWorkspace(ws);
                  setWorkspaceMenuOpen(false);
                }}
                className={`w-full flex items-center gap-2 p-2 rounded-lg text-left text-xs transition-colors ${
                  currentWs.id === ws.id
                    ? "bg-obsidian-accent/15 text-obsidian-accent font-bold"
                    : "text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-surface"
                }`}
              >
                <span>{ws.avatar || "⚡"}</span>
                <div className="truncate">
                  <div className="truncate font-semibold">{ws.name}</div>
                  <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted capitalize">
                    {ws.plan_type || ws.plan || "Pro"}
                  </div>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* 3. Navigation Links (Scrollable) */}
      <div className="flex-1 overflow-y-auto px-3 py-4 space-y-6">
        {NAVIGATION_SECTIONS.map((section) => (
          <div key={section.title} className="space-y-1">
            {!sidebarCollapsed && (
              <div className="px-3 text-[10px] font-mono font-semibold tracking-wider uppercase text-pearl-muted dark:text-obsidian-muted mb-1.5">
                {section.title}
              </div>
            )}
            {section.items.map((item) => {
              const Icon = ICON_MAP[item.icon] || LayoutDashboard;
              const active = location.pathname === item.path;

              return (
                <Link
                  key={item.id}
                  to={item.path}
                  title={sidebarCollapsed ? item.label : undefined}
                  className={`flex items-center justify-between px-3 py-2 rounded-xl text-xs font-medium transition-all ${
                    active
                      ? "bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-accent dark:text-obsidian-accent font-semibold shadow-sm border border-pearl-border/80 dark:border-obsidian-border"
                      : "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-obsidian-text hover:bg-pearl-elevated/50 dark:hover:bg-obsidian-elevated/40"
                  } ${sidebarCollapsed ? "justify-center px-0" : ""}`}
                >
                  <div className="flex items-center gap-2.5 truncate">
                    <Icon className="w-4 h-4 shrink-0" />
                    {!sidebarCollapsed && <span className="truncate">{item.label}</span>}
                  </div>
                  {!sidebarCollapsed && item.badge && (
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded-md bg-pearl-border/40 dark:bg-obsidian-border/60 text-pearl-text dark:text-obsidian-text">
                      {item.badge}
                    </span>
                  )}
                </Link>
              );
            })}
          </div>
        ))}
      </div>

      {/* 4. Local AI Diagnostics Footprint */}
      <div className="p-3 border-t border-pearl-border dark:border-obsidian-border bg-pearl-elevated/30 dark:bg-obsidian-elevated/30">
        {!sidebarCollapsed ? (
          <div className="p-2.5 rounded-xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-1.5">
            <div className="flex items-center justify-between text-[11px] font-bold text-pearl-text dark:text-white">
              <span className="flex items-center gap-1.5">
                <Activity className="w-3.5 h-3.5 text-emerald-500 animate-pulse" />
                Local AI Engine
              </span>
              <span className="font-mono text-[9px] text-emerald-500 bg-emerald-500/10 px-1 rounded">READY</span>
            </div>
            <div className="text-[10px] font-mono text-pearl-muted dark:text-obsidian-muted flex justify-between">
              <span>Whisper:</span>
              <span className="text-obsidian-ai font-semibold">INT8 (CPU)</span>
            </div>
            <div className="text-[10px] font-mono text-pearl-muted dark:text-obsidian-muted flex justify-between">
              <span>Vision:</span>
              <span className="text-obsidian-accent font-semibold">MediaPipe</span>
            </div>
          </div>
        ) : (
          <div className="flex justify-center" title="Local AI Engine Ready">
            <Activity className="w-4 h-4 text-emerald-500" />
          </div>
        )}
      </div>
    </aside>
  );
}
