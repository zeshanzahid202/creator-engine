import React, { useEffect, useMemo, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import { validateSceneGraph, type SceneGraphV1, type SceneLayer } from "@creator-engine/scene-engine";
import type { BrandDNAV1 } from "@creator-engine/brand-engine";
import { PLATFORM_SAFE_ZONES } from "@creator-engine/shared-contracts";
import { KonvaSceneStage, type CanvasToolMode } from "./KonvaSceneStage";
import { StudioThreeColumnDock } from "./StudioThreeColumnDock";
import { InspectorTabs, WorkspaceHeaderBar } from "./WorkspaceFramework";
import { useTypographyLibrary } from "../typography/useTypographyLibrary";
import { WEIGHT_LABELS } from "../typography/fontConstants";
import { loadFaceForCanvas } from "../typography/fontLoader";

function buildPolygonPathSvg(w: number, h: number, sides = 6): string {
  const rx = w / 2;
  const ry = h / 2;
  const cmds: string[] = [];
  for (let i = 0; i < sides; i++) {
    const a = -Math.PI / 2 + (2 * Math.PI * i) / sides;
    cmds.push(`${i === 0 ? "M" : "L"} ${(rx + rx * Math.cos(a)).toFixed(1)} ${(ry + ry * Math.sin(a)).toFixed(1)}`);
  }
  cmds.push("Z");
  return cmds.join(" ");
}

function buildStarPathSvg(w: number, h: number, pointsCount = 5): string {
  const rx = w / 2;
  const ry = h / 2;
  const cmds: string[] = [];
  for (let i = 0; i < pointsCount * 2; i++) {
    const a = -Math.PI / 2 + (Math.PI * i) / pointsCount;
    const s = i % 2 === 0 ? 1 : 0.44;
    cmds.push(`${i === 0 ? "M" : "L"} ${(rx + rx * s * Math.cos(a)).toFixed(1)} ${(ry + ry * s * Math.sin(a)).toFixed(1)}`);
  }
  cmds.push("Z");
  return cmds.join(" ");
}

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

function resolveColor(token: string | undefined, brand?: BrandDNAV1, fallback = "#1D4ED8"): string {
  if (!token) return fallback;
  if (token.startsWith("#")) return token;
  if (brand && token.startsWith("$dna.color.")) {
    const role = token.split(".").pop() || "";
    const pal = brand.deterministicRules.palette as unknown as Record<string, string>;
    if (pal[role]) return pal[role];
  }
  const map: Record<string, string> = {
    "$dna.color.primary": "#1D4ED8",
    "$dna.color.secondary": "#1B1917",
    "$dna.color.accent": "#3B82F6",
    "$dna.color.background": "#141312",
    "$dna.color.surface": "#22201D",
    "$dna.color.text_primary": "#FAF8F4",
    "$dna.color.text_inverse": "#151412",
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
  const [templates, setTemplates] = useState<Array<{ templateId: string; name: string; category?: string }>>([]);
  const [selectedTpl, setSelectedTpl] = useState("tpl_product_launch");
  const [newTitle, setNewTitle] = useState("Campaign Hero Scene");
  const [activeSceneId, setActiveSceneId] = useState<string>(initialSceneId || "");
  const [draft, setDraft] = useState<SceneGraphV1 | null>(null);
  const [undoStack, setUndoStack] = useState<SceneGraphV1[]>([]);
  const [redoStack, setRedoStack] = useState<SceneGraphV1[]>([]);
  const [clipboardLayers, setClipboardLayers] = useState<SceneLayer[]>([]);
  const [selectedLayerId, setSelectedLayerId] = useState<string>("");
  const [selectedLayerIds, setSelectedLayerIds] = useState<string[]>([]);
  const [toolMode, setToolMode] = useState<CanvasToolMode>("select");
  const [showRulers, setShowRulers] = useState(true);
  const [activePageIdx, setActivePageIdx] = useState(0);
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
  const [presentationOpen, setPresentationOpen] = useState(false);
  const [svgImportOpen, setSvgImportOpen] = useState(false);
  const [svgImportMarkup, setSvgImportMarkup] = useState('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400"><circle cx="200" cy="200" r="140" fill="#7650D7"/><rect x="110" y="160" width="180" height="80" rx="16" fill="#49D5DF"/></svg>');
  const [traceAssetId, setTraceAssetId] = useState("");
  const [harmonyBase, setHarmonyBase] = useState("#7650D7");
  const [harmonyScheme, setHarmonyScheme] = useState<"analogous" | "complementary" | "triadic" | "monochrome">("triadic");
  const [harmonySwatches, setHarmonySwatches] = useState<Array<{ hex: string; best_text: string; contrast_on_dark: number; wcag_aa: boolean }>>([]);
  const [busy, setBusy] = useState(false);
  const [symbols, setSymbols] = useState<Array<{ id: string; name: string; layer: SceneLayer }>>(() => {
    try {
      const raw = localStorage.getItem(`ce_vector_symbols_${workspaceId}`);
      return raw ? (JSON.parse(raw) as Array<{ id: string; name: string; layer: SceneLayer }>) : [];
    } catch {
      return [];
    }
  });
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
      setSelectedLayerIds(firstLayer ? [firstLayer] : []);
      setActivePageIdx(0);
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

  const handleSelectLayer = (layerId: string, additive = false) => {
    if (!layerId) {
      setSelectedLayerId("");
      setSelectedLayerIds([]);
      return;
    }
    setSelectedLayerId(layerId);
    setSelectedLayerIds((prev) => {
      if (!additive) return [layerId];
      return prev.includes(layerId) ? prev.filter((id) => id !== layerId) : [...prev, layerId];
    });
  };

  const handleAddLayer = (type: "text" | "rect" | "ellipse" | "star" | "hex" | "qr" | "chart" | "table") => {
    mutateDraft((scn) => {
      const id = `lyr_${type}_${Math.random().toString(36).slice(2, 7)}`;
      const maxZ = scn.layers.reduce((m, l) => Math.max(m, l.geometry.zIndex), 0);
      const isVec = type === "star" || type === "hex";
      const actualType: SceneLayer["type"] = isVec ? "path" : type;
      const w = type === "chart" ? 480 : type === "table" ? 560 : type === "qr" ? 220 : type === "text" ? 420 : 240;
      const h = type === "chart" ? 300 : type === "table" ? 240 : type === "qr" ? 220 : type === "text" ? 80 : 240;
      const content: SceneLayer["content"] =
        type === "text"
          ? { text: "New editable text block", assetId: null }
          : type === "star"
          ? { shapeKind: "star", pathData: buildStarPathSvg(w, h, 5) }
          : type === "hex"
          ? { shapeKind: "polygon", pathData: buildPolygonPathSvg(w, h, 6) }
          : type === "qr"
          ? { qrPayload: "https://creatorengine.local/share" }
          : type === "chart"
          ? { chartSpec: { kind: "bar", title: "Campaign Metrics", labels: ["Q1", "Q2", "Q3", "Q4"], values: [32, 58, 49, 86] } }
          : type === "table"
          ? { tableData: { headers: ["Metric", "Target", "Actual"], rows: [["Reach", "10K", "12.4K"], ["Clicks", "850", "1.1K"]], striped: true } }
          : { assetId: null };

      scn.layers.push({
        id,
        type: actualType,
        role: type === "text" ? "subtext" : "decorative",
        priority: 3,
        visible: true,
        geometry: { x: 80, y: 120, width: w, height: h, rotation: 0, opacity: 1, zIndex: maxZ + 1 },
        constraints: {
          pinX: "left",
          pinY: "top",
          marginPx: { top: 24, right: 24, bottom: 24, left: 24 },
          preserveAspect: true,
          lockBrandToken: false,
        },
        style: {
          fill: type === "text" ? "$dna.color.text_primary" : type === "qr" ? "#111827" : "$dna.color.accent",
          fontSize: type === "text" ? 32 : undefined,
          lineHeight: 1.25,
        },
        content,
      });
      setSelectedLayerId(id);
      setSelectedLayerIds([id]);
      return scn;
    });
  };

  const handleCreatePathLayer = (pathData: string, bounds: { x: number; y: number; width: number; height: number }) => {
    mutateDraft((scn) => {
      const id = `lyr_path_${Math.random().toString(36).slice(2, 7)}`;
      const maxZ = scn.layers.reduce((m, l) => Math.max(m, l.geometry.zIndex), 0);
      const closed = pathData.trim().endsWith("Z");
      scn.layers.push({
        id,
        type: "path",
        role: "decorative",
        priority: 4,
        visible: true,
        geometry: { x: bounds.x, y: bounds.y, width: bounds.width, height: bounds.height, rotation: 0, opacity: 1, zIndex: maxZ + 1 },
        constraints: { pinX: "left", pinY: "top", marginPx: { top: 16, right: 16, bottom: 16, left: 16 }, preserveAspect: true, lockBrandToken: false },
        style: { fill: closed ? "$dna.color.primary" : "none", stroke: "#49D5DF", strokeWidth: 4 },
        content: { shapeKind: "path", pathData },
      });
      setSelectedLayerId(id);
      setSelectedLayerIds([id]);
      return scn;
    });
    setToolMode("select");
    onNotify("Created vector path layer on canvas.");
  };

  const handleSwitchPage = (idx: number) => {
    if (!draft?.pages || !draft.pages[idx]) return;
    // Sync current active page layers back before switching
    mutateDraft((scn) => {
      if (scn.pages && scn.pages[activePageIdx]) {
        scn.pages[activePageIdx].layers = structuredClone(scn.layers);
      }
      if (scn.pages && scn.pages[idx]) {
        scn.layers = structuredClone(scn.pages[idx].layers);
      }
      return scn;
    });
    setActivePageIdx(idx);
    const nextFirst = draft.pages[idx].layers[0]?.id || "";
    setSelectedLayerId(nextFirst);
    setSelectedLayerIds(nextFirst ? [nextFirst] : []);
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

  const handleSceneOp = async (
    op: "align" | "add_page" | "delete_page" | "group" | "ungroup" | "reorder_z" | "boolean_op",
    option = "center"
  ) => {
    if (!activeSceneId || !draft) return;
    setBusy(true);
    try {
      const multi = selectedLayerIds.length >= 2 ? selectedLayerIds : selectedLayerId ? [selectedLayerId] : draft.layers.map((l) => l.id).slice(0, 2);
      const activePgId = draft.pages?.[activePageIdx]?.id;
      const res = await client.applySceneOp(activeSceneId, {
        op,
        layer_ids: multi,
        group_id: selectedLayer?.type === "group" ? selectedLayer.id : undefined,
        align_mode: option,
        direction: option as "front" | "back" | "forward" | "backward",
        boolean_mode: option as "union" | "subtract" | "intersect" | "exclude",
        page_id: activePgId,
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

  const handleImportSvg = async () => {
    if (!svgImportMarkup.trim()) return;
    setBusy(true);
    try {
      const res = await client.importSvgScene({
        workspace_id: workspaceId,
        svg_markup: svgImportMarkup,
        title: `${newTitle || "SVG"} Import`,
        project_id: projectId || undefined,
        brand_version_id: brandVersionId || undefined,
      });
      setSvgImportOpen(false);
      await loadList();
      setActiveSceneId(res.data.id);
      onNotify("Imported SVG geometry as editable vector SceneGraph.");
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleTraceAsset = async () => {
    if (!traceAssetId) return;
    setBusy(true);
    try {
      const res = await client.traceRasterScene(workspaceId, {
        title: "Traced Vector Graphic",
        mediaAssetId: traceAssetId,
        projectId: projectId || undefined,
      });
      await loadList();
      setActiveSceneId(res.data.id);
      onNotify("Traced raster asset into editable vector path layers.");
    } catch (e) {
      onNotify((e as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleGeneratePalette = async () => {
    try {
      const res = await client.getPaletteHarmony(harmonyBase, harmonyScheme);
      setHarmonySwatches(res.data.swatches || []);
      onNotify(`Generated WCAG ${harmonyScheme} palette.`);
    } catch (e) {
      onNotify((e as Error).message, true);
    }
  };

  const handlePickEyeDropper = async () => {
    const EyeDropperCtor = (window as unknown as { EyeDropper?: new () => { open: () => Promise<{ sRGBHex: string }> } }).EyeDropper;
    if (!EyeDropperCtor || !selectedLayer) {
      onNotify("Use color swatch input below or Chromium EyeDropper API to sample canvas pixels.");
      return;
    }
    try {
      const res = await new EyeDropperCtor().open();
      mutateDraft((scn) => {
        const t = scn.layers.find((l) => l.id === selectedLayer.id);
        if (t) t.style = { ...(t.style || {}), fill: res.sRGBHex };
        return scn;
      });
      onNotify(`Sampled color ${res.sRGBHex}.`);
    } catch {
      // user cancelled eyedropper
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

  const handleCopyLayers = () => {
    if (!draft) return;
    const targets = selectedLayerIds.length > 0 ? selectedLayerIds : selectedLayerId ? [selectedLayerId] : [];
    const copied = draft.layers.filter((l) => targets.includes(l.id));
    if (copied.length === 0) return;
    setClipboardLayers(structuredClone(copied));
    onNotify(`Copied ${copied.length} layer(s) to clipboard.`);
  };

  const handlePasteLayers = (source?: SceneLayer[]) => {
    const items = source ?? clipboardLayers;
    if (!draft || items.length === 0) return;
    const pastedIds: string[] = [];
    mutateDraft((scn) => {
      let maxZ = scn.layers.reduce((m, l) => Math.max(m, l.geometry.zIndex), 0);
      for (const src of items) {
        const clone = structuredClone(src);
        clone.id = `lyr_${Math.random().toString(36).slice(2, 8)}`;
        clone.geometry.x = Math.round(clone.geometry.x + 24);
        clone.geometry.y = Math.round(clone.geometry.y + 24);
        maxZ += 1;
        clone.geometry.zIndex = maxZ;
        scn.layers.push(clone);
        pastedIds.push(clone.id);
      }
      return scn;
    });
    if (pastedIds.length > 0) {
      setSelectedLayerId(pastedIds[pastedIds.length - 1]);
      setSelectedLayerIds(pastedIds);
      onNotify(`Pasted ${pastedIds.length} layer(s).`);
    }
  };

  const handleDuplicateLayers = () => {
    if (!draft) return;
    const targets = selectedLayerIds.length > 0 ? selectedLayerIds : selectedLayerId ? [selectedLayerId] : [];
    const copied = draft.layers.filter((l) => targets.includes(l.id));
    if (copied.length > 0) handlePasteLayers(copied);
  };

  const handleDeleteSelectedLayers = () => {
    if (!draft) return;
    const targets = new Set(selectedLayerIds.length > 0 ? selectedLayerIds : selectedLayerId ? [selectedLayerId] : []);
    if (targets.size === 0) return;
    mutateDraft((scn) => {
      scn.layers = scn.layers.filter((l) => !targets.has(l.id) || Boolean(l.locked));
      return scn;
    });
    setSelectedLayerId("");
    setSelectedLayerIds([]);
    onNotify("Removed selected unlocked layer(s).");
  };

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName?.toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if ((e.key === "Delete" || e.key === "Backspace") && !e.ctrlKey && !e.metaKey) {
        e.preventDefault();
        handleDeleteSelectedLayers();
        return;
      }
      if (!(e.ctrlKey || e.metaKey)) return;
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
      } else if (k === "c") {
        e.preventDefault();
        handleCopyLayers();
      } else if (k === "v") {
        e.preventDefault();
        handlePasteLayers();
      } else if (k === "d") {
        e.preventDefault();
        handleDuplicateLayers();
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
            <label className="ce-label">Template ({templates.length})</label>
            <select className="ce-select" value={selectedTpl} onChange={(e) => setSelectedTpl(e.target.value)}>
              {templates.map((t) => (
                <option key={t.templateId} value={t.templateId}>
                  {t.category ? `[${t.category}] ` : ""}{t.name}
                </option>
              ))}
            </select>
          </div>
          <button className="ce-btn ce-btn-primary" type="button" disabled={busy} onClick={handleCreateScene}>
            + Create Scene
          </button>
          <button className="ce-btn" type="button" onClick={() => setSvgImportOpen((v) => !v)}>
            Import SVG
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

      {svgImportOpen && (
        <div className="ce-card" style={{ display: "grid", gap: 10 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
            <strong style={{ fontSize: 13 }}>Vector Import &amp; Raster-to-Vector Tracing</strong>
            <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 11 }} onClick={() => setSvgImportOpen(false)}>Close</button>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
            <div style={{ display: "grid", gap: 6 }}>
              <label className="ce-label">Paste SVG Markup (Safe defusedxml Import)</label>
              <textarea className="ce-textarea ce-mono" rows={4} value={svgImportMarkup} onChange={(e) => setSvgImportMarkup(e.target.value)} style={{ fontSize: 11 }} />
              <div style={{ display: "flex", gap: 6 }}>
                <button type="button" className="ce-btn ce-btn-primary" disabled={busy} onClick={handleImportSvg}>Import SVG Into Editable Layers</button>
                <label className="ce-btn" style={{ cursor: "pointer" }}>
                  Upload .svg File
                  <input type="file" accept=".svg,image/svg+xml" hidden onChange={async (e) => { const f = e.target.files?.[0]; if (f) setSvgImportMarkup(await f.text()); e.target.value = ""; }} />
                </label>
              </div>
            </div>
            <div style={{ display: "grid", gap: 6, alignContent: "start" }}>
              <label className="ce-label">Trace Workspace Image Into Vector Contours</label>
              <select className="ce-select" value={traceAssetId} onChange={(e) => setTraceAssetId(e.target.value)}>
                <option value="">-- Select uploaded PNG/JPEG asset --</option>
                {assets.filter((a) => a.mime_type.startsWith("image/")).map((a) => (
                  <option key={a.id} value={a.id}>{a.file_name}</option>
                ))}
              </select>
              <button type="button" className="ce-btn" disabled={busy || !traceAssetId} onClick={handleTraceAsset}>Trace Image to SVG Path Layers</button>
            </div>
          </div>
        </div>
      )}

      {draft ? (
        <StudioThreeColumnDock
          left={(
          <div className="ce-card" style={{ display: "grid", gap: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 6 }}>
              <strong style={{ fontSize: 13 }}>Layers ({draft.layers.length})</strong>
              <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleAddLayer("text")}>+ Text</button>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleAddLayer("rect")}>+ Rect</button>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleAddLayer("ellipse")}>+ Circle</button>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleAddLayer("star")}>+ Star</button>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleAddLayer("hex")}>+ Hex</button>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleAddLayer("qr")}>+ QR</button>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleAddLayer("chart")}>+ Chart</button>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleAddLayer("table")}>+ Table</button>
                <button className="ce-btn" style={{ padding: "3px 7px", fontSize: 10.5 }} type="button" onClick={() => handleSceneOp("add_page")}>+ Page</button>
              </div>
            </div>
            <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={!selectedLayerId} onClick={() => handleSceneOp("align", "left")}>Align L</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={!selectedLayerId} onClick={() => handleSceneOp("align", "center")}>Align C</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={!selectedLayerId} onClick={() => handleSceneOp("align", "right")}>Align R</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={selectedLayerIds.length < 3} onClick={() => handleSceneOp("align", "distribute_h")}>Dist H</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={selectedLayerIds.length < 2} onClick={() => handleSceneOp("group")}>Group</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={selectedLayer?.type !== "group"} onClick={() => handleSceneOp("ungroup")}>Ungroup</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={!selectedLayerId} onClick={() => handleSceneOp("reorder_z", "front")}>To Front</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={!selectedLayerId} onClick={() => handleSceneOp("reorder_z", "back")}>To Back</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={selectedLayerIds.length < 2} onClick={() => handleSceneOp("boolean_op", "union")}>Bool Union</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={selectedLayerIds.length < 2} onClick={() => handleSceneOp("boolean_op", "subtract")}>Subtract</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={selectedLayerIds.length < 2} onClick={() => handleSceneOp("boolean_op", "intersect")}>Intersect</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={selectedLayerIds.length < 2} onClick={() => handleSceneOp("boolean_op", "exclude")}>Exclude</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={!selectedLayerId} onClick={handleCopyLayers} title="Ctrl+C">Copy</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={clipboardLayers.length === 0} onClick={() => handlePasteLayers()} title="Ctrl+V">Paste</button>
              <button className="ce-btn" style={{ padding: "2px 6px", fontSize: 10.5 }} type="button" disabled={!selectedLayerId} onClick={handleDuplicateLayers} title="Ctrl+D">Duplicate</button>
              <button
                className="ce-btn"
                style={{ padding: "2px 6px", fontSize: 10.5 }}
                type="button"
                disabled={!selectedLayer}
                onClick={() => {
                  if (!selectedLayer) return;
                  const entry = {
                    id: `sym_${Math.random().toString(36).slice(2, 7)}`,
                    name: `${selectedLayer.role}_${selectedLayer.type}`,
                    layer: structuredClone(selectedLayer),
                  };
                  const next = [...symbols.slice(-11), entry];
                  setSymbols(next);
                  try {
                    localStorage.setItem(`ce_vector_symbols_${workspaceId}`, JSON.stringify(next));
                  } catch {
                    // ignore storage quota
                  }
                  onNotify(`Saved "${entry.name}" as reusable symbol.`);
                }}
              >
                + Symbol
              </button>
            </div>

            <div style={{ display: "grid", gap: 5, maxHeight: 230, overflowY: "auto" }}>
              {[...draft.layers]
                .sort((a, b) => b.geometry.zIndex - a.geometry.zIndex)
                .map((lyr) => {
                  const isSel = selectedLayerIds.includes(lyr.id) || selectedLayerId === lyr.id;
                  return (
                    <div key={lyr.id} style={{ display: "flex", gap: 4, alignItems: "center" }}>
                      <input
                        type="checkbox"
                        aria-label={`Select ${lyr.id}`}
                        checked={selectedLayerIds.includes(lyr.id)}
                        onChange={() => handleSelectLayer(lyr.id, true)}
                      />
                      <button
                        type="button"
                        className={`ce-nav-btn ${isSel ? "active" : ""}`}
                        style={{ flex: 1 }}
                        onClick={(e) => handleSelectLayer(lyr.id, e.shiftKey)}
                      >
                        <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                          {lyr.role} ({lyr.type})
                        </span>
                        <span style={{ fontSize: 10.5 }}>{lyr.visible === false ? "hidden" : `z${lyr.geometry.zIndex}`}</span>
                      </button>
                    </div>
                  );
                })}
            </div>

            {symbols.length > 0 && (
              <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10 }}>
                <strong style={{ fontSize: 12 }}>Reusable Symbols ({symbols.length})</strong>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginTop: 6 }}>
                  {symbols.map((sym) => (
                    <button
                      key={sym.id}
                      type="button"
                      className="ce-btn"
                      style={{ padding: "3px 8px", fontSize: 10.5 }}
                      onClick={() => handlePasteLayers([sym.layer])}
                      title="Insert symbol instance onto canvas"
                    >
                      + {sym.name}
                    </button>
                  ))}
                </div>
              </div>
            )}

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
                    <div style={{ display: "flex", gap: 4 }}>
                      {(["select", "pen", "freehand"] as const).map((tm) => (
                        <button
                          key={tm}
                          type="button"
                          className={toolMode === tm ? "ce-btn ce-btn-primary" : "ce-btn"}
                          style={{ padding: "3px 7px", fontSize: 10.5, textTransform: "capitalize" }}
                          onClick={() => setToolMode(tm)}
                        >
                          {tm}
                        </button>
                      ))}
                    </div>
                    <label style={{ fontSize: 11, display: "flex", alignItems: "center", gap: 4 }}>
                      <input type="checkbox" checked={snapEnabled} onChange={(e) => setSnapEnabled(e.target.checked)} />
                      Snap
                    </label>
                    <label style={{ fontSize: 11, display: "flex", alignItems: "center", gap: 4 }}>
                      <input type="checkbox" checked={snapGrid} onChange={(e) => setSnapGrid(e.target.checked)} />
                      Grid
                    </label>
                    <label style={{ fontSize: 11, display: "flex", alignItems: "center", gap: 4 }}>
                      <input type="checkbox" checked={showRulers} onChange={(e) => setShowRulers(e.target.checked)} />
                      Rulers
                    </label>
                    <div style={{ display: "flex", gap: 4, alignItems: "center" }}>
                      <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 11 }} onClick={() => setCanvasZoom((z) => Math.max(0.35, Number((z - 0.1).toFixed(2))))}>-</button>
                      <span style={{ fontSize: 11, minWidth: 34, textAlign: "center" }}>{Math.round(canvasZoom * 100)}%</span>
                      <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 11 }} onClick={() => setCanvasZoom((z) => Math.min(2.2, Number((z + 0.1).toFixed(2))))}>+</button>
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
              {draft.pages && draft.pages.length > 0 && (
                <div style={{ display: "flex", gap: 4, flexWrap: "wrap", alignItems: "center", marginLeft: "auto" }}>
                  <span style={{ color: "var(--ce-muted)" }}>Slides/Pages:</span>
                  {draft.pages.map((pg, idx) => (
                    <button
                      key={pg.id}
                      type="button"
                      className={activePageIdx === idx ? "ce-btn ce-btn-primary" : "ce-btn"}
                      style={{ padding: "3px 8px", fontSize: 10.5 }}
                      onClick={() => handleSwitchPage(idx)}
                    >
                      {pg.name}
                    </button>
                  ))}
                  {draft.pages.length > 1 && (
                    <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 10.5 }} onClick={() => handleSceneOp("delete_page")}>
                      - Del Page
                    </button>
                  )}
                  <button type="button" className="ce-btn ce-btn-primary" style={{ padding: "3px 9px", fontSize: 10.5 }} onClick={() => setPresentationOpen(true)}>
                    Present Deck
                  </button>
                </div>
              )}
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
                  selectedLayerIds={selectedLayerIds}
                  showSafeZones={showSafeZones}
                  safeInsets={safeInsets}
                  snapEnabled={snapEnabled}
                  snapGrid={snapGrid}
                  showRulers={showRulers}
                  zoom={canvasZoom}
                  onZoomChange={setCanvasZoom}
                  toolMode={toolMode}
                  resolveColor={resolveColor}
                  onSelectLayer={handleSelectLayer}
                  onCommitGeometry={handleCommitGeometry}
                  onCreatePathLayer={handleCreatePathLayer}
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
                    const fill = resolveColor(lyr.style?.fill, activeBrandDna, "#1D4ED8");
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
                <button className="ce-btn" type="button" disabled={busy} onClick={() => handleExport(["pptx"])}>
                  Export PPTX
                </button>
                <button className="ce-btn ce-btn-primary" type="button" disabled={busy} onClick={() => handleExport(["png", "jpeg", "svg", "pdf", "pptx"], true)}>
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

                <div>
                  <label className="ce-label">Layer Role</label>
                  <select
                    className="ce-select"
                    value={selectedLayer.role || "decorative"}
                    onChange={(e) =>
                      mutateDraft((scn) => {
                        const t = scn.layers.find((l) => l.id === selectedLayer.id);
                        if (t) t.role = e.target.value as SceneLayer["role"];
                        return scn;
                      })
                    }
                  >
                    {(["background_media", "hero_media", "brand_logo", "kicker", "headline", "subtext", "cta_container", "cta_text", "disclaimer", "surface", "decorative"] as const).map((r) => (
                      <option key={r} value={r}>{r}</option>
                    ))}
                  </select>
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

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, padding: 8, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)" }}>
                  <div>
                    <label className="ce-label">Fill Hex / Token</label>
                    <div style={{ display: "flex", gap: 4 }}>
                      <input
                        className="ce-input"
                        value={selectedLayer.style?.fill || "#7650D7"}
                        onChange={(e) => {
                          const v = e.target.value;
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) t.style = { ...(t.style || {}), fill: v };
                            return scn;
                          });
                        }}
                      />
                      <button type="button" className="ce-btn" style={{ padding: "4px 6px", fontSize: 10 }} onClick={handlePickEyeDropper} title="Sample Pixel">Pick</button>
                    </div>
                  </div>
                  <div>
                    <label className="ce-label">Stroke Color &amp; Width</label>
                    <div style={{ display: "flex", gap: 4 }}>
                      <input
                        className="ce-input"
                        placeholder="none or #FFF"
                        value={selectedLayer.style?.stroke || ""}
                        onChange={(e) => {
                          const v = e.target.value || null;
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) t.style = { ...(t.style || {}), stroke: v };
                            return scn;
                          });
                        }}
                      />
                      <input
                        className="ce-input"
                        type="number"
                        min={0}
                        max={24}
                        style={{ width: 52 }}
                        value={Number(selectedLayer.style?.strokeWidth || 0)}
                        onChange={(e) => {
                          const w = Number(e.target.value);
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) t.style = { ...(t.style || {}), strokeWidth: w };
                            return scn;
                          });
                        }}
                      />
                    </div>
                  </div>
                  <div>
                    <label className="ce-label">Stroke Dash</label>
                    <select
                      className="ce-select"
                      value={selectedLayer.style?.strokeDash ? selectedLayer.style.strokeDash.join(",") : ""}
                      onChange={(e) => {
                        const raw = e.target.value;
                        const dash = raw ? raw.split(",").map(Number) : undefined;
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t) t.style = { ...(t.style || {}), strokeDash: dash };
                          return scn;
                        });
                      }}
                    >
                      <option value="">Solid</option>
                      <option value="10,6">Dashed (10, 6)</option>
                      <option value="3,5">Dotted (3, 5)</option>
                      <option value="14,5,3,5">Dash-Dot</option>
                    </select>
                  </div>

                  {selectedLayer.type === "path" && (
                    <div style={{ gridColumn: "1 / -1", display: "grid", gap: 6, padding: 8, borderRadius: 8, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)" }}>
                      <strong style={{ fontSize: 11.5 }}>Vector Path &amp; Cubic Handles (d)</strong>
                      <textarea
                        className="ce-textarea ce-mono"
                        rows={3}
                        style={{ fontSize: 11 }}
                        value={selectedLayer.content?.pathData || ""}
                        onChange={(e) => {
                          const pd = e.target.value;
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) t.content = { ...(t.content || {}), pathData: pd };
                            return scn;
                          });
                        }}
                      />
                      <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                        <button
                          type="button"
                          className="ce-btn"
                          style={{ padding: "3px 8px", fontSize: 10.5 }}
                          onClick={() => {
                            const cur = (selectedLayer.content?.pathData || "").trim();
                            if (!cur) return;
                            const next = /[Zz]$/.test(cur) ? cur.replace(/\s*[Zz]$/, "") : `${cur} Z`;
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) t.content = { ...(t.content || {}), pathData: next };
                              return scn;
                            });
                          }}
                        >
                          {/[Zz]$/.test((selectedLayer.content?.pathData || "").trim()) ? "Open Path" : "Close Path (Z)"}
                        </button>
                        <button
                          type="button"
                          className="ce-btn"
                          style={{ padding: "3px 8px", fontSize: 10.5 }}
                          onClick={() => {
                            const cur = (selectedLayer.content?.pathData || "").trim();
                            const pts = Array.from(cur.matchAll(/[ML]\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)/gi)).map((m) => ({
                              x: Number(m[1]),
                              y: Number(m[2]),
                            }));
                            if (pts.length < 3) return;
                            const kept = pts.filter((_, i) => i === 0 || i === pts.length - 1 || i % 2 === 0);
                            const closed = /[Zz]$/.test(cur);
                            const simplified = kept.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ") + (closed ? " Z" : "");
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) t.content = { ...(t.content || {}), pathData: simplified };
                              return scn;
                            });
                            onNotify(`Simplified path from ${pts.length} to ${kept.length} anchors.`);
                          }}
                        >
                          Simplify Path
                        </button>
                        <button
                          type="button"
                          className="ce-btn"
                          style={{ padding: "3px 8px", fontSize: 10.5 }}
                          onClick={() => {
                            const cur = (selectedLayer.content?.pathData || "").trim();
                            const pts = Array.from(cur.matchAll(/[ML]\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)/gi)).map((m) => ({
                              x: Number(m[1]),
                              y: Number(m[2]),
                            }));
                            if (pts.length < 2) return;
                            const closed = /[Zz]$/.test(cur);
                            const cmds: string[] = [`M ${pts[0].x.toFixed(1)} ${pts[0].y.toFixed(1)}`];
                            for (let i = 1; i < pts.length; i += 1) {
                              const prev = pts[i - 1];
                              const p = pts[i];
                              const c1x = prev.x + (p.x - prev.x) * 0.33;
                              const c1y = prev.y + (p.y - prev.y) * 0.15;
                              const c2x = prev.x + (p.x - prev.x) * 0.67;
                              const c2y = p.y - (p.y - prev.y) * 0.15;
                              cmds.push(`C ${c1x.toFixed(1)} ${c1y.toFixed(1)} ${c2x.toFixed(1)} ${c2y.toFixed(1)} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`);
                            }
                            const next = cmds.join(" ") + (closed ? " Z" : "");
                            mutateDraft((scn) => {
                              const t = scn.layers.find((l) => l.id === selectedLayer.id);
                              if (t) t.content = { ...(t.content || {}), pathData: next };
                              return scn;
                            });
                            onNotify("Converted line segments to cubic Bezier handles (C).");
                          }}
                        >
                          To Cubic (C)
                        </button>
                      </div>
                    </div>
                  )}

                  <div>
                    <label className="ce-label">Corner Radius</label>
                    <input
                      className="ce-input"
                      type="number"
                      min={0}
                      max={120}
                      value={Number(selectedLayer.style?.cornerRadius ?? 8)}
                      onChange={(e) => {
                        const cr = Number(e.target.value);
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t) t.style = { ...(t.style || {}), cornerRadius: cr };
                          return scn;
                        });
                      }}
                    />
                  </div>
                  <div>
                    <label className="ce-label">Blend Mode</label>
                    <select
                      className="ce-select"
                      value={selectedLayer.style?.blendMode || "normal"}
                      onChange={(e) => {
                        const bm = e.target.value as NonNullable<SceneLayer["style"]>["blendMode"];
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t) t.style = { ...(t.style || {}), blendMode: bm };
                          return scn;
                        });
                      }}
                    >
                      <option value="normal">Normal</option>
                      <option value="multiply">Multiply</option>
                      <option value="screen">Screen</option>
                      <option value="overlay">Overlay</option>
                      <option value="darken">Darken</option>
                      <option value="lighten">Lighten</option>
                    </select>
                  </div>
                </div>

                {selectedLayer.type === "qr" && (
                  <div>
                    <label className="ce-label">QR Payload URL / Text</label>
                    <input
                      className="ce-input"
                      value={selectedLayer.content?.qrPayload || ""}
                      onChange={(e) => {
                        const val = e.target.value;
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t) t.content = { ...(t.content || {}), qrPayload: val };
                          return scn;
                        });
                      }}
                    />
                  </div>
                )}

                {selectedLayer.type === "chart" && selectedLayer.content?.chartSpec && (
                  <div style={{ display: "grid", gap: 6, padding: 8, borderRadius: 8, background: "var(--ce-elevated)" }}>
                    <label className="ce-label">Chart Type &amp; Data</label>
                    <select
                      className="ce-select"
                      value={selectedLayer.content.chartSpec.kind}
                      onChange={(e) => {
                        const kind = e.target.value as "bar" | "line" | "pie";
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t && t.content?.chartSpec) t.content.chartSpec.kind = kind;
                          return scn;
                        });
                      }}
                    >
                      <option value="bar">Bar Chart</option>
                      <option value="line">Line Chart</option>
                      <option value="pie">Pie Chart</option>
                    </select>
                    <input
                      className="ce-input"
                      placeholder="Labels CSV (Q1, Q2, Q3)"
                      value={(selectedLayer.content.chartSpec.labels || []).join(", ")}
                      onChange={(e) => {
                        const labels = e.target.value.split(",").map((s) => s.trim()).filter(Boolean);
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t && t.content?.chartSpec) t.content.chartSpec.labels = labels;
                          return scn;
                        });
                      }}
                    />
                    <input
                      className="ce-input"
                      placeholder="Values CSV (30, 50, 80)"
                      value={(selectedLayer.content.chartSpec.values || []).join(", ")}
                      onChange={(e) => {
                        const values = e.target.value.split(",").map((s) => Number(s.trim())).filter((n) => Number.isFinite(n));
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t && t.content?.chartSpec) t.content.chartSpec.values = values;
                          return scn;
                        });
                      }}
                    />
                  </div>
                )}

                {selectedLayer.type === "table" && selectedLayer.content?.tableData && (
                  <div style={{ display: "grid", gap: 6, padding: 8, borderRadius: 8, background: "var(--ce-elevated)" }}>
                    <label className="ce-label">Table Headers (CSV)</label>
                    <input
                      className="ce-input"
                      value={(selectedLayer.content.tableData.headers || []).join(", ")}
                      onChange={(e) => {
                        const headers = e.target.value.split(",").map((s) => s.trim());
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t && t.content?.tableData) t.content.tableData.headers = headers;
                          return scn;
                        });
                      }}
                    />
                    <label className="ce-label">Rows (One line per row, comma-separated)</label>
                    <textarea
                      className="ce-textarea ce-mono"
                      rows={3}
                      style={{ fontSize: 11 }}
                      value={(selectedLayer.content.tableData.rows || []).map((r) => r.join(", ")).join("\n")}
                      onChange={(e) => {
                        const rows = e.target.value.split("\n").filter((l) => l.trim()).map((l) => l.split(",").map((c) => c.trim()));
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t && t.content?.tableData) t.content.tableData.rows = rows;
                          return scn;
                        });
                      }}
                    />
                  </div>
                )}

                {selectedLayer.type === "path" && (
                  <div style={{ display: "grid", gap: 6, padding: 8, borderRadius: 8, background: "var(--ce-elevated)" }}>
                    <label className="ce-label">Text On Path (Optional SVG Curve Label)</label>
                    <input
                      className="ce-input"
                      placeholder="Curved text label..."
                      value={selectedLayer.content?.textOnPath || ""}
                      onChange={(e) => {
                        const v = e.target.value || null;
                        mutateDraft((scn) => {
                          const t = scn.layers.find((l) => l.id === selectedLayer.id);
                          if (t) t.content = { ...(t.content || {}), textOnPath: v };
                          return scn;
                        });
                      }}
                    />
                  </div>
                )}

                {draft?.pages && draft.pages[activePageIdx] && (
                  <div style={{ padding: 8, borderRadius: 8, background: "var(--ce-elevated)", display: "grid", gap: 4 }}>
                    <label className="ce-label">Slide Speaker Notes ({draft.pages[activePageIdx].name})</label>
                    <textarea
                      className="ce-textarea"
                      rows={2}
                      placeholder="Presenter notes exported directly into PPTX..."
                      value={draft.pages[activePageIdx].notes || ""}
                      onChange={(e) => {
                        const notes = e.target.value;
                        mutateDraft((scn) => {
                          if (scn.pages && scn.pages[activePageIdx]) {
                            scn.pages[activePageIdx].notes = notes;
                          }
                          return scn;
                        });
                      }}
                    />
                  </div>
                )}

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

              <div style={{ borderTop: "1px solid var(--ce-border)", paddingTop: 10, display: "grid", gap: 8 }}>
                <strong style={{ fontSize: 12 }}>WCAG Palette Harmony Generator</strong>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  <input className="ce-input" style={{ width: 92, padding: "4px 6px", fontSize: 11 }} value={harmonyBase} onChange={(e) => setHarmonyBase(e.target.value)} />
                  <select className="ce-select" style={{ flex: 1, fontSize: 11 }} value={harmonyScheme} onChange={(e) => setHarmonyScheme(e.target.value as "analogous" | "complementary" | "triadic" | "monochrome")}>
                    <option value="triadic">Triadic</option>
                    <option value="complementary">Complementary</option>
                    <option value="analogous">Analogous</option>
                    <option value="monochrome">Monochrome</option>
                  </select>
                  <button type="button" className="ce-btn" style={{ fontSize: 11 }} onClick={handleGeneratePalette}>Generate</button>
                </div>
                {harmonySwatches.length > 0 && (
                  <div style={{ display: "flex", gap: 6 }}>
                    {harmonySwatches.map((sw, i) => (
                      <button
                        key={i}
                        type="button"
                        onClick={() => {
                          if (!selectedLayer) return;
                          mutateDraft((scn) => {
                            const t = scn.layers.find((l) => l.id === selectedLayer.id);
                            if (t) t.style = { ...(t.style || {}), fill: sw.hex };
                            return scn;
                          });
                        }}
                        style={{ flex: 1, padding: 6, borderRadius: 6, border: "1px solid var(--ce-border)", background: sw.hex, color: sw.best_text, fontSize: 10, cursor: "pointer" }}
                        title={`Click to apply ${sw.hex} (WCAG dark contrast ${sw.contrast_on_dark}:1)`}
                      >
                        {sw.hex}
                      </button>
                    ))}
                  </div>
                )}
              </div>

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
                onSelectLayer={handleSelectLayer}
                onCommitGeometry={handleCommitGeometry}
              />
            </div>
          </div>
        </div>
      )}

      {presentationOpen && draft && draft.pages && draft.pages.length > 0 && (
        <div className="ce-modal-backdrop" onClick={() => setPresentationOpen(false)}>
          <div className="ce-modal-card" style={{ width: "min(1020px, 96vw)", display: "grid", gap: 12 }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong className="ce-serif" style={{ fontSize: 18 }}>
                Presentation Playback — Slide {activePageIdx + 1} / {draft.pages.length}: {draft.pages[activePageIdx]?.name}
              </strong>
              <div style={{ display: "flex", gap: 6 }}>
                <button type="button" className="ce-btn" disabled={activePageIdx <= 0} onClick={() => handleSwitchPage(activePageIdx - 1)}>Prev</button>
                <button type="button" className="ce-btn" disabled={activePageIdx >= draft.pages.length - 1} onClick={() => handleSwitchPage(activePageIdx + 1)}>Next</button>
                <button type="button" className="ce-btn ce-btn-primary" onClick={() => setPresentationOpen(false)}>Exit Show</button>
              </div>
            </div>
            <div style={{ background: "#111110", borderRadius: 10, padding: 16, display: "grid", placeItems: "center" }}>
              <KonvaSceneStage
                draft={draft}
                activeBrandDna={activeBrandDna}
                selectedLayerId=""
                showSafeZones={false}
                snapEnabled={false}
                snapGrid={false}
                zoom={Math.min(1.0, 500 / draft.canvas.height)}
                resolveColor={resolveColor}
                onSelectLayer={() => undefined}
                onCommitGeometry={() => undefined}
              />
            </div>
            {draft.pages[activePageIdx]?.notes && (
              <div style={{ padding: 10, borderRadius: 8, background: "var(--ce-elevated)", fontSize: 12.5 }}>
                <strong>Speaker Notes:</strong> {draft.pages[activePageIdx].notes}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
