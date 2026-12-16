/**
 * Creator Engine — Interactive Audio Waveform & Region Editor (`wavesurfer.js@8.1.2`, BSD-3-Clause)
 * + Browser MediaRecorder Voice-Over Capture -> Asset Library Upload.
 */

import React, { useEffect, useRef, useState } from "react";
import WaveSurfer from "wavesurfer.js";
import RegionsPlugin from "wavesurfer.js/dist/plugins/regions.esm.js";
import type { CreatorEngineClient } from "@creator-engine/sdk";

interface Props {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  assetId: string;
  assetName?: string;
  trimStart: number;
  trimEnd: number;
  onRegionChange: (startSec: number, endSec: number) => void;
  onUploadedVoiceAsset: (newAssetId: string) => Promise<void>;
  onNotify: (msg: string, isError?: boolean) => void;
}

export function WaveSurferPanel({
  client,
  workspaceId,
  projectId,
  assetId,
  assetName,
  trimStart,
  trimEnd,
  onRegionChange,
  onUploadedVoiceAsset,
  onNotify,
}: Props): React.ReactElement {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const wsRef = useRef<WaveSurfer | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  const [ready, setReady] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [duration, setDuration] = useState(0);
  const [currentTime, setCurrentTime] = useState(0);
  const [recording, setRecording] = useState(false);

  useEffect(() => {
    const el = containerRef.current;
    if (!el || !assetId) {
      setReady(false);
      return;
    }

    let cancelled = false;
    const regions = RegionsPlugin.create();
    const ws = WaveSurfer.create({
      container: el,
      waveColor: "#7650D7",
      progressColor: "#49D5DF",
      cursorColor: "#F0F0F6",
      height: 76,
      barWidth: 2,
      barGap: 1,
      plugins: [regions],
    });
    wsRef.current = ws;

    ws.on("play", () => setPlaying(true));
    ws.on("pause", () => setPlaying(false));
    ws.on("timeupdate", (t) => setCurrentTime(Number(t.toFixed(2))));
    ws.on("ready", () => {
      if (cancelled) return;
      const dur = ws.getDuration();
      setDuration(Number(dur.toFixed(2)));
      setReady(true);
      regions.clearRegions();
      const s = Math.max(0, Math.min(trimStart, dur));
      const e = trimEnd > s && trimEnd <= dur ? trimEnd : Math.max(Math.min(dur, s + 3), dur);
      regions.addRegion({
        start: s,
        end: e,
        color: "rgba(73, 213, 223, 0.22)",
        drag: true,
        resize: true,
      });
    });

    regions.on("region-updated", (region) => {
      onRegionChange(Number(region.start.toFixed(2)), Number(region.end.toFixed(2)));
    });

    client
      .fetchBinary(`/audio/stream/${encodeURIComponent(assetId)}`)
      .then((blob) => {
        if (!cancelled) return ws.loadBlob(blob);
      })
      .catch((err) => {
        if (!cancelled) onNotify(`Waveform stream notice: ${(err as Error).message}`, true);
      });

    return () => {
      cancelled = true;
      ws.destroy();
      wsRef.current = null;
      setReady(false);
      setPlaying(false);
    };
  }, [assetId]);

  const toggleRecording = async () => {
    if (recording) {
      recorderRef.current?.stop();
      setRecording(false);
      return;
    }
    if (!navigator.mediaDevices?.getUserMedia) {
      onNotify("Microphone recording unavailable in this browser context.", true);
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const rec = new MediaRecorder(stream);
      chunksRef.current = [];
      rec.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };
      rec.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        const file = new File([blob], `voiceover_${Date.now()}.webm`, { type: "audio/webm" });
        try {
          const uploaded = await client.uploadCreativeAsset(workspaceId, file, projectId || undefined);
          await onUploadedVoiceAsset(uploaded.data.id);
          onNotify(`Recorded & saved voice-over (${file.name}).`);
        } catch (err) {
          onNotify((err as Error).message, true);
        }
      };
      recorderRef.current = rec;
      rec.start();
      setRecording(true);
      onNotify("Microphone recording started — click Stop Recording when done.");
    } catch (err) {
      onNotify(`Microphone access unavailable: ${(err as Error).message}`, true);
    }
  };

  return (
    <div style={{ display: "grid", gap: 8, padding: 10, borderRadius: 8, background: "var(--ce-elevated)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
        <strong style={{ fontSize: 12 }}>
          WaveSurfer Region Editor {assetName ? `· ${assetName}` : ""}
        </strong>
        <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
          <button
            type="button"
            className="ce-btn"
            style={{ padding: "4px 9px", fontSize: 11 }}
            disabled={!ready}
            onClick={() => wsRef.current?.playPause()}
          >
            {playing ? "Pause" : "Play Waveform"}
          </button>
          <button
            type="button"
            className={recording ? "ce-btn ce-btn-primary" : "ce-btn"}
            style={{ padding: "4px 9px", fontSize: 11 }}
            onClick={toggleRecording}
          >
            {recording ? "Stop Mic Recording" : "Record Voice-Over"}
          </button>
          <span style={{ fontSize: 11, color: "var(--ce-muted)" }}>
            {currentTime}s / {duration}s
          </span>
        </div>
      </div>
      <div
        ref={containerRef}
        data-testid="wavesurfer-container"
        style={{ minHeight: 76, borderRadius: 6, background: "#090a0e", overflow: "hidden" }}
      />
      {!assetId && (
        <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>
          Select an audio or video asset above to load its interactive WaveSurfer timeline and drag trim regions.
        </div>
      )}
    </div>
  );
}
