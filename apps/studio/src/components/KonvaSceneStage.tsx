/**
 * Creator Engine — Interactive HTML5 Canvas Stage (`konva@10.14.0` MIT)
 * + Smart Object/Grid Snapping, Vector Path / Pen / Freehand Drawing,
 * Multi-Select, Rulers, Infinite Pan/Wheel-Zoom, Charts, Tables & QR Codes.
 */

import React, { useEffect, useMemo, useRef, useState } from "react";
import Konva from "konva";
import { loadPerformanceSettings } from "../utils/performanceSettings";
import {
  calculateSceneSnap,
  type SceneGraphV1,
  type SceneLayer,
  type SmartGuideLine,
} from "@creator-engine/scene-engine";
import type { BrandDNAV1 } from "@creator-engine/brand-engine";
import type { CreatorEngineClient } from "@creator-engine/sdk";

export type CanvasToolMode = "select" | "pen" | "freehand";

interface Props {
  client?: CreatorEngineClient;
  draft: SceneGraphV1;
  activeBrandDna?: BrandDNAV1;
  selectedLayerId: string;
  selectedLayerIds?: string[];
  showSafeZones: boolean;
  safeInsets?: { top: number; bottom: number; left: number; right: number } | null;
  snapEnabled: boolean;
  snapGrid: boolean;
  showRulers?: boolean;
  zoom: number;
  onZoomChange?: (nextZoom: number) => void;
  toolMode?: CanvasToolMode;
  fontRevision?: number;
  resolveColor: (token: string | undefined, brand?: BrandDNAV1, fallback?: string) => string;
  onSelectLayer: (layerId: string, additive?: boolean) => void;
  onCommitGeometry: (layerId: string, geometry: SceneLayer["geometry"]) => void;
  onCreatePathLayer?: (pathData: string, bounds: { x: number; y: number; width: number; height: number }) => void;
}

function normalizePointsToPath(pts: Array<{ x: number; y: number }>, close = false): { d: string; x: number; y: number; width: number; height: number } | null {
  if (pts.length < 2) return null;
  const xs = pts.map((p) => p.x);
  const ys = pts.map((p) => p.y);
  const minX = Math.min(...xs);
  const minY = Math.min(...ys);
  const maxX = Math.max(...xs);
  const maxY = Math.max(...ys);
  const width = Math.max(12, maxX - minX);
  const height = Math.max(12, maxY - minY);
  const cmds = pts.map((p, idx) => `${idx === 0 ? "M" : "L"} ${(p.x - minX).toFixed(1)} ${(p.y - minY).toFixed(1)}`);
  if (close) cmds.push("Z");
  return { d: cmds.join(" "), x: Math.round(minX), y: Math.round(minY), width: Math.round(width), height: Math.round(height) };
}

export function KonvaSceneStage({
  client,
  draft,
  activeBrandDna,
  selectedLayerId,
  selectedLayerIds,
  showSafeZones,
  safeInsets,
  snapEnabled,
  snapGrid,
  showRulers = false,
  zoom,
  onZoomChange,
  toolMode = "select",
  fontRevision,
  resolveColor,
  onSelectLayer,
  onCommitGeometry,
  onCreatePathLayer,
}: Props): React.ReactElement {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const stageRef = useRef<Konva.Stage | null>(null);
  const mainLayerRef = useRef<Konva.Layer | null>(null);
  const guideLayerRef = useRef<Konva.Layer | null>(null);
  const transformerRef = useRef<Konva.Transformer | null>(null);
  const [guides, setGuides] = useState<SmartGuideLine[]>([]);
  const [panOffset, setPanOffset] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const [penPoints, setPenPoints] = useState<Array<{ x: number; y: number }>>([]);
  const freehandRef = useRef<Array<{ x: number; y: number }>>([]);
  const drawingRef = useRef(false);
  const imgCacheRef = useRef<Map<string, HTMLImageElement | "loading" | "error">>(new Map());
  const objectUrlsRef = useRef<string[]>([]);
  const [imgTick, setImgTick] = useState(0);

  useEffect(() => {
    return () => {
      objectUrlsRef.current.forEach((u) => URL.revokeObjectURL(u));
      objectUrlsRef.current = [];
    };
  }, []);
  const panningRef = useRef<{ active: boolean; startX: number; startY: number; origX: number; origY: number }>({
    active: false,
    startX: 0,
    startY: 0,
    origX: 0,
    origY: 0,
  });

  const baseScale = useMemo(() => {
    const maxW = 540;
    const maxH = 440;
    return Math.min(maxW / Math.max(1, draft.canvas.width), maxH / Math.max(1, draft.canvas.height));
  }, [draft.canvas.width, draft.canvas.height]);

  const effectiveScale = baseScale * zoom;
  const stageWidth = Math.max(220, Math.round(draft.canvas.width * effectiveScale));
  const stageHeight = Math.max(220, Math.round(draft.canvas.height * effectiveScale));

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    // Cap pixelRatio on 8 GB / Intel UHD 620 hardware to cut framebuffer memory & paint time
    const perfInit = loadPerformanceSettings();
    Konva.pixelRatio = perfInit.lowSpecMode || perfInit.previewQuality === "low" ? 1 : Math.min(2, window.devicePixelRatio || 1);

    const stage = new Konva.Stage({
      container,
      width: stageWidth,
      height: stageHeight,
      scaleX: effectiveScale,
      scaleY: effectiveScale,
      x: panOffset.x,
      y: panOffset.y,
    });

    const mainLayer = new Konva.Layer();
    const guideLayer = new Konva.Layer({ listening: false });
    const transformer = new Konva.Transformer({
      rotateEnabled: true,
      keepRatio: false,
      borderStroke: "#FF4A1F",
      borderStrokeWidth: 2,
      anchorStroke: "#FF4A1F",
      anchorFill: "#14110F",
      anchorSize: 9,
      boundBoxFunc: (oldBox, newBox) => (newBox.width < 12 || newBox.height < 12 ? oldBox : newBox),
    });

    stage.add(mainLayer);
    stage.add(guideLayer);
    mainLayer.add(transformer);

    stageRef.current = stage;
    mainLayerRef.current = mainLayer;
    guideLayerRef.current = guideLayer;
    transformerRef.current = transformer;

    const onPerfChange = () => {
      const perf = loadPerformanceSettings();
      Konva.pixelRatio = perf.lowSpecMode || perf.previewQuality === "low" ? 1 : Math.min(2, window.devicePixelRatio || 1);
      stage.batchDraw();
    };
    window.addEventListener("ce:perf-settings-changed", onPerfChange);

    return () => {
      window.removeEventListener("ce:perf-settings-changed", onPerfChange);
      stage.destroy();
      stageRef.current = null;
      mainLayerRef.current = null;
      guideLayerRef.current = null;
      transformerRef.current = null;
    };
  }, []);

  // Fast in-place viewport zoom & pan update without destroying canvas stage or layer nodes
  useEffect(() => {
    const stage = stageRef.current;
    if (!stage) return;
    stage.width(stageWidth);
    stage.height(stageHeight);
    stage.scale({ x: effectiveScale, y: effectiveScale });
    stage.position({ x: panOffset.x, y: panOffset.y });
    stage.batchDraw();
  }, [stageWidth, stageHeight, effectiveScale, panOffset.x, panOffset.y]);

  useEffect(() => {
    const stage = stageRef.current;
    const mainLayer = mainLayerRef.current;
    const guideLayer = guideLayerRef.current;
    const transformer = transformerRef.current;
    if (!stage || !mainLayer || !guideLayer || !transformer) return;

    mainLayer.getChildren().forEach((child) => {
      if (child !== transformer) child.destroy();
    });
    guideLayer.destroyChildren();

    const bgRect = new Konva.Rect({
      x: 0,
      y: 0,
      width: draft.canvas.width,
      height: draft.canvas.height,
      fill: resolveColor(draft.canvas.background.value, activeBrandDna, "#14110F"),
      name: "ce-canvas-bg",
    });
    bgRect.on("click tap", () => {
      if (toolMode === "select") onSelectLayer("", false);
    });
    mainLayer.add(bgRect);

    // Optional canvas grid overlay
    if (snapGrid || draft.canvas.gridEnabled) {
      const step = draft.canvas.gridSize || 48;
      for (let gx = step; gx < draft.canvas.width; gx += step) {
        guideLayer.add(
          new Konva.Line({ points: [gx, 0, gx, draft.canvas.height], stroke: "rgba(138, 123, 107,0.18)", strokeWidth: 1, listening: false })
        );
      }
      for (let gy = step; gy < draft.canvas.height; gy += step) {
        guideLayer.add(
          new Konva.Line({ points: [0, gy, draft.canvas.width, gy], stroke: "rgba(138, 123, 107,0.18)", strokeWidth: 1, listening: false })
        );
      }
    }

    const activeMulti = new Set(selectedLayerIds && selectedLayerIds.length ? selectedLayerIds : selectedLayerId ? [selectedLayerId] : []);
    const visibleLayers = [...draft.layers]
      .filter((l) => l.visible !== false && l.type !== "group")
      .sort((a, b) => a.geometry.zIndex - b.geometry.zIndex);

    const selectedNodes: Konva.Node[] = [];

    for (const lyr of visibleLayers) {
      const g = lyr.geometry;
      const fill = lyr.style?.fill === "none" ? "transparent" : resolveColor(lyr.style?.fill, activeBrandDna, "#FF4A1F");
      const stroke = lyr.style?.stroke && lyr.style.stroke !== "none" ? resolveColor(lyr.style.stroke, activeBrandDna, "#FFFFFF") : undefined;
      const strokeWidth = lyr.style?.strokeWidth || 0;
      const shEnabled = Boolean(lyr.style?.shadow?.enabled);
      const shadowProps = shEnabled
        ? {
            shadowColor: resolveColor(lyr.style?.shadow?.color, activeBrandDna, "#000000"),
            shadowBlur: lyr.style?.shadow?.blur ?? 12,
            shadowOffsetX: lyr.style?.shadow?.offsetX ?? 0,
            shadowOffsetY: lyr.style?.shadow?.offsetY ?? 6,
            shadowOpacity: 0.45,
          }
        : {};
      const otherLayers = visibleLayers.filter((o) => o.id !== lyr.id);
      const canDrag = !lyr.locked && toolMode === "select";

      let node: Konva.Group | Konva.Shape;
      if (lyr.type === "ellipse") {
        node = new Konva.Ellipse({
          id: lyr.id,
          x: g.x + g.width / 2,
          y: g.y + g.height / 2,
          radiusX: Math.max(8, g.width / 2),
          radiusY: Math.max(8, g.height / 2),
          fill,
          stroke,
          strokeWidth,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: canDrag,
          ...shadowProps,
        });
      } else if (lyr.type === "path" && lyr.content?.pathData) {
        const group = new Konva.Group({
          id: lyr.id,
          x: g.x,
          y: g.y,
          width: g.width,
          height: g.height,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: canDrag,
        });
        group.add(
          new Konva.Path({
            x: 0,
            y: 0,
            data: lyr.content.pathData,
            fill,
            stroke,
            strokeWidth,
            dash: lyr.style?.strokeDash || undefined,
            ...shadowProps,
          })
        );
        if (lyr.content.textOnPath) {
          group.add(
            new Konva.Text({
              x: 12,
              y: Math.max(6, g.height * 0.4),
              width: Math.max(40, g.width - 24),
              text: lyr.content.textOnPath,
              fill: resolveColor("$dna.color.text_primary", activeBrandDna, "#F4EEE3"),
              fontSize: lyr.style?.fontSize || 22,
              fontStyle: "bold",
              align: "center",
              listening: false,
            })
          );
        }
        node = group;
      } else if (lyr.type === "text") {
        const weightNum = Number(lyr.style?.fontWeight || 700);
        const weightToken = weightNum >= 600 ? "bold" : "normal";
        const italicToken = lyr.style?.fontStyle === "italic" ? "italic" : "";
        const konvaFontStyle = [italicToken, weightToken].filter(Boolean).join(" ") || "normal";
        const family =
          lyr.style?.fontFamily && !lyr.style.fontFamily.startsWith("$")
            ? `"${lyr.style.fontFamily}", Inter, system-ui, sans-serif`
            : "Inter, system-ui, sans-serif";
        node = new Konva.Text({
          id: lyr.id,
          x: g.x,
          y: g.y,
          width: g.width,
          height: g.height,
          text: lyr.content?.text || "Text Layer",
          fontFamily: family,
          fontSize: lyr.style?.fontSize || 32,
          fontStyle: konvaFontStyle,
          letterSpacing: lyr.style?.letterSpacing || 0,
          align: lyr.style?.align || (lyr.style?.textDirection === "rtl" ? "right" : "left"),
          lineHeight: lyr.style?.lineHeight || 1.2,
          fill,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: canDrag,
          ...shadowProps,
        });
      } else if (lyr.type === "qr") {
        const group = new Konva.Group({
          id: lyr.id,
          x: g.x,
          y: g.y,
          width: g.width,
          height: g.height,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: canDrag,
        });
        group.add(new Konva.Rect({ x: 0, y: 0, width: g.width, height: g.height, cornerRadius: 8, fill: "#FFFFFF" }));
        // Deterministic decorative QR matrix visual proxy matching real server export
        const nCell = 7;
        const step = Math.min(g.width, g.height) / (nCell + 2);
        for (let r = 0; r < nCell; r++) {
          for (let c = 0; c < nCell; c++) {
            const isFinder = (r < 2 && c < 2) || (r < 2 && c >= nCell - 2) || (r >= nCell - 2 && c < 2);
            if (isFinder || (r + c * 3) % 2 === 0) {
              group.add(new Konva.Rect({ x: (c + 1) * step, y: (r + 1) * step, width: step * 0.85, height: step * 0.85, fill: "#14110F", listening: false }));
            }
          }
        }
        node = group;
      } else if (lyr.type === "chart" && lyr.content?.chartSpec) {
        const spec = lyr.content.chartSpec;
        const group = new Konva.Group({
          id: lyr.id,
          x: g.x,
          y: g.y,
          width: g.width,
          height: g.height,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: canDrag,
        });
        group.add(new Konva.Rect({ x: 0, y: 0, width: g.width, height: g.height, cornerRadius: 12, fill: resolveColor("$dna.color.surface", activeBrandDna, "#211B16"), stroke: stroke || "#3A322A", strokeWidth: 1 }));
        if (spec.title) {
          group.add(new Konva.Text({ x: 16, y: 12, text: spec.title, fill: resolveColor("$dna.color.text_primary", activeBrandDna, "#F4EEE3"), fontSize: 16, fontStyle: "bold", listening: false }));
        }
        const vals = spec.values?.length ? spec.values : [20, 48, 36, 75];
        const maxV = Math.max(...vals.map((v) => Math.abs(v)), 1);
        const plotW = Math.max(30, g.width - 48);
        const plotH = Math.max(30, g.height - 72);
        const slot = plotW / vals.length;
        const barCol = resolveColor(lyr.style?.fill || "$dna.color.accent", activeBrandDna, "#E7DCC8");
        vals.forEach((v, idx) => {
          const bh = Math.max(6, (Math.max(0, v) / maxV) * plotH);
          group.add(
            new Konva.Rect({
              x: 24 + idx * slot + slot * 0.2,
              y: 44 + plotH - bh,
              width: Math.max(8, slot * 0.6),
              height: bh,
              cornerRadius: 4,
              fill: barCol,
              listening: false,
            })
          );
        });
        node = group;
      } else if (lyr.type === "table" && lyr.content?.tableData) {
        const td = lyr.content.tableData;
        const rows = [...(td.headers?.length ? [td.headers] : []), ...(td.rows || [])];
        const group = new Konva.Group({
          id: lyr.id,
          x: g.x,
          y: g.y,
          width: g.width,
          height: g.height,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: canDrag,
        });
        const rCount = Math.max(1, rows.length);
        const cCount = Math.max(1, td.headers?.length || td.rows?.[0]?.length || 1);
        const cw = g.width / cCount;
        const rh = g.height / rCount;
        const hdrBg = resolveColor(td.headerBg || "$dna.color.primary", activeBrandDna, "#B44A22");
        rows.forEach((r, ri) => {
          const isHdr = ri === 0 && Boolean(td.headers?.length);
          group.add(new Konva.Rect({ x: 0, y: ri * rh, width: g.width, height: rh, fill: isHdr ? hdrBg : ri % 2 === 1 ? "#211B16" : "#2A231C", stroke: "#3A322A", strokeWidth: 1, listening: false }));
          for (let ci = 0; ci < cCount; ci++) {
            group.add(new Konva.Text({ x: ci * cw + 10, y: ri * rh + Math.max(6, rh * 0.35), width: Math.max(16, cw - 16), text: String(r[ci] ?? ""), fill: "#F4EEE3", fontSize: 13, fontStyle: isHdr ? "bold" : "normal", listening: false }));
          }
        });
        node = group;
      } else if (lyr.type === "image" || lyr.type === "logo_slot") {
        const rawAsset = lyr.content?.assetId || "";
        const cleanAssetId = rawAsset.replace(/^asset:\/\//, "");
        let loadedImg: HTMLImageElement | null = null;
        if (cleanAssetId && client) {
          const cached = imgCacheRef.current.get(cleanAssetId);
          if (cached && cached !== "loading" && cached !== "error") {
            loadedImg = cached;
          } else if (!cached) {
            imgCacheRef.current.set(cleanAssetId, "loading");
            client
              .fetchBinary(`/media/${encodeURIComponent(cleanAssetId)}/stream`)
              .then((blob: Blob) => {
                const url = URL.createObjectURL(blob);
                objectUrlsRef.current.push(url);
                const img = new Image();
                img.onload = () => {
                  imgCacheRef.current.set(cleanAssetId, img);
                  setImgTick((t) => t + 1);
                };
                img.onerror = () => {
                  imgCacheRef.current.set(cleanAssetId, "error");
                };
                img.src = url;
              })
              .catch(() => {
                imgCacheRef.current.set(cleanAssetId, "error");
              });
          }
        }
        const isCircle = lyr.style?.clipMask === "circle";
        const group = new Konva.Group({
          id: lyr.id,
          x: g.x,
          y: g.y,
          width: g.width,
          height: g.height,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: canDrag,
          clipFunc: isCircle
            ? (ctx) => {
                const r = Math.min(g.width, g.height) / 2;
                ctx.arc(g.width / 2, g.height / 2, r, 0, Math.PI * 2, false);
              }
            : undefined,
        });
        group.add(
          new Konva.Rect({
            x: 0,
            y: 0,
            width: g.width,
            height: g.height,
            cornerRadius: isCircle ? Math.min(g.width, g.height) / 2 : lyr.style?.cornerRadius ?? 10,
            fill: resolveColor(lyr.style?.fill || "$dna.color.surface", activeBrandDna, "#2A231C"),
            stroke: stroke || (loadedImg ? undefined : "rgba(138, 123, 107,0.45)"),
            strokeWidth: stroke ? strokeWidth : loadedImg ? 0 : 2,
            dash: loadedImg ? undefined : [8, 6],
            ...shadowProps,
          })
        );
        if (loadedImg && loadedImg.naturalWidth > 0 && loadedImg.naturalHeight > 0) {
          const fitMode = lyr.content?.fit || "cover";
          let crop: { x: number; y: number; width: number; height: number } | undefined;
          let drawW = g.width;
          let drawH = g.height;
          let drawX = 0;
          let drawY = 0;
          const imgRatio = loadedImg.naturalWidth / loadedImg.naturalHeight;
          const boxRatio = g.width / Math.max(1, g.height);
          if (fitMode === "contain") {
            if (imgRatio > boxRatio) {
              drawW = g.width;
              drawH = g.width / imgRatio;
              drawY = (g.height - drawH) / 2;
            } else {
              drawH = g.height;
              drawW = g.height * imgRatio;
              drawX = (g.width - drawW) / 2;
            }
          } else if (fitMode === "cover") {
            if (imgRatio > boxRatio) {
              const cw = loadedImg.naturalHeight * boxRatio;
              crop = { x: (loadedImg.naturalWidth - cw) / 2, y: 0, width: cw, height: loadedImg.naturalHeight };
            } else {
              const ch = loadedImg.naturalWidth / boxRatio;
              crop = { x: 0, y: (loadedImg.naturalHeight - ch) / 2, width: loadedImg.naturalWidth, height: ch };
            }
          }
          group.add(
            new Konva.Image({
              x: drawX,
              y: drawY,
              width: drawW,
              height: drawH,
              image: loadedImg,
              crop,
              cornerRadius: isCircle ? Math.min(drawW, drawH) / 2 : lyr.style?.cornerRadius ?? 10,
              listening: false,
            })
          );
        } else {
          group.add(
            new Konva.Text({
              x: 10,
              y: g.height / 2 - 10,
              width: Math.max(24, g.width - 20),
              text: cleanAssetId ? `Loading ${lyr.type}...` : lyr.type === "logo_slot" ? "LOGO SLOT" : "IMAGE SLOT",
              fill: "#A89B8A",
              fontSize: 16,
              fontStyle: "bold",
              align: "center",
              listening: false,
            })
          );
        }
        node = group;
      } else {
        const grad = (lyr.style as Record<string, unknown> | undefined)?.gradient as
          | { start?: string; end?: string; stops?: string[] }
          | undefined;
        const gradC1 = grad?.stops?.[0] || grad?.start;
        const gradC2 = grad?.stops?.[1] || grad?.end;
        const gradProps =
          gradC1 && gradC2
            ? {
                fillLinearGradientStartPoint: { x: 0, y: 0 },
                fillLinearGradientEndPoint: { x: g.width, y: g.height },
                fillLinearGradientColorStops: [
                  0,
                  resolveColor(gradC1, activeBrandDna, "#FF4A1F"),
                  1,
                  resolveColor(gradC2, activeBrandDna, "#E7DCC8"),
                ],
              }
            : { fill };
        const group = new Konva.Group({
          id: lyr.id,
          x: g.x,
          y: g.y,
          width: g.width,
          height: g.height,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: canDrag,
        });
        group.add(
          new Konva.Rect({
            x: 0,
            y: 0,
            width: g.width,
            height: g.height,
            cornerRadius: lyr.style?.cornerRadius ?? (lyr.role === "cta_container" ? 14 : 8),
            ...gradProps,
            stroke,
            strokeWidth,
            dash: lyr.style?.strokeDash || undefined,
            ...shadowProps,
          })
        );
        if (lyr.content?.text) {
          group.add(
            new Konva.Text({
              x: 12,
              y: g.height / 2 - 12,
              width: Math.max(24, g.width - 24),
              text: lyr.content.text,
              fill: resolveColor("$dna.color.text_primary", activeBrandDna, "#F4EEE3"),
              fontSize: 22,
              fontStyle: "bold",
              align: "center",
              listening: false,
            })
          );
        }
        node = group;
      }

      const evtNode: Konva.Node = node;
      evtNode.on("click tap", (evt) => {
        evt.cancelBubble = true;
        if (toolMode === "select") {
          onSelectLayer(lyr.id, Boolean(evt.evt.shiftKey));
        }
      });

      evtNode.on("dragmove", () => {
        if (!snapEnabled) return;
        const nx = lyr.type === "ellipse" ? evtNode.x() - g.width / 2 : evtNode.x();
        const ny = lyr.type === "ellipse" ? evtNode.y() - g.height / 2 : evtNode.y();
        const snapped = calculateSceneSnap(
          { x: nx, y: ny, width: g.width, height: g.height },
          otherLayers,
          draft.canvas.width,
          draft.canvas.height,
          { snapToObjects: true, snapToGrid: snapGrid, gridSize: draft.canvas.gridSize || 24, threshold: 12 }
        );
        if (lyr.type === "ellipse") {
          evtNode.x(snapped.x + g.width / 2);
          evtNode.y(snapped.y + g.height / 2);
        } else {
          evtNode.x(snapped.x);
          evtNode.y(snapped.y);
        }
        setGuides(snapped.guides);
      });

      evtNode.on("dragend", () => {
        setGuides([]);
        const nx = lyr.type === "ellipse" ? Math.round(evtNode.x() - g.width / 2) : Math.round(evtNode.x());
        const ny = lyr.type === "ellipse" ? Math.round(evtNode.y() - g.height / 2) : Math.round(evtNode.y());
        onCommitGeometry(lyr.id, { ...g, x: nx, y: ny });
      });

      evtNode.on("transformend", () => {
        const sx = evtNode.scaleX();
        const sy = evtNode.scaleY();
        evtNode.scaleX(1);
        evtNode.scaleY(1);
        const newW = Math.max(16, Math.round(g.width * sx));
        const newH = Math.max(16, Math.round(g.height * sy));
        const nx = lyr.type === "ellipse" ? Math.round(evtNode.x() - newW / 2) : Math.round(evtNode.x());
        const ny = lyr.type === "ellipse" ? Math.round(evtNode.y() - newH / 2) : Math.round(evtNode.y());
        onCommitGeometry(lyr.id, {
          ...g,
          x: nx,
          y: ny,
          width: newW,
          height: newH,
          rotation: Math.round(evtNode.rotation()),
        });
      });

      mainLayer.add(node);
      if (activeMulti.has(lyr.id) && !lyr.locked && toolMode === "select") {
        selectedNodes.push(node);
      }
    }

    if (selectedNodes.length) {
      transformer.nodes(selectedNodes);
      transformer.moveToTop();
    } else {
      transformer.nodes([]);
    }

    if (showSafeZones && safeInsets) {
      guideLayer.add(
        new Konva.Rect({
          x: safeInsets.left,
          y: safeInsets.top,
          width: draft.canvas.width - safeInsets.left - safeInsets.right,
          height: draft.canvas.height - safeInsets.top - safeInsets.bottom,
          stroke: "#f59e0b",
          strokeWidth: 3,
          dash: [12, 8],
          listening: false,
        })
      );
    }

    // Active pen preview line
    if (toolMode === "pen" && penPoints.length > 0) {
      const flat = penPoints.flatMap((p) => [p.x, p.y]);
      guideLayer.add(new Konva.Line({ points: flat, stroke: "#B44A22", strokeWidth: 3, listening: false }));
      penPoints.forEach((p) => {
        guideLayer.add(new Konva.Circle({ x: p.x, y: p.y, radius: 6, fill: "#B44A22", stroke: "#14110F", strokeWidth: 2, listening: false }));
      });
    }

    mainLayer.draw();
    guideLayer.draw();
  }, [
    draft,
    activeBrandDna,
    selectedLayerId,
    selectedLayerIds,
    showSafeZones,
    safeInsets,
    snapEnabled,
    snapGrid,
    toolMode,
    penPoints,
    fontRevision,
    resolveColor,
    onSelectLayer,
    onCommitGeometry,
  ]);

  // Interactive Pen, Freehand & Wheel/Pan handlers attached cleanly to Stage
  useEffect(() => {
    const stage = stageRef.current;
    const guideLayer = guideLayerRef.current;
    if (!stage || !guideLayer) return;

    const toCanvasPt = () => {
      const ptr = stage.getPointerPosition();
      if (!ptr) return null;
      return {
        x: Math.round((ptr.x - panOffset.x) / effectiveScale),
        y: Math.round((ptr.y - panOffset.y) / effectiveScale),
      };
    };

    stage.off("mousedown touchstart mousemove mouseup dblclick wheel");

    stage.on("wheel", (e) => {
      if (!onZoomChange) return;
      e.evt.preventDefault();
      const delta = e.evt.deltaY > 0 ? -0.08 : 0.08;
      onZoomChange(Math.max(0.35, Math.min(2.5, Number((zoom + delta).toFixed(2)))));
    });

    stage.on("mousedown touchstart", (e) => {
      // Middle-click or Alt+drag pans viewport
      const evt = e.evt as MouseEvent;
      if (evt && (evt.button === 1 || evt.altKey)) {
        panningRef.current = { active: true, startX: evt.clientX, startY: evt.clientY, origX: panOffset.x, origY: panOffset.y };
        return;
      }
      const pt = toCanvasPt();
      if (!pt) return;
      if (toolMode === "freehand") {
        drawingRef.current = true;
        freehandRef.current = [pt];
      } else if (toolMode === "pen") {
        setPenPoints((prev) => [...prev, pt]);
      }
    });

    stage.on("mousemove touchmove", (e) => {
      const evt = e.evt as MouseEvent;
      if (panningRef.current.active && evt) {
        setPanOffset({
          x: panningRef.current.origX + (evt.clientX - panningRef.current.startX),
          y: panningRef.current.origY + (evt.clientY - panningRef.current.startY),
        });
        return;
      }
      if (toolMode === "freehand" && drawingRef.current) {
        const pt = toCanvasPt();
        if (!pt) return;
        const arr = freehandRef.current;
        const prev = arr[arr.length - 1];
        if (!prev || Math.hypot(pt.x - prev.x, pt.y - prev.y) >= 6) {
          arr.push(pt);
          guideLayer.getChildren((n) => n.name() === "ce-freehand-live").forEach((n) => n.destroy());
          guideLayer.add(
            new Konva.Line({
              name: "ce-freehand-live",
              points: arr.flatMap((p) => [p.x, p.y]),
              stroke: "#B44A22",
              strokeWidth: 4,
              tension: 0.4,
              listening: false,
            })
          );
          guideLayer.draw();
        }
      }
    });

    stage.on("mouseup touchend", () => {
      if (panningRef.current.active) {
        panningRef.current.active = false;
        return;
      }
      if (toolMode === "freehand" && drawingRef.current) {
        drawingRef.current = false;
        guideLayer.getChildren((n) => n.name() === "ce-freehand-live").forEach((n) => n.destroy());
        guideLayer.draw();
        const built = normalizePointsToPath(freehandRef.current, false);
        freehandRef.current = [];
        if (built && onCreatePathLayer) {
          onCreatePathLayer(built.d, { x: built.x, y: built.y, width: built.width, height: built.height });
        }
      }
    });

    stage.on("dblclick", () => {
      if (toolMode === "pen" && penPoints.length >= 2) {
        const built = normalizePointsToPath(penPoints, penPoints.length >= 3);
        setPenPoints([]);
        if (built && onCreatePathLayer) {
          onCreatePathLayer(built.d, { x: built.x, y: built.y, width: built.width, height: built.height });
        }
      }
    });
  }, [toolMode, effectiveScale, panOffset, zoom, penPoints, onZoomChange, onCreatePathLayer]);

  useEffect(() => {
    const guideLayer = guideLayerRef.current;
    if (!guideLayer) return;
    guideLayer.getChildren((n) => n.name() === "ce-snap-guide").forEach((n) => n.destroy());
    for (const gd of guides) {
      const points =
        gd.type === "vertical"
          ? [gd.position, gd.start, gd.position, gd.end]
          : [gd.start, gd.position, gd.end, gd.position];
      guideLayer.add(
        new Konva.Line({
          name: "ce-snap-guide",
          points,
          stroke: "#FF4A1F",
          strokeWidth: 2,
          dash: [6, 4],
          listening: false,
        })
      );
    }
    guideLayer.draw();
  }, [guides]);

  return (
    <div style={{ display: "grid", justifyItems: "center", gap: 6 }}>
      {showRulers && (
        <div
          className="ce-mono"
          style={{
            width: stageWidth,
            height: 18,
            background: "var(--ce-elevated)",
            border: "1px solid var(--ce-border)",
            borderRadius: 4,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            padding: "0 8px",
            fontSize: 9.5,
            color: "var(--ce-muted)",
          }}
        >
          <span>0 px</span>
          <span>{Math.round(draft.canvas.width * 0.25)}</span>
          <span>{Math.round(draft.canvas.width * 0.5)}</span>
          <span>{Math.round(draft.canvas.width * 0.75)}</span>
          <span>{draft.canvas.width} px</span>
        </div>
      )}
      <div
        ref={containerRef}
        data-testid="konva-stage-container"
        style={{
          border: "1px solid var(--ce-border)",
          borderRadius: 6,
          overflow: "hidden",
          boxShadow: "0 12px 32px rgba(0, 0, 0, 0.35)",
          cursor: toolMode === "select" ? "default" : "crosshair",
          background: "#14110F",
        }}
      />
      <div style={{ display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap", justifyContent: "center" }}>
        <span className="ce-mono" style={{ fontSize: 10.5, color: "var(--ce-muted)" }}>
          {toolMode === "pen"
            ? `Pen Tool: click vertices (${penPoints.length} placed) · double-click to finish path`
            : toolMode === "freehand"
            ? "Freehand Draw: drag on canvas to draw smoothed vector path"
            : "Interactive Stage · Wheel Zoom · Alt+Drag Pan · Shift+Click Multi-Select"}
        </span>
        {(panOffset.x !== 0 || panOffset.y !== 0) && (
          <button type="button" className="ce-btn" style={{ padding: "2px 6px", fontSize: 10 }} onClick={() => setPanOffset({ x: 0, y: 0 })}>
            Reset Pan
          </button>
        )}
        {toolMode === "pen" && penPoints.length >= 2 && (
          <button
            type="button"
            className="ce-btn ce-btn-primary"
            style={{ padding: "2px 8px", fontSize: 10 }}
            onClick={() => {
              const built = normalizePointsToPath(penPoints, penPoints.length >= 3);
              setPenPoints([]);
              if (built && onCreatePathLayer) {
                onCreatePathLayer(built.d, { x: built.x, y: built.y, width: built.width, height: built.height });
              }
            }}
          >
            Finish Path
          </button>
        )}
      </div>
    </div>
  );
}
