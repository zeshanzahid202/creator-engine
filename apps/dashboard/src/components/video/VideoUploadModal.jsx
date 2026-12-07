import React, { useState, useRef } from "react";
import { Upload, X, AlertCircle, CheckCircle2, Film, ShieldCheck, Loader2 } from "lucide-react";
import { Button, Badge } from "@unierax/ui";
import { apiClient } from "../../services/apiClient.js";
import { useWorkspace } from "../../contexts/WorkspaceContext.jsx";

export function VideoUploadModal({ isOpen, onClose, onUploadSuccess, projectId = null }) {
  const { activeWorkspace } = useWorkspace();
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [rightsConfirmed, setRightsConfirmed] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  if (!isOpen) return null;

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const validateAndSetFile = (file) => {
    setError(null);
    const validExts = [".mp4", ".mov", ".webm", ".mkv"];
    const ext = "." + file.name.split(".").pop().toLowerCase();
    if (!validExts.includes(ext)) {
      setError(`Unsupported file format. Please upload MP4, MOV, WebM, or MKV.`);
      return;
    }
    // 500 MB max limit
    if (file.size > 500 * 1024 * 1024) {
      setError(`File is too large (${(file.size / (1024 * 1024)).toFixed(1)} MB). Maximum limit is 500 MB.`);
      return;
    }
    setSelectedFile(file);
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!selectedFile || !activeWorkspace?.id) return;
    if (!rightsConfirmed) {
      setError("You must confirm media copyright ownership before uploading.");
      return;
    }

    setUploading(true);
    setProgress(0);
    setError(null);

    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("workspace_id", activeWorkspace.id);
    if (projectId) {
      formData.append("project_id", projectId);
    }
    formData.append("rights_confirmed", "true");

    try {
      const res = await apiClient.upload("/media/upload", formData, (pct) => {
        setProgress(pct);
      });

      if (onUploadSuccess) {
        onUploadSuccess(res.data);
      }
      onClose();
    } catch (err) {
      setError(err.message || "Failed to upload video.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-lg rounded-3xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-2xl p-6 sm:p-8">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-2xl bg-obsidian-accent/15 flex items-center justify-center text-obsidian-accent">
              <Upload className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-heading text-base font-bold text-pearl-text dark:text-white">
                Upload Video Asset
              </h3>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted">
                Private sandboxed storage in <strong className="text-obsidian-accent">{activeWorkspace?.name || "Workspace"}</strong>
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            disabled={uploading}
            className="p-1.5 rounded-xl text-pearl-muted dark:text-obsidian-muted hover:text-white hover:bg-obsidian-elevated"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleUpload} className="space-y-5">
          {/* Dropzone */}
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={() => !uploading && fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition-all ${
              dragActive
                ? "border-obsidian-accent bg-obsidian-accent/10"
                : selectedFile
                ? "border-emerald-500/60 bg-emerald-500/5"
                : "border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent/50 bg-pearl-elevated/40 dark:bg-obsidian-elevated/40"
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".mp4,.mov,.webm,.mkv"
              onChange={handleFileChange}
              className="hidden"
            />
            {selectedFile ? (
              <div className="space-y-2">
                <div className="w-10 h-10 rounded-xl bg-emerald-500/20 text-emerald-400 flex items-center justify-center mx-auto">
                  <Film className="w-5 h-5" />
                </div>
                <div className="font-semibold text-xs text-pearl-text dark:text-white truncate max-w-xs mx-auto">
                  {selectedFile.name}
                </div>
                <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted font-mono">
                  {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB • Ready for ingestion
                </div>
              </div>
            ) : (
              <div className="space-y-2">
                <Upload className="w-8 h-8 text-pearl-muted dark:text-obsidian-muted mx-auto" />
                <div className="text-xs font-semibold text-pearl-text dark:text-white">
                  Click to select or drag and drop video
                </div>
                <div className="text-[11px] text-pearl-muted dark:text-obsidian-muted">
                  Supports MP4, MOV, WebM, MKV (Up to 500 MB)
                </div>
              </div>
            )}
          </div>

          {/* Rights Affirmation */}
          <label className="flex items-start gap-3 p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border cursor-pointer select-none">
            <input
              type="checkbox"
              checked={rightsConfirmed}
              onChange={(e) => setRightsConfirmed(e.target.checked)}
              className="mt-0.5 w-4 h-4 rounded text-obsidian-accent focus:ring-obsidian-accent"
            />
            <div className="text-xs">
              <span className="font-semibold text-pearl-text dark:text-white">
                Content Rights & Copyright Affirmation
              </span>
              <p className="text-[11px] text-pearl-muted dark:text-obsidian-muted mt-0.5 leading-tight">
                I affirm that I own or hold legal permission to process and edit this media file.
              </p>
            </div>
          </label>

          {/* Upload Progress Bar */}
          {uploading && (
            <div className="space-y-1.5">
              <div className="flex justify-between text-xs text-pearl-muted dark:text-obsidian-muted">
                <span>Uploading to local storage...</span>
                <span className="font-mono text-obsidian-accent">{progress}%</span>
              </div>
              <div className="w-full h-2 rounded-full bg-pearl-elevated dark:bg-obsidian-elevated overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-obsidian-accent to-purple-500 transition-all duration-150"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          )}

          {/* Actions */}
          <div className="flex justify-end gap-3 pt-2">
            <Button
              type="button"
              variant="ghost"
              size="sm"
              disabled={uploading}
              onClick={onClose}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              variant="ai"
              size="sm"
              disabled={!selectedFile || uploading || !rightsConfirmed}
            >
              {uploading ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin mr-1.5" />
                  <span>Uploading ({progress}%)...</span>
                </>
              ) : (
                <>
                  <Upload className="w-3.5 h-3.5 mr-1.5" />
                  <span>Start Upload & Processing</span>
                </>
              )}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
