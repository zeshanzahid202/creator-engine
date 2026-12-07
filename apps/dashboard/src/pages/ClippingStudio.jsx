import React, { useState, useEffect, useRef, useCallback } from "react";
import { Link } from "react-router-dom";
import {
  Scissors,
  Upload,
  Sparkles,
  Play,
  Pause,
  Film,
  CheckCircle2,
  Clock,
  Shield,
  FileVideo,
  Layers,
  ArrowRight,
  Sliders,
  Check,
  X,
  Edit2,
  RefreshCw,
  Loader2,
  AlertCircle,
  Hash,
  Bot,
  Volume2
} from "lucide-react";
import { Badge, Button, Card, StateBadge } from "@unierax/ui";
import { useWorkspace } from "../contexts/WorkspaceContext.jsx";
import { apiClient } from "../services/apiClient.js";
import { VideoUploadModal } from "../components/video/VideoUploadModal.jsx";

export function ClippingStudio() {
  const { activeWorkspace } = useWorkspace();

  // Media selection
  const [assets, setAssets] = useState([]);
  const [selectedAsset, setSelectedAsset] = useState(null);
  const [loadingAssets, setLoadingAssets] = useState(false);
  const [uploadModalOpen, setUploadModalOpen] = useState(false);

  // Settings
  const [rightsConfirmed, setRightsConfirmed] = useState(true);
  const [targetPlatform, setTargetPlatform] = useState("tiktok");
  const [clipLength, setClipLength] = useState("30-60s");
  const [clipCount, setClipCount] = useState(5);
  const [language, setLanguage] = useState("en");

  // Local AI Model Status
  const [ollamaStatus, setOllamaStatus] = useState({ available: false, models: [] });

  // Processing state
  const [activeJobId, setActiveJobId] = useState(null);
  const [jobStatus, setJobStatus] = useState("idle"); // idle, queued, processing, completed, failed
  const [jobProgress, setJobProgress] = useState(0);
  const [jobStage, setJobStage] = useState("");
  const [jobError, setJobError] = useState(null);

  // Results
  const [candidates, setCandidates] = useState([]);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [transcript, setTranscript] = useState(null);
  const [loadingResults, setLoadingResults] = useState(false);

  // Edit Candidate Modal
  const [editCandidateModal, setEditCandidateModal] = useState(null);
  const [editStart, setEditStart] = useState(0);
  const [editEnd, setEditEnd] = useState(0);
  const [editTitle, setEditTitle] = useState("");

  // Video playback
  const videoRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);

  // 1. Fetch Workspace Media
  const fetchAssets = useCallback(async () => {
    if (!activeWorkspace?.id) return;
    setLoadingAssets(true);
    try {
      const res = await apiClient.get(`/media/?workspace_id=${activeWorkspace.id}`);
      const list = res.data || [];
      setAssets(list);
      if (list.length > 0 && !selectedAsset) {
        setSelectedAsset(list[0]);
      }
    } catch (err) {
      console.warn("Could not fetch media in Clipping Studio:", err.message);
    } finally {
      setLoadingAssets(false);
    }
  }, [activeWorkspace?.id, selectedAsset]);

  useEffect(() => {
    fetchAssets();
  }, [fetchAssets]);

  // 2. Check Ollama Status
  useEffect(() => {
    async function checkOllama() {
      try {
        const res = await apiClient.get("/clipping/ollama/status");
        setOllamaStatus(res || { available: false, models: [] });
      } catch (err) {
        setOllamaStatus({ available: false, models: [] });
      }
    }
    checkOllama();
  }, []);

  // 3. Fetch Existing Candidates & Transcript when selectedAsset changes
  const fetchResultsForAsset = useCallback(async (assetId) => {
    if (!assetId) return;
    setLoadingResults(true);
    try {
      const [candsRes, transRes] = await Promise.allSettled([
        apiClient.get(`/clipping/candidates/${assetId}`),
        apiClient.get(`/clipping/transcript/${assetId}`)
      ]);

      if (candsRes.status === "fulfilled" && Array.isArray(candsRes.value)) {
        setCandidates(candsRes.value);
        if (candsRes.value.length > 0) {
          setSelectedCandidate(candsRes.value[0]);
        } else {
          setSelectedCandidate(null);
        }
      } else {
        setCandidates([]);
        setSelectedCandidate(null);
      }

      if (transRes.status === "fulfilled" && transRes.value) {
        setTranscript(transRes.value);
      } else {
        setTranscript(null);
      }
    } catch (err) {
      console.warn("Could not load clipping results:", err.message);
    } finally {
      setLoadingResults(false);
    }
  }, []);

  useEffect(() => {
    if (selectedAsset?.id) {
      fetchResultsForAsset(selectedAsset.id);
    }
  }, [selectedAsset?.id, fetchResultsForAsset]);

  // 4. Job Polling & SSE Stream
  useEffect(() => {
    if (!activeJobId) return;

    let intervalId = null;
    let eventSource = null;

    // SSE Stream
    try {
      eventSource = new EventSource(`/api/v1/jobs/${activeJobId}/stream`);
      eventSource.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.progress !== undefined) setJobProgress(data.progress);
          if (data.stage) setJobStage(data.stage);
          if (data.status === "completed") {
            setJobStatus("completed");
            eventSource.close();
            if (selectedAsset?.id) fetchResultsForAsset(selectedAsset.id);
          } else if (data.status === "failed") {
            setJobStatus("failed");
            setJobError(data.error_message || "AI clipping analysis failed");
            eventSource.close();
          }
        } catch (e) {}
      };
    } catch (err) {
      console.debug("SSE error, falling back to polling");
    }

    // Polling fallback
    intervalId = setInterval(async () => {
      try {
        const res = await apiClient.get(`/clipping/status/${activeJobId}`);
        if (res) {
          setJobProgress(res.progress_percentage || 0);
          setJobStage(res.current_stage || "");
          if (res.status === "completed") {
            setJobStatus("completed");
            clearInterval(intervalId);
            if (eventSource) eventSource.close();
            if (selectedAsset?.id) fetchResultsForAsset(selectedAsset.id);
          } else if (res.status === "failed") {
            setJobStatus("failed");
            setJobError(res.error_message || "Processing failed");
            clearInterval(intervalId);
            if (eventSource) eventSource.close();
          }
        }
      } catch (e) {}
    }, 2000);

    return () => {
      if (intervalId) clearInterval(intervalId);
      if (eventSource) eventSource.close();
    };
  }, [activeJobId, selectedAsset?.id, fetchResultsForAsset]);

  // Launch AI Analysis
  const handleStartProcessing = async () => {
    if (!selectedAsset) {
      alert("Please select or upload a video first.");
      return;
    }
    if (!rightsConfirmed) {
      alert("Please confirm copyright and usage authorization before processing.");
      return;
    }

    setJobStatus("processing");
    setJobProgress(5);
    setJobStage("Submitting video to AI Clipping Engine...");
    setJobError(null);

    try {
      const minDur = clipLength === "15-30s" ? 15.0 : clipLength === "30-60s" ? 30.0 : 60.0;
      const maxDur = clipLength === "15-30s" ? 30.0 : clipLength === "30-60s" ? 60.0 : 90.0;

      const res = await apiClient.post("/clipping/analyze", {
        media_asset_id: selectedAsset.id,
        workspace_id: activeWorkspace?.id,
        language: language === "auto" ? null : language,
        max_clips: Number(clipCount) || 5,
        target_platform: targetPlatform,
        min_clip_duration: minDur,
        max_clip_duration: maxDur
      });

      if (res && res.job_id) {
        setActiveJobId(res.job_id);
      }
    } catch (err) {
      setJobStatus("failed");
      setJobError(err.message || "Failed to start AI clipping");
    }
  };

  // Candidate Actions
  const handleApproveCandidate = async (candId) => {
    try {
      await apiClient.post(`/clipping/candidates/${candId}/approve`);
      setCandidates((prev) =>
        prev.map((c) => (c.id === candId ? { ...c, status: "approved" } : c))
      );
      if (selectedCandidate?.id === candId) {
        setSelectedCandidate((prev) => ({ ...prev, status: "approved" }));
      }
    } catch (err) {
      alert("Approval failed: " + err.message);
    }
  };

  const handleRejectCandidate = async (candId) => {
    try {
      await apiClient.post(`/clipping/candidates/${candId}/reject`);
      setCandidates((prev) =>
        prev.map((c) => (c.id === candId ? { ...c, status: "rejected" } : c))
      );
      if (selectedCandidate?.id === candId) {
        setSelectedCandidate((prev) => ({ ...prev, status: "rejected" }));
      }
    } catch (err) {
      alert("Rejection failed: " + err.message);
    }
  };

  const handleSaveEditCandidate = async () => {
    if (!editCandidateModal) return;
    try {
      await apiClient.put(`/clipping/candidates/${editCandidateModal.id}`, {
        start_time: Number(editStart),
        end_time: Number(editEnd),
        title: editTitle
      });

      setCandidates((prev) =>
        prev.map((c) =>
          c.id === editCandidateModal.id
            ? {
                ...c,
                start_time: Number(editStart),
                end_time: Number(editEnd),
                duration_seconds: round(Number(editEnd) - Number(editStart), 2),
                title: editTitle
              }
            : c
        )
      );

      if (selectedCandidate?.id === editCandidateModal.id) {
        setSelectedCandidate((prev) => ({
          ...prev,
          start_time: Number(editStart),
          end_time: Number(editEnd),
          duration_seconds: round(Number(editEnd) - Number(editStart), 2),
          title: editTitle
        }));
      }

      setEditCandidateModal(null);
    } catch (err) {
      alert("Failed to update candidate: " + err.message);
    }
  };

  const formatTime = (secs) => {
    if (!secs || isNaN(secs)) return "00:00";
    const m = Math.floor(secs / 60);
    const s = Math.floor(secs % 60);
    return `${m < 10 ? "0" : ""}${m}:${s < 10 ? "0" : ""}${s}`;
  };

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-mono text-obsidian-ai bg-obsidian-ai/10 px-2.5 py-0.5 rounded-full mb-1">
            <Sparkles className="w-3.5 h-3.5" /> Phase 04 Local AI Engine Active
          </div>
          <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Scissors className="w-6 h-6 text-obsidian-accent" />
            AI Clipping Studio
          </h1>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-0.5">
            Extract high-retention vertical highlights from long videos using Faster-Whisper, PySceneDetect & Local LLM.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* Local LLM indicator */}
          <div className="flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border font-mono">
            <Bot className={`w-3.5 h-3.5 ${ollamaStatus.available ? "text-emerald-400" : "text-amber-400"}`} />
            <span>{ollamaStatus.available ? `Ollama (${ollamaStatus.selected_model || "Online"})` : "Local Heuristic AI"}</span>
          </div>

          <Link to="/editor">
            <Button size="sm" variant="ai">
              <Film className="w-4 h-4 mr-1.5" />
              <span>Open in Creator Canvas</span>
            </Button>
          </Link>
        </div>
      </div>

      {/* Main 2-Column Workflow */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Form: Ingest & Settings (5 Cols) */}
        <div className="lg:col-span-5 space-y-6">
          {/* Source Video Selection / Upload */}
          <div className="p-5 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
                <FileVideo className="w-4 h-4 text-obsidian-accent" />
                Source Master Video
              </h3>
              <Button size="sm" variant="outline" onClick={() => setUploadModalOpen(true)}>
                <Upload className="w-3.5 h-3.5 mr-1" /> Upload
              </Button>
            </div>

            {assets.length > 0 ? (
              <div className="space-y-2">
                <label className="text-xs font-medium text-pearl-muted dark:text-obsidian-muted">
                  Select Video from Workspace
                </label>
                <select
                  value={selectedAsset?.id || ""}
                  onChange={(e) => {
                    const found = assets.find((a) => a.id === e.target.value);
                    if (found) setSelectedAsset(found);
                  }}
                  className="w-full text-xs p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none font-mono"
                >
                  {assets.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.file_name} ({formatTime(a.duration_seconds)}) - {a.width}x{a.height}
                    </option>
                  ))}
                </select>
              </div>
            ) : (
              <div
                onClick={() => setUploadModalOpen(true)}
                className="p-6 rounded-xl border border-dashed border-pearl-border dark:border-obsidian-border text-center cursor-pointer hover:border-obsidian-accent transition-colors"
              >
                <Upload className="w-8 h-8 text-pearl-muted dark:text-obsidian-muted mx-auto mb-2" />
                <p className="text-xs font-bold text-pearl-text dark:text-white">No videos in workspace</p>
                <p className="text-[10px] text-pearl-muted dark:text-obsidian-muted mt-1">Click to upload an MP4, MOV or WebM video</p>
              </div>
            )}

            {selectedAsset && (
              <div className="p-3 rounded-xl bg-pearl-elevated/50 dark:bg-obsidian-elevated/50 border border-pearl-border/60 dark:border-obsidian-border/60 flex items-center gap-3">
                <div className="w-16 h-10 rounded-lg bg-black overflow-hidden relative shrink-0">
                  {selectedAsset.thumbnail_path ? (
                    <img src={`/api/v1/media/${selectedAsset.id}/thumbnail`} alt="" className="w-full h-full object-cover" />
                  ) : (
                    <Film className="w-5 h-5 text-zinc-600 m-auto" />
                  )}
                </div>
                <div className="min-w-0 flex-1 text-xs">
                  <div className="font-bold text-pearl-text dark:text-white truncate">{selectedAsset.file_name}</div>
                  <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted font-mono">
                    {formatTime(selectedAsset.duration_seconds)} • {selectedAsset.width}x{selectedAsset.height} • {selectedAsset.video_codec?.toUpperCase() || "H.264"}
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Configuration Card */}
          <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
            <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
              <Sliders className="w-4 h-4 text-obsidian-accent" />
              AI Clipping Parameters
            </h3>

            {/* Target Platform */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-pearl-muted dark:text-obsidian-muted">
                Target Platform Format
              </label>
              <div className="grid grid-cols-4 gap-2">
                {[
                  { id: "tiktok", label: "TikTok (9:16)" },
                  { id: "reels", label: "Reels (9:16)" },
                  { id: "shorts", label: "Shorts (9:16)" },
                  { id: "linkedin", label: "Feed (1:1)" }
                ].map((item) => (
                  <button
                    key={item.id}
                    onClick={() => setTargetPlatform(item.id)}
                    className={`p-2 rounded-xl text-center text-xs transition-colors border ${
                      targetPlatform === item.id
                        ? "bg-obsidian-accent/15 border-obsidian-accent text-obsidian-accent font-bold"
                        : "bg-pearl-elevated dark:bg-obsidian-elevated border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                    }`}
                  >
                    {item.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Clip Length & Count */}
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-medium text-pearl-muted dark:text-obsidian-muted">
                  Desired Duration
                </label>
                <select
                  value={clipLength}
                  onChange={(e) => setClipLength(e.target.value)}
                  className="w-full text-xs p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none"
                >
                  <option value="15-30s">15 - 30 seconds (Hook)</option>
                  <option value="30-60s">30 - 60 seconds (Standard)</option>
                  <option value="60-90s">60 - 90 seconds (Deep Dive)</option>
                </select>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-medium text-pearl-muted dark:text-obsidian-muted">
                  Number of Clips
                </label>
                <select
                  value={clipCount}
                  onChange={(e) => setClipCount(Number(e.target.value))}
                  className="w-full text-xs p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none"
                >
                  <option value={3}>3 Top Highlights</option>
                  <option value={5}>5 Highlights</option>
                  <option value={8}>8 Highlights</option>
                </select>
              </div>
            </div>

            {/* Language */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-pearl-muted dark:text-obsidian-muted">
                Spoken Language (Faster-Whisper)
              </label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="w-full text-xs p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none"
              >
                <option value="en">English (US/UK)</option>
                <option value="ur">Urdu (اردو)</option>
                <option value="hi">Hindi (हिन्दी)</option>
                <option value="es">Spanish</option>
                <option value="fr">French</option>
                <option value="auto">Auto-Detect Language</option>
              </select>
            </div>

            {/* Mandatory Content Rights Confirmation */}
            <div className="p-3 rounded-xl bg-pearl-elevated/70 dark:bg-obsidian-elevated/70 border border-pearl-border dark:border-obsidian-border flex items-start gap-2.5">
              <input
                type="checkbox"
                id="rights"
                checked={rightsConfirmed}
                onChange={(e) => setRightsConfirmed(e.target.checked)}
                className="mt-0.5 rounded border-pearl-border dark:border-obsidian-border text-obsidian-accent focus:ring-0 cursor-pointer"
              />
              <label htmlFor="rights" className="text-[11px] text-pearl-muted dark:text-obsidian-muted leading-tight cursor-pointer">
                <strong>Content Rights Affirmation:</strong> I confirm that I own or hold valid commercial license rights to this video.
              </label>
            </div>

            <Button
              variant="ai"
              onClick={handleStartProcessing}
              disabled={jobStatus === "processing" || !selectedAsset}
              className="w-full font-semibold"
            >
              {jobStatus === "processing" ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Analyzing Highlights ({jobProgress}%)...
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4 mr-2" />
                  Run Local AI Extraction
                </>
              )}
            </Button>

            {/* Processing Progress Bar */}
            {jobStatus === "processing" && (
              <div className="p-3.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border space-y-2">
                <div className="flex justify-between text-xs">
                  <span className="font-bold text-pearl-text dark:text-white flex items-center gap-1.5">
                    <Loader2 className="w-3.5 h-3.5 animate-spin text-obsidian-ai" />
                    {jobStage || "Processing..."}
                  </span>
                  <span className="font-mono text-obsidian-accent">{jobProgress}%</span>
                </div>
                <div className="w-full h-2 rounded-full bg-pearl-surface dark:bg-obsidian-surface overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-obsidian-accent to-obsidian-ai transition-all duration-300 rounded-full"
                    style={{ width: `${jobProgress}%` }}
                  />
                </div>
              </div>
            )}

            {jobError && (
              <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{jobError}</span>
              </div>
            )}
          </div>
        </div>

        {/* Right Output: Detected Highlights & Preview (7 Cols) */}
        <div className="lg:col-span-7 space-y-6">
          {/* Highlight Cards */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-obsidian-ai" />
                AI Highlight Candidates ({candidates.length})
              </h3>
              <span className="text-[11px] font-mono text-pearl-muted dark:text-obsidian-muted">
                Ranked by AI Retention Score
              </span>
            </div>

            {loadingResults ? (
              <div className="p-8 text-center text-pearl-muted dark:text-obsidian-muted space-y-2">
                <Loader2 className="w-6 h-6 animate-spin mx-auto text-obsidian-accent" />
                <p className="text-xs">Loading highlight candidates...</p>
              </div>
            ) : candidates.length > 0 ? (
              <div className="space-y-3">
                {candidates.map((clip, idx) => (
                  <div
                    key={clip.id}
                    onClick={() => setSelectedCandidate(clip)}
                    className={`p-4 rounded-2xl border transition-all cursor-pointer ${
                      selectedCandidate?.id === clip.id
                        ? "bg-pearl-elevated dark:bg-obsidian-elevated border-obsidian-accent shadow-xl ring-1 ring-obsidian-accent/30"
                        : "bg-pearl-surface dark:bg-obsidian-surface border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent/40"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="w-5 h-5 rounded-full bg-obsidian-accent/20 text-obsidian-accent text-xs font-mono font-bold flex items-center justify-center">
                          {idx + 1}
                        </span>
                        <span className="font-mono text-xs font-semibold text-pearl-accent dark:text-obsidian-accent">
                          {formatTime(clip.start_time)} - {formatTime(clip.end_time)} ({clip.duration_seconds}s)
                        </span>
                        <span
                          className={`text-[9px] font-mono px-1.5 py-0.5 rounded uppercase font-bold ${
                            clip.status === "approved"
                              ? "bg-emerald-500/15 text-emerald-400"
                              : clip.status === "rejected"
                              ? "bg-red-500/15 text-red-400"
                              : "bg-zinc-500/15 text-zinc-400"
                          }`}
                        >
                          {clip.status}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400 font-bold">
                          Score: {clip.viral_score}/100
                        </span>
                      </div>
                    </div>

                    <h4 className="font-heading text-sm font-bold text-pearl-text dark:text-white mt-2">
                      {clip.title}
                    </h4>

                    <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1 italic">
                      "{clip.hook_text}"
                    </p>

                    {clip.reasoning && (
                      <p className="text-[11px] text-pearl-muted dark:text-zinc-400 mt-2 bg-black/20 p-2 rounded-lg font-mono">
                        💡 {clip.reasoning}
                      </p>
                    )}

                    {clip.suggested_hashtags && clip.suggested_hashtags.length > 0 && (
                      <div className="flex flex-wrap gap-1 mt-2">
                        {clip.suggested_hashtags.map((h, i) => (
                          <span key={i} className="text-[10px] font-mono text-cyan-400 bg-cyan-400/10 px-1.5 py-0.5 rounded">
                            {h}
                          </span>
                        ))}
                      </div>
                    )}

                    <div className="mt-3 pt-3 border-t border-pearl-border/60 dark:border-obsidian-border/60 flex items-center justify-between text-xs">
                      <div className="flex items-center gap-2">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleApproveCandidate(clip.id);
                          }}
                          className={`px-2 py-1 rounded-lg text-xs font-semibold flex items-center gap-1 transition-colors ${
                            clip.status === "approved"
                              ? "bg-emerald-500 text-black font-bold"
                              : "bg-emerald-500/15 text-emerald-400 hover:bg-emerald-500/25"
                          }`}
                        >
                          <Check className="w-3 h-3" /> Approve
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleRejectCandidate(clip.id);
                          }}
                          className={`px-2 py-1 rounded-lg text-xs font-semibold flex items-center gap-1 transition-colors ${
                            clip.status === "rejected"
                              ? "bg-red-500 text-white font-bold"
                              : "bg-red-500/15 text-red-400 hover:bg-red-500/25"
                          }`}
                        >
                          <X className="w-3 h-3" /> Reject
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            setEditCandidateModal(clip);
                            setEditStart(clip.start_time);
                            setEditEnd(clip.end_time);
                            setEditTitle(clip.title || "");
                          }}
                          className="px-2 py-1 rounded-lg text-xs font-semibold bg-pearl-elevated dark:bg-obsidian-elevated hover:border-obsidian-accent border border-pearl-border dark:border-obsidian-border flex items-center gap-1"
                        >
                          <Edit2 className="w-3 h-3 text-obsidian-accent" /> Edit
                        </button>
                      </div>

                      <Link to="/editor" className="text-obsidian-accent font-semibold flex items-center gap-1 hover:underline">
                        Canvas Editor <ArrowRight className="w-3.5 h-3.5" />
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-center space-y-2">
                <Scissors className="w-8 h-8 text-pearl-muted dark:text-obsidian-muted mx-auto" />
                <p className="text-xs font-bold text-pearl-text dark:text-white">No AI highlights generated yet</p>
                <p className="text-[11px] text-pearl-muted dark:text-obsidian-muted">
                  Select a video and click "Run Local AI Extraction" to automatically discover viral segments.
                </p>
              </div>
            )}
          </div>

          {/* Selected Candidate Video Preview Player */}
          {selectedCandidate && selectedCandidate.has_preview && (
            <div className="p-5 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="font-heading text-xs font-bold uppercase tracking-wider text-pearl-text dark:text-white flex items-center gap-1.5">
                  <Play className="w-3.5 h-3.5 text-obsidian-accent" />
                  Rendered Preview: {selectedCandidate.title}
                </h4>
                <span className="font-mono text-[10px] text-emerald-400 bg-emerald-400/10 px-2 py-0.5 rounded">
                  Lossless FFmpeg Cut
                </span>
              </div>

              <div className="w-full aspect-video bg-black rounded-xl overflow-hidden relative">
                <video
                  ref={videoRef}
                  src={`/api/v1/clipping/candidates/${selectedCandidate.id}/preview`}
                  controls
                  className="w-full h-full object-contain"
                />
              </div>
            </div>
          )}

          {/* Transcript Viewer with Click-to-Seek */}
          {transcript && transcript.segments && (
            <div className="p-5 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="font-heading text-xs font-bold uppercase tracking-wider text-pearl-text dark:text-white">
                  Whisper Aligned Transcript ({transcript.word_count} words)
                </h4>
                <span className="font-mono text-[10px] text-obsidian-ai bg-obsidian-ai/10 px-2 py-0.5 rounded">
                  Language: {transcript.language?.toUpperCase() || "EN"}
                </span>
              </div>

              <div className="max-h-56 overflow-y-auto space-y-2 pr-2 divide-y divide-pearl-border/40 dark:divide-obsidian-border/40 text-xs">
                {transcript.segments.map((seg) => (
                  <div key={seg.id} className="pt-2 flex items-start gap-3">
                    <span className="font-mono text-[10px] text-obsidian-accent shrink-0 mt-0.5">
                      {formatTime(seg.start_time)}
                    </span>
                    <p className="text-pearl-text dark:text-zinc-200 leading-relaxed">
                      {seg.text}
                      {seg.is_user_edited && (
                        <span className="ml-1 text-[9px] text-amber-400 font-mono">(edited)</span>
                      )}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Upload Modal */}
      {uploadModalOpen && (
        <VideoUploadModal
          isOpen={uploadModalOpen}
          onClose={() => setUploadModalOpen(false)}
          onSuccess={(newAsset) => {
            fetchAssets();
            if (newAsset) setSelectedAsset(newAsset);
          }}
        />
      )}

      {/* Edit Candidate Boundary Modal */}
      {editCandidateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
          <div className="w-full max-w-md p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4 shadow-2xl">
            <div className="flex items-center justify-between pb-2 border-b border-pearl-border/60 dark:border-obsidian-border/60">
              <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
                <Edit2 className="w-4 h-4 text-obsidian-accent" />
                Edit Highlight Boundaries
              </h3>
              <button
                onClick={() => setEditCandidateModal(null)}
                className="p-1 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:text-white"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <label className="font-medium text-pearl-muted dark:text-obsidian-muted">Title</label>
                <input
                  type="text"
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  className="w-full mt-1 p-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-medium text-pearl-muted dark:text-obsidian-muted">Start (seconds)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={editStart}
                    onChange={(e) => setEditStart(e.target.value)}
                    className="w-full mt-1 p-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white font-mono focus:outline-none"
                  />
                </div>
                <div>
                  <label className="font-medium text-pearl-muted dark:text-obsidian-muted">End (seconds)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={editEnd}
                    onChange={(e) => setEditEnd(e.target.value)}
                    className="w-full mt-1 p-2 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white font-mono focus:outline-none"
                  />
                </div>
              </div>

              <div className="p-3 rounded-xl bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 text-[11px] text-pearl-muted dark:text-obsidian-muted font-mono">
                Duration: {round(Math.max(0, Number(editEnd) - Number(editStart)), 2)}s
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-2 border-t border-pearl-border/60 dark:border-obsidian-border/60">
              <Button size="sm" variant="outline" onClick={() => setEditCandidateModal(null)}>
                Cancel
              </Button>
              <Button size="sm" variant="ai" onClick={handleSaveEditCandidate}>
                Save Boundaries
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function round(val, places) {
  const factor = Math.pow(10, places);
  return Math.round(val * factor) / factor;
}
