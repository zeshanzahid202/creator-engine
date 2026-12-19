/**
 * Creator Engine — Interactive HTML5 Canvas Stage (`konva@10.14.0` MIT)
 * + Smart Object/Grid Snapping (`Augani/openreel-video` MIT utility adaptation).
 *
 * Syncs interactive layer drag, resize, rotation, zoom/pan, and safe-zone overlays
 * back into canonical SceneGraph v1.0 state.
 */

import React, { useEffect, useMemo, useRef, useState } from "react";
import Konva from "konva";
import { calculateSceneSnap, type SceneGraphV1, type SceneLayer, type SmartGuideLine } from "@creator-engine/scene-engine";
import type { BrandDNAV1 } from "@creator-engine/brand-engine";

interface Props {
  draft: SceneGraphV1;
  activeBrandDna?: BrandDNAV1;
  selectedLayerId: string;
  showSafeZones: boolean;
  safeInsets?: { top: number; bottom: number; left: number; right: number } | null;
  snapEnabled: boolean;
  snapGrid: boolean;
  zoom: number;
  fontRevision?: number;
  resolveColor: (token: string | undefined, brand?: BrandDNAV1, fallback?: string) => string;
  onSelectLayer: (layerId: string) => void;
  onCommitGeometry: (layerId: string, geometry: SceneLayer["geometry"]) => void;
}

export function KonvaSceneStage({
  draft,
  activeBrandDna,
  selectedLayerId,
  showSafeZones,
  safeInsets,
  snapEnabled,
  snapGrid,
  zoom,
  fontRevision,
  resolveColor,
  onSelectLayer,
  onCommitGeometry,
}: Props): React.ReactElement {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const stageRef = useRef<Konva.Stage | null>(null);
  const mainLayerRef = useRef<Konva.Layer | null>(null);
  const guideLayerRef = useRef<Konva.Layer | null>(null);
  const transformerRef = useRef<Konva.Transformer | null>(null);
  const [guides, setGuides] = useState<SmartGuideLine[]>([]);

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

    const stage = new Konva.Stage({
      container,
      width: stageWidth,
      height: stageHeight,
      scaleX: effectiveScale,
      scaleY: effectiveScale,
    });

    const mainLayer = new Konva.Layer();
    const guideLayer = new Konva.Layer({ listening: false });
    const transformer = new Konva.Transformer({
      rotateEnabled: true,
      keepRatio: false,
      borderStroke: "#00C8E8",
      borderStrokeWidth: 2,
      anchorStroke: "#00C8E8",
      anchorFill: "#0B1220",
      anchorSize: 9,
      boundBoxFunc: (oldBox, newBox) => (newBox.width < 20 || newBox.height < 16 ? oldBox : newBox),
    });

    stage.add(mainLayer);
    stage.add(guideLayer);
    mainLayer.add(transformer);

    stageRef.current = stage;
    mainLayerRef.current = mainLayer;
    guideLayerRef.current = guideLayer;
    transformerRef.current = transformer;

    return () => {
      stage.destroy();
      stageRef.current = null;
      mainLayerRef.current = null;
      guideLayerRef.current = null;
      transformerRef.current = null;
    };
  }, [stageWidth, stageHeight, effectiveScale]);

  useEffect(() => {
    const stage = stageRef.current;
    const mainLayer = mainLayerRef.current;
    const guideLayer = guideLayerRef.current;
    const transformer = transformerRef.current;
    if (!stage || !mainLayer || !guideLayer || !transformer) return;

    // Clear previous scene nodes except transformer
    mainLayer.getChildren().forEach((child) => {
      if (child !== transformer) child.destroy();
    });
    guideLayer.destroyChildren();

    const bgRect = new Konva.Rect({
      x: 0,
      y: 0,
      width: draft.canvas.width,
      height: draft.canvas.height,
      fill: resolveColor(draft.canvas.background.value, activeBrandDna, "#101116"),
      name: "ce-canvas-bg",
    });
    bgRect.on("click tap", () => onSelectLayer(""));
    mainLayer.add(bgRect);

    const visibleLayers = [...draft.layers]
      .filter((l) => l.visible !== false && l.type !== "group")
      .sort((a, b) => a.geometry.zIndex - b.geometry.zIndex);

    let selectedNode: Konva.Group | Konva.Shape | null = null;

    for (const lyr of visibleLayers) {
      const g = lyr.geometry;
      const fill = resolveColor(lyr.style?.fill, activeBrandDna, "#0057FF");
      const otherLayers = visibleLayers.filter((o) => o.id !== lyr.id);

      let node: Konva.Group | Konva.Shape;
      if (lyr.type === "ellipse") {
        node = new Konva.Ellipse({
          id: lyr.id,
          x: g.x + g.width / 2,
          y: g.y + g.height / 2,
          radiusX: Math.max(8, g.width / 2),
          radiusY: Math.max(8, g.height / 2),
          fill,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: !lyr.locked,
        });
      } else if (lyr.type === "text") {
        const weightNum = Number(lyr.style?.fontWeight || 700);
        const weightToken = weightNum >= 600 ? "bold" : "normal";
        const italicToken = lyr.style?.fontStyle === "italic" ? "italic" : "";
        const konvaFontStyle = [italicToken, weightToken].filter(Boolean).join(" ") || "normal";
        const family = lyr.style?.fontFamily && !lyr.style.fontFamily.startsWith("$")
          ? `"${lyr.style.fontFamily}", Inter, system-ui, sans-serif`
          : 'Inter, system-ui, sans-serif';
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
          draggable: !lyr.locked,
        });
      } else {
        const group = new Konva.Group({
          id: lyr.id,
          x: g.x,
          y: g.y,
          width: g.width,
          height: g.height,
          opacity: g.opacity ?? 1,
          rotation: g.rotation || 0,
          draggable: !lyr.locked,
        });
        group.add(
          new Konva.Rect({
            x: 0,
            y: 0,
            width: g.width,
            height: g.height,
            cornerRadius: 12,
            fill,
          })
        );
        if (lyr.content?.text) {
          group.add(
            new Konva.Text({
              x: 8,
              y: Math.max(6, g.height / 2 - 12),
              width: Math.max(20, g.width - 16),
              align: "center",
              text: lyr.content.text,
              fontSize: 22,
              fontStyle: "bold",
              fill: "#F0F0F6",
              listening: false,
            })
          );
        }
        node = group;
      }

      const evtNode: Konva.Node = node;

      evtNode.on("click tap", (evt) => {
        evt.cancelBubble = true;
        onSelectLayer(lyr.id);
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
          { snapToObjects: true, snapToGrid: snapGrid, gridSize: 24, threshold: 12 }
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
        onCommitGeometry(lyr.id, {
          ...g,
          x: nx,
          y: ny,
        });
      });

      evtNode.on("transformend", () => {
        const sx = evtNode.scaleX();
        const sy = evtNode.scaleY();
        evtNode.scaleX(1);
        evtNode.scaleY(1);
        const newW = Math.max(20, Math.round(g.width * sx));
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
      if (lyr.id === selectedLayerId && !lyr.locked) {
        selectedNode = node;
      }
    }

    if (selectedNode) {
      transformer.nodes([selectedNode]);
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

    mainLayer.draw();
    guideLayer.draw();
  }, [
    draft,
    activeBrandDna,
    selectedLayerId,
    showSafeZones,
    safeInsets,
    snapEnabled,
    snapGrid,
    fontRevision,
    resolveColor,
    onSelectLayer,
    onCommitGeometry,
  ]);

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
          stroke: "#2dd4bf",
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
      <div
        ref={containerRef}
        data-testid="konva-stage-container"
        style={{
          border: "1px solid var(--ce-border)",
          borderRadius: 6,
          overflow: "hidden",
          boxShadow: "0 12px 32px rgba(0, 0, 0, 0.35)",
          background: "#101116",
        }}
      />
      <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>
        Konva Stage ({Math.round(zoom * 100)}%) · Drag layers directly · Smart Snap {snapEnabled ? "ON" : "OFF"}
      </div>
    </div>
  );
}
