import React, { useEffect, useRef, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import type { AnimationTrack, SceneGraphV1, SceneLayer } from "@creator-engine/scene-engine";
import { WorkspaceHeaderBar } from "./WorkspaceFramework";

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
  const [temperature, setTemperature] = useState(0);
  const [rotateDeg, setRotateDeg] = useState(0);
  const [flip, setFlip] = useState("none");
  const [filterPreset, setFilterPreset] = useState("none");
  const [aspectRatio, setAspectRatio] = useState("keep");
  const [quality, setQuality] = useState(90);
  const [format, setFormat] = useState<"png" | "jpeg" | "webp">("webp");
  const [upscale2x, setUpscale2x] = useState(false);
  const [removeBg, setRemoveBg] = useState(false);
  const [zoom, setZoom] = useState(1);
  const [dragHover, setDragHover] = useState(false);
  const [compareMode, setCompareMode] = useState<"after" | "before" | "split">("after");
  const [sourceBlobUrl, setSourceBlobUrl] = useState<string | null>(null);
  const [imageMeta, setImageMeta] = useState<{ mean_luminance?: number; mean_rgb?: number[]; has_alpha?: boolean; aspect_label?: string } | null>(null);

  type RecipeSnapshot = {
    brightness: number;
    contrast: number;
    saturation: number;
    temperature: number;
    rotateDeg: number;
    flip: string;
    filterPreset: string;
    aspectRatio: string;
    quality: number;
    format: "png" | "jpeg" | "webp";
    upscale2x: boolean;
    removeBg: boolean;
  };
  const [recipeUndo, setRecipeUndo] = useState<RecipeSnapshot[]>([]);
  const [recipeRedo, setRecipeRedo] = useState<RecipeSnapshot[]>([]);

  const currentRecipe = (): RecipeSnapshot => ({
    brightness,
    contrast,
    saturation,
    temperature,
    rotateDeg,
    flip,
    filterPreset,
    aspectRatio,
    quality,
    format,
    upscale2x,
    removeBg,
  });

  const applyRecipe = (r: RecipeSnapshot) => {
    setBrightness(r.brightness);
    setContrast(r.contrast);
    setSaturation(r.saturation);
    setTemperature(r.temperature);
    setRotateDeg(r.rotateDeg);
    setFlip(r.flip);
    setFilterPreset(r.filterPreset);
    setAspectRatio(r.aspectRatio);
    setQuality(r.quality);
    setFormat(r.format);
    setUpscale2x(r.upscale2x);
    setRemoveBg(r.removeBg);
  };

  const pushRecipeUndo = () => {
    setRecipeUndo((u) => [...u.slice(-19), currentRecipe()]);
    setRecipeRedo([]);
  };

  const handleRecipeUndo = () => {
    if (recipeUndo.length === 0) return;
    const prev = recipeUndo[recipeUndo.length - 1];
    setRecipeRedo((r) => [...r, currentRecipe()]);
    setRecipeUndo((u) => u.slice(0, -1));
    applyRecipe(prev);
  };

  const handleRecipeRedo = () => {
    if (recipeRedo.length === 0) return;
    const next = recipeRedo[recipeRedo.length - 1];
    setRecipeUndo((u) => [...u, currentRecipe()]);
    setRecipeRedo((r) => r.slice(0, -1));
    applyRecipe(next);
  };

  const handleResetRecipe = () => {
    pushRecipeUndo();
    applyRecipe({
      brightness: 0,
      contrast: 1.0,
      saturation: 1.0,
      temperature: 0,
      rotateDeg: 0,
      flip: "none",
      filterPreset: "none",
      aspectRatio: "keep",
      quality: 90,
      format: "webp",
      upscale2x: false,
      removeBg: false,
    });
  };

  const [resultInfo, setResultInfo] = useState<{ format: string; width: number; height: number; file_size_bytes: number; download_url: string; saved_asset_id?: string; blobUrl?: string } | null>(null);

  useEffect(() => {
    return () => {
      if (resultInfo?.blobUrl) URL.revokeObjectURL(resultInfo.blobUrl);
    };
  }, [resultInfo]);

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

  useEffect(() => {
    if (!selectedAssetId || !workspaceId) return;
    // Restore persisted non-destructive recipe if available
    try {
      const raw = localStorage.getItem(`ce_image_recipe_${workspaceId}_${selectedAssetId}`);
      if (raw) {
        applyRecipe(JSON.parse(raw) as RecipeSnapshot);
      }
    } catch {
      // ignore invalid recipe
    }
    let active = true;
    let createdUrl: string | null = null;
    client.fetchBinary(`/media/${encodeURIComponent(selectedAssetId)}/stream`).then((blob) => {
      if (!active) return;
      createdUrl = URL.createObjectURL(blob);
      setSourceBlobUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return createdUrl;
      });
    }).catch(() => {});
    client.getImageMetadata(selectedAssetId)
      .then((json) => {
        if (active && json?.data) setImageMeta(json.data);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [selectedAssetId, workspaceId]);

  useEffect(() => {
    if (!selectedAssetId || !workspaceId) return;
    try {
      localStorage.setItem(`ce_image_recipe_${workspaceId}_${selectedAssetId}`, JSON.stringify(currentRecipe()));
    } catch {
      // ignore storage errors
    }
  }, [selectedAssetId, workspaceId, brightness, contrast, saturation, temperature, rotateDeg, flip, filterPreset, aspectRatio, quality, format, upscale2x, removeBg]);

  const uploadImageFile = async (file: File) => {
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

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) await uploadImageFile(file);
  };

  const runProcess = async () => {
    if (!selectedAssetId) return;
    setBusy(true);
    try {
      const res = await client.processImageAsset(selectedAssetId, {
        brightness,
        contrast,
        saturation,
        temperature,
        rotate_deg: rotateDeg,
        flip,
        filter_preset: filterPreset,
        brand_hex: activeBrandHex || "#1D4ED8",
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

  const handleProcess = async (e: React.FormEvent) => {
    e.preventDefault();
    await runProcess();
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
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Image Studio — Non-Destructive Photo & LUT Editor"
        paradigm="2. Image Studio"
        subtitle="Non-destructive OpenCV grading, temperature, before/after compare, GrabCut matte, Lanczos 2x upscale & SceneGraph injection."
        canUndo={recipeUndo.length > 0}
        canRedo={recipeRedo.length > 0}
        onUndo={handleRecipeUndo}
        onRedo={handleRecipeRedo}
        zoom={zoom}
        onZoomChange={setZoom}
        exportLabel={`Export ${format.toUpperCase()}`}
        onOpenExport={!busy && selectedAssetId ? runProcess : undefined}
      />

      <div className="ce-studio-split">
        {/* Left/Center Photography Viewport */}
        <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <strong style={{ fontSize: 13.5 }}>Photography Proof Viewport</strong>
            <div style={{ display: "flex", gap: 4, alignItems: "center" }}>
              {(["after", "before", "split"] as const).map((cm) => (
                <button
                  key={cm}
                  type="button"
                  className={compareMode === cm ? "ce-btn ce-btn-primary" : "ce-btn"}
                  style={{ padding: "3px 8px", fontSize: 10.5, textTransform: "capitalize" }}
                  onClick={() => setCompareMode(cm)}
                >
                  {cm}
                </button>
              ))}
            </div>
            <select className="ce-select" style={{ maxWidth: 260 }} value={selectedAssetId} onChange={(e) => setSelectedAssetId(e.target.value)}>
              <option value="">-- Select uploaded image ({images.length}) --</option>
              {images.map((im) => (
                <option key={im.id} value={im.id}>
                  {im.file_name} ({im.width || "?"}×{im.height || "?"})
                </option>
              ))}
            </select>
          </div>

          <div
            className={`ce-artgrid ce-stage-frame ${dragHover ? "ce-dropzone-active" : ""}`}
            onDragOver={(e) => {
              e.preventDefault();
              setDragHover(true);
            }}
            onDragLeave={() => setDragHover(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragHover(false);
              const f = e.dataTransfer.files?.[0];
              if (f) void uploadImageFile(f);
            }}
          >
            {compareMode === "split" && sourceBlobUrl && resultInfo?.blobUrl ? (
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, width: "100%" }}>
                <div style={{ textAlign: "center" }}>
                  <div style={{ fontSize: 10.5, color: "var(--ce-muted)", marginBottom: 4 }}>Before (Original)</div>
                  <img src={sourceBlobUrl} alt="Original Source" style={{ maxHeight: Math.round(320 * zoom), maxWidth: "100%", objectFit: "contain", borderRadius: 8 }} />
                </div>
                <div style={{ textAlign: "center" }}>
                  <div style={{ fontSize: 10.5, color: "var(--ce-muted)", marginBottom: 4 }}>After (Non-Destructive)</div>
                  <img src={resultInfo.blobUrl} alt="Processed Image Output" style={{ maxHeight: Math.round(320 * zoom), maxWidth: "100%", objectFit: "contain", borderRadius: 8 }} />
                </div>
              </div>
            ) : compareMode === "before" && sourceBlobUrl ? (
              <img
                src={sourceBlobUrl}
                alt="Original Source"
                style={{ maxHeight: Math.round(340 * zoom), maxWidth: "100%", objectFit: "contain", borderRadius: 8 }}
              />
            ) : resultInfo?.blobUrl ? (
              <img
                src={resultInfo.blobUrl}
                alt="Processed Image Output"
                style={{ maxHeight: Math.round(340 * zoom), maxWidth: "100%", objectFit: "contain", borderRadius: 8 }}
              />
            ) : sourceBlobUrl ? (
              <img
                src={sourceBlobUrl}
                alt="Source Image Preview"
                style={{ maxHeight: Math.round(340 * zoom), maxWidth: "100%", objectFit: "contain", borderRadius: 8 }}
              />
            ) : (
              <div className="ce-empty-state" style={{ borderStyle: dragHover ? "solid" : "dashed", width: "100%" }}>
                <strong>Drop PNG / JPEG / WEBP here or pick from uploaded plates</strong>
                <span style={{ fontSize: 12 }}>
                  Adjust tone &amp; LUT controls on the right, then export cleanly via the Precision toolbar.
                </span>
              </div>
            )}
          </div>

          {imageMeta && (
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap", fontSize: 11, color: "var(--ce-muted)", padding: "6px 10px", borderRadius: 6, background: "var(--ce-elevated)" }}>
              <span>Histogram Mean Luma: <strong>{imageMeta.mean_luminance ?? "—"}</strong></span>
              <span>RGB Avg: <strong>{imageMeta.mean_rgb ? imageMeta.mean_rgb.join(", ") : "—"}</strong></span>
              <span>Alpha: <strong>{imageMeta.has_alpha ? "Yes" : "No"}</strong></span>
              <span>Aspect: <strong>{imageMeta.aspect_label || "—"}</strong></span>
            </div>
          )}

          {resultInfo && (
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
              <span className="ce-mono" style={{ fontSize: 12, color: "var(--ce-muted)" }}>
                {resultInfo.format.toUpperCase()} · {resultInfo.width}×{resultInfo.height} · {(resultInfo.file_size_bytes / 1024).toFixed(1)} KB
              </span>
              {resultInfo.blobUrl && (
                <a href={resultInfo.blobUrl} download={`image_studio.${resultInfo.format === "jpeg" ? "jpg" : resultInfo.format}`} className="ce-btn ce-btn-primary">
                  Download {resultInfo.format.toUpperCase()} File
                </a>
              )}
            </div>
          )}

          <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "flex", gap: 8, alignItems: "end", flexWrap: "wrap" }}>
            <div style={{ flex: "1 1 200px" }}>
              <label className="ce-label">Send Plate to SceneGraph Scene</label>
              <select className="ce-select" value={selectedSceneId} onChange={(e) => setSelectedSceneId(e.target.value)}>
                <option value="">-- Select Target Scene --</option>
                {scenes.map((s) => (
                  <option key={s.id} value={s.id}>{s.title}</option>
                ))}
              </select>
            </div>
            <button type="button" className="ce-btn" disabled={busy || !selectedSceneId || (!resultInfo?.saved_asset_id && !selectedAssetId)} onClick={handleInsertScene}>
              Insert into Scene &amp; Open Designer
            </button>
          </div>
        </div>

        {/* Right Color & Transform Inspector */}
        <form className="ce-card" onSubmit={handleProcess} style={{ display: "grid", gap: 11 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
            <strong style={{ fontSize: 13.5 }}>Color, Grade &amp; Transform Controls</strong>
            <button type="button" className="ce-btn" style={{ padding: "2px 8px", fontSize: 10.5 }} onClick={handleResetRecipe}>Reset</button>
          </div>
          <div>
            <label className="ce-label">Upload Source Image (PNG / JPEG / WEBP)</label>
            <input className="ce-input" type="file" accept=".png,.jpg,.jpeg,.webp" onChange={handleUpload} disabled={busy} />
          </div>

          <div style={{ display: "grid", gap: 8 }}>
            <div>
              <label className="ce-label">Brightness ({brightness})</label>
              <input className="ce-input" type="range" min={-80} max={80} value={brightness} onChange={(e) => { pushRecipeUndo(); setBrightness(Number(e.target.value)); }} />
            </div>
            <div>
              <label className="ce-label">Contrast ({contrast.toFixed(1)})</label>
              <input className="ce-input" type="range" min={0.4} max={2.2} step={0.1} value={contrast} onChange={(e) => { pushRecipeUndo(); setContrast(Number(e.target.value)); }} />
            </div>
            <div>
              <label className="ce-label">Saturation ({saturation.toFixed(1)})</label>
              <input className="ce-input" type="range" min={0} max={2.5} step={0.1} value={saturation} onChange={(e) => { pushRecipeUndo(); setSaturation(Number(e.target.value)); }} />
            </div>
            <div>
              <label className="ce-label">Temperature ({temperature > 0 ? `+${temperature}` : temperature})</label>
              <input className="ce-input" type="range" min={-80} max={80} value={temperature} onChange={(e) => { pushRecipeUndo(); setTemperature(Number(e.target.value)); }} />
            </div>
          </div>

          <div className="ce-grid-2">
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
          </div>

          <div>
            <label className="ce-label">Filter / LUT Preset</label>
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

          <div className="ce-grid-3">
            <div>
              <label className="ce-label">Crop Ratio</label>
              <select className="ce-select" value={aspectRatio} onChange={(e) => setAspectRatio(e.target.value)}>
                <option value="keep">Keep</option>
                <option value="1:1">1:1</option>
                <option value="4:5">4:5</option>
                <option value="9:16">9:16</option>
                <option value="16:9">16:9</option>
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

          <div style={{ display: "grid", gap: 6, fontSize: 12 }}>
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
  const [fps, setFps] = useState(15);
  const [loopPlayback, setLoopPlayback] = useState(true);
  const [kfLayerId, setKfLayerId] = useState("");
  const [kfProperty, setKfProperty] = useState<"opacity" | "x_offset" | "y_offset" | "rotation" | "scaleX">("opacity");
  const [kfEasing, setKfEasing] = useState<"linear" | "easeIn" | "easeOut" | "easeInOut" | "bounceOut">("easeInOut");
  const [kfTimeMs, setKfTimeMs] = useState(0);
  const [kfValue, setKfValue] = useState(0);
  const [playheadMs, setPlayheadMs] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [busy, setBusy] = useState(false);
  const [renderedVideo, setRenderedVideo] = useState<{ blobUrl: string; file_name: string; meta: string } | null>(null);
  const rafRef = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (renderedVideo?.blobUrl) URL.revokeObjectURL(renderedVideo.blobUrl);
    };
  }, [renderedVideo]);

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
        if (next > durationMs) {
          if (!loopPlayback) {
            setPlaying(false);
            return durationMs;
          }
          return 0;
        }
        return next;
      });
      rafRef.current = requestAnimationFrame(tick);
    };
    rafRef.current = requestAnimationFrame(tick);
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [playing, durationMs, loopPlayback]);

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

  const handleCreateMotionProject = async () => {
    if (!workspaceId) return;
    setBusy(true);
    try {
      const res = await client.createScene({
        workspace_id: workspaceId,
        title: `Motion Comp ${scenes.length + 1}`,
        template_id: "tpl_product_launch",
      });
      const created = res.data;
      setScenes((prev) => [created, ...prev]);
      setActiveSceneId(created.id);
      setScene(created.scene);
      setKfLayerId(created.scene.layers[0]?.id || "");
      onNotify(`Created standalone motion project "${created.title}".`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleAddKeyframe = async () => {
    if (!scene || !activeSceneId) return;
    const targetLayerId = kfLayerId || scene.layers[0]?.id;
    if (!targetLayerId) return;
    const nextScene: SceneGraphV1 = structuredClone(scene);
    const tracks = [...(nextScene.animations || [])];
    const existing = tracks.find((t) => t.layerId === targetLayerId && t.property === kfProperty);
    if (existing) {
      existing.keyframes = [
        ...existing.keyframes.filter((k) => k.timeMs !== kfTimeMs),
        { timeMs: kfTimeMs, value: kfValue, easing: kfEasing },
      ].sort((a, b) => a.timeMs - b.timeMs);
    } else {
      tracks.push({
        layerId: targetLayerId,
        property: kfProperty,
        keyframes: [{ timeMs: kfTimeMs, value: kfValue, easing: kfEasing }],
      });
    }
    nextScene.animations = tracks;
    setScene(nextScene);
    setBusy(true);
    try {
      const res = await client.updateScene(
        activeSceneId,
        nextScene,
        `Added ${kfProperty} keyframe at ${kfTimeMs}ms`
      );
      setScene(res.data.scene);
      onNotify(`Saved ${kfProperty} keyframe (${kfTimeMs}ms -> ${kfValue}).`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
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
      const res = await client.exportAnimatedScene(activeSceneId, durationMs, fps);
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
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Animation Studio — Keyframe Timeline & VP9 Motion"
        paradigm="7. Animation Studio"
        subtitle="Keyframe-first SceneGraph motion scrubbing with deterministic opacity, translation, rotation & WebM export."
        exportLabel="Export WebM"
        onOpenExport={!busy && activeSceneId ? handleExportMotion : undefined}
      />

      <div style={{ display: "grid", gridTemplateColumns: "1.4fr 1fr", gap: 16, alignItems: "start" }}>
        <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <strong style={{ fontSize: 13.5 }}>Motion Stage &amp; Scrub Bar</strong>
            <div style={{ display: "flex", gap: 8 }}>
              <button type="button" className="ce-btn ce-btn-primary" disabled={!scene} onClick={() => setPlaying((p) => !p)}>
                {playing ? "Pause Timeline" : "Play Timeline"}
              </button>
              <span className="ce-badge ce-mono">{Math.round(playheadMs)} / {durationMs} ms</span>
            </div>
          </div>

          {scene && (
            <svg
              viewBox={`0 0 ${scene.canvas.width} ${scene.canvas.height}`}
              style={{ width: "100%", maxHeight: 330, background: "#111110", borderRadius: 8, border: "1px solid var(--ce-border)", userSelect: "none" }}
            >
              <defs>
                <clipPath id="ceAnimStageClip">
                  <rect x={0} y={0} width={scene.canvas.width} height={scene.canvas.height} />
                </clipPath>
              </defs>
              <rect x={0} y={0} width={scene.canvas.width} height={scene.canvas.height} fill="#111110" />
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
                        <text x={gx} y={gy + fs} fill="#F4F1EB" fontSize={fs} fontWeight="700">
                          {lines.slice(0, lyr.constraints?.maxLines || 3).map((ln, idx) => (
                            <tspan key={idx} x={gx} dy={idx === 0 ? 0 : fs * 1.2}>{ln}</tspan>
                          ))}
                        </text>
                      ) : (
                        <rect x={gx} y={gy} width={lyr.geometry.width} height={lyr.geometry.height} rx={12} fill={lyr.role === "cta_container" ? "#1D4ED8" : "#23221E"} />
                      )}
                    </g>
                  );
                })}
              </g>
            </svg>
          )}

          <div>
            <label className="ce-label">Keyframe Scrubber</label>
            <input
              className="ce-input"
              type="range"
              min={0}
              max={durationMs}
              step={25}
              value={playheadMs}
              onChange={(e) => {
                setPlaying(false);
                setPlayheadMs(Number(e.target.value));
              }}
            />
          </div>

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

        <div className="ce-card" style={{ display: "grid", gap: 12, alignContent: "start" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <strong style={{ fontSize: 13.5 }}>Preset &amp; Keyframe Track Inspector</strong>
            <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "4px 10px", fontSize: 11 }} disabled={busy} onClick={handleCreateMotionProject}>
              + New Motion Project
            </button>
          </div>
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

          <div className="ce-grid-2">
            <div>
              <label className="ce-label">Duration ({durationMs} ms)</label>
              <input className="ce-input" type="number" min={500} max={8000} step={250} value={durationMs} onChange={(e) => setDurationMs(Number(e.target.value))} />
            </div>
            <div>
              <label className="ce-label">Frame Rate (FPS)</label>
              <select className="ce-select" value={fps} onChange={(e) => setFps(Number(e.target.value))}>
                <option value={15}>15 FPS</option>
                <option value={24}>24 FPS</option>
                <option value={30}>30 FPS</option>
              </select>
            </div>
          </div>

          <label style={{ fontSize: 12, display: "flex", alignItems: "center", gap: 6 }}>
            <input type="checkbox" checked={loopPlayback} onChange={(e) => setLoopPlayback(e.target.checked)} />
            Loop Timeline Preview
          </label>

          {scene && scene.layers.length > 0 && (
            <div style={{ display: "grid", gap: 8, padding: 10, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)" }}>
              <strong style={{ fontSize: 12 }}>Custom Keyframe Editor</strong>
              <div className="ce-grid-2">
                <select className="ce-select" value={kfLayerId || scene.layers[0]?.id || ""} onChange={(e) => setKfLayerId(e.target.value)}>
                  {scene.layers.map((l) => (
                    <option key={l.id} value={l.id}>{l.role} ({l.type})</option>
                  ))}
                </select>
                <select className="ce-select" value={kfProperty} onChange={(e) => setKfProperty(e.target.value as typeof kfProperty)}>
                  <option value="opacity">opacity</option>
                  <option value="x_offset">x_offset</option>
                  <option value="y_offset">y_offset</option>
                  <option value="rotation">rotation</option>
                  <option value="scaleX">scaleX</option>
                </select>
              </div>
              <div className="ce-grid-3">
                <input className="ce-input" type="number" min={0} max={durationMs} step={100} value={kfTimeMs} onChange={(e) => setKfTimeMs(Number(e.target.value))} aria-label="Keyframe Time ms" />
                <input className="ce-input" type="number" step={0.1} value={kfValue} onChange={(e) => setKfValue(Number(e.target.value))} aria-label="Keyframe Value" />
                <select className="ce-select" value={kfEasing} onChange={(e) => setKfEasing(e.target.value as typeof kfEasing)}>
                  <option value="easeInOut">easeInOut</option>
                  <option value="easeOut">easeOut</option>
                  <option value="easeIn">easeIn</option>
                  <option value="bounceOut">bounceOut</option>
                  <option value="linear">linear</option>
                </select>
              </div>
              <button type="button" className="ce-btn" disabled={busy} onClick={handleAddKeyframe}>
                + Add / Save Keyframe
              </button>
            </div>
          )}

          <div style={{ display: "grid", gap: 8 }}>
            <button type="button" className="ce-btn" disabled={busy || !activeSceneId} onClick={handleApplyPreset}>
              Apply Motion Preset to Scene
            </button>
            <button type="button" className="ce-btn ce-btn-primary" disabled={busy || !activeSceneId} onClick={handleExportMotion}>
              {busy ? "Rendering WebM..." : "Export Motion WebM"}
            </button>
          </div>

          <div className="ce-mono" style={{ fontSize: 11.5, color: "var(--ce-muted)", paddingTop: 6, borderTop: "1px solid var(--ce-border)" }}>
            Active Keyframe Tracks: {(scene?.animations || []).length}
          </div>
        </div>
      </div>
    </div>
  );
}
