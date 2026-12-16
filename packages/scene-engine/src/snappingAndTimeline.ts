/**
 * Creator Engine — Canvas Smart Snapping & Non-Overlapping Multi-Track Timeline Utilities
 *
 * Adapted and customized for SceneGraph v1.0 from Augani/openreel-video
 * (https://github.com/Augani/openreel-video, commit d6bbac4ff99ed810877aaaea314d58042a3733c8)
 *
 * Copyright (c) 2024-2026 Augustus Otu and Contributors (MIT License)
 * Modifications Copyright (c) 2026 UniEraX Creator Engine
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 */

import type { SceneLayer } from "./index";

export interface BoundsRect {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface SnapConfig {
  snapToObjects?: boolean;
  snapToGrid?: boolean;
  gridSize?: number;
  threshold?: number;
}

export interface SmartGuideLine {
  type: "vertical" | "horizontal";
  position: number;
  start: number;
  end: number;
}

interface SnapPoint {
  value: number;
}

export function calculateSceneSnap(
  movingBounds: BoundsRect,
  otherLayers: SceneLayer[],
  canvasWidth: number,
  canvasHeight: number,
  config: SnapConfig = {}
): { x: number; y: number; guides: SmartGuideLine[] } {
  const threshold = config.threshold ?? 10;
  const snapToObjects = config.snapToObjects ?? true;
  const snapToGrid = config.snapToGrid ?? false;
  const gridSize = config.gridSize ?? 24;

  let snapX = movingBounds.x;
  let snapY = movingBounds.y;
  const guides: SmartGuideLine[] = [];

  const hPoints: SnapPoint[] = [];
  const vPoints: SnapPoint[] = [];

  if (snapToObjects) {
    hPoints.push({ value: 0 }, { value: canvasWidth / 2 }, { value: canvasWidth });
    vPoints.push({ value: 0 }, { value: canvasHeight / 2 }, { value: canvasHeight });

    for (const lyr of otherLayers) {
      if (lyr.visible === false || lyr.type === "group") continue;
      const { x, y, width, height } = lyr.geometry;
      hPoints.push({ value: x }, { value: x + width / 2 }, { value: x + width });
      vPoints.push({ value: y }, { value: y + height / 2 }, { value: y + height });
    }
  }

  if (snapToGrid && gridSize > 0) {
    for (let gx = 0; gx <= canvasWidth; gx += gridSize) hPoints.push({ value: gx });
    for (let gy = 0; gy <= canvasHeight; gy += gridSize) vPoints.push({ value: gy });
  }

  let bestDx = threshold + 1;
  const xEdges: Array<{ val: number; kind: "left" | "center" | "right" }> = [
    { val: movingBounds.x, kind: "left" },
    { val: movingBounds.x + movingBounds.width / 2, kind: "center" },
    { val: movingBounds.x + movingBounds.width, kind: "right" },
  ];
  for (const edge of xEdges) {
    for (const pt of hPoints) {
      const dist = Math.abs(edge.val - pt.value);
      if (dist < bestDx && dist <= threshold) {
        bestDx = dist;
        snapX =
          edge.kind === "left"
            ? pt.value
            : edge.kind === "center"
            ? pt.value - movingBounds.width / 2
            : pt.value - movingBounds.width;
        guides.push({ type: "vertical", position: pt.value, start: 0, end: canvasHeight });
      }
    }
  }

  let bestDy = threshold + 1;
  const yEdges: Array<{ val: number; kind: "top" | "middle" | "bottom" }> = [
    { val: movingBounds.y, kind: "top" },
    { val: movingBounds.y + movingBounds.height / 2, kind: "middle" },
    { val: movingBounds.y + movingBounds.height, kind: "bottom" },
  ];
  for (const edge of yEdges) {
    for (const pt of vPoints) {
      const dist = Math.abs(edge.val - pt.value);
      if (dist < bestDy && dist <= threshold) {
        bestDy = dist;
        snapY =
          edge.kind === "top"
            ? pt.value
            : edge.kind === "middle"
            ? pt.value - movingBounds.height / 2
            : pt.value - movingBounds.height;
        guides.push({ type: "horizontal", position: pt.value, start: 0, end: canvasWidth });
      }
    }
  }

  const deduped = guides.filter(
    (g, i, arr) => i === arr.findIndex((o) => o.type === g.type && Math.abs(o.position - g.position) < 0.5)
  );
  return { x: Math.round(snapX * 10) / 10, y: Math.round(snapY * 10) / 10, guides: deduped };
}

export interface TimelineClipItem {
  id: string;
  media_asset_id: string;
  label: string;
  start_sec: number;
  end_sec: number;
  speed: number;
}

const PLACEMENT_EPSILON = 0.0001;

export function timelineIntervalsOverlap(
  aStart: number,
  aDur: number,
  bStart: number,
  bDur: number
): boolean {
  return aStart < bStart + bDur - PLACEMENT_EPSILON && bStart < aStart + aDur - PLACEMENT_EPSILON;
}

export function splitClipAtPlayhead(
  clips: TimelineClipItem[],
  clipId: string,
  splitOffsetSec: number
): TimelineClipItem[] {
  const idx = clips.findIndex((c) => c.id === clipId);
  if (idx < 0) return clips;
  const target = clips[idx];
  const minSplit = target.start_sec + 0.15;
  const maxSplit = target.end_sec - 0.15;
  if (maxSplit <= minSplit) return clips;
  const clamped = Math.max(minSplit, Math.min(maxSplit, splitOffsetSec));
  const left: TimelineClipItem = { ...target, end_sec: Number(clamped.toFixed(2)), label: `${target.label} (A)` };
  const right: TimelineClipItem = {
    ...target,
    id: `${target.id}_b_${Math.random().toString(36).slice(2, 6)}`,
    start_sec: Number(clamped.toFixed(2)),
    label: `${target.label} (B)`,
  };
  return [...clips.slice(0, idx), left, right, ...clips.slice(idx + 1)];
}

export function computeTimelineDurationSec(clips: TimelineClipItem[]): number {
  return Number(
    clips
      .reduce((acc, c) => acc + Math.max(0.1, (c.end_sec - c.start_sec) / Math.max(0.25, c.speed || 1)), 0)
      .toFixed(2)
  );
}
