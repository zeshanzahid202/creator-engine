import React, { useState } from "react";
import { Download, X, AlertCircle, Loader2, Sparkles, CheckCircle2 } from "lucide-react";
import { Button, Badge } from "@unierax/ui";
import { apiClient } from "../../services/apiClient.js";

export function VideoExportModal({
  isOpen,
  onClose,
  mediaAsset,
  onExportSuccess
}) {
  const [resolution, setResolution] = useState("1080p");
  const [quality, setQuality] = useState("standard");
  const [targetPlatform, setTargetPlatform] = useState("tiktok");
  const [submitting, setSubmitting] = useState(false);
  const [activeJob, setActiveJob] = useState(null);
  const [completedExport, setCompletedExport] = useState(null);
  const [error, setError] = useState(null);

  if (!isOpen || !mediaAsset) return null;

  const handleStartExport = async (e) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    setCompletedExport(null);

    try {
      const resp = await apiClient.post("/exports/", {
        media_asset_id: mediaAsset.id,
        resolution,
        quality,
        target_platform: targetPlatform
      });

      const job = resp.data;
      setActiveJob(job);
      pollJobStatus(job.id);
    } catch (err) {
      setError(err.message || "Failed to submit export render job");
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
          setCompletedExport(j.result);
          if (onExportSuccess) onExportSuccess(j.result);
        } else if (j.status === "failed") {
          clearInterval(interval);
          setSubmitting(false);
          setError(j.error_message || "Export render failed.");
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
              <Download className="w-4 h-4" />
            </div>
            <div>
              <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white">
                Render Final MP4 Export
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

        <form onSubmit={handleStartExport} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1.5">
              Resolution
            </label>
            <div className="grid grid-cols-2 gap-2">
              {[
                { id: "720p", label: "720p HD", desc: "Fast render, low size" },
                { id: "1080p", label: "1080p Full HD", desc: "Standard production" }
              ].map((r) => (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => setResolution(r.id)}
                  className={`p-2.5 rounded-xl border text-left transition-all ${
                    resolution === r.id
                      ? "border-obsidian-accent bg-obsidian-accent/10 ring-1 ring-obsidian-accent"
                      : "border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated"
                  }`}
                >
                  <div className="font-bold text-xs text-pearl-text dark:text-white">{r.label}</div>
                  <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted">{r.desc}</div>
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1.5">
              Quality Preset
            </label>
            <div className="grid grid-cols-3 gap-2">
              {[
                { id: "draft", label: "Draft" },
                { id: "standard", label: "Standard" },
                { id: "high", label: "High" }
              ].map((q) => (
                <button
                  key={q.id}
                  type="button"
                  onClick={() => setQuality(q.id)}
                  className={`p-2 rounded-xl border text-xs font-medium text-center transition-all ${
                    quality === q.id
                      ? "border-obsidian-accent bg-obsidian-accent/10 text-obsidian-accent font-bold"
                      : "border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted"
                  }`}
                >
                  {q.label}
                </button>
              ))}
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

          {/* Completed Download Button */}
          {completedExport && (
            <div className="p-3 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 text-center space-y-2">
              <div className="flex items-center justify-center gap-1.5 text-xs text-emerald-400 font-semibold">
                <CheckCircle2 className="w-4 h-4" />
                <span>MP4 Render Complete!</span>
              </div>
              <a
                href={completedExport.output_path ? `http://localhost:8000/api/v1/exports/${completedExport.export_id}/download` : "#"}
                target="_blank"
                rel="noreferrer"
                download
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-emerald-500 text-black font-bold text-xs hover:bg-emerald-400 transition-colors"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Download MP4 File</span>
              </a>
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
                  <span>Rendering...</span>
                </>
              ) : (
                <>
                  <Download className="w-3.5 h-3.5 mr-1" />
                  <span>Render MP4</span>
                </>
              )}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
