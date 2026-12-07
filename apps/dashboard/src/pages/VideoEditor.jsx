import React, { useState, useRef, useEffect, useCallback } from "react";
import {
  Film,
  Play,
  Pause,
  SkipBack,
  SkipForward,
  RotateCcw,
  RotateCw,
  Sliders,
  Volume2,
  VolumeX,
  Type,
  Subtitles,
  Music,
  Layers,
  Sparkles,
  Palette,
  Maximize2,
  Lock,
  Unlock,
  Eye,
  EyeOff,
  ZoomIn,
  ZoomOut,
  Scissors,
  Download,
  Share2,
  Check,
  ChevronRight,
  Move,
  Crop,
  Sun,
  Grid,
  Plus,
  RefreshCw,
  Loader2
} from "lucide-react";
import { Badge, Button } from "@unierax/ui";
import { useWorkspace } from "../contexts/WorkspaceContext.jsx";
import { apiClient } from "../services/apiClient.js";
import { VideoUploadModal } from "../components/video/VideoUploadModal.jsx";
import { VideoPreviewPlayer } from "../components/video/VideoPreviewPlayer.jsx";
import { VideoTrimmerModal } from "../components/video/VideoTrimmerModal.jsx";
import { VideoReframeModal } from "../components/video/VideoReframeModal.jsx";
import { VideoExportModal } from "../components/video/VideoExportModal.jsx";

export function VideoEditor() {
  const { activeWorkspace } = useWorkspace();

  // Media assets from backend
  const [assets, setAssets] = useState([]);
  const [selectedAsset, setSelectedAsset] = useState(null);
  const [loadingAssets, setLoadingAssets] = useState(false);

  // Modals
  const [uploadModalOpen, setUploadModalOpen] = useState(false);
  const [trimModalOpen, setTrimModalOpen] = useState(false);
  const [reframeModalOpen, setReframeModalOpen] = useState(false);
  const [exportModalOpen, setExportModalOpen] = useState(false);

  // Topbar state
  const [projectTitle, setProjectTitle] = useState("UniEraX_Clip_Project_01");
  const [aspectRatio, setAspectRatio] = useState("9:16");
  const [previewQuality, setPreviewQuality] = useState("720p");
  const [isSaved, setIsSaved] = useState(true);

  // Left tab navigation
  const [activeTab, setActiveTab] = useState("media");

  // Center Canvas Playback State
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(45.0);
  const [zoomLevel, setZoomLevel] = useState("Fit");
  const [showSafeZones, setShowSafeZones] = useState(true);
  const videoRef = useRef(null);

  // Right Inspector State
  const [posX, setPosX] = useState(0);
  const [posY, setPosY] = useState(0);
  const [scale, setScale] = useState(100);
  const [rotation, setRotation] = useState(0);
  const [opacity, setOpacity] = useState(100);

  // Color adjustments
  const [brightness, setBrightness] = useState(100);
  const [contrast, setContrast] = useState(105);
  const [saturation, setSaturation] = useState(115);
  const [temp, setTemp] = useState(0);

  // Fetch workspace media
  const fetchAssets = useCallback(async () => {
    if (!activeWorkspace?.id) return;
    setLoadingAssets(true);
    try {
      const res = await apiClient.get(`/media/?workspace_id=${activeWorkspace.id}`);
      const list = res.data || [];
      setAssets(list);
      if (list.length > 0 && !selectedAsset) {
        setSelectedAsset(list[0]);
        if (list[0].duration_seconds) {
          setDuration(list[0].duration_seconds);
        }
        setProjectTitle(list[0].file_name.replace(/\.[^/.]+$/, ""));
      }
    } catch (err) {
      console.warn("Could not fetch media assets in editor:", err.message);
    } finally {
      setLoadingAssets(false);
    }
  }, [activeWorkspace?.id, selectedAsset]);

  useEffect(() => {
    fetchAssets();
  }, [fetchAssets]);

  // When selectedAsset changes, update duration and title
  const handleSelectAsset = (asset) => {
    setSelectedAsset(asset);
    if (asset.duration_seconds) {
      setDuration(asset.duration_seconds);
    }
    setProjectTitle(asset.file_name.replace(/\.[^/.]+$/, ""));
    setCurrentTime(0);
    setIsPlaying(false);
  };

  // Video element sync
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    const onTimeUpdate = () => setCurrentTime(video.currentTime);
    const onLoadedMetadata = () => {
      if (video.duration && !isNaN(video.duration)) {
        setDuration(video.duration);
      }
    };
    const onEnded = () => setIsPlaying(false);

    video.addEventListener("timeupdate", onTimeUpdate);
    video.addEventListener("loadedmetadata", onLoadedMetadata);
    video.addEventListener("ended", onEnded);

    return () => {
      video.removeEventListener("timeupdate", onTimeUpdate);
      video.removeEventListener("loadedmetadata", onLoadedMetadata);
      video.removeEventListener("ended", onEnded);
    };
  }, [selectedAsset]);

  const togglePlay = () => {
    const video = videoRef.current;
    if (!video) return;
    if (video.paused) {
      video.play().catch(() => {});
      setIsPlaying(true);
    } else {
      video.pause();
      setIsPlaying(false);
    }
  };

  const handleSeek = (newTime) => {
    const video = videoRef.current;
    const clamped = Math.max(0, Math.min(duration, newTime));
    setCurrentTime(clamped);
    if (video) {
      video.currentTime = clamped;
    }
  };

  // Timeline track controls
  const [tracks, setTracks] = useState([
    { id: "v1", type: "video", name: "Primary Video Stream", locked: false, visible: true, color: "bg-indigo-600/60 border-indigo-400" },
    { id: "c1", type: "captions", name: "Dynamic Karaoke Captions", locked: false, visible: true, color: "bg-purple-600/60 border-purple-400" },
    { id: "a1", type: "audio", name: "Master Audio Track", locked: false, visible: true, color: "bg-emerald-600/60 border-emerald-400" },
    { id: "a2", type: "audio", name: "BGM / Ambient Soundbed", locked: false, visible: true, color: "bg-blue-600/60 border-blue-400" }
  ]);

  // Selected Clip on Timeline
  const [selectedClipId, setSelectedClipId] = useState("v1");

  // Format time mm:ss.ms
  const formatTime = (secs) => {
    if (!secs || isNaN(secs)) return "00:00.0";
    const mins = Math.floor(secs / 60);
    const remSecs = (secs % 60).toFixed(1);
    return `${mins < 10 ? "0" : ""}${mins}:${remSecs < 10 ? "0" : ""}${remSecs}`;
  };

  const toggleTrackLock = (id) => {
    setTracks(tracks.map(t => t.id === id ? { ...t, locked: !t.locked } : t));
  };

  const toggleTrackVisibility = (id) => {
    setTracks(tracks.map(t => t.id === id ? { ...t, visible: !t.visible } : t));
  };

  return (
    <div className="fixed inset-0 top-16 z-30 flex flex-col bg-pearl-bg dark:bg-obsidian-bg text-pearl-text dark:text-obsidian-text overflow-hidden select-none">
      {/* 1. TOP TOOLBAR */}
      <div className="h-14 border-b border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface px-4 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <input
            type="text"
            value={projectTitle}
            onChange={(e) => {
              setProjectTitle(e.target.value);
              setIsSaved(false);
            }}
            className="font-heading font-bold text-sm bg-transparent border-b border-transparent hover:border-pearl-border dark:hover:border-obsidian-border focus:border-obsidian-accent focus:outline-none px-1 text-pearl-text dark:text-white"
          />
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400">
            {isSaved ? "Saved Locally" : "Unsaved Changes"}
          </span>
          <div className="border-l border-pearl-border dark:border-obsidian-border pl-3 flex items-center gap-1">
            <button className="p-1.5 rounded hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted" title="Undo (Ctrl+Z)">
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
            <button className="p-1.5 rounded hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted" title="Redo (Ctrl+Y)">
              <RotateCw className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        {/* Center Canvas Format Selectors */}
        <div className="flex items-center gap-2">
          <div className="flex items-center rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border p-0.5 text-xs">
            {["9:16", "1:1", "16:9", "4:5"].map((ratio) => (
              <button
                key={ratio}
                onClick={() => setAspectRatio(ratio)}
                className={`px-2.5 py-1 rounded-lg font-mono text-xs transition-colors ${
                  aspectRatio === ratio
                    ? "bg-obsidian-accent text-obsidian-bg font-bold shadow-sm"
                    : "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                }`}
              >
                {ratio}
              </button>
            ))}
          </div>

          <button
            onClick={() => {
              if (!selectedAsset) {
                alert("Please select or upload a video first.");
                return;
              }
              setReframeModalOpen(true);
            }}
            className="text-xs px-2.5 py-1.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent text-pearl-text dark:text-white flex items-center gap-1 font-medium transition-colors"
            title="Convert aspect ratio with smart reframing"
          >
            <Crop className="w-3.5 h-3.5 text-obsidian-ai" />
            <span>Reframe</span>
          </button>

          <select
            value={previewQuality}
            onChange={(e) => setPreviewQuality(e.target.value)}
            className="text-xs p-1.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none font-mono"
          >
            <option value="1080p">1080p (Full)</option>
            <option value="720p">720p (Fast)</option>
            <option value="480p">480p (Proxy)</option>
          </select>
        </div>

        {/* Right Action */}
        <div className="flex items-center gap-2">
          <Button
            size="sm"
            variant="ai"
            onClick={() => {
              if (!selectedAsset) {
                alert("Please select or upload a video first.");
                return;
              }
              setExportModalOpen(true);
            }}
          >
            <Download className="w-3.5 h-3.5 mr-1" />
            <span>Export Clip</span>
          </Button>
        </div>
      </div>

      {/* 2. MIDDLE WORKSPACE (Left Panel + Center Canvas + Right Inspector) */}
      <div className="flex-1 flex min-h-0 overflow-hidden">
        {/* LEFT TOOL PANEL (280px) */}
        <div className="w-64 border-r border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface flex flex-col shrink-0">
          {/* Navigation Tabs */}
          <div className="grid grid-cols-4 border-b border-pearl-border dark:border-obsidian-border p-1 bg-pearl-elevated/40 dark:bg-obsidian-elevated/40">
            {[
              { id: "media", label: "Media", icon: Film },
              { id: "text", label: "Text", icon: Type },
              { id: "captions", label: "Captions", icon: Subtitles },
              { id: "audio", label: "Audio", icon: Music }
            ].map((t) => {
              const Icon = t.icon;
              return (
                <button
                  key={t.id}
                  onClick={() => setActiveTab(t.id)}
                  className={`p-2 rounded-lg flex flex-col items-center gap-1 text-[10px] transition-colors ${
                    activeTab === t.id
                      ? "bg-pearl-surface dark:bg-obsidian-surface text-obsidian-accent font-bold shadow-sm"
                      : "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span>{t.label}</span>
                </button>
              );
            })}
          </div>

          {/* Left Tab Contents */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3">
            {activeTab === "media" && (
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="text-xs font-bold text-pearl-text dark:text-white">Workspace Assets</div>
                  <button
                    onClick={fetchAssets}
                    className="p-1 rounded text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                    title="Refresh media"
                  >
                    <RefreshCw className={`w-3 h-3 ${loadingAssets ? "animate-spin" : ""}`} />
                  </button>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  {assets.map((asset) => (
                    <div
                      key={asset.id}
                      onClick={() => handleSelectAsset(asset)}
                      className={`aspect-video rounded-lg border overflow-hidden relative cursor-pointer transition-all ${
                        selectedAsset?.id === asset.id
                          ? "border-obsidian-accent ring-2 ring-obsidian-accent/30 shadow-md"
                          : "border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent/60"
                      }`}
                    >
                      {asset.thumbnail_path ? (
                        <img
                          src={`/api/v1/media/${asset.id}/thumbnail`}
                          alt={asset.file_name}
                          className="w-full h-full object-cover"
                        />
                      ) : (
                        <div className="w-full h-full bg-zinc-900 flex items-center justify-center">
                          <Film className="w-6 h-6 text-zinc-600" />
                        </div>
                      )}
                      <span className="absolute bottom-1 right-1 text-[8px] bg-black/80 px-1 rounded text-white font-mono">
                        {formatTime(asset.duration_seconds || 0)}
                      </span>
                      {selectedAsset?.id === asset.id && (
                        <span className="absolute top-1 left-1 w-2 h-2 rounded-full bg-emerald-400" />
                      )}
                    </div>
                  ))}

                  <div
                    onClick={() => setUploadModalOpen(true)}
                    className="aspect-video bg-pearl-elevated dark:bg-obsidian-elevated rounded-lg border border-dashed border-pearl-border dark:border-obsidian-border flex flex-col items-center justify-center text-[10px] text-pearl-muted dark:text-obsidian-muted cursor-pointer hover:border-obsidian-accent hover:text-obsidian-accent transition-colors"
                  >
                    <Plus className="w-4 h-4 mb-0.5" />
                    <span>Upload</span>
                  </div>
                </div>

                {selectedAsset && (
                  <div className="mt-4 p-2.5 rounded-xl bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 border border-pearl-border dark:border-obsidian-border text-[11px] space-y-1">
                    <div className="font-bold text-pearl-text dark:text-white truncate">
                      {selectedAsset.file_name}
                    </div>
                    <div className="text-pearl-muted dark:text-obsidian-muted font-mono text-[10px]">
                      {selectedAsset.width || 1920}x{selectedAsset.height || 1080} • {selectedAsset.video_codec?.toUpperCase() || "H.264"}
                    </div>
                  </div>
                )}
              </div>
            )}

            {activeTab === "captions" && (
              <div className="space-y-3">
                <div className="text-xs font-bold text-pearl-text dark:text-white">Caption Style Presets</div>
                {["Viral Karaoke Bounce", "Cyber Neon Glow", "Minimal Clean Underline"].map((preset, idx) => (
                  <div key={idx} className="p-3 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 text-xs hover:border-obsidian-accent cursor-pointer">
                    <div className="font-bold text-pearl-text dark:text-white">{preset}</div>
                    <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted mt-1">High retention mobile subtitle style</div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === "text" && (
              <div className="space-y-2">
                <div className="text-xs font-bold text-pearl-text dark:text-white">Typography Layers</div>
                <button className="w-full p-2.5 rounded-xl border border-pearl-border dark:border-obsidian-border text-left text-xs font-bold hover:border-obsidian-accent">
                  + Add Header Text
                </button>
                <button className="w-full p-2.5 rounded-xl border border-pearl-border dark:border-obsidian-border text-left text-xs hover:border-obsidian-accent">
                  + Add Subtitle Callout
                </button>
              </div>
            )}

            {activeTab === "audio" && (
              <div className="space-y-2">
                <div className="text-xs font-bold text-pearl-text dark:text-white">Audio Tracks</div>
                <div className="p-2.5 rounded-xl bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 text-xs">
                  <span>Normalized Voice (-14 LUFS)</span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* CENTRAL VIDEO WORKSPACE */}
        <div className="flex-1 flex flex-col items-center justify-between p-4 bg-zinc-950/90 relative overflow-hidden">
          {/* Top canvas overlay info */}
          <div className="w-full flex items-center justify-between text-xs text-zinc-400 font-mono px-4 z-10">
            <div className="flex items-center gap-2">
              <span className="bg-black/60 px-2 py-0.5 rounded">CANVAS: {aspectRatio}</span>
              <button
                onClick={() => setShowSafeZones(!showSafeZones)}
                className={`px-2 py-0.5 rounded ${showSafeZones ? "bg-obsidian-ai text-obsidian-bg font-bold" : "bg-zinc-800 text-zinc-400"}`}
              >
                Safe Zones: {showSafeZones ? "ON" : "OFF"}
              </button>
            </div>
            <div className="flex items-center gap-2">
              <span>Zoom: {zoomLevel}</span>
            </div>
          </div>

          {/* Canvas Render Area */}
          <div className="my-auto relative flex items-center justify-center">
            {/* The 9:16 or selected frame box */}
            <div
              className={`relative bg-black rounded-2xl shadow-2xl border-2 border-obsidian-border overflow-hidden transition-all duration-300 flex items-center justify-center ${
                aspectRatio === "9:16" ? "w-[240px] h-[426px]" : aspectRatio === "1:1" ? "w-[360px] h-[360px]" : aspectRatio === "4:5" ? "w-[300px] h-[375px]" : "w-[480px] h-[270px]"
              }`}
              style={{
                filter: `brightness(${brightness}%) contrast(${contrast}%) saturate(${saturation}%)`
              }}
            >
              {/* Media Asset Canvas Video Element */}
              {selectedAsset ? (
                <video
                  ref={videoRef}
                  src={`/api/v1/media/${selectedAsset.id}/stream`}
                  className="w-full h-full object-contain pointer-events-auto"
                  playsInline
                  crossOrigin="anonymous"
                  style={{
                    transform: `scale(${scale / 100}) rotate(${rotation}deg) translate(${posX}px, ${posY}px)`,
                    opacity: opacity / 100
                  }}
                  onClick={togglePlay}
                />
              ) : (
                <div className="flex flex-col items-center justify-center p-6 text-center text-zinc-500 space-y-3">
                  <Film className="w-10 h-10 text-zinc-600 animate-pulse" />
                  <div className="text-xs">No video loaded</div>
                  <Button size="sm" variant="ai" onClick={() => setUploadModalOpen(true)}>
                    <Plus className="w-3.5 h-3.5 mr-1" />
                    Upload Video
                  </Button>
                </div>
              )}

              {/* Dynamic Animated Caption Display */}
              <div className="absolute inset-x-2 top-1/2 -translate-y-1/2 text-center pointer-events-none">
                <span className="text-xs font-black uppercase text-amber-300 bg-black/80 px-2.5 py-1 rounded shadow-xl tracking-wide">
                  ONE VIDEO. ENDLESS POSSIBILITIES.
                </span>
              </div>

              {/* Safe-Zone Overlays for TikTok/Reels */}
              {showSafeZones && aspectRatio === "9:16" && (
                <div className="absolute inset-0 pointer-events-none border border-dashed border-cyan-400/50 flex flex-col justify-between p-3">
                  <div className="text-[9px] font-mono text-cyan-300 bg-black/60 px-1 rounded self-start">
                    Top Safe Zone
                  </div>
                  <div className="text-[9px] font-mono text-cyan-300 bg-black/60 px-1 rounded self-center">
                    Center Speaker Track
                  </div>
                  <div className="text-[9px] font-mono text-cyan-300 bg-black/60 px-1 rounded self-end">
                    Bottom Caption Line
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Central Playback Controls Bar */}
          <div className="flex items-center gap-4 px-6 py-2 rounded-2xl bg-obsidian-surface/90 border border-obsidian-border text-white shadow-xl z-10">
            <button
              onClick={() => handleSeek(currentTime - 1)}
              className="p-1.5 hover:text-obsidian-accent"
              title="Step back 1s"
            >
              <SkipBack className="w-4 h-4" />
            </button>
            <button
              onClick={togglePlay}
              className="p-2.5 rounded-xl bg-obsidian-accent text-obsidian-bg hover:brightness-110 shadow-lg font-bold"
            >
              {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5 ml-0.5" />}
            </button>
            <button
              onClick={() => handleSeek(currentTime + 1)}
              className="p-1.5 hover:text-obsidian-accent"
              title="Step forward 1s"
            >
              <SkipForward className="w-4 h-4" />
            </button>

            <div className="font-mono text-xs text-zinc-300 border-l border-zinc-700 pl-4">
              <span className="text-obsidian-ai font-bold">{formatTime(currentTime)}</span> / <span>{formatTime(duration)}</span>
            </div>
          </div>
        </div>

        {/* RIGHT PROPERTY INSPECTOR (280px) */}
        <div className="w-72 border-l border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface p-4 flex flex-col overflow-y-auto space-y-5 shrink-0">
          <div className="flex items-center justify-between pb-2 border-b border-pearl-border/60 dark:border-obsidian-border/60">
            <h3 className="font-heading text-xs font-bold uppercase tracking-wider text-pearl-text dark:text-white">
              Layer Inspector
            </h3>
            <span className="font-mono text-[10px] text-obsidian-accent bg-obsidian-accent/15 px-2 py-0.5 rounded">
              {selectedClipId.toUpperCase()}
            </span>
          </div>

          {/* Transform Controls */}
          <div className="space-y-3">
            <h4 className="text-xs font-bold text-pearl-text dark:text-white flex items-center gap-1.5">
              <Move className="w-3.5 h-3.5 text-obsidian-accent" />
              Transform & Position
            </h4>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>
                <label className="text-[10px] text-pearl-muted dark:text-obsidian-muted">X Offset</label>
                <input
                  type="number"
                  value={posX}
                  onChange={(e) => setPosX(Number(e.target.value))}
                  className="w-full p-1.5 rounded-lg bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border font-mono"
                />
              </div>
              <div>
                <label className="text-[10px] text-pearl-muted dark:text-obsidian-muted">Y Offset</label>
                <input
                  type="number"
                  value={posY}
                  onChange={(e) => setPosY(Number(e.target.value))}
                  className="w-full p-1.5 rounded-lg bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border font-mono"
                />
              </div>
            </div>

            <div className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="text-pearl-muted dark:text-obsidian-muted">Scale Zoom</span>
                <span className="font-mono text-obsidian-accent">{scale}%</span>
              </div>
              <input
                type="range"
                min="50"
                max="200"
                value={scale}
                onChange={(e) => setScale(Number(e.target.value))}
                className="w-full accent-obsidian-accent cursor-pointer"
              />
            </div>

            <div className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="text-pearl-muted dark:text-obsidian-muted">Opacity</span>
                <span className="font-mono">{opacity}%</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={opacity}
                onChange={(e) => setOpacity(Number(e.target.value))}
                className="w-full accent-obsidian-accent cursor-pointer"
              />
            </div>
          </div>

          {/* Color Adjustment Controls */}
          <div className="space-y-3 pt-3 border-t border-pearl-border/60 dark:border-obsidian-border/60">
            <h4 className="text-xs font-bold text-pearl-text dark:text-white flex items-center gap-1.5">
              <Sun className="w-3.5 h-3.5 text-amber-400" />
              Color Grading & LUT
            </h4>

            <div className="space-y-2 text-xs">
              <div>
                <div className="flex justify-between">
                  <span className="text-pearl-muted dark:text-obsidian-muted">Brightness</span>
                  <span className="font-mono">{brightness}%</span>
                </div>
                <input
                  type="range"
                  min="50"
                  max="150"
                  value={brightness}
                  onChange={(e) => setBrightness(Number(e.target.value))}
                  className="w-full accent-amber-400 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between">
                  <span className="text-pearl-muted dark:text-obsidian-muted">Contrast</span>
                  <span className="font-mono">{contrast}%</span>
                </div>
                <input
                  type="range"
                  min="50"
                  max="150"
                  value={contrast}
                  onChange={(e) => setContrast(Number(e.target.value))}
                  className="w-full accent-amber-400 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between">
                  <span className="text-pearl-muted dark:text-obsidian-muted">Saturation</span>
                  <span className="font-mono">{saturation}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="200"
                  value={saturation}
                  onChange={(e) => setSaturation(Number(e.target.value))}
                  className="w-full accent-amber-400 cursor-pointer"
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 3. BOTTOM MULTI-TRACK TIMELINE (240px) */}
      <div className="h-60 border-t border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface flex flex-col shrink-0">
        {/* Timeline Controls Header */}
        <div className="h-10 px-4 border-b border-pearl-border dark:border-obsidian-border flex items-center justify-between text-xs font-mono">
          <div className="flex items-center gap-3">
            <span className="font-bold text-pearl-text dark:text-white flex items-center gap-1.5">
              <Layers className="w-3.5 h-3.5 text-obsidian-accent" />
              Multi-Track Timeline
            </span>
            <span className="text-[10px] text-pearl-muted dark:text-obsidian-muted">
              4 Active Tracks • 60 FPS Canvas
            </span>
          </div>

          <div className="flex items-center gap-2">
            <button className="p-1 hover:text-obsidian-accent" title="Zoom out timeline">
              <ZoomOut className="w-3.5 h-3.5" />
            </button>
            <span className="text-[10px] text-pearl-muted dark:text-obsidian-muted">100%</span>
            <button className="p-1 hover:text-obsidian-accent" title="Zoom in timeline">
              <ZoomIn className="w-3.5 h-3.5" />
            </button>
            <div className="border-l border-pearl-border dark:border-obsidian-border pl-2">
              <button
                onClick={() => {
                  if (!selectedAsset) {
                    alert("Please select or upload a video first.");
                    return;
                  }
                  setTrimModalOpen(true);
                }}
                className="px-2.5 py-1 rounded bg-pearl-elevated dark:bg-obsidian-elevated hover:border-obsidian-accent border border-pearl-border dark:border-obsidian-border text-[11px] flex items-center gap-1.5 text-pearl-text dark:text-white font-medium"
              >
                <Scissors className="w-3 h-3 text-obsidian-accent" /> Trim / Cut
              </button>
            </div>
          </div>
        </div>

        {/* Tracks Body & Playhead Scrubber */}
        <div className="flex-1 overflow-y-auto overflow-x-hidden flex relative">
          {/* Track Headers (Left 200px) */}
          <div className="w-52 border-r border-pearl-border dark:border-obsidian-border bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 shrink-0 divide-y divide-pearl-border/60 dark:divide-obsidian-border/60">
            {tracks.map((track) => (
              <div key={track.id} className="h-10 px-3 flex items-center justify-between text-xs">
                <span className="font-medium text-pearl-text dark:text-white truncate text-[11px]">
                  {track.name}
                </span>
                <div className="flex items-center gap-1 shrink-0">
                  <button
                    onClick={() => toggleTrackVisibility(track.id)}
                    className="p-1 text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                  >
                    {track.visible ? <Eye className="w-3 h-3" /> : <EyeOff className="w-3 h-3 text-red-400" />}
                  </button>
                  <button
                    onClick={() => toggleTrackLock(track.id)}
                    className="p-1 text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                  >
                    {track.locked ? <Lock className="w-3 h-3 text-amber-400" /> : <Unlock className="w-3 h-3" />}
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Timeline Visual Canvas Area */}
          <div
            className="flex-1 relative overflow-x-auto divide-y divide-pearl-border/60 dark:divide-obsidian-border/60 bg-pearl-bg/50 dark:bg-obsidian-bg/50 cursor-pointer"
            onClick={(e) => {
              const rect = e.currentTarget.getBoundingClientRect();
              const clickX = e.clientX - rect.left;
              const ratio = Math.max(0, Math.min(1, clickX / rect.width));
              handleSeek(ratio * duration);
            }}
          >
            {/* Visual Playhead Scrubber Line */}
            <div
              className="absolute top-0 bottom-0 w-0.5 bg-red-500 z-20 pointer-events-none transition-all duration-75"
              style={{ left: `${duration > 0 ? (currentTime / duration) * 100 : 0}%` }}
            >
              <div className="w-3 h-3 bg-red-500 rounded-full -ml-[5px] -mt-1 shadow-md" />
            </div>

            {tracks.map((track) => (
              <div
                key={track.id}
                onClick={(e) => {
                  e.stopPropagation();
                  setSelectedClipId(track.id);
                }}
                className="h-10 px-2 py-1.5 relative cursor-pointer"
              >
                {/* Track Item Bar */}
                <div
                  className={`h-full rounded-md border ${track.color} px-3 flex items-center justify-between text-[10px] font-mono font-bold text-white shadow-sm transition-all ${
                    selectedClipId === track.id ? "ring-2 ring-white" : ""
                  }`}
                  style={{ width: "95%" }}
                >
                  <span className="truncate">{track.name}</span>
                  <span className="text-[9px] opacity-80">
                    00:00 - {formatTime(duration)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* MODALS */}
      {uploadModalOpen && (
        <VideoUploadModal
          isOpen={uploadModalOpen}
          onClose={() => setUploadModalOpen(false)}
          onSuccess={(newAsset) => {
            fetchAssets();
            if (newAsset) handleSelectAsset(newAsset);
          }}
        />
      )}

      {trimModalOpen && selectedAsset && (
        <VideoTrimmerModal
          isOpen={trimModalOpen}
          asset={selectedAsset}
          onClose={() => setTrimModalOpen(false)}
          onComplete={(trimmedAsset) => {
            fetchAssets();
            if (trimmedAsset) handleSelectAsset(trimmedAsset);
          }}
        />
      )}

      {reframeModalOpen && selectedAsset && (
        <VideoReframeModal
          isOpen={reframeModalOpen}
          asset={selectedAsset}
          onClose={() => setReframeModalOpen(false)}
          onComplete={(reframedAsset) => {
            fetchAssets();
            if (reframedAsset) handleSelectAsset(reframedAsset);
          }}
        />
      )}

      {exportModalOpen && selectedAsset && (
        <VideoExportModal
          isOpen={exportModalOpen}
          asset={selectedAsset}
          onClose={() => setExportModalOpen(false)}
        />
      )}
    </div>
  );
}
