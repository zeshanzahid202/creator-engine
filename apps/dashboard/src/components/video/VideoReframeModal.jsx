import React, { useState } from "react";
import { Smartphone, X, AlertCircle, Loader2, Sparkles, Check } from "lucide-react";
import { Button, Badge } from "@unierax/ui";
import { apiClient } from "../../services/apiClient.js";

const TARGET_ASPECTS = [
  { id: "9:16", label: "9:16 Vertical", desc: "TikTok, Reels, YouTube Shorts" },
  { id: "16:9", label: "16:9 Landscape", desc: "YouTube, Desktop" },
  { id: "1:1", label: "1:1 Square", desc: "Instagram Feed" },
  { id: "4:5", label: "4:5 Portrait", desc: "Facebook, Social Feed" }
];

export function VideoReframeModal({
  isOpen,
  onClose,
  mediaAsset,
  onReframeSuccess
}) {
  const [selectedAspect, setSelectedAspect] = useState("9:16");
  const [mode, setMode] = useState("fit");
  const [submitting, setSubmitting] = useState(false);
  const [activeJob, setActiveJob] = useState(null);
  const [error, setError] = useState(null);

  if (!isOpen || !mediaAsset) return null;

  const handleStartReframe = async (e) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);

    try {
      const resp = await apiClient.post(`/media/${mediaAsset.id}/reframe`, {
        target_aspect: selectedAspect,
        mode
      });

      const job = resp.data;
      setActiveJob(job);
      pollJobStatus(job.id);
    } catch (err) {
      setError(err.message || "Failed to submit reframe job");
      setSubmitting(false);
    }
  };

  const pollJobStatus = (jobId) => {
    const interval = setInterval(async () => {
      try {
        const res = await apiClient.get(`/jobs/${jobId}`);
        const j = res.data;
        setActiveJob(j);

        if (j.status === "completed") {
          clearInterval(interval);
          setSubmitting(false);
          if (onReframeSuccess) onReframeSuccess(j.result);
        } else if (j.status === "failed") {
          clearInterval(interval);
          setSubmitting(false);
          setError(j.error_message || "Reframing job failed.");
        }
      } catch (err) {
        clearInterval(interval);
        setSubmitting(false);
      }
    }, 1000);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-md rounded-3xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-2xl p-6 space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl bg-obsidian-accent/15 flex items-center justify-center text-obsidian-accent">
              <Smartphone className="w-4 h-4" />
            </div>
            <div>
              <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white">
                Smart Aspect Ratio Conversion
              </h3>
              <p className="text-[11px] text-pearl-muted dark:text-obsidian-muted truncate max-w-xs">
                {mediaAsset.file_name}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            disabled={submitting}
            className="p-1 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:text-white"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {error && (
          <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleStartReframe} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-2">
              Target Aspect Ratio
            </label>
            <div className="grid grid-cols-2 gap-2">
              {TARGET_ASPECTS.map((a) => (
                <button
                  key={a.id}
                  type="button"
                  onClick={() => setSelectedAspect(a.id)}
                  className={`p-3 rounded-xl border text-left transition-all ${
                    selectedAspect === a.id
                      ? "border-obsidian-accent bg-obsidian-accent/10 shadow-sm ring-1 ring-obsidian-accent"
                      : "border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated"
                  }`}
                >
                  <div className="font-bold text-xs text-pearl-text dark:text-white">{a.label}</div>
                  <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted">{a.desc}</div>
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1.5">
              Framing Mode
            </label>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setMode("fit")}
                className={`p-2.5 rounded-xl border text-xs font-medium transition-all ${
                  mode === "fit"
                    ? "border-obsidian-accent bg-obsidian-accent/10 text-obsidian-accent font-bold"
                    : "border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted"
                }`}
              >
                Fit (Letterbox / Pillarbox)
              </button>
              <button
                type="button"
                onClick={() => setMode("crop")}
                className={`p-2.5 rounded-xl border text-xs font-medium transition-all ${
                  mode === "crop"
                    ? "border-obsidian-accent bg-obsidian-accent/10 text-obsidian-accent font-bold"
                    : "border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted"
                }`}
              >
                Fill (Center Crop)
              </button>
            </div>
          </div>

          {/* Active Job Progress */}
          {activeJob && (
            <div className="space-y-2 p-3 rounded-xl bg-obsidian-accent/10 border border-obsidian-accent/20">
              <div className="flex justify-between text-xs">
                <span className="font-medium text-pearl-text dark:text-white">{activeJob.current_stage}</span>
                <span className="font-mono text-obsidian-accent">{activeJob.progress_percentage}%</span>
              </div>
              <div className="w-full h-1.5 bg-black/40 rounded-full overflow-hidden">
                <div
                  className="h-full bg-obsidian-accent transition-all duration-200"
                  style={{ width: `${activeJob.progress_percentage}%` }}
                />
              </div>
            </div>
          )}

          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="ghost" size="sm" onClick={onClose} disabled={submitting}>
              Close
            </Button>
            <Button type="submit" variant="ai" size="sm" disabled={submitting}>
              {submitting ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin mr-1" />
                  <span>Converting...</span>
                </>
              ) : (
                <>
                  <Smartphone className="w-3.5 h-3.5 mr-1" />
                  <span>Convert Aspect Ratio</span>
                </>
              )}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
