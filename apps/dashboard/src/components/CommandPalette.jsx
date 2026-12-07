import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Search,
  LayoutDashboard,
  FolderKanban,
  Film,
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
  X,
  Palette
} from "lucide-react";
import { useDashboardStore } from "../stores/useDashboardStore.js";
import { useTheme } from "@unierax/ui";

const COMMAND_ITEMS = [
  { label: "Dashboard Overview", path: "/", icon: LayoutDashboard, category: "WORKSPACE" },
  { label: "Projects Directory", path: "/projects", icon: FolderKanban, category: "WORKSPACE" },
  { label: "Media Library", path: "/media-library", icon: Film, category: "WORKSPACE" },
  { label: "Brand Kits Management", path: "/brand-kits", icon: Palette, category: "WORKSPACE" },

  { label: "AI Clipping Studio", path: "/clipping", icon: Scissors, category: "CREATION" },
  { label: "Creator Canvas Video Editor", path: "/editor", icon: Sparkles, category: "CREATION" },
  { label: "Animated Caption Studio", path: "/captions", icon: Subtitles, category: "CREATION" },
  { label: "Smart Reframe 9:16", path: "/smart-reframe", icon: Smartphone, category: "CREATION" },
  { label: "Enhancement Lab", path: "/enhancement", icon: Sliders, category: "CREATION" },
  { label: "Color Grading Studio", path: "/color-grading", icon: SunMedium, category: "CREATION" },
  { label: "AI Writing Studio", path: "/ai-writing", icon: PenTool, category: "CREATION" },
  { label: "Thumbnail Studio", path: "/thumbnails", icon: Image, category: "CREATION" },

  { label: "Content Planner", path: "/planner", icon: Calendar, category: "GROWTH" },
  { label: "Trend Intelligence", path: "/trends", icon: TrendingUp, category: "GROWTH" },
  { label: "Content Analytics", path: "/analytics", icon: BarChart3, category: "GROWTH" },
  { label: "Multi-Platform Publishing", path: "/publishing", icon: Share2, category: "GROWTH" },
  { label: "Automation Builder", path: "/automations", icon: Cpu, category: "GROWTH" },

  { label: "Agency Workspace", path: "/agency", icon: Briefcase, category: "MANAGEMENT" },
  { label: "Client Management", path: "/clients", icon: Users, category: "MANAGEMENT" },
  { label: "Team Collaboration", path: "/team", icon: UserCheck, category: "MANAGEMENT" },
  { label: "Approval Queue", path: "/approvals", icon: CheckSquare, category: "MANAGEMENT" },
  { label: "Billing & Subscriptions", path: "/billing", icon: CreditCard, category: "MANAGEMENT" },
  { label: "Notifications Center", path: "/notifications", icon: Bell, category: "MANAGEMENT" },
  { label: "Super Admin Console", path: "/admin", icon: ShieldAlert, category: "ADMIN" },
  { label: "System Settings", path: "/settings", icon: Settings, category: "MANAGEMENT" }
];

export function CommandPalette() {
  const { commandPaletteOpen, setCommandPaletteOpen } = useDashboardStore();
  const [query, setQuery] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);
  const navigate = useNavigate();
  const { setTheme } = useTheme();

  useEffect(() => {
    const handleKeyDown = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCommandPaletteOpen(!commandPaletteOpen);
      }
      if (e.key === "Escape" && commandPaletteOpen) {
        setCommandPaletteOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [commandPaletteOpen, setCommandPaletteOpen]);

  const filtered = COMMAND_ITEMS.filter((item) =>
    item.label.toLowerCase().includes(query.toLowerCase()) ||
    item.category.toLowerCase().includes(query.toLowerCase())
  );

  const handleSelect = (item) => {
    navigate(item.path);
    setCommandPaletteOpen(false);
    setQuery("");
  };

  if (!commandPaletteOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center pt-20 px-4 bg-black/70 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="w-full max-w-xl rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-2xl overflow-hidden flex flex-col">
        {/* Search Input Bar */}
        <div className="p-4 border-b border-pearl-border dark:border-obsidian-border flex items-center gap-3">
          <Search className="w-5 h-5 text-pearl-muted dark:text-obsidian-muted shrink-0" />
          <input
            autoFocus
            type="text"
            placeholder="Type a command or jump to studio... (Press ESC to close)"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setSelectedIndex(0);
            }}
            className="flex-1 bg-transparent text-sm text-pearl-text dark:text-white focus:outline-none placeholder:text-pearl-muted dark:placeholder:text-obsidian-muted"
          />
          <button
            onClick={() => setCommandPaletteOpen(false)}
            className="p-1 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Results List */}
        <div className="max-h-80 overflow-y-auto p-2 space-y-1">
          {filtered.length === 0 ? (
            <div className="p-6 text-center text-xs text-pearl-muted dark:text-obsidian-muted">
              No matching modules or actions found.
            </div>
          ) : (
            filtered.map((item, index) => {
              const Icon = item.icon;
              return (
                <button
                  key={item.path}
                  onClick={() => handleSelect(item)}
                  className={`w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-left text-xs transition-colors ${
                    index === selectedIndex
                      ? "bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-accent dark:text-obsidian-accent font-semibold"
                      : "text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated/60 dark:hover:bg-obsidian-elevated/60"
                  }`}
                >
                  <div className="flex items-center gap-2.5">
                    <Icon className="w-4 h-4 text-pearl-muted dark:text-obsidian-muted shrink-0" />
                    <span>{item.label}</span>
                  </div>
                  <span className="font-mono text-[10px] text-pearl-muted dark:text-obsidian-muted uppercase px-1.5 py-0.5 rounded bg-pearl-border/40 dark:bg-obsidian-border/40">
                    {item.category}
                  </span>
                </button>
              );
            })
          )}
        </div>

        {/* Quick Theme Actions Footer */}
        <div className="p-3 border-t border-pearl-border dark:border-obsidian-border bg-pearl-elevated/50 dark:bg-obsidian-elevated/50 flex items-center justify-between text-[11px] text-pearl-muted dark:text-obsidian-muted">
          <div className="flex items-center gap-2">
            <span>Theme:</span>
            <button
              onClick={() => setTheme("dark")}
              className="hover:underline font-mono text-obsidian-accent"
            >
              Dark
            </button>
            <span>•</span>
            <button
              onClick={() => setTheme("light")}
              className="hover:underline font-mono text-pearl-accent"
            >
              Light
            </button>
          </div>
          <div className="flex items-center gap-1 font-mono">
            <kbd className="px-1.5 py-0.5 rounded bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border">ESC</kbd> to exit
          </div>
        </div>
      </div>
    </div>
  );
}
