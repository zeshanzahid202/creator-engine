import React, { useEffect, useMemo, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import { validateSceneGraph, type SceneGraphV1, type SceneLayer } from "@creator-engine/scene-engine";
import type { BrandDNAV1 } from "@creator-engine/brand-engine";
import { PLATFORM_SAFE_ZONES } from "@creator-engine/shared-contracts";
import { KonvaSceneStage } from "./KonvaSceneStage";
import { StudioThreeColumnDock } from "./StudioThreeColumnDock";
import { InspectorTabs, WorkspaceHeaderBar } from "./WorkspaceFramework";
import { useTypographyLibrary } from "../typography/useTypographyLibrary";
import { WEIGHT_LABELS } from "../typography/fontConstants";
import { loadFaceForCanvas } from "../typography/fontLoader";

interface Props {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  brandVersionId: string;
  activeBrandDna?: BrandDNAV1;
  initialSceneId?: string;
  assets: Array<{ id: string; file_name: string; mime_type: string }>;
  onNotify: (msg: string, isError?: boolean) => void;
  onRecordExport?: (entry: { label: string; format: string; sizeBytes: number; downloadUrl: string }) => void;
}

interface SceneListItem {
  id: string;
  title: string;
  current_version_no: number;
  quality_score?: number;
  scene: SceneGraphV1;
}

function resolveColor(token: string | undefined, brand?: BrandDNAV1, fallback = "#0057FF"): string {
  if (!token) return fallback;
  if (token.startsWith("#")) return token;
  if (brand && token.startsWith("$dna.color.")) {
    const role = token.split(".").pop() || "";
    const pal = brand.deterministicRules.palette as unknown as Record<string, string>;
    if (pal[role]) return pal[role];
  }
  const map: Record<string, string> = {
    "$dna.color.primary": "#0057FF",
    "$dna.color.secondary": "#151D2B",
    "$dna.color.accent": "#00C8E8",
    "$dna.color.background": "#0B1220",
    "$dna.color.surface": "#151D2B",
    "$dna.color.text_primary": "#F7F9FC",
    "$dna.color.text_inverse": "#0B1220",
  };
  return map[token] || fallback;
}

function wrapSvgLines(text: string, fontSize: number, boxWidth: number, maxLines?: number): string[] {
  if (!text) return [];
  const avgChar = Math.max(6, fontSize * 0.54);
  const charsPerLine = Math.max(8, Math.floor(boxWidth / avgChar));
  const words = text.split(/\s+/);
  const lines: string[] = [];
  let current = "";
  for (const w of words) {
    const candidate = current ? `${current} ${w}` : w;
    if (candidate.length <= charsPerLine) {
      current = candidate;
    } else {
      if (current) lines.push(current);
      current = w;
    }
  }
  if (current) lines.push(current);
  return maxLines ? lines.slice(0, maxLines) : lines;
}

export function DesignCanvasStudio({
  client,
  workspaceId,
  projectId,
  brandVersionId,
  activeBrandDna,
  initialSceneId,
  assets,
  onNotify,
  onRecordExport,
}: Props): React.ReactElement {
  const [scenes, setScenes] = useState<SceneListItem[]>([]);
  const [templates, setTemplates] = useState<Array<{ templateId: string; name: string }>>([]);
  const [selectedTpl, setSelectedTpl] = useState("tpl_product_launch");
  const [newTitle, setNewTitle] = useState("Campaign Hero Scene");
  const [activeSceneId, setActiveSceneId] = useState<string>(initialSceneId || "");
  const [draft, setDraft] = useState<SceneGraphV1 | null>(null);
  const [undoStack, setUndoStack] = useState<SceneGraphV1[]>([]);
  const [redoStack, setRedoStack] = useState<SceneGraphV1[]>([]);
  const [selectedLayerId, setSelectedLayerId] = useState<string>("");
  const [showSafeZones, setShowSafeZones] = useState(true);
  const [qualityGate, setQualityGate] = useState<Record<string, unknown> | null>(null);
  const [revisions, setRevisions] = useState<Array<{ version_no: number; change_summary: string; content_hash: string }>>([]);
  const [exportsList, setExportsList] = useState<Array<{ export_id: string; format: string; file_name: string; file_size_bytes: number; download_url: string }>>([]);
  const [stageMode, setStageMode] = useState<"konva" | "svg">("konva");
  const [snapEnabled, setSnapEnabled] = useState(true);
  const [snapGrid, setSnapGrid] = useState(false);
  const [canvasZoom, setCanvasZoom] = useState(1);
  const [customW, setCustomW] = useState(1080);
  const [customH, setCustomH] = useState(1080);
  const [inspectorTab, setInspectorTab] = useState<"layer" | "governance">("layer");
  const [dragHover, setDragHover] = useState(false);
  const [fullscreenOpen, setFullscreenOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const typography = useTypographyLibrary({ client, onNotify });
  const [fontTick, setFontTick] = useState(0);

  const sortedFonts = useMemo(() => {
    return [...typography.catalogFonts].sort((a, b) => {
      const aScore = (typography.installedFonts[a.slug] ? 2 : 0) + (typography.favorites.includes(a.slug) ? 1 : 0);
      const bScore = (typography.installedFonts[b.slug] ? 2 : 0) + (typography.favorites.includes(b.slug) ? 1 : 0);
      if (aScore !== bScore) return bScore - aScore;
      return a.family.localeCompare(b.family);
    });
  }, [typography.catalogFonts, typography.installedFonts, typography.favorites]);

  useEffect(() => {
    if (!draft) return;
    let active = true;
    const textLayers = draft.layers.filter((l) => l.type === "text" && l.style?.fontFamily && !l.style.fontFamily.startsWith("$"));
    if (!textLayers.length) return;
    Promise.all(
      textLayers.map((l) =>
        loadFaceForCanvas(l.style!.fontFamily!, l.style?.fontWeight || 400, l.style?.fontStyle === "italic", l.style?.fontSize || 32)
      )
    ).then(() => {
      if (active) setFontTick((t) => t + 1);
    });
    return () => {
      active = false;
    };
  }, [draft, typography.installedFonts]);

  const loadList = async () => {
    try {
      const [sRes, tRes] = await Promise.all([
        client.listScenes(workspaceId),
        client.listSceneTemplates(),
      ]);
      setScenes(sRes.data || []);
      setTemplates(tRes.data || []);
      if (!activeSceneId && (sRes.data?.length || 0) > 0) {
        setActiveSceneId(sRes.data[0].id);
      }
    } catch (e) {
      onNotify((e as Error).message, true);
    }
  };

  useEffect(() => {
    if (workspaceId) {
      loadList();
    }
  }, [workspaceId]);

  useEffect(() => {
    if (initialSceneId) {
      setActiveSceneId(initialSceneId);
    }
  }, [initialSceneId]);

  const loadSceneDetails = async (sid: string) => {
    if (!sid) return;
    try {
      const [detRes, revRes] = await Promise.all([
        client.getScene(sid),
        client.listSceneRevisions(sid),
      ]);
      setDraft(detRes.data.scene);
      setCustomW(detRes.data.scene.canvas.width);
      setCustomH(detRes.data.scene.canvas.height);
      setQualityGate(detRes.data.quality_gate);
      setRevisions(revRes.data || []);
      setUndoStack([]);
      setRedoStack([]);
      const firstLayer = detRes.data.scene.layers[0]?.id || "";
      setSelectedLayerId(firstLayer);
    } catch (e) {
      onNotify((e as Error).message, true);
    }
  };

  useEffect(() => {
    if (activeSceneId) {
      loadSceneDetails(activeSceneId);
    }
  }, [activeSceneId]);

  const selectedLayer: SceneLayer | undefined = useMemo(
    () => draft?.layers.find((l) => l.id === selectedLayerId),
    [draft, selectedLayerId]
  );

  const mutateDraft = (updater: (prev: SceneGraphV1) => SceneGraphV1) => {
    if (!draft) return;
    const prevSnapshot = structuredClone(draft);
    const nextSnapshot = updater(structuredClone(draft));
    setUndoStack((s) => [...s.slice(-24), prevSnapshot]);
    setRedoStack([]);
    setDraft(nextSnapshot);
  };

  const handleCommitGeometry = (layerId: string, geometry: SceneLayer["geometry"]) => {
    mutateDraft((scn) => {
      const target = scn.layers.find((l) => l.id === layerId);
      if (target) target.geometry = geometry;
      return scn;
    });
  };

  const handleApplyCustomDimensions = () => {
    const w = Math.max(200, Math.min(4096, Math.round(customW || 1080)));
    const h = Math.max(200, Math.min(4096, Math.round(customH || 1080)));
    mutateDraft((scn) => {
      scn.canvas.width = w;
      scn.canvas.height = h;
      return scn;
    });
    onNotify(`Updated custom canvas dimensions to ${w}x${h} (click Save to persist).`);
  };

  const handleUndo = () => {
    if (!draft || undoStack.length === 0) return;
    const prev = undoStack[undoStack.length - 1];
    setRedoStack((r) => [...r, structuredClone(draft)]);
    setUndoStack((u) => u.slice(0, -1));
    setDraft(prev);
  };

  const handleRedo = () => {
    if (!draft || redoStack.length === 0) return;
    const next = redoStack[redoStack.length - 1];
    setUndoStack((u) => [...u, structuredClone(draft)]);
    setRedoStack((r) => r.slice(0, -1));
    setDraft(next);
  };

  const handleCreateScene = async () => {
    setBusy(true);
    try {
      const res = await client.createScene({
        workspace_id: workspaceId,
        project_id: projectId || undefined,
        brand_version_id: brandVersionId || undefined,
        title: newTitle.trim() || "Untitled Scene",
        template_id: selectedTpl,
      });
      await loadList();
      setActiveSceneId(res.data.id);
      onNotify("Scene created and persisted.");
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleSaveRevision = async () => {
    if (!activeSceneId || !draft) return;
    setBusy(true);
    try {
      const res = await client.updateScene(activeSceneId, draft, "Studio canvas edit");
      setDraft(res.data.scene);
      setQualityGate(res.data.quality_gate);
      const revRes = await client.listSceneRevisions(activeSceneId);
      setRevisions(revRes.data || []);
      await loadList();
      onNotify(`Saved persistent revision v${res.data.current_version_no}.`);
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleReflow = async (aspect: string) => {
    if (!activeSceneId) return;
    setBusy(true);
    try {
      const res = await client.reflowScene(activeSceneId, aspect);
      setDraft(res.data.scene);
      setQualityGate(res.data.quality_gate);
      const revRes = await client.listSceneRevisions(activeSceneId);
      setRevisions(revRes.data || []);
      onNotify(`Reflowed deterministically to ${aspect}.`);
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleAddLayer = (type: "text" | "rect") => {
    mutateDraft((scn) => {
      const id = `lyr_${type}_${Math.random().toString(36).slice(2, 7)}`;
      const maxZ = scn.layers.reduce((m, l) => Math.max(m, l.geometry.zIndex), 0);
      scn.layers.push({
        id,
        type,
        role: type === "text" ? "subtext" : "decorative",
        priority: 3,
        visible: true,
        geometry: { x: 80, y: 140, width: 380, height: type === "text" ? 72 : 120, rotation: 0, opacity: 1, zIndex: maxZ + 1 },
        constraints: {
          pinX: "left",
          pinY: "top",
          marginPx: { top: 24, right: 24, bottom: 24, left: 24 },
          preserveAspect: true,
          lockBrandToken: true,
        },
        style: {
          fill: type === "text" ? "$dna.color.text_primary" : "$dna.color.accent",
          fontSize: type === "text" ? 32 : undefined,
          lineHeight: 1.25,
        },
        content: {
          text: type === "text" ? "New editable text block" : undefined,
          assetId: null,
        },
      });
      setSelectedLayerId(id);
      return scn;
    });
  };

  const handleExport = async (formats: string[], includeZip = false) => {
    if (!activeSceneId) return;
    setBusy(true);
    try {
      const res = await client.exportScene(activeSceneId, formats, includeZip);
      const added = res.data.artifacts || [];
      const addedFormats = new Set(added.map((a) => a.format));
      setExportsList((prev) => [...prev.filter((p) => !addedFormats.has(p.format)), ...added]);
      if (onRecordExport) {
        added.forEach((a) =>
          onRecordExport({
            label: a.file_name,
            format: a.format,
            sizeBytes: a.file_size_bytes,
            downloadUrl: a.download_url,
          })
        );
      }
      onNotify(`Rendered ${res.data.artifacts.length} verified export artifact(s).`);
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const downloadArtifact = async (url: string, filename: string) => {
    try {
      const blob = await client.fetchBinary(url);
      const href = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = href;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(href);
    } catch (e) {
      onNotify((e as Error).message, true);
    }
  };

  const handleDuplicateScene = async () => {
    if (!activeSceneId) return;
    setBusy(true);
    try {
      const res = await client.duplicateScene(activeSceneId);
      await loadList();
      setActiveSceneId(res.data.id);
      onNotify(`Duplicated scene as "${res.data.title}".`);
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleFixQuality = async () => {
    if (!activeSceneId) return;
    setBusy(true);
    try {
      const res = await client.fixSceneQuality(activeSceneId);
      setDraft(res.data.scene.scene);
      setQualityGate(res.data.after);
      const revRes = await client.listSceneRevisions(activeSceneId);
      setRevisions(revRes.data || []);
      onNotify(`Auto-fixed QualityGate: ${String(res.data.before.score)} -> ${String(res.data.after.score)}.`);
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleSceneOp = async (op: "align" | "add_page" | "group" | "ungroup", alignMode = "center") => {
    if (!activeSceneId || !draft) return;
    setBusy(true);
    try {
      const layerIds = selectedLayerId ? [selectedLayerId] : draft.layers.map((l) => l.id).slice(0, 2);
      const res = await client.applySceneOp(activeSceneId, {
        op,
        layer_ids: layerIds,
        align_mode: alignMode,
        page_name: `Page ${(draft.pages?.length || 1) + 1}`,
      });
      setDraft(res.data.scene.scene);
      setQualityGate(res.data.quality_gate);
      const revRes = await client.listSceneRevisions(activeSceneId);
      setRevisions(revRes.data || []);
      onNotify(`Applied scene operation "${op}".`);
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleDownloadSceneJson = () => {
    if (!draft) return;
    const blob = new Blob([JSON.stringify(draft, null, 2)], { type: "application/json" });
    const href = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = href;
    a.download = `${draft.id || "scene"}.scene.json`;
    a.click();
    URL.revokeObjectURL(href);
  };

  const handleImportSceneJson = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file || !activeSceneId) return;
    try {
      const text = await file.text();
      const parsed = validateSceneGraph(JSON.parse(text));
      mutateDraft(() => parsed);
      onNotify(`Recovered SceneGraph JSON (${parsed.layers.length} layers). Click "Save Revision" to persist.`);
    } catch (err) {
      onNotify(`Invalid scene backup file: ${(err as Error).message}`, true);
    }
  };

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (!(e.ctrlKey || e.metaKey)) return;
      const tag = (e.target as HTMLElement | null)?.tagName?.toLowerCase();
      if (tag === "input" || tag === "textarea") return;
      const k = e.key.toLowerCase();
      if (k === "z") {
        e.preventDefault();
        handleUndo();
      } else if (k === "y") {
        e.preventDefault();
        handleRedo();
      } else if (k === "s") {
        e.preventDefault();
        void handleSaveRevision();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  });

  const safeInsets = draft ? PLATFORM_SAFE_ZONES[draft.canvas.safeZonePreset] : undefined;

  const insertDroppedOrPickedAsset = (spec: { assetId?: string; layerSpec?: { type: "rect" | "ellipse" | "text" | "image"; fill?: string; text?: string; width?: number; height?: number; assetId?: string }; title?: string }) => {
    if (!draft) return;
    mutateDraft((scn) => {
      const id = `lyr_ast_${Math.random().toString(36).slice(2, 7)}`;
      const maxZ = scn.layers.reduce((m, l) => Math.max(m, l.geometry.zIndex), 0);
      const ls = spec.layerSpec;
      const lyrType = ls?.type || (spec.assetId ? "image" : "rect");
      scn.layers.push({
        id,
        type: lyrType,
        role: lyrType === "text" ? "subtext" : lyrType === "image" ? "hero_media" : "decorative",
        priority: 3,
        visible: true,
        geometry: {
          x: 90,
          y: 120,
          width: ls?.width || 360,
          height: ls?.height || (lyrType === "text" ? 90 : 240),
          rotation: 0,
          opacity: 1,
          zIndex: maxZ + 1,
        },
        constraints: {
          pinX: "left",
          pinY: "top",
          marginPx: { top: 24, right: 24, bottom: 24, left: 24 },
          preserveAspect: true,
          lockBrandToken: false,
        },
        style: {
          fill: ls?.fill || (lyrType === "text" ? "$dna.color.text_primary" : "$dna.color.accent"),
          fontSize: lyrType === "text" ? 30 : undefined,
          lineHeight: 1.25,
        },
        content: {
          text: ls?.text,
          assetId: ls?.assetId || spec.assetId || null,
        },
      });
      setSelectedLayerId(id);
      return scn;
    });
    onNotify(`Inserted "${spec.title || "resource"}" onto SceneGraph canvas.`);
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title={draft ? `Design Studio — ${draft.layers.length} Layers (${draft.canvas.aspectRatio})` : "Design Studio — SceneGraph v1.0 & Konva"}
        paradigm="Canvas-First · Deterministic Reflow"
        subtitle="Multi-layer interactive composition, safe-zone governance, drag-and-drop asset insertion & simultaneous exports."
        canUndo={undoStack.length > 0}
        canRedo={redoStack.length > 0}
        onUndo={handleUndo}
        onRedo={handleRedo}
        zoom={canvasZoom}
        onZoomChange={setCanvasZoom}
        showGrid={showSafeZones}
        onToggleGrid={() => setShowSafeZones((v) => !v)}
        onFullscreen={draft ? () => setFullscreenOpen(true) : undefined}
        exportLabel="Export ZIP"
        onOpenExport={draft ? () => void handleExport(["png", "jpeg", "svg", "pdf"], true) : undefined}
      />

      <div className="ce-card" style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "end", justifyContent: "space-between" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "end" }}>
          <div>
            <label className="ce-label">Active Scene</label>
            <select
              className="ce-select"
              style={{ minWidth: 220 }}
              value={activeSceneId}
              onChange={(e) => setActiveSceneId(e.target.value)}
            >
              <option value="">-- Select Scene --</option>
              {scenes.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.title} (v{s.current_version_no})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="ce-label">New Scene Title</label>
            <input className="ce-input" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} />
          </div>
          <div>
            <label className="ce-label">Template</label>
            <select className="ce-select" value={selectedTpl} onChange={(e) => setSelectedTpl(e.target.value)}>
              {templates.map((t) => (
                <option key={t.templateId} value={t.templateId}>
                  {t.name}
                </option>
              ))}
            </select>
          </div>
          <button className="ce-btn ce-btn-primary" type="button" disabled={busy} onClick={handleCreateScene}>
            + Create Scene
          </button>
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button className="ce-btn" type="button" disabled={undoStack.length === 0} onClick={handleUndo} title="Ctrl+Z">
            Undo ({undoStack.length})
          </button>
          <button className="ce-btn" type="button" disabled={redoStack.length === 0} onClick={handleRedo} title="Ctrl+Y">
            Redo ({redoStack.length})
          </button>
          <button className="ce-btn" type="button" disabled={busy || !draft} onClick={handleDuplicateScene}>
            Duplicate
          </button>
          <button className="ce-btn" type="button" disabled={busy || !draft} onClick={handleFixQuality}>
            Auto-Fix QG
          </button>
          <button className="ce-btn" type="button" disabled={!draft} onClick={handleDownloadSceneJson} aria-label="Download scene JSON backup">
            JSON Backup
          </button>
          <label className="ce-btn" style={{ cursor: activeSceneId ? "pointer" : "not-allowed" }} title="Restore a validated .scene.json backup into the current editor">
            Restore JSON
            <input type="file" accept=".json,.scene.json" hidden disabled={!activeSceneId} onChange={handleImportSceneJson} />
          </label>
          <button className="ce-btn ce-btn-primary" type="button" disabled={busy || !draft} onClick={handleSaveRevision} title="Ctrl+S">
            Save Revision
          </button>
        </div>
      </div>

      {draft ? (
        <StudioThreeColumnDock
          left={(
          <div className="ce-card" style={{ display: "grid", gap: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong style={{ fontSize: 13 }}>Layers ({draft.layers.length})</strong>
              <div style={{ display: "flex", gap: 4 }}>
                <button className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} type="button" onClick={() => handleAddLayer("text")}>
                  + Text
                </button>
                <button className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} type="button" onClick={() => handleAddLayer("rect")}>
                  + Shape
                </button>
                <button className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} type="button" onClick={() => handleSceneOp("add_page")}>
                  + Page
                </button>
              </div>
            </div>
            <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
              <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 11 }} type="button" disabled={!selectedLayerId} onClick={() => handleSceneOp("align", "left")}>Align L</button>
              <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 11 }} type="button" disabled={!selectedLayerId} onClick={() => handleSceneOp("align", "center")}>Align C</button>
              <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 11 }} type="button" disabled={!selectedLayerId} onClick={() => handleSceneOp("align", "right")}>Align R</button>
            </div>

            <div style={{ display: "grid", gap: 6 }}>
              {[...draft.layers]
                .sort((a, b) => b.geometry.zIndex - a.geometry.zIndex)
                .map((lyr) => (
                  <button
                    key={lyr.id}
                    type="button"
                    className={`ce-nav-btn ${selectedLayerId === lyr.id ? "active" : ""}`}
                    onClick={() => setSelectedLayerId(lyr.id)}
                  >
                    <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {lyr.role} ({lyr.type})
                    </span>
                    <span style={{ fontSize: 11 }}>{lyr.visible === false ? "hidden" : `z${lyr.geometry.zIndex}`}</span>
                  </button>
                ))}
            </div>

            <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10 }}>
              <strong style={{ fontSize: 12 }}>Creative Asset Drawer ({assets.length}) — Click or Drag to Stage</strong>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6, marginTop: 8, maxHeight: 130, overflowY: "auto" }}>
                {assets.slice(0, 8).map((as) => (
                  <button
                    key={as.id}
                    type="button"
                    draggable
                    onDragStart={(e) => {
                      e.dataTransfer.setData("application/x-ce-asset", JSON.stringify({ assetId: `asset://${as.id}`, title: as.file_name }));
                    }}
                    onClick={() => insertDroppedOrPickedAsset({ assetId: `asset://${as.id}`, title: as.file_name })}
                    style={{ padding: 6, borderRadius: 6, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", fontSize: 10.5, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", textAlign: "left", cursor: "pointer" }}
                    title={`Insert or drag ${as.file_name}`}
                  >
                    + {as.file_name}
                  </button>
                ))}
              </div>
            </div>

            <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10 }}>
              <strong style={{ fontSize: 12 }}>Saved Revisions ({revisions.length})</strong>
              <div style={{ display: "grid", gap: 6, marginTop: 8, maxHeight: 190, overflowY: "auto" }}>
                {revisions.map((r) => (
                  <div key={r.version_no} style={{ fontSize: 11, display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
                    <span>
                      v{r.version_no}: {r.change_summary}
                    </span>
                    <button
                      type="button"
                      className="ce-btn"
                      style={{ padding: "2px 6px", fontSize: 10 }}
                      onClick={() => client.restoreSceneRevision(activeSceneId, r.version_no).then(() => loadSceneDetails(activeSceneId))}
                    >
                      Restore
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>
          )}
          center={(
          <div className="ce-card" style={{ display: "grid", gap: 12 }}>
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
              <div style={{ display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
                <span className="ce-badge">
                  {draft.canvas.width}x{draft.canvas.height} ({draft.canvas.aspectRatio})
                </span>
                {(["1:1", "4:5", "9:16", "16:9"] as const).map((ratio) => (
                  <button key={ratio} type="button" className="ce-btn" style={{ padding: "4px 9px", fontSize: 11 }} disabled={busy} onClick={() => handleReflow(ratio)}>
                    Reflow {ratio}
                  </button>
                ))}
                <button
                  type="button"
                  className={stageMode === "konva" ? "ce-btn ce-btn-primary" : "ce-btn"}
                  style={{ padding: "4px 9px", fontSize: 11 }}
                  onClick={() => setStageMode(stageMode === "konva" ? "svg" : "konva")}
                >
                  {stageMode === "konva" ? "Stage: Konva (Interactive)" : "Stage: SVG"}
                </button>
              </div>
              <div style={{ display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap" }}>
                <label style={{ fontSize: 11, display: "flex", alignItems: "center", gap: 4 }}>
                  <input type="checkbox" checked={showSafeZones} onChange={(e) => setShowSafeZones(e.target.checked)} />
                  Safe-zones
                </label>
                {stageMode === "konva" && (
                  <>
                    <label style={{ fontSize: 11, display: "flex", alignItems: "center", gap: 4 }}>
                      <input type="checkbox" checked={snapEnabled} onChange={(e) => setSnapEnabled(e.target.checked)} />
                      Snap
                    </label>
                    <label style={{ fontSize: 11, display: "flex", alignItems: "center", gap: 4 }}>
                      <input type="checkbox" checked={snapGrid} onChange={(e) => setSnapGrid(e.target.checked)} />
                      Grid
                    </label>
                    <div style={{ display: "flex", gap: 4, alignItems: "center" }}>
                      <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 11 }} onClick={() => setCanvasZoom((z) => Math.max(0.5, Number((z - 0.1).toFixed(2))))}>-</button>
                      <span style={{ fontSize: 11, minWidth: 34, textAlign: "center" }}>{Math.round(canvasZoom * 100)}%</span>
                      <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 11 }} onClick={() => setCanvasZoom((z) => Math.min(1.5, Number((z + 0.1).toFixed(2))))}>+</button>
                    </div>
                  </>
                )}
              </div>
            </div>

            <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap", fontSize: 11 }}>
              <span style={{ color: "var(--ce-muted)" }}>Custom Size:</span>
              <input className="ce-input" type="number" min={200} max={4096} style={{ width: 82, padding: "4px 6px", fontSize: 11 }} value={customW} onChange={(e) => setCustomW(Number(e.target.value))} />
              <span>×</span>
              <input className="ce-input" type="number" min={200} max={4096} style={{ width: 82, padding: "4px 6px", fontSize: 11 }} value={customH} onChange={(e) => setCustomH(Number(e.target.value))} />
              <button type="button" className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} onClick={handleApplyCustomDimensions}>
                Apply Size
              </button>
            </div>

            <div
              className={`ce-artgrid ${dragHover ? "ce-dropzone-active" : ""}`}
              onDragOver={(e) => {
                e.preventDefault();
                setDragHover(true);
              }}
              onDragLeave={() => setDragHover(false)}
              onDrop={(e) => {
                e.preventDefault();
                setDragHover(false);
                const raw = e.dataTransfer.getData("application/x-ce-asset");
                if (!raw) return;
                try {
                  const parsed = JSON.parse(raw) as { assetId?: string; mediaAssetId?: string; layerSpec?: { type: "rect" | "ellipse" | "text" | "image"; fill?: string; text?: string; width?: number; height?: number; assetId?: string }; title?: string };
                  insertDroppedOrPickedAsset({
                    assetId: parsed.assetId || (parsed.mediaAssetId ? `asset://${parsed.mediaAssetId}` : undefined),
                    layerSpec: parsed.layerSpec,
                    title: parsed.title,
                  });
                } catch {
                  // ignore malformed drops
                }
              }}
              style={{ backgroundColor: "#111110", borderRadius: 10, padding: 16, display: "flex", justifyContent: "center", overflow: "auto", border: "1px solid var(--ce-border)", transition: "border-color 140ms ease, box-shadow 140ms ease" }}
            >
              {stageMode === "konva" ? (
                <KonvaSceneStage
                  fontRevision={fontTick}
                  draft={draft}
                  activeBrandDna={activeBrandDna}
                  selectedLayerId={selectedLayerId}
                  showSafeZones={showSafeZones}
                  safeInsets={safeInsets}
                  snapEnabled={snapEnabled}
                  snapGrid={snapGrid}
                  zoom={canvasZoom}
                  resolveColor={resolveColor}
                  onSelectLayer={setSelectedLayerId}
                  onCommitGeometry={handleCommitGeometry}
                />
              ) : (
                <svg
                  viewBox={`0 0 ${draft.canvas.width} ${draft.canvas.height}`}
                  style={{ maxHeight: 460, maxWidth: "100%", border: "1px solid var(--ce-border)", borderRadius: 6 }}
                >
                <rect
                  x={0}
                  y={0}
                  width={draft.canvas.width}
                  height={draft.canvas.height}
                  fill={resolveColor(draft.canvas.background.value, activeBrandDna, "#101116")}
                />
                {[...draft.layers]
                  .filter((l) => l.visible !== false && l.type !== "group")
                  .sort((a, b) => a.geometry.zIndex - b.geometry.zIndex)
                  .map((lyr) => {
                    const g = lyr.geometry;
                    const cx = g.x + g.width / 2;
                    const cy = g.y + g.height / 2;
                    const fill = resolveColor(lyr.style?.fill, activeBrandDna, "#0057FF");
                    const isSel = lyr.id === selectedLayerId;
                    const strokeProps = isSel ? { stroke: "#2dd4bf", strokeWidth: 4, strokeDasharray: "10 6" } : {};
                    const rotTransform = g.rotation ? `rotate(${g.rotation} ${cx} ${cy})` : undefined;

                    if (lyr.type === "ellipse") {
                      return (
                        <ellipse
                          key={lyr.id}
                          cx={cx}
                          cy={cy}
                          rx={g.width / 2}
                          ry={g.height / 2}
                          fill={fill}
                          opacity={g.opacity ?? 1}
                          transform={rotTransform}
                          onClick={() => setSelectedLayerId(lyr.id)}
                          style={{ cursor: "pointer" }}
                          {...strokeProps}
                        />
                      );
                    }
                    if (lyr.type === "text") {
                      const fs = lyr.style?.fontSize || 32;
                      const lh = lyr.style?.lineHeight || 1.2;
                      const wrapped = wrapSvgLines(lyr.content?.text || "", fs, g.width, lyr.constraints?.maxLines);
                      return (
                        <g key={lyr.id} onClick={() => setSelectedLayerId(lyr.id)} style={{ cursor: "pointer" }} transform={rotTransform}>
                          {isSel && <rect x={g.x} y={g.y} width={g.width} height={g.height} fill="transparent" {...strokeProps} />}
                          <text
                            fill={fill}
                            fontFamily={lyr.style?.fontFamily && !lyr.style.fontFamily.startsWith("$") ? `"${lyr.style.fontFamily}", sans-serif` : undefined}
                            fontSize={fs}
                            fontWeight={String(lyr.style?.fontWeight || 700)}
                            fontStyle={lyr.style?.fontStyle === "italic" ? "italic" : undefined}
                            letterSpacing={lyr.style?.letterSpacing || undefined}
                            direction={lyr.style?.textDirection === "rtl" ? "rtl" : undefined}
                            opacity={g.opacity ?? 1}
                          >
                            {wrapped.map((ln, idx) => (
                              <tspan key={idx} x={g.x} y={g.y + fs + idx * fs * lh}>
                                {ln}
                              </tspan>
                            ))}
                          </text>
                        </g>
                      );
                    }
                    return (
                      <g key={lyr.id} onClick={() => setSelectedLayerId(lyr.id)} style={{ cursor: "pointer" }} transform={rotTransform}>
                        <rect
                          x={g.x}
                          y={g.y}
                          width={g.width}
                          height={g.height}
                          rx={12}
                          fill={fill}
                          opacity={g.opacity ?? 1}
                          {...strokeProps}
                        />
                        {lyr.content?.text && (
                          <text x={cx} y={cy + 7} textAnchor="middle" fill="#F0F0F6" fontSize={22} fontWeight={700}>
                            {lyr.content.text}
                          </text>
                        )}
                      </g>
                    );
                  })}

                {showSafeZones && safeInsets && (
                  <rect
                    x={safeInsets.left}
                    y={safeInsets.top}
                    width={draft.canvas.width - safeInsets.left - safeInsets.right}
                    height={draft.canvas.height - safeInsets.top - safeInsets.bottom}
                    fill="none"
                    stroke="#f59e0b"
                    strokeWidth={3}
                    strokeDasharray="12 8"
                    pointerEvents="none"
                  />
                )}
              </svg>
              )}
            </div>

            <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center", justifyContent: "space-between" }}>
              <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                <button className="ce-btn" type="button" disabled={busy} onClick={() => handleExport(["png"])}>
                  Export PNG
                </button>
                <button className="ce-btn" type="button" disabled={busy} onClick={() => handleExport(["jpeg"])}>
                  Export JPEG
                </button>
                <button className="ce-btn" type="button" disabled={busy} onClick={() => handleExport(["svg"])}>
                  Export SVG
                </button>
                <button className="ce-btn" type="button" disabled={busy} onClick={() => handleExport(["pdf"])}>
                  Export PDF
                </button>
                <button className="ce-btn ce-btn-primary" type="button" disabled={busy} onClick={() => handleExport(["png", "jpeg", "svg", "pdf"], true)}>
                  Export Full ZIP
                </button>
              </div>
            </div>

            {exportsList.length > 0 && (
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8, borderTop: "1px solid var(--ce-border)", paddingTop: 10 }}>
                {exportsList.map((a) => (
                  <button key={a.export_id} type="button" className="ce-btn" onClick={() => downloadArtifact(a.download_url, a.file_name)}>
                    Download {a.format.toUpperCase()} ({(a.file_size_bytes / 1024).toFixed(1)} KB)
                  </button>
                ))}
              </div>
            )}
          </div>
          )}
          right={(
          <div className="ce-card" style={{ display: "grid", gap: 14 }}>
            <InspectorTabs
              tabs={[
                { id: "layer", label: "Layer Properties" },
                { id: "governance", label: "BrandDNA & QG" },
              ]}
              active={inspectorTab}
              onChange={setInspectorTab}
            />
            {inspectorTab === "layer" && (
            <>
            <strong style={{ fontSize: 13 }}>Layer Inspector</strong>
            {selectedLayer ? (
              <div style={{ display: "grid", gap: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                  <span style={{ fontSize: 12 }}>{selectedLayer.id}</span>
                  <div style={{ display: "flex", gap: 10 }}>
                    <label style={{ fontSize: 12 }}>
                      <input
                        type="checkbox"
                        checked={selectedLayer.visible !== false}
                        onChange={(e) =>
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) t.visible = e.target.checked;
                            return scn;
                          })
                        }
                      />{" "}
                      Visible
                    </label>
                    <label style={{ fontSize: 12 }}>
                      <input
                        type="checkbox"
                        checked={Boolean(selectedLayer.locked)}
                        onChange={(e) =>
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) t.locked = e.target.checked;
                            return scn;
                          })
                        }
                      />{" "}
                      Locked
                    </label>
                  </div>
                </div>

                {selectedLayer.content && (
                  <div>
                    <label className="ce-label">Text Content</label>
                    <input
                      className="ce-input"
                      value={selectedLayer.content.text || ""}
                      onChange={(e) =>
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t) {
                            t.content = { ...(t.content || {}), text: e.target.value };
                          }
                          return scn;
                        })
                      }
                    />
                  </div>
                )}

                {selectedLayer.type === "text" && (() => {
                  const activeFam = selectedLayer.style?.fontFamily || "";
                  const matched = typography.catalogFonts.find(
                    (f) => f.family.toLowerCase() === activeFam.toLowerCase()
                  );
                  const isCached = matched ? Boolean(typography.installedFonts[matched.slug]) : false;
                  return (
                    <div style={{ display: "grid", gap: 8, padding: 10, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)" }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <strong style={{ fontSize: 11.5 }}>Typography (google/fonts)</strong>
                        {matched && (
                          <span className={`ce-badge ${isCached ? "ce-badge-ok" : "ce-badge-cobalt"}`} style={{ fontSize: 9.5 }}>
                            {isCached ? "Offline" : matched.license}
                          </span>
                        )}
                      </div>
                      <select
                        className="ce-select"
                        value={matched?.slug || ""}
                        onChange={async (e) => {
                          const slug = e.target.value;
                          if (!slug) {
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) t.style = { ...(t.style || {}), fontFamily: undefined, fontLicense: undefined };
                              return scn;
                            });
                            return;
                          }
                          const font = typography.catalogFonts.find((f) => f.slug === slug);
                          if (!font) return;
                          if (!typography.installedFonts[font.slug]) {
                            const saved = await typography.quickDownload(font);
                            if (!saved) return;
                          }
                          const w = font.weights.includes(Number(selectedLayer.style?.fontWeight))
                            ? Number(selectedLayer.style?.fontWeight)
                            : font.weights.includes(700)
                            ? 700
                            : font.weights[0] || 400;
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) {
                              t.style = {
                                ...(t.style || {}),
                                fontFamily: font.family,
                                fontWeight: w,
                                fontStyle: font.hasItalic ? t.style?.fontStyle : "normal",
                                textDirection: font.isRtl ? "rtl" : "ltr",
                                fontLicense: `${font.license} (${font.licenseFile})`,
                              };
                            }
                            return scn;
                          });
                          await loadFaceForCanvas(font.family, w, selectedLayer.style?.fontStyle === "italic", selectedLayer.style?.fontSize || 32);
                          setFontTick((n) => n + 1);
                        }}
                      >
                        <option value="">BrandDNA Default Font</option>
                        {sortedFonts.map((f) => (
                          <option key={f.slug} value={f.slug}>
                            {typography.installedFonts[f.slug] ? "● " : "○ "}
                            {typography.favorites.includes(f.slug) ? "★ " : ""}
                            {f.family} ({f.license})
                          </option>
                        ))}
                      </select>

                      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
                        <select
                          className="ce-select"
                          value={String(selectedLayer.style?.fontWeight || 700)}
                          onChange={(e) => {
                            const w = Number(e.target.value);
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) t.style = { ...(t.style || {}), fontWeight: w };
                              return scn;
                            });
                          }}
                        >
                          {(matched?.weights || [400, 500, 600, 700, 800]).map((w) => (
                            <option key={w} value={String(w)}>
                              {w} {WEIGHT_LABELS[w] || ""}
                            </option>
                          ))}
                        </select>
                        <input
                          className="ce-input"
                          type="number"
                          min={10}
                          max={240}
                          aria-label="Font Size"
                          value={Number(selectedLayer.style?.fontSize || 32)}
                          onChange={(e) => {
                            const fs = Number(e.target.value);
                            if (!Number.isFinite(fs) || fs < 8) return;
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) t.style = { ...(t.style || {}), fontSize: fs };
                              return scn;
                            });
                          }}
                        />
                      </div>

                      <div style={{ display: "flex", gap: 5 }}>
                        <button
                          type="button"
                          className={`ce-btn ${selectedLayer.style?.fontStyle === "italic" ? "ce-btn-primary" : ""}`}
                          style={{ flex: 1, fontSize: 11, fontStyle: "italic", padding: "4px 6px" }}
                          onClick={() =>
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) {
                                t.style = {
                                  ...(t.style || {}),
                                  fontStyle: t.style?.fontStyle === "italic" ? "normal" : "italic",
                                };
                              }
                              return scn;
                            })
                          }
                        >
                          Italic
                        </button>
                        <button
                          type="button"
                          className={`ce-btn ${selectedLayer.style?.textDirection === "rtl" ? "ce-btn-primary" : ""}`}
                          style={{ flex: 1, fontSize: 11, padding: "4px 6px" }}
                          onClick={() =>
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) {
                                t.style = {
                                  ...(t.style || {}),
                                  textDirection: t.style?.textDirection === "rtl" ? "ltr" : "rtl",
                                };
                              }
                              return scn;
                            })
                          }
                        >
                          {selectedLayer.style?.textDirection === "rtl" ? "RTL" : "LTR"}
                        </button>
                      </div>

                      <label className="ce-label" style={{ margin: 0 }}>
                        Letter Spacing ({(selectedLayer.style?.letterSpacing ?? 0).toFixed(1)}px)
                        <input
                          style={{ width: "100%" }}
                          type="range"
                          min={-4}
                          max={16}
                          step={0.5}
                          value={selectedLayer.style?.letterSpacing ?? 0}
                          onChange={(e) => {
                            const ls = Number(e.target.value);
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) t.style = { ...(t.style || {}), letterSpacing: ls };
                              return scn;
                            });
                          }}
                        />
                      </label>
                      {matched && (
                        <div style={{ fontSize: 10, color: "var(--ce-muted)" }}>
                          License preserved: {matched.license} · {matched.licenseFile}
                        </div>
                      )}
                    </div>
                  );
                })()}

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
                  {(["x", "y", "width", "height", "rotation", "zIndex"] as const).map((field) => (
                    <div key={field}>
                      <label className="ce-label">{field}</label>
                      <input
                        className="ce-input"
                        type="number"
                        value={Number(selectedLayer.geometry[field] ?? 0)}
                        onChange={(e) => {
                          const v = Number(e.target.value);
                          if (!Number.isFinite(v)) return;
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) {
                              (t.geometry as unknown as Record<string, number>)[field] = v;
                            }
                            return scn;
                          });
                        }}
                      />
                    </div>
                  ))}
                </div>

                <div>
                  <label className="ce-label">Opacity ({(selectedLayer.geometry.opacity ?? 1).toFixed(2)})</label>
                  <input
                    style={{ width: "100%" }}
                    type="range"
                    min="0"
                    max="1"
                    step="0.05"
                    value={selectedLayer.geometry.opacity ?? 1}
                    onChange={(e) => {
                      const val = Number(e.target.value);
                      mutateDraft((scn) => {
                        const t = scn.layers.find((l) => l.id === selectedLayer.id);
                        if (t) t.geometry.opacity = val;
                        return scn;
                      });
                    }}
                  />
                </div>

                {(selectedLayer.type === "image" || selectedLayer.type === "logo_slot") && (
                  <div>
                    <label className="ce-label">Attach Uploaded Asset</label>
                    <select
                      className="ce-select"
                      value={selectedLayer.content?.assetId || ""}
                      onChange={(e) =>
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t) {
                            t.content = { ...(t.content || {}), assetId: e.target.value || null };
                          }
                          return scn;
                        })
                      }
                    >
                      <option value="">-- Placeholder / None --</option>
                      {assets
                        .filter((a) => a.mime_type.startsWith("image/"))
                        .map((a) => (
                          <option key={a.id} value={`asset://${a.id}`}>
                            {a.file_name}
                          </option>
                        ))}
                    </select>
                  </div>
                )}
              </div>
            ) : (
              <p style={{ fontSize: 12, color: "var(--ce-muted)" }}>Select a layer to edit geometry, text, or visibility.</p>
            )}
            </>
            )}

            {inspectorTab === "governance" && (
            <div style={{ display: "grid", gap: 12 }}>

            {activeBrandDna && (
              <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 12, display: "grid", gap: 8 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <strong style={{ fontSize: 12 }}>BrandDNA Inspector</strong>
                  <span className="ce-badge ce-badge-cobalt">{activeBrandDna.brandName}</span>
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  {Object.entries(activeBrandDna.deterministicRules.palette)
                    .slice(0, 5)
                    .map(([role, hex]) => (
                      <div key={role} style={{ flex: 1, textAlign: "center" }} title={`${role}: ${String(hex)}`}>
                        <div style={{ height: 18, borderRadius: 4, background: String(hex), border: "1px solid var(--ce-border-strong)" }} />
                        <div className="ce-mono" style={{ fontSize: 9, color: "var(--ce-muted)", marginTop: 2 }}>
                          {String(hex).slice(0, 7)}
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            )}

            <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 12 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong style={{ fontSize: 13 }}>QualityGate v1.0</strong>
                {qualityGate && (
                  <span className={`ce-badge ${qualityGate.passed ? "ce-badge-ok" : "ce-badge-danger"}`}>
                    Score: {String(qualityGate.score)} / 100
                  </span>
                )}
              </div>
              <div style={{ marginTop: 8, display: "grid", gap: 6, fontSize: 11 }}>
                {Array.isArray(qualityGate?.violations) && qualityGate.violations.length > 0 ? (
                  (qualityGate.violations as Array<{ code: string; severity: string; message: string; correction_suggestion?: string }>).map((v, idx) => (
                    <div key={idx} style={{ padding: 8, borderRadius: 6, background: "var(--ce-elevated)", display: "grid", gap: 3 }}>
                      <div>
                        <strong>[{v.code} · {v.severity}]</strong> {v.message}
                      </div>
                      {v.correction_suggestion && (
                        <div style={{ color: "var(--ce-muted)", fontSize: 11 }}>Suggestion: {v.correction_suggestion}</div>
                      )}
                    </div>
                  ))
                ) : (
                  <div style={{ color: "var(--ce-ok)" }}>All deterministic layout, bounds, contrast & brand checks passed.</div>
                )}
              </div>
            </div>
            </div>
            )}
          </div>
          )}
        />
      ) : (
        <div className="ce-card">
          <p style={{ color: "var(--ce-muted)", fontSize: 13 }}>No scene selected. Create a scene from a template above to start designing.</p>
        </div>
      )}

      {fullscreenOpen && draft && (
        <div className="ce-modal-backdrop" onClick={() => setFullscreenOpen(false)}>
          <div className="ce-modal-card" style={{ width: "min(960px, 95vw)" }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong className="ce-serif" style={{ fontSize: 18 }}>
                Scene Fullscreen Proof ({draft.canvas.width}×{draft.canvas.height} · {draft.canvas.aspectRatio})
              </strong>
              <button type="button" className="ce-btn" onClick={() => setFullscreenOpen(false)}>Close</button>
            </div>
            <div style={{ background: "#111110", borderRadius: 10, padding: 16, display: "grid", placeItems: "center" }}>
              <KonvaSceneStage
                draft={draft}
                activeBrandDna={activeBrandDna}
                selectedLayerId={selectedLayerId}
                showSafeZones={showSafeZones}
                safeInsets={safeInsets}
                snapEnabled={snapEnabled}
                snapGrid={snapGrid}
                zoom={Math.min(1.0, 560 / draft.canvas.height)}
                resolveColor={resolveColor}
                onSelectLayer={setSelectedLayerId}
                onCommitGeometry={handleCommitGeometry}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
