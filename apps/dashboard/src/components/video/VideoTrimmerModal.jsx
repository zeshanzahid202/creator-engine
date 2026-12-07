import React, { useState, useEffect } from "react";
import { Scissors, X, Clock, AlertCircle, CheckCircle2, Download, Loader2 } from "lucide-react";
import { Button, Badge } from "@unierax/ui";
import { apiClient } from "../../services/apiClient.js";

export function VideoTrimmerModal({
  isOpen,
  onClose,
  mediaAsset,
  currentPlayheadTime = 0,
  onTrimSuccess
}) {
  const [startTime, setStartTime] = useState(0);
  const [endTime, setEndTime] = useState(10);
  const [accurate, setAccurate] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [activeJob, setActiveJob] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (mediaAsset?.duration_seconds) {
      setStartTime(0);
      setEndTime(Math.min(30, Math.round(mediaAsset.duration_seconds)));
    }
  }, [mediaAsset]);

  if (!isOpen || !mediaAsset) return null;

  const duration = Math.max(0, endTime - startTime);

  const handleStartTrim = async (e) => {
    e.preventDefault();
    setError(null);
    if (startTime < 0 || endTime <= startTime) {
      setError("End time must be strictly greater than start time.");
      return;
    }

    setSubmitting(true);
    try {
      const resp = await apiClient.post(`/media/${mediaAsset.id}/trim`, {
        start_seconds: parseFloat(startTime),
        end_seconds: parseFloat(endTime),
        accurate
      });

      const job = resp.data;
      setActiveJob(job);
      pollJobStatus(job.id);
    } catch (err) {
      setError(err.message || "Failed to submit trim job");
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
          if (onTrimSuccess) onTrimSuccess(j.result);
        } else if (j.status === "failed") {
          clearInterval(interval);
          setSubmitting(false);
          setError(j.error_message || "Trimming job failed.");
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
              <Scissors className="w-4 h-4" />
            </div>
            <div>
              <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white">
                Trim Video Range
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

        {/* Inputs */}
        <form onSubmit={handleStartTrim} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1">
                Start Timestamp (s)
              </label>
              <div className="flex gap-1.5">
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  max={mediaAsset.duration_seconds || 9999}
                  value={startTime}
                  onChange={(e) => setStartTime(parseFloat(e.target.value) || 0)}
                  disabled={submitting}
                  className="w-full px-3 py-1.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
                />
                <button
                  type="button"
                  title="Set to Current Playhead"
                  onClick={() => setStartTime(parseFloat(currentPlayheadTime.toFixed(1)))}
                  className="px-2 py-1 bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border rounded-xl text-[10px] text-obsidian-accent hover:border-obsidian-accent"
                >
                  Set
                </button>
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-1">
                End Timestamp (s)
              </label>
              <div className="flex gap-1.5">
                <input
                  type="number"
                  step="0.1"
                  min="0.1"
                  max={mediaAsset.duration_seconds || 9999}
                  value={endTime}
                  onChange={(e) => setEndTime(parseFloat(e.target.value) || 0)}
                  disabled={submitting}
                  className="w-full px-3 py-1.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs text-pearl-text dark:text-white focus:outline-none focus:border-obsidian-accent"
                />
                <button
                  type="button"
                  title="Set to Current Playhead"
                  onClick={() => setEndTime(parseFloat(currentPlayheadTime.toFixed(1)))}
                  className="px-2 py-1 bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border rounded-xl text-[10px] text-obsidian-accent hover:border-obsidian-accent"
                >
                  Set
                </button>
              </div>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 border border-pearl-border dark:border-obsidian-border flex items-center justify-between text-xs">
            <span className="text-pearl-muted dark:text-obsidian-muted">Selected Duration:</span>
            <span className="font-mono font-bold text-obsidian-accent">{duration.toFixed(1)} seconds</span>
          </div>

          <label className="flex items-center gap-2 text-xs text-pearl-muted dark:text-obsidian-muted cursor-pointer select-none">
            <input
              type="checkbox"
              checked={accurate}
              onChange={(e) => setAccurate(e.target.checked)}
              className="w-3.5 h-3.5 rounded text-obsidian-accent"
            />
            <span>Frame-accurate cutting (re-encode cut boundaries)</span>
          </label>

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

          {/* Actions */}
          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="ghost" size="sm" onClick={onClose} disabled={submitting}>
              Close
            </Button>
            <Button type="submit" variant="ai" size="sm" disabled={submitting || duration <= 0}>
              {submitting ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin mr-1" />
                  <span>Processing...</span>
                </>
              ) : (
                <>
                  <Scissors className="w-3.5 h-3.5 mr-1" />
                  <span>Start Trim Job</span>
                </>
              )}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
