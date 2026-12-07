import React, { useState, useEffect, useCallback } from "react";
import { Link } from "react-router-dom";
import {
  FolderKanban,
  Search,
  Plus,
  Film,
  MoreVertical,
  Scissors,
  Clock,
  Sparkles,
  Calendar,
  Grid,
  List,
  Trash2,
  AlertCircle,
  X,
  Loader2,
  RefreshCw
} from "lucide-react";
import { Badge, Button, Card, StateBadge } from "@unierax/ui";
import { useWorkspace } from "../contexts/WorkspaceContext.jsx";
import { apiClient } from "../services/apiClient.js";

const DEFAULT_THUMBS = [
  "https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=600&auto=format&fit=crop&q=80",
  "https://images.unsplash.com/photo-1551836022-d5d88e9218df?w=600&auto=format&fit=crop&q=80",
  "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop&q=80",
  "https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?w=600&auto=format&fit=crop&q=80"
];

export function Projects() {
  const { activeWorkspace } = useWorkspace();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [viewMode, setViewMode] = useState("grid");
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newDesc, setNewDesc] = useState("");
  const [creating, setCreating] = useState(false);
  const [seeding, setSeeding] = useState(false);

  const fetchProjects = useCallback(async () => {
    if (!activeWorkspace?.id) return;
    setLoading(true);
    try {
      const res = await apiClient.get(`/projects/?workspace_id=${activeWorkspace.id}`);
      setProjects(res.items || []);
    } catch (err) {
      console.warn("Could not load projects from API:", err.message);
      // Fallback local projects if offline
      setProjects([
        {
          id: "p1",
          title: "Alex Hormozi Podcast Breakdown (Full Episode)",
          status: "ready_for_review",
          created_at: new Date().toISOString(),
          settings: { duration: "48:12", clips: 8, thumb: DEFAULT_THUMBS[0] }
        },
        {
          id: "p2",
          title: "SaaS Growth Secrets 2026 Masterclass",
          status: "reframing",
          created_at: new Date(Date.now() - 3600000 * 5).toISOString(),
          settings: { duration: "18:40", clips: 4, thumb: DEFAULT_THUMBS[1] }
        },
        {
          id: "p3",
          title: "AI Engineering & Multi-Agent Architecture",
          status: "completed",
          created_at: new Date(Date.now() - 86400000).toISOString(),
          settings: { duration: "1:14:05", clips: 14, thumb: DEFAULT_THUMBS[2] }
        }
      ]);
    } finally {
      setLoading(false);
    }
  }, [activeWorkspace?.id]);

  useEffect(() => {
    fetchProjects();
  }, [fetchProjects]);

  const handleCreateProject = async (e) => {
    e.preventDefault();
    if (!newTitle.trim() || !activeWorkspace?.id) return;
    setCreating(true);
    try {
      await apiClient.post("/projects/", {
        workspace_id: activeWorkspace.id,
        title: newTitle.trim(),
        description: newDesc.trim() || null,
        status: "draft",
        settings: {
          duration: "00:00",
          clips: 0,
          thumb: DEFAULT_THUMBS[projects.length % DEFAULT_THUMBS.length]
        }
      });
      setNewTitle("");
      setNewDesc("");
      setCreateModalOpen(false);
      await fetchProjects();
    } catch (err) {
      alert("Failed to create project: " + err.message);
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteProject = async (id, title) => {
    if (!confirm(`Are you sure you want to delete "${title}"?`)) return;
    try {
      await apiClient.delete(`/projects/${id}`);
      setProjects((prev) => prev.filter((p) => p.id !== id));
    } catch (err) {
      alert("Failed to delete project: " + err.message);
    }
  };

  const handleSeedDemos = async () => {
    if (!activeWorkspace?.id) return;
    setSeeding(true);
    try {
      const demos = [
        {
          title: "Alex Hormozi Podcast Breakdown (Full Episode)",
          description: "High retention long-form breakdown into 8 viral shorts",
          status: "ready_for_review",
          settings: { duration: "48:12", clips: 8, thumb: DEFAULT_THUMBS[0] }
        },
        {
          title: "SaaS Growth Secrets 2026 Masterclass",
          description: "Smart 9:16 reframing with MediaPipe facial tracker",
          status: "reframing",
          settings: { duration: "18:40", clips: 4, thumb: DEFAULT_THUMBS[1] }
        },
        {
          title: "AI Engineering & Multi-Agent Architecture",
          description: "Fast-paced technical walkthrough with animated captions",
          status: "completed",
          settings: { duration: "1:14:05", clips: 14, thumb: DEFAULT_THUMBS[2] }
        }
      ];

      for (const d of demos) {
        await apiClient.post("/projects/", {
          workspace_id: activeWorkspace.id,
          title: d.title,
          description: d.description,
          status: d.status,
          settings: d.settings
        });
      }
      await fetchProjects();
    } catch (err) {
      alert("Seed failed: " + err.message);
    } finally {
      setSeeding(false);
    }
  };

  const filtered = projects.filter((p) => {
    if (filter !== "all" && p.status !== filter) return false;
    if (search && !p.title.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header & New Project CTA */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <FolderKanban className="w-6 h-6 text-obsidian-accent" />
            Project Management
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
            Organize long-form video masters, transcription histories, and generated short-form collections in <strong className="text-obsidian-accent">{activeWorkspace?.name || "Workspace"}</strong>.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" onClick={fetchProjects} disabled={loading} title="Refresh">
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          </Button>

          <Button variant="ai" onClick={() => setCreateModalOpen(true)}>
            <Plus className="w-4 h-4 mr-1.5" />
            <span>New Video Project</span>
          </Button>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-3 p-3 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border">
        <div className="flex items-center gap-2 w-full sm:w-80 px-3 py-1.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs">
          <Search className="w-4 h-4 text-pearl-muted dark:text-obsidian-muted" />
          <input
            type="text"
            placeholder="Search projects..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-transparent text-pearl-text dark:text-white focus:outline-none placeholder:text-pearl-muted dark:placeholder:text-obsidian-muted"
          />
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto justify-between sm:justify-end">
          <div className="flex items-center gap-1 overflow-x-auto py-1">
            {["all", "draft", "transcribing", "ready_for_review", "reframing", "completed"].map((st) => (
              <button
                key={st}
                onClick={() => setFilter(st)}
                className={`px-2.5 py-1 rounded-lg text-[11px] font-medium transition-colors whitespace-nowrap ${
                  filter === st
                    ? "bg-obsidian-accent/15 text-obsidian-accent font-semibold"
                    : "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                }`}
              >
                {st.replace(/_/g, " ").toUpperCase()}
              </button>
            ))}
          </div>

          <div className="border-l border-pearl-border dark:border-obsidian-border pl-2 flex items-center gap-1">
            <button
              onClick={() => setViewMode("grid")}
              className={`p-1.5 rounded-lg ${
                viewMode === "grid"
                  ? "bg-pearl-elevated dark:bg-obsidian-elevated text-obsidian-accent"
                  : "text-pearl-muted dark:text-obsidian-muted"
              }`}
            >
              <Grid className="w-4 h-4" />
            </button>
            <button
              onClick={() => setViewMode("list")}
              className={`p-1.5 rounded-lg ${
                viewMode === "list"
                  ? "bg-pearl-elevated dark:bg-obsidian-elevated text-obsidian-accent"
                  : "text-pearl-muted dark:text-obsidian-muted"
              }`}
            >
              <List className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Loading State */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[1, 2, 3].map((n) => (
            <div key={n} className="rounded-2xl border border-obsidian-border bg-obsidian-surface p-4 space-y-4 animate-pulse">
              <div className="aspect-video w-full bg-obsidian-elevated rounded-xl" />
              <div className="h-4 bg-obsidian-elevated rounded w-3/4" />
              <div className="h-3 bg-obsidian-elevated rounded w-1/2" />
            </div>
          ))}
        </div>
      ) : filtered.length === 0 ? (
        /* Empty State */
        <div className="p-12 text-center rounded-3xl border border-dashed border-pearl-border dark:border-obsidian-border bg-pearl-surface/40 dark:bg-obsidian-surface/40 max-w-lg mx-auto space-y-4">
          <div className="w-12 h-12 rounded-2xl bg-obsidian-accent/10 text-obsidian-accent flex items-center justify-center mx-auto">
            <FolderKanban className="w-6 h-6" />
          </div>
          <div className="space-y-1">
            <h3 className="font-heading text-base font-bold text-pearl-text dark:text-white">
              No Projects Found
            </h3>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted">
              {search ? "No projects match your search criteria." : "This workspace has no video projects yet. Create your first project or populate sample demos."}
            </p>
          </div>
          <div className="flex items-center justify-center gap-3 pt-2">
            <Button variant="secondary" size="sm" onClick={handleSeedDemos} disabled={seeding}>
              <Sparkles className="w-3.5 h-3.5 mr-1.5 text-obsidian-accent" />
              <span>{seeding ? "Populating..." : "Populate Sample Demos"}</span>
            </Button>
            <Button variant="ai" size="sm" onClick={() => setCreateModalOpen(true)}>
              <Plus className="w-3.5 h-3.5 mr-1.5" />
              <span>Create Project</span>
            </Button>
          </div>
        </div>
      ) : viewMode === "grid" ? (
        /* Grid View */
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {filtered.map((p, idx) => {
            const thumb = p.settings?.thumb || DEFAULT_THUMBS[idx % DEFAULT_THUMBS.length];
            const duration = p.settings?.duration || "24:10";
            const clipCount = p.settings?.clips !== undefined ? p.settings.clips : 6;
            const dateStr = p.created_at ? new Date(p.created_at).toLocaleDateString() : "Recent";

            return (
              <Card key={p.id} hover className="overflow-hidden flex flex-col justify-between">
                <div>
                  <div className="aspect-video w-full bg-black relative overflow-hidden">
                    <img src={thumb} alt={p.title} className="w-full h-full object-cover opacity-85" />
                    <span className="absolute bottom-2 right-2 font-mono text-xs bg-black/80 text-white px-1.5 py-0.5 rounded">
                      {duration}
                    </span>
                    <div className="absolute top-2 left-2">
                      <StateBadge state={p.status} />
                    </div>
                  </div>
                  <div className="p-4 space-y-2">
                    <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white line-clamp-1">
                      {p.title}
                    </h3>
                    <div className="flex items-center justify-between text-xs text-pearl-muted dark:text-obsidian-muted">
                      <span className="flex items-center gap-1">
                        <Scissors className="w-3.5 h-3.5 text-obsidian-accent" />
                        {clipCount} Generated Clips
                      </span>
                      <span className="font-mono text-[11px]">{dateStr}</span>
                    </div>
                  </div>
                </div>

                <div className="p-4 border-t border-pearl-border/60 dark:border-obsidian-border/60 flex items-center justify-between gap-2">
                  <Link to="/editor" className="flex-1">
                    <Button size="sm" variant="secondary" className="w-full text-xs">
                      Open in Editor
                    </Button>
                  </Link>
                  <Link to="/clipping">
                    <Button size="sm" variant="ghost" className="text-xs">
                      Re-Clip
                    </Button>
                  </Link>
                  <button
                    onClick={() => handleDeleteProject(p.id, p.title)}
                    className="p-1.5 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:text-red-400 hover:bg-red-500/10 transition-colors"
                    title="Delete project"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </Card>
            );
          })}
        </div>
      ) : (
        /* List View */
        <div className="rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface overflow-hidden">
          <table className="w-full text-left text-xs">
            <thead className="bg-pearl-elevated dark:bg-obsidian-elevated border-b border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted uppercase font-mono text-[10px]">
              <tr>
                <th className="p-4">Project</th>
                <th className="p-4">Duration</th>
                <th className="p-4">Clips</th>
                <th className="p-4">Status</th>
                <th className="p-4">Created</th>
                <th className="p-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-pearl-border/60 dark:divide-obsidian-border/60">
              {filtered.map((p, idx) => {
                const thumb = p.settings?.thumb || DEFAULT_THUMBS[idx % DEFAULT_THUMBS.length];
                const duration = p.settings?.duration || "24:10";
                const clipCount = p.settings?.clips !== undefined ? p.settings.clips : 6;
                const dateStr = p.created_at ? new Date(p.created_at).toLocaleDateString() : "Recent";

                return (
                  <tr key={p.id} className="hover:bg-pearl-elevated/40 dark:hover:bg-obsidian-elevated/40">
                    <td className="p-4 font-bold text-pearl-text dark:text-white flex items-center gap-3">
                      <img src={thumb} alt="" className="w-10 h-7 rounded object-cover" />
                      <span className="line-clamp-1">{p.title}</span>
                    </td>
                    <td className="p-4 font-mono">{duration}</td>
                    <td className="p-4 font-semibold text-obsidian-accent">{clipCount} clips</td>
                    <td className="p-4"><StateBadge state={p.status} /></td>
                    <td className="p-4 font-mono text-pearl-muted dark:text-obsidian-muted">{dateStr}</td>
                    <td className="p-4 text-right space-x-1">
                      <Link to="/editor">
                        <Button size="sm" variant="secondary">Open</Button>
                      </Link>
                      <button
                        onClick={() => handleDeleteProject(p.id, p.title)}
                        className="p-1.5 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:text-red-400 hover:bg-red-500/10 inline-flex items-center"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Create Project Modal */}
      {createModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="w-full max-w-md rounded-3xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-2xl p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <FolderKanban className="w-5 h-5 text-obsidian-accent" />
                <h3 className="font-heading text-base font-bold text-pearl-text dark:text-white">
                  Create Video Project
                </h3>
              </div>
              <button
                onClick={() => setCreateModalOpen(false)}
                className="p-1 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:text-white"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleCreateProject} className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1">
                  Project Title *
                </label>
                <input
                  type="text"
                  required
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  placeholder="e.g. Alex Hormozi Breakdown Part 2"
                  className="w-full px-3 py-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1">
                  Project Description (Optional)
                </label>
                <textarea
                  rows={2}
                  value={newDesc}
                  onChange={(e) => setNewDesc(e.target.value)}
                  placeholder="Notes, targets, or episode context..."
                  className="w-full px-3 py-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent resize-none"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <Button type="button" variant="ghost" size="sm" onClick={() => setCreateModalOpen(false)}>
                  Cancel
                </Button>
                <Button type="submit" variant="ai" size="sm" disabled={creating}>
                  {creating ? <Loader2 className="w-3.5 h-3.5 animate-spin mr-1" /> : <Plus className="w-3.5 h-3.5 mr-1" />}
                  <span>{creating ? "Creating..." : "Create Project"}</span>
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
