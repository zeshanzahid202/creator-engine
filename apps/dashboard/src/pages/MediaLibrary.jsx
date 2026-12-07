import React, { useState, useEffect, useCallback } from "react";
import {
  Film,
  Upload,
  Search,
  Trash2,
  Download,
  HardDrive,
  Play,
  Scissors,
  Smartphone,
  Sparkles,
  RefreshCw,
  Loader2,
  AlertCircle
} from "lucide-react";
import { Button, Card, Badge } from "@unierax/ui";
import { useWorkspace } from "../contexts/WorkspaceContext.jsx";
import { apiClient } from "../services/apiClient.js";
import { VideoUploadModal } from "../components/video/VideoUploadModal.jsx";
import { VideoPreviewPlayer } from "../components/video/VideoPreviewPlayer.jsx";
import { VideoTrimmerModal } from "../components/video/VideoTrimmerModal.jsx";
import { VideoReframeModal } from "../components/video/VideoReframeModal.jsx";
import { VideoExportModal } from "../components/video/VideoExportModal.jsx";

export function MediaLibrary() {
  const { activeWorkspace } = useWorkspace();
  const [assets, setAssets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [uploadModalOpen, setUploadModalOpen] = useState(false);

  // Active operation modals
  const [previewAsset, setPreviewAsset] = useState(null);
  const [trimAsset, setTrimAsset] = useState(null);
  const [reframeAsset, setReframeAsset] = useState(null);
  const [exportAsset, setExportAsset] = useState(null);

  const fetchAssets = useCallback(async () => {
    if (!activeWorkspace?.id) return;
    setLoading(true);
    try {
      const res = await apiClient.get(`/media/?workspace_id=${activeWorkspace.id}`);
      setAssets(res.data || []);
    } catch (err) {
      console.warn("Could not fetch media assets:", err.message);
    } finally {
      setLoading(false);
    }
  }, [activeWorkspace?.id]);

  useEffect(() => {
    fetchAssets();
  }, [fetchAssets]);

  const handleDelete = async (id, name) => {
    if (!confirm(`Are you sure you want to permanently delete "${name}"?`)) return;
    try {
      await apiClient.delete(`/media/${id}`);
      setAssets((prev) => prev.filter((a) => a.id !== id));
      if (previewAsset?.id === id) setPreviewAsset(null);
    } catch (err) {
      alert("Failed to delete media asset: " + err.message);
    }
  };

  const filtered = assets.filter((a) => {
    if (search && !a.file_name.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  const formatBytes = (bytes) => {
    if (!bytes || bytes === 0) return "0 MB";
    const mb = bytes / (1024 * 1024);
    if (mb > 1024) return `${(mb / 1024).toFixed(2)} GB`;
    return `${mb.toFixed(1)} MB`;
  };

  const formatDuration = (secs) => {
    if (!secs || secs === 0) return "00:00";
    const mins = Math.floor(secs / 60);
    const rem = Math.floor(secs % 60);
    return `${mins < 10 ? "0" : ""}${mins}:${rem < 10 ? "0" : ""}${rem}`;
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Film className="w-6 h-6 text-obsidian-accent" />
            Media Library
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
            Private, sandboxed local media storage in <strong className="text-obsidian-accent">{activeWorkspace?.name || "Workspace"}</strong> with zero external leakage.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" onClick={fetchAssets} disabled={loading} title="Refresh">
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          </Button>
          <Button variant="ai" onClick={() => setUploadModalOpen(true)}>
            <Upload className="w-4 h-4 mr-1.5" />
            <span>Upload Raw Video</span>
          </Button>
        </div>
      </div>

      {/* Storage Banner */}
      <div className="p-4 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 text-xs">
        <div className="flex items-center gap-2">
          <HardDrive className="w-4 h-4 text-emerald-500 shrink-0" />
          <span className="font-medium text-pearl-text dark:text-white">
            Isolated Storage: <code className="font-mono text-obsidian-accent">./storage/uploads/{activeWorkspace?.id?.slice(0, 8)}</code>
          </span>
        </div>
        <span className="text-pearl-muted dark:text-obsidian-muted font-mono">
          {assets.length} Indexed Videos • 53.7 GB Available on Disk
        </span>
      </div>

      {/* Active Video Preview Player (when selected) */}
      {previewAsset && (
        <div className="p-4 rounded-3xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Play className="w-4 h-4 text-obsidian-accent" />
              <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white truncate">
                Preview: {previewAsset.file_name}
              </h3>
            </div>
            <div className="flex items-center gap-2">
              <Button size="sm" variant="secondary" onClick={() => setTrimAsset(previewAsset)}>
                <Scissors className="w-3.5 h-3.5 mr-1 text-obsidian-accent" />
                <span>Trim</span>
              </Button>
              <Button size="sm" variant="secondary" onClick={() => setReframeAsset(previewAsset)}>
                <Smartphone className="w-3.5 h-3.5 mr-1 text-purple-400" />
                <span>Reframe</span>
              </Button>
              <Button size="sm" variant="ai" onClick={() => setExportAsset(previewAsset)}>
                <Download className="w-3.5 h-3.5 mr-1" />
                <span>Export</span>
              </Button>
              <button
                onClick={() => setPreviewAsset(null)}
                className="p-1 rounded text-pearl-muted hover:text-white"
              >
                ✕
              </button>
            </div>
          </div>

          <div className="max-w-3xl mx-auto">
            <VideoPreviewPlayer
              src={`http://localhost:8000/api/v1/media/${previewAsset.id}/stream`}
              poster={`http://localhost:8000/api/v1/media/${previewAsset.id}/thumbnail`}
              aspectRatio={previewAsset.aspect_ratio || "16:9"}
            />
          </div>
        </div>
      )}

      {/* Filter / Search Bar */}
      <div className="flex items-center gap-2 px-3 py-2 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-xs max-w-md">
        <Search className="w-4 h-4 text-pearl-muted dark:text-obsidian-muted" />
        <input
          type="text"
          placeholder="Search videos by filename..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full bg-transparent text-pearl-text dark:text-white focus:outline-none placeholder:text-pearl-muted dark:placeholder:text-obsidian-muted"
        />
      </div>

      {/* Grid of Real Media Assets */}
      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="rounded-2xl border border-obsidian-border bg-obsidian-surface p-4 space-y-3 animate-pulse">
              <div className="aspect-video bg-obsidian-elevated rounded-xl" />
              <div className="h-4 bg-obsidian-elevated rounded w-3/4" />
              <div className="h-3 bg-obsidian-elevated rounded w-1/2" />
            </div>
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <div className="p-12 text-center rounded-3xl border border-dashed border-pearl-border dark:border-obsidian-border bg-pearl-surface/40 dark:bg-obsidian-surface/40 max-w-md mx-auto space-y-3">
          <div className="w-12 h-12 rounded-2xl bg-obsidian-accent/10 text-obsidian-accent flex items-center justify-center mx-auto">
            <Film className="w-6 h-6" />
          </div>
          <h3 className="font-heading text-base font-bold text-pearl-text dark:text-white">
            No Videos in Library
          </h3>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted">
            Upload your first video asset to extract metadata, generate posters, and trim clips.
          </p>
          <Button variant="ai" size="sm" onClick={() => setUploadModalOpen(true)}>
            <Upload className="w-3.5 h-3.5 mr-1" />
            <span>Upload First Video</span>
          </Button>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
          {filtered.map((asset) => {
            const hasThumb = Boolean(asset.thumbnail_path);
            const thumbUrl = `http://localhost:8000/api/v1/media/${asset.id}/thumbnail`;

            return (
              <Card key={asset.id} hover className="p-3 space-y-3 flex flex-col justify-between overflow-hidden group">
                <div>
                  <div
                    onClick={() => setPreviewAsset(asset)}
                    className="aspect-video bg-black rounded-xl relative overflow-hidden cursor-pointer group-hover:ring-1 group-hover:ring-obsidian-accent transition-all"
                  >
                    {hasThumb ? (
                      <img
                        src={thumbUrl}
                        alt={asset.file_name}
                        className="w-full h-full object-cover"
                        onError={(e) => {
                          e.target.style.display = "none";
                        }}
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-pearl-muted text-xs font-mono">
                        {asset.status === "processing" ? (
                          <div className="flex items-center gap-1.5 text-obsidian-accent">
                            <Loader2 className="w-4 h-4 animate-spin" />
                            <span>Probing...</span>
                          </div>
                        ) : (
                          "Video"
                        )}
                      </div>
                    )}

                    {/* Duration badge */}
                    <span className="absolute bottom-1.5 right-1.5 font-mono text-[10px] bg-black/80 text-white px-1.5 py-0.5 rounded backdrop-blur-sm">
                      {formatDuration(asset.duration_seconds)}
                    </span>

                    {/* Aspect ratio badge */}
                    {asset.aspect_ratio && (
                      <span className="absolute top-1.5 left-1.5 font-mono text-[9px] bg-obsidian-accent/90 text-obsidian-bg font-bold px-1 rounded">
                        {asset.aspect_ratio}
                      </span>
                    )}

                    {/* Play hover overlay */}
                    <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 flex items-center justify-center transition-opacity">
                      <div className="p-2.5 rounded-full bg-obsidian-accent text-obsidian-bg">
                        <Play className="w-4 h-4 fill-current ml-0.5" />
                      </div>
                    </div>
                  </div>

                  <h4 className="font-heading text-xs font-bold text-pearl-text dark:text-white mt-2 truncate" title={asset.file_name}>
                    {asset.file_name}
                  </h4>

                  <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted font-mono mt-1 flex justify-between">
                    <span>{formatBytes(asset.file_size_bytes)}</span>
                    <span>{asset.width && asset.height ? `${asset.width}x${asset.height}` : "H.264"}</span>
                  </div>
                </div>

                <div className="pt-2 border-t border-pearl-border/60 dark:border-obsidian-border/60 flex items-center justify-between gap-1 text-xs">
                  <div className="flex items-center gap-1">
                    <button
                      onClick={() => setTrimAsset(asset)}
                      title="Trim Video"
                      className="p-1.5 rounded-lg hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated text-pearl-muted hover:text-obsidian-accent transition-colors"
                    >
                      <Scissors className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => setReframeAsset(asset)}
                      title="Convert Aspect Ratio"
                      className="p-1.5 rounded-lg hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated text-pearl-muted hover:text-purple-400 transition-colors"
                    >
                      <Smartphone className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => setExportAsset(asset)}
                      title="Render Export"
                      className="p-1.5 rounded-lg hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated text-pearl-muted hover:text-emerald-400 transition-colors"
                    >
                      <Download className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  <button
                    onClick={() => handleDelete(asset.id, asset.file_name)}
                    title="Delete Media"
                    className="p-1.5 rounded-lg hover:bg-red-500/10 text-pearl-muted hover:text-red-400 transition-colors"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </Card>
            );
          })}
        </div>
      )}

      {/* Upload Modal */}
      <VideoUploadModal
        isOpen={uploadModalOpen}
        onClose={() => setUploadModalOpen(false)}
        onUploadSuccess={(newAsset) => {
          setAssets((prev) => [newAsset, ...prev]);
          setPreviewAsset(newAsset);
        }}
      />

      {/* Trimmer Modal */}
      {trimAsset && (
        <VideoTrimmerModal
          isOpen={true}
          onClose={() => setTrimAsset(null)}
          mediaAsset={trimAsset}
          onTrimSuccess={() => {
            setTrimAsset(null);
            fetchAssets();
          }}
        />
      )}

      {/* Reframe Modal */}
      {reframeAsset && (
        <VideoReframeModal
          isOpen={true}
          onClose={() => setReframeAsset(null)}
          mediaAsset={reframeAsset}
          onReframeSuccess={() => {
            setReframeAsset(null);
            fetchAssets();
          }}
        />
      )}

      {/* Export Modal */}
      {exportAsset && (
        <VideoExportModal
          isOpen={true}
          onClose={() => setExportAsset(null)}
          mediaAsset={exportAsset}
          onExportSuccess={() => {
            fetchAssets();
          }}
        />
      )}
    </div>
  );
}

export function BrandKits() {
  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white">
            Brand Kit Management
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
            Store distinct color palettes, font families, logos, and caption animations for each client account.
          </p>
        </div>
        <Button variant="primary">+ Create Brand Kit</Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {["Apex Media Master Kit", "Acme Growth Brand Kit", "Personal Creator Style"].map((kit, i) => (
          <Card key={i} className="p-6 space-y-4">
            <h3 className="font-heading text-base font-bold">{kit}</h3>
            <div className="space-y-2">
              <span className="text-[11px] text-pearl-muted dark:text-obsidian-muted">Palette Tokens</span>
              <div className="flex gap-2">
                <span className="w-6 h-6 rounded-full bg-purple-600" />
                <span className="w-6 h-6 rounded-full bg-indigo-500" />
                <span className="w-6 h-6 rounded-full bg-pink-500" />
                <span className="w-6 h-6 rounded-full bg-amber-400" />
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
