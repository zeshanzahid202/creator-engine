import React from "react";
import { CheckCircle2, Clock, Download, X } from "lucide-react";

export interface RenderQueueEntry {
  id: string;
  label: string;
  format: string;
  status: "running" | "completed" | "failed";
  sizeBytes?: number;
  downloadUrl?: string;
  createdAt: string;
}

export function RenderQueueDrawer({
  open,
  onClose,
  items,
  exportFolder,
  onSelectExportFolder,
  onDownloadItem,
}: {
  open: boolean;
  onClose: () => void;
  items: RenderQueueEntry[];
  exportFolder?: string;
  onSelectExportFolder?: () => void;
  onDownloadItem?: (item: RenderQueueEntry) => Promise<void> | void;
}): React.ReactElement | null {
  if (!open) return null;

  return (
    <aside
      aria-label="Render Queue and Exports"
      style={{
        position: "fixed",
        top: 0,
        right: 0,
        bottom: 0,
        width: 380,
        maxWidth: "96vw",
        background: "var(--ce-surface)",
        borderLeft: "1px solid var(--ce-border)",
        zIndex: 78,
        display: "grid",
        gridTemplateRows: "auto auto 1fr",
        padding: 16,
        gap: 12,
        boxShadow: "var(--ce-shadow)",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <strong style={{ fontSize: 15 }}>Render Queue &amp; Exports</strong>
          <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>Session jobs &amp; verified artifacts</div>
        </div>
        <button type="button" className="ce-btn" style={{ padding: "4px 8px" }} onClick={onClose} aria-label="Close Render Queue">
          <X size={14} />
        </button>
      </div>

      {onSelectExportFolder && (
        <div style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", display: "grid", gap: 6 }}>
          <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>Desktop Export Folder</div>
          <div className="ce-mono" style={{ fontSize: 11, wordBreak: "break-all" }}>
            {exportFolder || "Browser Downloads / Local Storage"}
          </div>
          <button type="button" className="ce-btn" style={{ justifySelf: "start", padding: "4px 9px", fontSize: 11 }} onClick={onSelectExportFolder}>
            Choose Export Folder
          </button>
        </div>
      )}

      <div style={{ overflowY: "auto", display: "grid", gap: 8, alignContent: "start" }}>
        {items.length === 0 ? (
          <div style={{ padding: 14, borderRadius: 8, background: "var(--ce-elevated)", fontSize: 12, color: "var(--ce-muted)" }}>
            No renders queued yet in this session. Export a SceneGraph asset, Animation WebM, Master WAV, or Campaign ZIP to track jobs live.
          </div>
        ) : (
          items.map((item) => (
            <div key={item.id} style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", fontSize: 12, display: "grid", gap: 5 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong className="ce-mono" style={{ fontSize: 11.5 }}>{item.label}</strong>
                <span className={item.status === "completed" ? "ce-badge ce-badge-ok" : "ce-badge ce-badge-cyan"} style={{ fontSize: 10 }}>
                  {item.status === "completed" ? <CheckCircle2 size={11} /> : <Clock size={11} />} {item.status}
                </span>
              </div>
              <div style={{ fontSize: 11, color: "var(--ce-muted)", display: "flex", justifyContent: "space-between" }}>
                <span>{item.format.toUpperCase()}</span>
                <span>{item.sizeBytes ? `${(item.sizeBytes / 1024).toFixed(1)} KB` : item.createdAt}</span>
              </div>
              {item.downloadUrl && (
                onDownloadItem ? (
                  <button
                    type="button"
                    className="ce-btn"
                    style={{ padding: "4px 8px", fontSize: 11, justifySelf: "start" }}
                    onClick={() => void onDownloadItem(item)}
                  >
                    <Download size={12} /> Download
                  </button>
                ) : (
                  <a className="ce-btn" style={{ padding: "4px 8px", fontSize: 11, justifySelf: "start" }} href={item.downloadUrl} download={item.label}>
                    <Download size={12} /> Download
                  </a>
                )
              )}
            </div>
          ))
        )}
      </div>
    </aside>
  );
}
