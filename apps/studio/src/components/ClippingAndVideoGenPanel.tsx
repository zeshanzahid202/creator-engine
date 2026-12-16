import React, { useEffect, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";

export function ClippingAndVideoGenPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  assets: Array<{ id: string; file_name: string; mime_type: string }>;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const { client, workspaceId, assets, onNotify } = props;
  const videoAssets = assets.filter((a) => (a.mime_type || "").startsWith("video/") || /\.(mp4|webm|mov)$/i.test(a.file_name));
  const [selectedVideoId, setSelectedVideoId] = useState(videoAssets[0]?.id || "");
  const [analysis, setAnalysis] = useState<{ duration_seconds: number; scenes: Array<{ scene_index: number; start_time: number; end_time: number }>; transcript_status: string; transcript_note: string } | null>(null);

  const [clipTitle, setClipTitle] = useState("Product Hook Highlight");
  const [startSec, setStartSec] = useState(0);
  const [endSec, setEndSec] = useState(1.5);
  const [aspectRatio, setAspectRatio] = useState("9:16");
  const [overlayText, setOverlayText] = useState("Creator Engine Highlight");
  const [captionsSrt, setCaptionsSrt] = useState("1\n00:00:00,000 --> 00:00:01,500\nPrecision Autonomous Inspection\n");
  const [clipZipUrl, setClipZipUrl] = useState<{ url: string; name: string; size: number } | null>(null);
  const [busy, setBusy] = useState(false);

  const [videoGen, setVideoGen] = useState<{ providers: Array<Record<string, unknown>>; any_ready: boolean; honesty_notice: string } | null>(null);
  const [vgProvider, setVgProvider] = useState("comfyui_local");
  const [vgPrompt, setVgPrompt] = useState("Autonomous inspection drone gliding smoothly over high-tech fulfillment bays");

  useEffect(() => {
    if (!selectedVideoId && videoAssets.length > 0) setSelectedVideoId(videoAssets[0].id);
  }, [assets]);

  useEffect(() => {
    client.getVideoGenStatus().then((r) => setVideoGen(r.data)).catch(() => {});
  }, []);

  const handleAnalyze = async () => {
    if (!selectedVideoId) return;
    setBusy(true);
    try {
      const res = await client.inspectVideoScenes(selectedVideoId, true);
      setAnalysis(res);
      if (res.scenes.length > 0) {
        setStartSec(res.scenes[0].start_time);
        setEndSec(Math.max(res.scenes[0].start_time + 0.5, Math.min(res.duration_seconds, res.scenes[0].end_time)));
      }
      onNotify(`Detected ${res.scenes.length} scene segment(s) in ${res.file_name}.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleBatchSlice = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedVideoId) return;
    setBusy(true);
    try {
      const res = await client.batchExportClips({
        media_asset_id: selectedVideoId,
        captions_srt: captionsSrt,
        clips: [
          { title: clipTitle, start_sec: startSec, end_sec: endSec, aspect_ratio: aspectRatio, overlay_text: overlayText },
          { title: `${clipTitle} Square`, start_sec: startSec, end_sec: endSec, aspect_ratio: "1:1", overlay_text: overlayText },
        ],
      });
      const blob = await client.fetchBinary(res.download_url);
      setClipZipUrl({ url: URL.createObjectURL(blob), name: res.zip_name, size: res.zip_size_bytes });
      onNotify(`Exported ${res.clips_count} reframed clips + SRT (${(res.zip_size_bytes / 1024).toFixed(1)} KB).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleSubmitVideoGen = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspaceId) return;
    setBusy(true);
    try {
      await client.submitVideoGenJob({
        workspace_id: workspaceId,
        provider: vgProvider,
        mode: "text_to_video",
        prompt: vgPrompt,
      });
      onNotify("Submitted AI Video job.");
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="ce-grid-2">
      <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Smart Clipping Studio (PySceneDetect + Reframe + Batch ZIP)</h2>
        <div>
          <label className="ce-label">Video Asset ({videoAssets.length})</label>
          <select className="ce-select" value={selectedVideoId} onChange={(e) => setSelectedVideoId(e.target.value)}>
            <option value="">-- Select uploaded video --</option>
            {videoAssets.map((v) => (
              <option key={v.id} value={v.id}>{v.file_name}</option>
            ))}
          </select>
        </div>

        <button type="button" className="ce-btn" disabled={busy || !selectedVideoId} onClick={handleAnalyze}>
          Analyze Scenes & Check Speech Recognition
        </button>

        {analysis && (
          <div style={{ padding: 10, borderRadius: 8, border: "1px solid var(--ce-border)", fontSize: 12, display: "grid", gap: 4 }}>
            <div><strong>Duration:</strong> {analysis.duration_seconds}s · <strong>Detected Scenes:</strong> {analysis.scenes.length}</div>
            <div>
              <strong>Whisper STT:</strong>{" "}
              <span className="ce-badge ce-badge-warn">{analysis.transcript_status}</span> — {analysis.transcript_note}
            </div>
          </div>
        )}

        <form onSubmit={handleBatchSlice} style={{ display: "grid", gap: 8 }}>
          <div className="ce-grid-3">
            <div>
              <label className="ce-label">Clip Title</label>
              <input className="ce-input" value={clipTitle} onChange={(e) => setClipTitle(e.target.value)} />
            </div>
            <div>
              <label className="ce-label">Start (sec)</label>
              <input className="ce-input" type="number" step={0.01} min={0} value={startSec} onChange={(e) => setStartSec(Number(e.target.value))} />
            </div>
            <div>
              <label className="ce-label">End (sec)</label>
              <input className="ce-input" type="number" step={0.01} min={0.1} value={endSec} onChange={(e) => setEndSec(Number(e.target.value))} />
            </div>
          </div>
          <div className="ce-grid-2">
            <div>
              <label className="ce-label">Primary Reframe Ratio</label>
              <select className="ce-select" value={aspectRatio} onChange={(e) => setAspectRatio(e.target.value)}>
                <option value="9:16">9:16 Reels/Shorts</option>
                <option value="1:1">1:1 Square</option>
                <option value="16:9">16:9 Landscape</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Burn-In Overlay Text</label>
              <input className="ce-input" value={overlayText} onChange={(e) => setOverlayText(e.target.value)} />
            </div>
          </div>
          <div>
            <label className="ce-label">Manual SRT Subtitle Editor</label>
            <textarea className="ce-textarea" rows={3} value={captionsSrt} onChange={(e) => setCaptionsSrt(e.target.value)} />
          </div>
          <button type="submit" className="ce-btn ce-btn-primary" disabled={busy || !selectedVideoId}>
            {busy ? "Extracting Clips..." : "Extract Multi-Ratio Clips & Export ZIP"}
          </button>
        </form>

        {clipZipUrl && (
          <a href={clipZipUrl.url} download={clipZipUrl.name} className="ce-btn ce-btn-primary">
            Download {clipZipUrl.name} ({(clipZipUrl.size / 1024).toFixed(1)} KB)
          </a>
        )}
      </div>

      <form className="ce-card" onSubmit={handleSubmitVideoGen} style={{ display: "grid", gap: 10, alignContent: "start" }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>AI Video Generation Infrastructure (Modular Registry)</h2>
        {videoGen && (
          <div style={{ fontSize: 12, color: "var(--ce-muted)", padding: 10, borderRadius: 8, border: "1px solid var(--ce-border)" }}>
            {videoGen.honesty_notice}
          </div>
        )}
        <div style={{ display: "grid", gap: 6 }}>
          {(videoGen?.providers || []).map((p) => (
            <div key={String(p.id)} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 12, padding: 8, borderRadius: 6, border: "1px solid var(--ce-border)" }}>
              <div>
                <strong>{String(p.name)}</strong>
                <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>Model: {String(p.default_model)} · Env: {String(p.env_var)}</div>
              </div>
              <span className={`ce-badge ${p.available ? "ce-badge-ok" : "ce-badge-warn"}`}>{String(p.status)}</span>
            </div>
          ))}
        </div>

        <div>
          <label className="ce-label">Target Provider</label>
          <select className="ce-select" value={vgProvider} onChange={(e) => setVgProvider(e.target.value)}>
            {(videoGen?.providers || []).map((p) => (
              <option key={String(p.id)} value={String(p.id)}>{String(p.name)}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="ce-label">Video Prompt (Fail-Closed Until Provider Online)</label>
          <textarea className="ce-textarea" rows={2} value={vgPrompt} onChange={(e) => setVgPrompt(e.target.value)} />
        </div>
        <button type="submit" className="ce-btn" disabled={busy}>
          Submit AI Video Synthesis Request
        </button>
      </form>
    </div>
  );
}
