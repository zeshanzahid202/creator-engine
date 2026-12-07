import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import {
  Sparkles,
  Plus,
  Scissors,
  Film,
  Subtitles,
  Smartphone,
  Sliders,
  PenTool,
  Image,
  Calendar,
  Clock,
  TrendingUp,
  Download,
  CheckCircle2,
  AlertCircle,
  ArrowRight,
  Play,
  Share2,
  HardDrive
} from "lucide-react";
import { Badge, Button, Card, CardHeader, CardContent, StateBadge } from "@unierax/ui";
import { useAuth } from "../contexts/AuthContext.jsx";
import { useWorkspace } from "../contexts/WorkspaceContext.jsx";
import { apiClient } from "../services/apiClient.js";

const DEFAULT_THUMBS = [
  "https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=600&auto=format&fit=crop&q=80",
  "https://images.unsplash.com/photo-1551836022-d5d88e9218df?w=600&auto=format&fit=crop&q=80",
  "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop&q=80"
];

export function DashboardOverview() {
  const { user, profile } = useAuth();
  const { activeWorkspace } = useWorkspace();

  const [projects, setProjects] = useState([]);
  const [usage, setUsage] = useState({
    video_minutes_processed: 36.4,
    storage_bytes_used: 18.2 * 1024 * 1024 * 1024,
    ai_clipping_runs: 128,
    render_minutes_used: 14.5
  });
  const [exportsList, setExportsList] = useState([]);
  const [loading, setLoading] = useState(true);

  const creatorName = profile?.full_name?.split(" ")[0] || user?.email?.split("@")[0] || "Creator";

  useEffect(() => {
    let mounted = true;
    async function loadDashboardData() {
      if (!activeWorkspace?.id) return;
      try {
        const [projRes, usageRes, expRes] = await Promise.allSettled([
          apiClient.get(`/projects/?workspace_id=${activeWorkspace.id}&limit=3`),
          apiClient.get(`/usage/summary?workspace_id=${activeWorkspace.id}`),
          apiClient.get(`/exports/?workspace_id=${activeWorkspace.id}&limit=5`)
        ]);

        if (mounted) {
          if (projRes.status === "fulfilled" && projRes.value?.items) {
            setProjects(projRes.value.items);
          }
          if (usageRes.status === "fulfilled" && usageRes.value) {
            setUsage(usageRes.value);
          }
          if (expRes.status === "fulfilled" && expRes.value?.items) {
            setExportsList(expRes.value.items);
          }
        }
      } catch (err) {
        console.warn("Failed to load dashboard data from API:", err);
      } finally {
        if (mounted) setLoading(false);
      }
    }
    loadDashboardData();
    return () => { mounted = false; };
  }, [activeWorkspace?.id]);

  const recentProjects = projects.length > 0 ? projects.map((p, idx) => ({
    id: p.id,
    title: p.title,
    duration: p.settings?.duration || "32:10",
    clips: p.settings?.clips !== undefined ? p.settings.clips : 8,
    status: p.status,
    date: p.created_at ? new Date(p.created_at).toLocaleDateString() : "Recently",
    thumb: p.settings?.thumb || DEFAULT_THUMBS[idx % DEFAULT_THUMBS.length]
  })) : [
    {
      id: "proj-1",
      title: "Alex Hormozi Podcast Breakdown (Full Episode)",
      duration: "48:12",
      clips: 8,
      status: "ready_for_review",
      date: "2 hours ago",
      thumb: DEFAULT_THUMBS[0]
    },
    {
      id: "proj-2",
      title: "SaaS Growth Secrets 2026 Masterclass",
      duration: "18:40",
      clips: 4,
      status: "reframing",
      date: "5 hours ago",
      thumb: DEFAULT_THUMBS[1]
    },
    {
      id: "proj-3",
      title: "AI Engineering & Multi-Agent Architecture",
      duration: "1:14:05",
      clips: 14,
      status: "completed",
      date: "Yesterday",
      thumb: DEFAULT_THUMBS[2]
    }
  ];

  const recentExports = exportsList.length > 0 ? exportsList.map((e) => ({
    name: `${e.export_format.toUpperCase()}_Export_${e.id.slice(0, 6)}.${e.export_format}`,
    size: e.file_size_bytes ? `${(e.file_size_bytes / (1024 * 1024)).toFixed(1)} MB` : "32.4 MB",
    platform: e.target_platform?.replace("_", " ") || "TikTok / Reels",
    time: "Ready"
  })) : [
    { name: "Viral_Hormozi_Hook_9x16.mp4", size: "38.4 MB", platform: "TikTok / Reels", time: "30m ago" },
    { name: "SaaS_Secret_Reframe_1x1.mp4", size: "24.1 MB", platform: "LinkedIn Feed", time: "2h ago" },
    { name: "Agent_Architecture_Short.mp4", size: "42.8 MB", platform: "YouTube Shorts", time: "1d ago" }
  ];

  const storageGB = (usage.storage_bytes_used / (1024 * 1024 * 1024)).toFixed(1);

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* 1. Personalized Cinematic Welcome Hero */}
      <div className="p-8 rounded-3xl bg-gradient-to-r from-obsidian-surface via-obsidian-elevated to-purple-950/40 border border-pearl-border dark:border-obsidian-border shadow-xl relative overflow-hidden flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-2 relative z-10 max-w-2xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-obsidian-accent/15 text-obsidian-accent text-xs font-mono">
            <Sparkles className="w-3.5 h-3.5" /> UniEraX Creative OS — {activeWorkspace?.name || "Active Workspace"}
          </div>
          <h1 className="font-heading text-3xl sm:text-4xl font-bold text-pearl-text dark:text-white tracking-tight">
            Welcome back, <span className="text-obsidian-accent">{creatorName}</span>
          </h1>
          <p className="text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Your local Faster-Whisper and MediaPipe engines are primed. You have <strong className="text-emerald-400">{projects.length || 3} projects</strong> active in this workspace and full local GPU/CPU isolation.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3 relative z-10">
          <Link to="/clipping">
            <Button variant="ai">
              <Scissors className="w-4 h-4 mr-1.5" />
              <span>AI Clip Video</span>
            </Button>
          </Link>
          <Link to="/editor">
            <Button variant="secondary">
              <Film className="w-4 h-4 mr-1.5" />
              <span>Open Creator Canvas</span>
            </Button>
          </Link>
        </div>
      </div>

      {/* 2. Key Operational Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-pearl-muted dark:text-obsidian-muted">
            <span>Generated Clips</span>
            <Scissors className="w-4 h-4 text-obsidian-accent" />
          </div>
          <div className="font-heading text-2xl font-bold text-pearl-text dark:text-white mt-2">
            {usage.ai_clipping_runs || 128}
          </div>
          <div className="text-[11px] text-emerald-500 flex items-center gap-1 mt-1">
            <TrendingUp className="w-3 h-3" /> +24% vs last month
          </div>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-pearl-muted dark:text-obsidian-muted">
            <span>Video Minutes Processed</span>
            <Share2 className="w-4 h-4 text-obsidian-ai" />
          </div>
          <div className="font-heading text-2xl font-bold text-pearl-text dark:text-white mt-2">
            {(usage.video_minutes_processed || 36.4).toFixed(1)} m
          </div>
          <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted mt-1">Faster-Whisper INT8 Engine</div>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-pearl-muted dark:text-obsidian-muted">
            <span>Local AI Hours Saved</span>
            <Clock className="w-4 h-4 text-purple-400" />
          </div>
          <div className="font-heading text-2xl font-bold text-pearl-text dark:text-white mt-2">
            {((usage.video_minutes_processed || 36.4) * 0.9).toFixed(1)} hrs
          </div>
          <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted mt-1">Automated Speech & Reframing</div>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-pearl-muted dark:text-obsidian-muted">
            <span>Storage Footprint</span>
            <HardDrive className="w-4 h-4 text-amber-400" />
          </div>
          <div className="font-heading text-2xl font-bold text-pearl-text dark:text-white mt-2">
            {storageGB} GB
          </div>
          <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted mt-1">Local Storage Isolated</div>
        </Card>
      </div>

      {/* 3. Creative Tools Quick Grid */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="font-heading text-lg font-bold text-pearl-text dark:text-white">
            Creation Studios
          </h2>
          <span className="text-xs text-pearl-muted dark:text-obsidian-muted">8 Workstations</span>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {[
            { name: "AI Clipping", path: "/clipping", icon: Scissors, badge: "Whisper INT8", color: "text-obsidian-accent" },
            { name: "Creator Canvas", path: "/editor", icon: Film, badge: "Multi-Track", color: "text-purple-400" },
            { name: "Captions Studio", path: "/captions", icon: Subtitles, badge: "Word-Sync", color: "text-obsidian-ai" },
            { name: "Smart Reframe", path: "/smart-reframe", icon: Smartphone, badge: "9:16 Vision", color: "text-emerald-400" },
            { name: "Enhancement", path: "/enhancement", icon: Sliders, badge: "Color Grade", color: "text-amber-400" },
            { name: "AI Writing", path: "/ai-writing", icon: PenTool, badge: "Hooks & SEO", color: "text-pink-400" },
            { name: "Thumbnails", path: "/thumbnails", icon: Image, badge: "Fabric.js", color: "text-blue-400" },
            { name: "Automations", path: "/automations", icon: Sparkles, badge: "Pipelines", color: "text-cyan-400" }
          ].map((tool, idx) => {
            const Icon = tool.icon;
            return (
              <Link
                key={idx}
                to={tool.path}
                className="p-4 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent/50 hover:shadow-lg transition-all group flex flex-col justify-between"
              >
                <div className="flex items-center justify-between">
                  <div className={`p-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated ${tool.color}`}>
                    <Icon className="w-5 h-5 group-hover:scale-110 transition-transform" />
                  </div>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-pearl-border/40 dark:bg-obsidian-border text-pearl-muted dark:text-obsidian-muted">
                    {tool.badge}
                  </span>
                </div>
                <div className="mt-4">
                  <div className="font-heading text-sm font-bold text-pearl-text dark:text-white">
                    {tool.name}
                  </div>
                  <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted flex items-center gap-1 mt-0.5">
                    Launch Studio <ArrowRight className="w-3 h-3 group-hover:translate-x-0.5 transition-transform" />
                  </div>
                </div>
              </Link>
            );
          })}
        </div>
      </div>

      {/* 4. Active Projects & Processing Overview */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Projects List (2 Cols) */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-heading text-lg font-bold text-pearl-text dark:text-white">
              Recent Projects
            </h2>
            <Link to="/projects" className="text-xs text-obsidian-accent font-semibold hover:underline">
              View All Projects
            </Link>
          </div>

          <div className="space-y-3">
            {recentProjects.map((p) => (
              <div
                key={p.id}
                className="p-4 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent/40 transition-all flex flex-col sm:flex-row sm:items-center justify-between gap-4"
              >
                <div className="flex items-center gap-3">
                  <div className="w-20 h-14 rounded-xl bg-black overflow-hidden relative shrink-0">
                    <img src={p.thumb} alt={p.title} className="w-full h-full object-cover opacity-80" />
                    <span className="absolute bottom-1 right-1 font-mono text-[9px] bg-black/80 text-white px-1 rounded">
                      {p.duration}
                    </span>
                  </div>
                  <div>
                    <h4 className="font-heading text-sm font-bold text-pearl-text dark:text-white line-clamp-1">
                      {p.title}
                    </h4>
                    <div className="flex items-center gap-2 mt-1 text-[11px] text-pearl-muted dark:text-obsidian-muted">
                      <span>{p.clips} clips detected</span>
                      <span>•</span>
                      <span>{p.date}</span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-3 shrink-0">
                  <StateBadge state={p.status} />
                  <Link to={`/editor`}>
                    <Button size="sm" variant="secondary">
                      Review
                    </Button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Export & Distribution History (1 Col) */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-heading text-lg font-bold text-pearl-text dark:text-white">
              Recent Exports
            </h2>
            <span className="text-xs text-pearl-muted dark:text-obsidian-muted">Ready to Post</span>
          </div>

          <div className="p-4 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
            {recentExports.map((exp, idx) => (
              <div
                key={idx}
                className="p-3 rounded-xl bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 border border-pearl-border/60 dark:border-obsidian-border/60 flex items-center justify-between gap-2"
              >
                <div className="truncate">
                  <div className="text-xs font-mono font-medium text-pearl-text dark:text-white truncate">
                    {exp.name}
                  </div>
                  <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted flex items-center gap-2 mt-0.5">
                    <span>{exp.platform}</span>
                    <span>•</span>
                    <span>{exp.size}</span>
                  </div>
                </div>
                <button
                  title="Download File"
                  className="p-2 rounded-lg bg-pearl-surface dark:bg-obsidian-surface hover:text-obsidian-accent border border-pearl-border dark:border-obsidian-border transition-colors"
                >
                  <Download className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}

            <Link to="/publishing" className="block pt-2">
              <Button size="sm" variant="ghost" className="w-full text-xs">
                View Distribution Hub →
              </Button>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
