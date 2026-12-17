import React, { useEffect, useRef, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import type { AnimationTrack, SceneGraphV1, SceneLayer } from "@creator-engine/scene-engine";

export function ImageStudioPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  activeBrandHex?: string;
  onRefreshAssets: () => Promise<void>;
  onOpenScene: (sceneId: string) => void;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const { client, workspaceId, projectId, activeBrandHex, onRefreshAssets, onOpenScene, onNotify } = props;
  const [images, setImages] = useState<Array<{ id: string; file_name: string; width?: number; height?: number; file_size_bytes: number; stream_url: string }>>([]);
  const [scenes, setScenes] = useState<Array<{ id: string; title: string }>>([]);
  const [selectedAssetId, setSelectedAssetId] = useState("");
  const [selectedSceneId, setSelectedSceneId] = useState("");
  const [busy, setBusy] = useState(false);

  const [brightness, setBrightness] = useState(0);
  const [contrast, setContrast] = useState(1.0);
  const [saturation, setSaturation] = useState(1.0);
  const [rotateDeg, setRotateDeg] = useState(0);
  const [flip, setFlip] = useState("none");
  const [filterPreset, setFilterPreset] = useState("none");
  const [aspectRatio, setAspectRatio] = useState("keep");
  const [quality, setQuality] = useState(90);
  const [format, setFormat] = useState<"png" | "jpeg" | "webp">("webp");
  const [upscale2x, setUpscale2x] = useState(false);
  const [removeBg, setRemoveBg] = useState(false);

  const [resultInfo, setResultInfo] = useState<{ format: string; width: number; height: number; file_size_bytes: number; download_url: string; saved_asset_id?: string; blobUrl?: string } | null>(null);

  const load = async () => {
    if (!workspaceId) return;
    try {
      const [imgRes, scnRes] = await Promise.all([
        client.listImageAssets(workspaceId, projectId || undefined),
        client.listScenes(workspaceId),
      ]);
      const list = imgRes.data || [];
      setImages(list);
      if (list.length > 0 && !selectedAssetId) setSelectedAssetId(list[0].id);
      const sList = (scnRes.data || []).map((s) => ({ id: s.id, title: s.title }));
      setScenes(sList);
      if (sList.length > 0 && !selectedSceneId) setSelectedSceneId(sList[0].id);
    } catch {
      // ignore initial
    }
  };

  useEffect(() => {
    load();
  }, [workspaceId, projectId]);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !workspaceId) return;
    setBusy(true);
    try {
      const res = await client.uploadImageAsset(workspaceId, file, projectId || undefined);
      onNotify(`Image "${res.data.file_name}" uploaded.`);
      await onRefreshAssets();
      await load();
      setSelectedAssetId(res.data.id);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleProcess = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedAssetId) return;
    setBusy(true);
    try {
      const res = await client.processImageAsset(selectedAssetId, {
        brightness,
        contrast,
        saturation,
        rotate_deg: rotateDeg,
        flip,
        filter_preset: filterPreset,
        brand_hex: activeBrandHex || "#49D5DF",
        aspect_ratio: aspectRatio,
        quality,
        format,
        upscale_2x: upscale2x,
        remove_background: removeBg,
        save_to_assets: true,
      });
      const blob = await client.fetchBinary(res.data.download_url);
      const blobUrl = URL.createObjectURL(blob);
      setResultInfo({ ...res.data, blobUrl });
      onNotify(`Exported ${res.data.format.toUpperCase()} (${res.data.width}x${res.data.height}, ${(res.data.file_size_bytes / 1024).toFixed(1)} KB).`);
      await onRefreshAssets();
      await load();
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleInsertScene = async () => {
    const targetAsset = resultInfo?.saved_asset_id || selectedAssetId;
    if (!targetAsset || !selectedSceneId) return;
    setBusy(true);
    try {
      await client.insertImageToScene(targetAsset, selectedSceneId);
      onNotify("Image asset placed into SceneGraph hero layer.");
      onOpenScene(selectedSceneId);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="ce-grid-2">
      <form className="ce-card" onSubmit={handleProcess} style={{ display: "grid", gap: 10 }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Image Studio (OpenCV + NumPy Deterministic Pipeline)</h2>
        <div>
          <label className="ce-label">Upload Source Image (PNG / JPEG / WEBP)</label>
          <input className="ce-input" type="file" accept=".png,.jpg,.jpeg,.webp" onChange={handleUpload} disabled={busy} />
        </div>
        <div>
          <label className="ce-label">Selected Image ({images.length})</label>
          <select className="ce-select" value={selectedAssetId} onChange={(e) => setSelectedAssetId(e.target.value)}>
            <option value="">-- Select uploaded image --</option>
            {images.map((im) => (
              <option key={im.id} value={im.id}>
                {im.file_name} ({im.width || "?"}x{im.height || "?"})
              </option>
            ))}
          </select>
        </div>

        <div className="ce-grid-3">
          <div>
            <label className="ce-label">Brightness ({brightness})</label>
            <input className="ce-input" type="range" min={-80} max={80} value={brightness} onChange={(e) => setBrightness(Number(e.target.value))} />
          </div>
          <div>
            <label className="ce-label">Contrast ({contrast.toFixed(1)})</label>
            <input className="ce-input" type="range" min={0.4} max={2.2} step={0.1} value={contrast} onChange={(e) => setContrast(Number(e.target.value))} />
          </div>
          <div>
            <label className="ce-label">Saturation ({saturation.toFixed(1)})</label>
            <input className="ce-input" type="range" min={0} max={2.5} step={0.1} value={saturation} onChange={(e) => setSaturation(Number(e.target.value))} />
          </div>
        </div>

        <div className="ce-grid-3">
          <div>
            <label className="ce-label">Rotate</label>
            <select className="ce-select" value={rotateDeg} onChange={(e) => setRotateDeg(Number(e.target.value))}>
              <option value={0}>0°</option>
              <option value={90}>90° CW</option>
              <option value={180}>180°</option>
              <option value={270}>270° CW</option>
            </select>
          </div>
          <div>
            <label className="ce-label">Flip</label>
            <select className="ce-select" value={flip} onChange={(e) => setFlip(e.target.value)}>
              <option value="none">None</option>
              <option value="horizontal">Horizontal</option>
              <option value="vertical">Vertical</option>
            </select>
          </div>
          <div>
            <label className="ce-label">Filter Preset</label>
            <select className="ce-select" value={filterPreset} onChange={(e) => setFilterPreset(e.target.value)}>
              <option value="none">None</option>
              <option value="brand_tint">BrandDNA Tint</option>
              <option value="duotone_cobalt">Cobalt Duotone</option>
              <option value="cinema_lut">Cinema LUT + Vignette</option>
              <option value="clarity_punch">Clarity Micro-Contrast</option>
              <option value="film_grain">Analog Film Grain</option>
              <option value="sharpen">Sharpen</option>
              <option value="grayscale">Grayscale</option>
              <option value="sepia">Sepia</option>
              <option value="vintage">Vintage</option>
              <option value="blur">Gaussian Blur</option>
            </select>
          </div>
        </div>

        <div className="ce-grid-3">
          <div>
            <label className="ce-label">Aspect Convert</label>
            <select className="ce-select" value={aspectRatio} onChange={(e) => setAspectRatio(e.target.value)}>
              <option value="keep">Keep Original</option>
              <option value="1:1">1:1 Square (1080)</option>
              <option value="4:5">4:5 Portrait</option>
              <option value="9:16">9:16 Story</option>
              <option value="16:9">16:9 Banner</option>
            </select>
          </div>
          <div>
            <label className="ce-label">Format</label>
            <select className="ce-select" value={format} onChange={(e) => setFormat(e.target.value as "png" | "jpeg" | "webp")}>
              <option value="png">PNG</option>
              <option value="jpeg">JPEG</option>
              <option value="webp">WEBP</option>
            </select>
          </div>
          <div>
            <label className="ce-label">Quality ({quality}%)</label>
            <input className="ce-input" type="number" min={20} max={100} value={quality} onChange={(e) => setQuality(Number(e.target.value))} />
          </div>
        </div>

        <div style={{ display: "flex", gap: 14, flexWrap: "wrap", fontSize: 12 }}>
          <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <input type="checkbox" checked={upscale2x} onChange={(e) => setUpscale2x(e.target.checked)} />
            Lanczos 2x Upscale
          </label>
          <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <input type="checkbox" checked={removeBg} onChange={(e) => setRemoveBg(e.target.checked)} />
            GrabCut Matte Cut (Offline Heuristic)
          </label>
        </div>

        <button type="submit" className="ce-btn ce-btn-primary" disabled={busy || !selectedAssetId}>
          {busy ? "Processing..." : `Process & Export ${format.toUpperCase()}`}
        </button>
      </form>

      <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
        <h3 style={{ margin: 0, fontSize: 15 }}>Rendered Output & SceneGraph Bridge</h3>
        {resultInfo?.blobUrl ? (
          <>
            <img src={resultInfo.blobUrl} alt="Processed Image Output" style={{ width: "100%", maxHeight: 320, objectFit: "contain", borderRadius: 8, background: "#0b0d13", border: "1px solid var(--ce-border)" }} />
            <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>
              {resultInfo.format.toUpperCase()} · {resultInfo.width}x{resultInfo.height} · {(resultInfo.file_size_bytes / 1024).toFixed(1)} KB
            </div>
            <a href={resultInfo.blobUrl} download={`image_studio.${resultInfo.format === "jpeg" ? "jpg" : resultInfo.format}`} className="ce-btn ce-btn-primary">
              Download {resultInfo.format.toUpperCase()} File
            </a>
          </>
        ) : (
          <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>
            Upload or pick an image on the left and run Process & Export to inspect pixel output and integrate into Design Studio.
          </div>
        )}

        <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "grid", gap: 8 }}>
          <label className="ce-label">Send Image to Design Scene</label>
          <select className="ce-select" value={selectedSceneId} onChange={(e) => setSelectedSceneId(e.target.value)}>
            <option value="">-- Select Target Scene --</option>
            {scenes.map((s) => (
              <option key={s.id} value={s.id}>{s.title}</option>
            ))}
          </select>
          <button type="button" className="ce-btn" disabled={busy || !selectedSceneId || (!resultInfo?.saved_asset_id && !selectedAssetId)} onClick={handleInsertScene}>
            Insert into SceneGraph & Open Designer
          </button>
        </div>
      </div>
    </div>
  );
}

export function AnimationStudioPanel(props: {
  client: CreatorEngineClient;
  workspaceId: string;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const { client, workspaceId, onNotify } = props;
  const [scenes, setScenes] = useState<Array<{ id: string; title: string; scene: SceneGraphV1 }>>([]);
  const [presets, setPresets] = useState<Array<{ presetId: string; name: string; durationMs: number }>>([]);
  const [activeSceneId, setActiveSceneId] = useState("");
  const [scene, setScene] = useState<SceneGraphV1 | null>(null);
  const [presetId, setPresetId] = useState("hero_entrance");
  const [durationMs, setDurationMs] = useState(2000);
  const [playheadMs, setPlayheadMs] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [busy, setBusy] = useState(false);
  const [renderedVideo, setRenderedVideo] = useState<{ blobUrl: string; file_name: string; meta: string } | null>(null);
  const rafRef = useRef<number | null>(null);

  useEffect(() => {
    if (!workspaceId) return;
    Promise.all([client.listScenes(workspaceId), client.listAnimationPresets()])
      .then(([sRes, pRes]) => {
        const list = sRes.data || [];
        setScenes(list);
        if (list.length > 0 && !activeSceneId) {
          setActiveSceneId(list[0].id);
          setScene(list[0].scene);
          setDurationMs(list[0].scene.canvas.durationMs || 2000);
        }
        const pList = pRes.data || [];
        setPresets(pList);
        if (pList.length > 0 && !pList.some((p) => p.presetId === presetId)) {
          setPresetId(pList[0].presetId);
        }
      })
      .catch(() => {});
  }, [workspaceId]);

  useEffect(() => {
    if (!playing) {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      return;
    }
    let last = performance.now();
    const tick = (now: number) => {
      const dt = now - last;
      last = now;
      setPlayheadMs((prev) => {
        const next = prev + dt;
        return next > durationMs ? 0 : next;
      });
      rafRef.current = requestAnimationFrame(tick);
    };
    rafRef.current = requestAnimationFrame(tick);
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [playing, durationMs]);

  const evalLayerAtTime = (lyr: SceneLayer, t: number): { opacity: number; dx: number; dy: number; rot: number; scale: number; text: string } => {
    const tracks: AnimationTrack[] = scene?.animations || [];
    let opacity = lyr.geometry.opacity ?? 1;
    let dx = 0;
    let dy = 0;
    let rot = lyr.geometry.rotation || 0;
    let scale = 1;
    let text = lyr.content?.text || "";
    for (const tr of tracks) {
      if (tr.layerId !== lyr.id || tr.keyframes.length === 0) continue;
      const pts = [...tr.keyframes].sort((a, b) => a.timeMs - b.timeMs);
      let val = pts[pts.length - 1].value;
      if (t <= pts[0].timeMs) val = pts[0].value;
      else {
        for (let i = 0; i < pts.length - 1; i++) {
          if (t >= pts[i].timeMs && t <= pts[i + 1].timeMs) {
            const u = (t - pts[i].timeMs) / Math.max(1, pts[i + 1].timeMs - pts[i].timeMs);
            val = pts[i].value + (pts[i + 1].value - pts[i].value) * u;
            break;
          }
        }
      }
      if (tr.property === "opacity") opacity = Math.max(0, Math.min(1, val));
      if (tr.property === "y_offset") dy = val;
      if (tr.property === "x_offset") dx = val;
      if (tr.property === "rotation") rot = val;
      if (tr.property === "scaleX") scale = val;
      if (tr.property === "textReveal" && text) text = text.slice(0, Math.max(1, Math.ceil(text.length * val)));
    }
    return { opacity, dx, dy, rot, scale, text };
  };

  const handleApplyPreset = async () => {
    if (!activeSceneId) return;
    setBusy(true);
    try {
      const res = await client.applyAnimationPreset(activeSceneId, presetId, durationMs);
      setScene(res.data.scene);
      setPlayheadMs(0);
      onNotify(`Applied preset '${presetId}' to SceneGraph.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleExportMotion = async () => {
    if (!activeSceneId) return;
    setBusy(true);
    try {
      const res = await client.exportAnimatedScene(activeSceneId, durationMs, 15);
      const blob = await client.fetchBinary(res.data.download_url);
      setRenderedVideo({
        blobUrl: URL.createObjectURL(blob),
        file_name: res.data.file_name,
        meta: `${res.data.frame_count} frames @ ${res.data.fps}fps · ${res.data.video_codec} · ${(res.data.file_size_bytes / 1024).toFixed(1)} KB`,
      });
      onNotify(`Rendered motion WebM (${res.data.frame_count} frames).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="ce-grid-2">
      <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Animation Studio MVP (SceneGraph Keyframe Timeline)</h2>
        <div>
          <label className="ce-label">Target SceneGraph Composition</label>
          <select
            className="ce-select"
            value={activeSceneId}
            onChange={(e) => {
              const found = scenes.find((s) => s.id === e.target.value);
              setActiveSceneId(e.target.value);
              setScene(found?.scene || null);
            }}
          >
            <option value="">-- Select Scene --</option>
            {scenes.map((s) => (
              <option key={s.id} value={s.id}>{s.title}</option>
            ))}
          </select>
        </div>

        <div className="ce-grid-2">
          <div>
            <label className="ce-label">Motion Preset</label>
            <select className="ce-select" value={presetId} onChange={(e) => setPresetId(e.target.value)}>
              {presets.length === 0 ? (
                <option value="hero_entrance">Hero Entrance (Fade + Lift)</option>
              ) : (
                presets.map((p) => (
                  <option key={p.presetId} value={p.presetId}>{p.name}</option>
                ))
              )}
            </select>
          </div>
          <div>
            <label className="ce-label">Duration ({durationMs} ms)</label>
            <input className="ce-input" type="number" min={500} max={8000} step={250} value={durationMs} onChange={(e) => setDurationMs(Number(e.target.value))} />
          </div>
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button type="button" className="ce-btn" disabled={busy || !activeSceneId} onClick={handleApplyPreset}>
            Apply Motion Preset
          </button>
          <button type="button" className="ce-btn ce-btn-primary" disabled={!scene} onClick={() => setPlaying((p) => !p)}>
            {playing ? "Pause Timeline" : "Play Timeline"}
          </button>
          <button type="button" className="ce-btn ce-btn-primary" disabled={busy || !activeSceneId} onClick={handleExportMotion}>
            {busy ? "Rendering WebM..." : "Export Motion WebM"}
          </button>
        </div>

        <div>
          <label className="ce-label">Timeline Scrub: {Math.round(playheadMs)} / {durationMs} ms</label>
          <input className="ce-input" type="range" min={0} max={durationMs} step={25} value={playheadMs} onChange={(e) => { setPlaying(false); setPlayheadMs(Number(e.target.value)); }} />
        </div>

        <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>
          Active Animation Tracks: {(scene?.animations || []).length}
        </div>
      </div>

      <div className="ce-card" style={{ display: "grid", gap: 10, alignContent: "start" }}>
        <h3 style={{ margin: 0, fontSize: 15 }}>Live Keyframe Stage & WebM Render</h3>
        {scene && (
          <svg
            viewBox={`0 0 ${scene.canvas.width} ${scene.canvas.height}`}
            style={{ width: "100%", maxHeight: 320, background: "#101116", borderRadius: 8, border: "1px solid var(--ce-border)", userSelect: "none" }}
          >
            <defs>
              <clipPath id="ceAnimStageClip">
                <rect x={0} y={0} width={scene.canvas.width} height={scene.canvas.height} />
              </clipPath>
            </defs>
            <rect x={0} y={0} width={scene.canvas.width} height={scene.canvas.height} fill="#101116" />
            <g clipPath="url(#ceAnimStageClip)">
              {scene.layers.filter((l) => l.visible !== false).map((lyr) => {
                const st = evalLayerAtTime(lyr, playheadMs);
                const gx = lyr.geometry.x + st.dx;
                const gy = lyr.geometry.y + st.dy;
                const cx = gx + lyr.geometry.width / 2;
                const cy = gy + lyr.geometry.height / 2;
                const fs = lyr.style?.fontSize || 32;
                const maxChars = Math.max(8, Math.floor(lyr.geometry.width / Math.max(6, fs * 0.56)));
                const words = (st.text || "").split(/\s+/);
                const lines: string[] = [];
                let lineBuf = "";
                for (const w of words) {
                  const cand = lineBuf ? `${lineBuf} ${w}` : w;
                  if (cand.length <= maxChars) lineBuf = cand;
                  else {
                    if (lineBuf) lines.push(lineBuf);
                    lineBuf = w;
                  }
                }
                if (lineBuf) lines.push(lineBuf);
                return (
                  <g key={lyr.id} opacity={st.opacity} transform={`translate(${cx} ${cy}) rotate(${st.rot}) scale(${st.scale}) translate(${-cx} ${-cy})`}>
                    {lyr.type === "text" ? (
                      <text x={gx} y={gy + fs} fill="#F0F0F6" fontSize={fs} fontWeight="700">
                        {lines.slice(0, lyr.constraints?.maxLines || 3).map((ln, idx) => (
                          <tspan key={idx} x={gx} dy={idx === 0 ? 0 : fs * 1.2}>{ln}</tspan>
                        ))}
                      </text>
                    ) : (
                      <rect x={gx} y={gy} width={lyr.geometry.width} height={lyr.geometry.height} rx={12} fill={lyr.role === "cta_container" ? "#0057FF" : "#151D2B"} />
                    )}
                  </g>
                );
              })}
            </g>
          </svg>
        )}

        {renderedVideo && (
          <div style={{ display: "grid", gap: 6 }}>
            <video controls src={renderedVideo.blobUrl} style={{ width: "100%", maxHeight: 240, borderRadius: 8, background: "#000" }} />
            <div style={{ fontSize: 12, color: "var(--ce-muted)" }}>{renderedVideo.meta}</div>
            <a href={renderedVideo.blobUrl} download={renderedVideo.file_name} className="ce-btn ce-btn-primary">
              Download {renderedVideo.file_name}
            </a>
          </div>
        )}
      </div>
    </div>
  );
}
