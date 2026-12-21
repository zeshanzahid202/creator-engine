import React, { useEffect, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import { WorkspaceHeaderBar } from "./WorkspaceFramework";

/** Studio 11: Smart Clipping Studio (Candidate-First) */
export function ClippingStudioPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  assets: Array<{ id: string; file_name: string; mime_type: string }>;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const { client, workspaceId, assets, onNotify } = props;
  const videoAssets = assets.filter((a) => (a.mime_type || "").startsWith("video/") || /\.(mp4|webm|mov)$/i.test(a.file_name));
  const [selectedVideoId, setSelectedVideoId] = useState(videoAssets[0]?.id || "");
  const [analysis, setAnalysis] = useState<{ duration_seconds: number; scenes: Array<{ scene_index: number; start_time: number; end_time: number }>; transcript_status: string; transcript_note: string; segments?: Array<{ start: number; end: number; text: string }> } | null>(null);

  type CandidateItem = { id: string; title: string; start_sec: number; end_sec: number; aspect_ratio: string; status: "pending" | "approved" | "rejected"; scoreLabel: string };
  type TimedSegment = { id: string; start: number; end: number; text: string };

  const [clipTitle, setClipTitle] = useState("Product Hook Highlight");
  const [startSec, setStartSec] = useState(0);
  const [endSec, setEndSec] = useState(1.5);
  const [aspectRatio, setAspectRatio] = useState("9:16");
  const [reframeMode, setReframeMode] = useState<"fit" | "active">("active");
  const [burnCaptions, setBurnCaptions] = useState(true);
  const [captionPreset, setCaptionPreset] = useState("viral_karaoke");
  const [overlayText, setOverlayText] = useState("Creator Engine Highlight");
  const [captionsSrt, setCaptionsSrt] = useState("1\n00:00:00,000 --> 00:00:01,500\nPrecision Autonomous Inspection\n");
  const [candidates, setCandidates] = useState<CandidateItem[]>([]);
  const [transcriptSegs, setTranscriptSegs] = useState<TimedSegment[]>([]);
  const [clipZipUrl, setClipZipUrl] = useState<{ url: string; name: string; size: number } | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!selectedVideoId && videoAssets.length > 0) setSelectedVideoId(videoAssets[0].id);
  }, [assets]);

  useEffect(() => {
    if (!workspaceId || !selectedVideoId) return;
    try {
      const raw = localStorage.getItem(`ce_clipping_state_${workspaceId}_${selectedVideoId}`);
      if (raw) {
        const parsed = JSON.parse(raw) as { candidates?: CandidateItem[]; transcriptSegs?: TimedSegment[]; captionsSrt?: string };
        if (parsed.candidates) setCandidates(parsed.candidates);
        if (parsed.transcriptSegs) setTranscriptSegs(parsed.transcriptSegs);
        if (parsed.captionsSrt) setCaptionsSrt(parsed.captionsSrt);
      }
    } catch {
      // ignore storage errors
    }
  }, [workspaceId, selectedVideoId]);

  useEffect(() => {
    if (!workspaceId || !selectedVideoId) return;
    try {
      localStorage.setItem(
        `ce_clipping_state_${workspaceId}_${selectedVideoId}`,
        JSON.stringify({ candidates, transcriptSegs, captionsSrt })
      );
    } catch {
      // ignore storage errors
    }
  }, [workspaceId, selectedVideoId, candidates, transcriptSegs, captionsSrt]);

  const formatSrtTime = (sec: number): string => {
    const msTotal = Math.max(0, Math.round(sec * 1000));
    const h = Math.floor(msTotal / 3600000);
    const m = Math.floor((msTotal % 3600000) / 60000);
    const s = Math.floor((msTotal % 60000) / 1000);
    const ms = msTotal % 1000;
    return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")},${String(ms).padStart(3, "0")}`;
  };

  const syncSegmentsToSrt = (segs: TimedSegment[]) => {
    setTranscriptSegs(segs);
    if (segs.length > 0) {
      const srt = segs
        .map((sg, i) => `${i + 1}\n${formatSrtTime(sg.start)} --> ${formatSrtTime(sg.end)}\n${sg.text}`)
        .join("\n\n") + "\n";
      setCaptionsSrt(srt);
    }
  };

  useEffect(() => {
    return () => {
      if (clipZipUrl?.url) URL.revokeObjectURL(clipZipUrl.url);
    };
  }, [clipZipUrl]);

  const handleAnalyze = async () => {
    if (!selectedVideoId) return;
    setBusy(true);
    try {
      const res = await client.inspectVideoScenes(selectedVideoId, true);
      setAnalysis(res);
      if (res.scenes.length > 0) {
        setStartSec(res.scenes[0].start_time);
        setEndSec(Math.max(res.scenes[0].start_time + 0.5, Math.min(res.duration_seconds, res.scenes[0].end_time)));
        setCandidates(
          res.scenes.map((sc: { scene_index: number; start_time: number; end_time: number }) => ({
            id: `cand_${sc.scene_index}`,
            title: `Scene #${sc.scene_index + 1}`,
            start_sec: sc.start_time,
            end_sec: Math.max(sc.start_time + 0.5, sc.end_time),
            aspect_ratio: aspectRatio,
            status: "approved",
            scoreLabel: `Scene boundary (${(sc.end_time - sc.start_time).toFixed(1)}s)`,
          }))
        );
      }
      if (Array.isArray(res.segments) && res.segments.length > 0) {
        syncSegmentsToSrt(
          res.segments.map((s: { start: number; end: number; text: string }, i: number) => ({
            id: `seg_${i}`,
            start: s.start,
            end: s.end,
            text: s.text,
          }))
        );
      }
      onNotify(`Detected ${res.scenes.length} scene segment(s) in ${res.file_name}.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleAddManualCandidate = () => {
    const item: CandidateItem = {
      id: `cand_${Math.random().toString(36).slice(2, 7)}`,
      title: clipTitle || "Manual Clip",
      start_sec: startSec,
      end_sec: Math.max(startSec + 0.5, endSec),
      aspect_ratio: aspectRatio,
      status: "approved",
      scoreLabel: `Manual (${(Math.max(startSec + 0.5, endSec) - startSec).toFixed(1)}s)`,
    };
    setCandidates((prev) => [...prev, item]);
    onNotify(`Queued candidate "${item.title}".`);
  };

  const handleBatchSlice = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedVideoId) return;
    const approved = candidates.filter((c) => c.status === "approved");
    const exportClips =
      approved.length > 0
        ? approved.map((c) => ({
            title: c.title,
            start_sec: c.start_sec,
            end_sec: c.end_sec,
            aspect_ratio: c.aspect_ratio,
            overlay_text: overlayText,
          }))
        : [
            { title: clipTitle, start_sec: startSec, end_sec: endSec, aspect_ratio: aspectRatio, overlay_text: overlayText },
            { title: `${clipTitle} Square`, start_sec: startSec, end_sec: endSec, aspect_ratio: "1:1", overlay_text: overlayText },
          ];
    setBusy(true);
    try {
      const res = await client.batchExportClips({
        media_asset_id: selectedVideoId,
        captions_srt: captionsSrt,
        reframe_mode: reframeMode,
        burn_captions: burnCaptions,
        caption_preset: captionPreset,
        clips: exportClips,
      });
      const blob = await client.fetchBinary(res.download_url);
      if (clipZipUrl?.url) URL.revokeObjectURL(clipZipUrl.url);
      setClipZipUrl({ url: URL.createObjectURL(blob), name: res.zip_name, size: res.zip_size_bytes });
      onNotify(`Exported ${res.clips_count} reframed clips + SRT (${(res.zip_size_bytes / 1024).toFixed(1)} KB).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Smart Clipping Studio — PySceneDetect & Batch Vertical Extraction"
        paradigm="11. Clipping Studio"
        subtitle="Candidate-first shot boundary detection, Whisper STT readiness inspection, and multi-ratio ZIP export with SRT."
      />

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1.2fr", gap: 16, alignItems: "start" }}>
        <div className="ce-card" style={{ display: "grid", gap: 12 }}>
          <strong style={{ fontSize: 13.5 }}>1. Detect Highlight Candidates</strong>
          <div>
            <label className="ce-label">Video Asset ({videoAssets.length})</label>
            <select className="ce-select" value={selectedVideoId} onChange={(e) => setSelectedVideoId(e.target.value)}>
              <option value="">-- Select uploaded video --</option>
              {videoAssets.map((v) => (
                <option key={v.id} value={v.id}>{v.file_name}</option>
              ))}
            </select>
          </div>
          <button type="button" className="ce-btn ce-btn-primary" disabled={busy || !selectedVideoId} onClick={handleAnalyze}>
            Analyze Scenes &amp; Speech Readiness
          </button>

          {analysis && (
            <div style={{ display: "grid", gap: 8 }}>
              <div style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", fontSize: 12, display: "grid", gap: 4 }}>
                <div><strong>Duration:</strong> {analysis.duration_seconds}s · <strong>Scenes Detected:</strong> {analysis.scenes.length}</div>
                <div>
                  <strong>Whisper STT:</strong>{" "}
                  <span className="ce-badge ce-badge-warn">{analysis.transcript_status}</span> — {analysis.transcript_note}
                </div>
              </div>
              {analysis.scenes.map((sc) => (
                <button
                  key={sc.scene_index}
                  type="button"
                  className="ce-nav-btn"
                  onClick={() => {
                    setStartSec(sc.start_time);
                    setEndSec(sc.end_time);
                  }}
                >
                  <span>Candidate #{sc.scene_index + 1}</span>
                  <span className="ce-mono" style={{ fontSize: 11 }}>{sc.start_time}s → {sc.end_time}s</span>
                </button>
              ))}
            </div>
          )}
        </div>

        <form className="ce-card" onSubmit={handleBatchSlice} style={{ display: "grid", gap: 10 }}>
          <strong style={{ fontSize: 13.5 }}>2. Reframe, Burn-In Overlay &amp; Package ZIP</strong>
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
                <option value="9:16">9:16 Reels / Shorts</option>
                <option value="1:1">1:1 Square</option>
                <option value="16:9">16:9 Landscape</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Smart Reframe Mode</label>
              <select className="ce-select" value={reframeMode} onChange={(e) => setReframeMode(e.target.value as "fit" | "active")}>
                <option value="active">Active Crop / Reframe</option>
                <option value="fit">Letterbox / Fit</option>
              </select>
            </div>
          </div>
          <div className="ce-grid-2">
            <div>
              <label className="ce-label">Burn-In Overlay Text</label>
              <input className="ce-input" value={overlayText} onChange={(e) => setOverlayText(e.target.value)} />
            </div>
            <div>
              <label className="ce-label">Caption Style Preset</label>
              <select className="ce-select" value={captionPreset} onChange={(e) => setCaptionPreset(e.target.value)}>
                <option value="viral_karaoke">Viral Highlight</option>
                <option value="clean_minimal">Clean Minimal</option>
                <option value="bold_impact">Bold Impact</option>
              </select>
            </div>
          </div>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <label style={{ fontSize: 12, display: "flex", alignItems: "center", gap: 6 }}>
              <input type="checkbox" checked={burnCaptions} onChange={(e) => setBurnCaptions(e.target.checked)} />
              Burn Timed Captions Into Clips
            </label>
            <button type="button" className="ce-btn" style={{ padding: "4px 10px", fontSize: 11 }} onClick={handleAddManualCandidate}>
              + Queue Candidate
            </button>
          </div>
          {candidates.length > 0 && (
            <div style={{ display: "grid", gap: 6, padding: 8, borderRadius: 8, background: "var(--ce-elevated)" }}>
              <strong style={{ fontSize: 11.5 }}>Candidate Queue ({candidates.filter((c) => c.status === "approved").length}/{candidates.length} Approved)</strong>
              {candidates.map((cand) => (
                <div key={cand.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, fontSize: 11, flexWrap: "wrap" }}>
                  <span><strong>{cand.title}</strong> ({cand.start_sec}s–{cand.end_sec}s · {cand.aspect_ratio})</span>
                  <div style={{ display: "flex", gap: 4 }}>
                    <button
                      type="button"
                      className={`ce-btn ${cand.status === "approved" ? "ce-btn-primary" : ""}`}
                      style={{ padding: "2px 6px", fontSize: 10 }}
                      onClick={() => setCandidates((prev) => prev.map((x) => (x.id === cand.id ? { ...x, status: "approved" } : x)))}
                    >
                      Approve
                    </button>
                    <button
                      type="button"
                      className="ce-btn"
                      style={{ padding: "2px 6px", fontSize: 10 }}
                      onClick={() => setCandidates((prev) => prev.map((x) => (x.id === cand.id ? { ...x, status: "rejected" } : x)))}
                    >
                      Reject
                    </button>
                    <button
                      type="button"
                      className="ce-btn"
                      style={{ padding: "2px 6px", fontSize: 10 }}
                      onClick={() => setCandidates((prev) => prev.filter((x) => x.id !== cand.id))}
                    >
                      Remove
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <label className="ce-label">Timed Transcript / SRT Sidecar Track</label>
              <button
                type="button"
                className="ce-btn"
                style={{ padding: "2px 6px", fontSize: 10 }}
                onClick={() => syncSegmentsToSrt([...transcriptSegs, { id: `seg_${Date.now()}`, start: startSec, end: endSec, text: overlayText || "New segment" }])}
              >
                + Add Timed Segment
              </button>
            </div>
            {transcriptSegs.length > 0 && (
              <div style={{ display: "grid", gap: 4, marginBottom: 6 }}>
                {transcriptSegs.map((seg) => (
                  <div key={seg.id} style={{ display: "flex", gap: 6, alignItems: "center" }}>
                    <span className="ce-mono" style={{ fontSize: 10.5, minWidth: 80 }}>{seg.start.toFixed(1)}s–{seg.end.toFixed(1)}s</span>
                    <input
                      className="ce-input"
                      style={{ padding: "3px 6px", fontSize: 11 }}
                      value={seg.text}
                      onChange={(e) => syncSegmentsToSrt(transcriptSegs.map((x) => (x.id === seg.id ? { ...x, text: e.target.value } : x)))}
                    />
                  </div>
                ))}
              </div>
            )}
            <textarea className="ce-textarea" rows={4} value={captionsSrt} onChange={(e) => setCaptionsSrt(e.target.value)} />
          </div>
          <button type="submit" className="ce-btn ce-btn-primary" disabled={busy || !selectedVideoId}>
            {busy ? "Extracting Clips..." : "Extract Multi-Ratio Clips & Export ZIP"}
          </button>

          {clipZipUrl && (
            <a href={clipZipUrl.url} download={clipZipUrl.name} className="ce-btn ce-btn-cyan">
              Download {clipZipUrl.name} ({(clipZipUrl.size / 1024).toFixed(1)} KB)
            </a>
          )}
        </form>
      </div>
    </div>
  );
}

/** Studio 4: AI Video Studio (Modular Provider Registry & Fail-Closed Truth) */
export function AIVideoStudioPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const { client, workspaceId, onNotify } = props;
  const [videoGen, setVideoGen] = useState<{ providers: Array<Record<string, unknown>>; any_ready: boolean; honesty_notice: string } | null>(null);
  const [jobs, setJobs] = useState<Array<Record<string, unknown>>>([]);
  const [vgProvider, setVgProvider] = useState("comfyui_local");
  const [vgMode, setVgMode] = useState("text_to_video");
  const [vgAspect, setVgAspect] = useState("16:9");
  const [vgDuration, setVgDuration] = useState(5);
  const [vgPrompt, setVgPrompt] = useState("Warm natural daylight moving across travertine limestone colonnade, 24fps film cadence");
  const [paidConsent, setPaidConsent] = useState(false);
  const [busy, setBusy] = useState(false);

  const loadJobs = async () => {
    if (!workspaceId) return;
    try {
      const r = await client.listVideoGenJobs(workspaceId);
      setJobs(r.data || []);
    } catch {
      // ignore initial
    }
  };

  useEffect(() => {
    client.getVideoGenStatus().then((r) => setVideoGen(r.data)).catch(() => {});
    void loadJobs();
  }, [workspaceId]);

  const selectedProviderObj = (videoGen?.providers || []).find((p) => String(p.id) === vgProvider);
  const isCloudProvider = selectedProviderObj?.kind === "cloud_api";

  const handleSubmitVideoGen = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspaceId) return;
    if (isCloudProvider && !paidConsent) {
      onNotify("Explicit paid-provider authorization is required before dispatching cloud video generation.", true);
      return;
    }
    setBusy(true);
    try {
      await client.submitVideoGenJob({
        workspace_id: workspaceId,
        provider: vgProvider,
        mode: vgMode,
        aspect_ratio: vgAspect,
        duration_seconds: vgDuration,
        prompt: vgPrompt,
      });
      await loadJobs();
      onNotify("Submitted AI Video job.");
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleCancelJob = async (jobId: string) => {
    if (!workspaceId) return;
    try {
      await client.cancelVideoGenJob(jobId, workspaceId);
      await loadJobs();
      onNotify(`Cancelled AI video job ${jobId}.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="AI Video Studio — Generative Provider Registry & Dispatch"
        paradigm="4. AI Video Studio"
        subtitle="Inspect local ComfyUI or configured external video synthesis endpoints with strict fail-closed truthfulness."
      />

      <div className="ce-grid-2">
        <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
          <strong style={{ fontSize: 13.5 }}>Configured Synthesis Providers</strong>
          {videoGen && (
            <div style={{ fontSize: 12, color: "var(--ce-muted)", padding: 10, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", display: "grid", gap: 4 }}>
              <div>{videoGen.honesty_notice}</div>
              <div className="ce-mono" style={{ fontSize: 10.5 }}>
                Hardware Requirement (Local Weights): 16 GB+ RAM, 8 GB+ VRAM GPU, ~8 GB disk. On 8 GB UHD 620 laptops, use Animation Studio (WebM VP9) or external APIs.
              </div>
            </div>
          )}
          <div style={{ display: "grid", gap: 8 }}>
            {(videoGen?.providers || []).map((p) => (
              <div key={String(p.id)} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 12, padding: 10, borderRadius: 8, background: "var(--ce-chrome)", border: "1px solid var(--ce-border)" }}>
                <div>
                  <strong>{String(p.name)}</strong>
                  <div className="ce-mono" style={{ fontSize: 10.5, color: "var(--ce-muted)", marginTop: 2 }}>
                    Model: {String(p.default_model)} · Env: {String(p.env_var)}
                  </div>
                </div>
                <span className={`ce-badge ${p.available ? "ce-badge-ok" : "ce-badge-warn"}`}>{String(p.status)}</span>
              </div>
            ))}
          </div>
        </div>

        <form className="ce-card" onSubmit={handleSubmitVideoGen} style={{ display: "grid", gap: 12, alignContent: "start" }}>
          <strong style={{ fontSize: 13.5 }}>Dispatch Video Synthesis Request</strong>
          <div className="ce-grid-2">
            <div>
              <label className="ce-label">Target Provider</label>
              <select className="ce-select" value={vgProvider} onChange={(e) => setVgProvider(e.target.value)}>
                {(videoGen?.providers || []).map((p) => (
                  <option key={String(p.id)} value={String(p.id)}>{String(p.name)}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="ce-label">Mode</label>
              <select className="ce-select" value={vgMode} onChange={(e) => setVgMode(e.target.value)}>
                <option value="text_to_video">Text to Video</option>
                <option value="image_to_video">Image to Video</option>
              </select>
            </div>
          </div>
          <div className="ce-grid-2">
            <div>
              <label className="ce-label">Aspect Ratio</label>
              <select className="ce-select" value={vgAspect} onChange={(e) => setVgAspect(e.target.value)}>
                <option value="16:9">16:9 Landscape</option>
                <option value="9:16">9:16 Vertical</option>
                <option value="1:1">1:1 Square</option>
              </select>
            </div>
            <div>
              <label className="ce-label">Duration ({vgDuration}s)</label>
              <input className="ce-input" type="number" min={2} max={15} value={vgDuration} onChange={(e) => setVgDuration(Number(e.target.value))} />
            </div>
          </div>
          <div>
            <label className="ce-label">Director Prompt (Fails Closed Unless Provider Is Reachable)</label>
            <textarea className="ce-textarea" rows={4} value={vgPrompt} onChange={(e) => setVgPrompt(e.target.value)} />
          </div>
          {isCloudProvider && (
            <label style={{ fontSize: 11.5, display: "flex", alignItems: "center", gap: 6 }}>
              <input type="checkbox" checked={paidConsent} onChange={(e) => setPaidConsent(e.target.checked)} />
              Authorize potential external cloud API billing for this job
            </label>
          )}
          <button type="submit" className="ce-btn ce-btn-primary" disabled={busy}>
            Submit AI Video Synthesis Request
          </button>

          <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "grid", gap: 8 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong style={{ fontSize: 12.5 }}>Provider Job Queue ({jobs.length})</strong>
              <button type="button" className="ce-btn" style={{ padding: "2px 8px", fontSize: 10.5 }} onClick={loadJobs}>Refresh</button>
            </div>
            {jobs.length === 0 ? (
              <div style={{ fontSize: 11.5, color: "var(--ce-muted)" }}>No queued AI generation jobs in this workspace.</div>
            ) : (
              jobs.map((j) => (
                <div key={String(j.job_id || j.id)} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, fontSize: 11, padding: 6, borderRadius: 6, background: "var(--ce-elevated)" }}>
                  <span><strong>{String(j.provider)}</strong> · {String(j.status)}</span>
                  {String(j.status) === "queued" && (
                    <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => void handleCancelJob(String(j.job_id || j.id))}>
                      Cancel
                    </button>
                  )}
                </div>
              ))
            )}
          </div>
        </form>
      </div>
    </div>
  );
}

/** Backwards-compatible wrapper if external imports still reference ClippingAndVideoGenPanel */
export function ClippingAndVideoGenPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  assets: Array<{ id: string; file_name: string; mime_type: string }>;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  return (
    <div style={{ display: "grid", gap: 20 }}>
      <ClippingStudioPanel {...props} />
      <AIVideoStudioPanel client={props.client} workspaceId={props.workspaceId} onNotify={props.onNotify} />
    </div>
  );
}
