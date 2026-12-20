/**
 * Creator Engine — SceneGraph v1.0 Canonical TypeScript Contract & Strict Validator
 * Clean-room schema unified for 2D graphics and multi-track video compositions.
 */

import {
  PLATFORM_SAFE_ZONES,
  type AdaptiveLayoutFormat,
  type AspectRatioPreset,
  type SafeZonePreset,
} from "@creator-engine/shared-contracts";

export const SCENE_ENGINE_SCHEMA_VERSION = "1.0.0" as const;

export const VALID_NODE_TYPES = [
  "text",
  "rect",
  "ellipse",
  "image",
  "logo_slot",
  "video_clip",
  "caption_track",
  "group",
  "path",
  "table",
  "chart",
  "qr",
] as const;

export type SceneLayerType = (typeof VALID_NODE_TYPES)[number];

export type SceneLayerRole =
  | "background_media"
  | "hero_media"
  | "brand_logo"
  | "kicker"
  | "headline"
  | "subtext"
  | "cta_container"
  | "cta_text"
  | "disclaimer"
  | "surface"
  | "decorative";

export type PinX = "left" | "center" | "right" | "stretch";
export type PinY = "top" | "middle" | "bottom" | "stretch";

export interface MarginBox {
  top: number;
  right: number;
  bottom: number;
  left: number;
}

export interface CanvasBackground {
  type: "solid" | "gradient";
  value: string;
}

export interface CanvasGuide {
  axis: "x" | "y";
  position: number;
}

export interface SceneCanvas {
  width: number;
  height: number;
  aspectRatio: AspectRatioPreset | "custom";
  fps: number;
  durationMs: number;
  background: CanvasBackground;
  safeZonePreset: SafeZonePreset;
  gridEnabled?: boolean;
  gridSize?: number;
  rulersEnabled?: boolean;
  guides?: CanvasGuide[] | null;
  formatProfile?: AdaptiveLayoutFormat | string;
}

export interface LayerGeometry {
  x: number;
  y: number;
  width: number;
  height: number;
  rotation: number;
  scaleX?: number;
  scaleY?: number;
  opacity?: number;
  zIndex: number;
}

export interface LayerConstraints {
  pinX: PinX;
  pinY: PinY;
  marginPx: MarginBox;
  minFontSize?: number;
  maxFontSize?: number;
  maxLines?: number;
  preserveAspect: boolean;
  lockBrandToken: boolean;
}

export interface GradientSpec {
  enabled: boolean;
  startColor: string;
  endColor: string;
  angleDeg?: number;
}

export interface CropBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface ShadowSpec {
  enabled: boolean;
  color?: string;
  blur?: number;
  offsetX?: number;
  offsetY?: number;
}

export interface TableDataSpec {
  headers: string[];
  rows: string[][];
  headerBg?: string;
  striped?: boolean;
}

export interface ChartDataSpec {
  kind: "bar" | "line" | "pie";
  title?: string;
  labels: string[];
  values: number[];
  unit?: string;
}

export interface LayerStyle {
  fill?: string;
  stroke?: string | null;
  strokeWidth?: number | null;
  strokeDash?: number[] | null;
  cornerRadius?: number | null;
  blendMode?: "normal" | "multiply" | "screen" | "overlay" | "darken" | "lighten" | null;
  shadow?: ShadowSpec | null;
  patternFill?: "none" | "dots" | "stripes" | "grid" | null;
  fontFamily?: string;
  fontSize?: number;
  fontWeight?: string | number;
  fontStyle?: "normal" | "italic";
  letterSpacing?: number;
  textDirection?: "ltr" | "rtl";
  textTransform?: "none" | "uppercase" | "lowercase" | "capitalize";
  fontVariationSettings?: string;
  fontLicense?: string;
  lineHeight?: number;
  align?: "left" | "center" | "right";
  gradient?: GradientSpec | null;
  clipMask?: "none" | "rounded" | "circle" | null;
}

export interface LayerContent {
  text?: string | null;
  assetId?: string | null;
  fit?: "cover" | "contain" | "fill" | null;
  crop?: CropBox | null;
  mediaStartMs?: number | null;
  mediaEndMs?: number | null;
  clipStartMs?: number | null;
  clipEndMs?: number | null;
  cameraTrackId?: string | null;
  pathData?: string | null;
  shapeKind?: "rect" | "polygon" | "star" | "line" | "arrow" | "path" | null;
  points?: number[] | null;
  sides?: number | null;
  textOnPath?: string | null;
  qrPayload?: string | null;
  chartSpec?: ChartDataSpec | null;
  tableData?: TableDataSpec | null;
  styleTokenId?: string | null;
}

export interface SceneLayer {
  id: string;
  type: SceneLayerType;
  role: SceneLayerRole;
  priority: number;
  visible?: boolean;
  locked?: boolean;
  parentId?: string | null;
  geometry: LayerGeometry;
  constraints: LayerConstraints;
  style?: LayerStyle;
  content?: LayerContent;
}

export interface ScenePage {
  id: string;
  name: string;
  layers: SceneLayer[];
  notes?: string | null;
  layoutType?: string | null;
  theme?: string | null;
  background?: CanvasBackground | null;
}

export interface SceneProvenance {
  sourceTemplateId: string;
  contentHash: string;
  qualityGateScore?: number;
  migratedFrom?: string | null;
}

export interface AnimationKeyframe {
  timeMs: number;
  value: number;
  easing?: "linear" | "easeIn" | "easeOut" | "easeInOut" | "bounceOut" | "cubicBezier";
  bezierPoints?: [number, number, number, number] | null;
}

export interface AnimationTrack {
  layerId: string;
  property: "x" | "y" | "x_offset" | "y_offset" | "rotation" | "scaleX" | "scaleY" | "opacity" | "textReveal";
  keyframes: AnimationKeyframe[];
}

export interface SceneGraphV1 {
  schemaVersion: typeof SCENE_ENGINE_SCHEMA_VERSION;
  id: string;
  kind: "graphic" | "video_composition";
  brandVersionId: string;
  canvas: SceneCanvas;
  layers: SceneLayer[];
  pages?: ScenePage[] | null;
  animations?: AnimationTrack[] | null;
  provenance: SceneProvenance;
}

export class SceneGraphValidationError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "SceneGraphValidationError";
  }
}

const ASSET_REF_RE = /^(?:(?:asset|stock|element):\/\/)?[A-Za-z0-9][A-Za-z0-9._-]{1,127}$/;
const HEX_OR_DNA_RE = /^(?:#[0-9A-Fa-f]{6}|\$dna\.[a-z0-9_]+(?:\.[a-z0-9_]+)+)$/;

function assertFinitePositive(val: unknown, label: string): number {
  if (typeof val !== "number" || !Number.isFinite(val) || val <= 0) {
    throw new SceneGraphValidationError(`${label} must be a finite number > 0`);
  }
  return val;
}

function assertFinite(val: unknown, label: string): number {
  if (typeof val !== "number" || !Number.isFinite(val)) {
    throw new SceneGraphValidationError(`${label} must be a finite number`);
  }
  return val;
}

export function validateSceneGraph(input: unknown): SceneGraphV1 {
  if (!input || typeof input !== "object") {
    throw new SceneGraphValidationError("SceneGraph payload must be a JSON object");
  }
  const graph = input as Record<string, unknown>;

  if (graph.schemaVersion !== SCENE_ENGINE_SCHEMA_VERSION) {
    throw new SceneGraphValidationError(
      `Unsupported schemaVersion '${String(graph.schemaVersion)}'; expected '${SCENE_ENGINE_SCHEMA_VERSION}'`
    );
  }
  if (typeof graph.id !== "string" || !graph.id.trim()) {
    throw new SceneGraphValidationError("SceneGraph.id must be a non-empty string");
  }
  if (graph.kind !== "graphic" && graph.kind !== "video_composition") {
    throw new SceneGraphValidationError("SceneGraph.kind must be 'graphic' or 'video_composition'");
  }
  if (typeof graph.brandVersionId !== "string" || !graph.brandVersionId.trim()) {
    throw new SceneGraphValidationError("SceneGraph.brandVersionId must be a non-empty string");
  }

  const canvas = graph.canvas as Record<string, unknown> | undefined;
  if (!canvas || typeof canvas !== "object") {
    throw new SceneGraphValidationError("SceneGraph.canvas is required");
  }
  assertFinitePositive(canvas.width, "canvas.width");
  assertFinitePositive(canvas.height, "canvas.height");
  const fps = assertFinitePositive(canvas.fps, "canvas.fps");
  if (fps > 240) {
    throw new SceneGraphValidationError("canvas.fps must be <= 240");
  }
  const durationMs = assertFinite(canvas.durationMs, "canvas.durationMs");
  if (durationMs < 0) {
    throw new SceneGraphValidationError("canvas.durationMs must be >= 0");
  }
  if (typeof canvas.safeZonePreset !== "string" || !(canvas.safeZonePreset in PLATFORM_SAFE_ZONES)) {
    throw new SceneGraphValidationError(`Unsupported canvas.safeZonePreset '${String(canvas.safeZonePreset)}'`);
  }

  const bg = canvas.background as Record<string, unknown> | undefined;
  if (!bg || typeof bg.value !== "string" || !HEX_OR_DNA_RE.test(bg.value.trim())) {
    throw new SceneGraphValidationError("canvas.background.value must be a 6-digit hex or $dna.* token");
  }

  const layers = graph.layers;
  if (!Array.isArray(layers) || layers.length === 0) {
    throw new SceneGraphValidationError("SceneGraph.layers must be a non-empty array");
  }

  const layerMap = new Map<string, Record<string, unknown>>();
  for (const raw of layers) {
    if (!raw || typeof raw !== "object") {
      throw new SceneGraphValidationError("Every layer must be an object");
    }
    const layer = raw as Record<string, unknown>;
    if (typeof layer.id !== "string" || !layer.id.trim()) {
      throw new SceneGraphValidationError("Layer.id must be a non-empty string");
    }
    if (layerMap.has(layer.id)) {
      throw new SceneGraphValidationError(`Duplicate layer id '${layer.id}'`);
    }
    if (typeof layer.type !== "string" || !(VALID_NODE_TYPES as readonly string[]).includes(layer.type)) {
      throw new SceneGraphValidationError(`Invalid layer type '${String(layer.type)}'`);
    }
    layerMap.set(layer.id, layer);

    const geom = layer.geometry as Record<string, unknown> | undefined;
    if (!geom || typeof geom !== "object") {
      throw new SceneGraphValidationError(`Layer '${layer.id}' missing geometry`);
    }
    assertFinite(geom.x, `${layer.id}.geometry.x`);
    assertFinite(geom.y, `${layer.id}.geometry.y`);
    assertFinitePositive(geom.width, `${layer.id}.geometry.width`);
    assertFinitePositive(geom.height, `${layer.id}.geometry.height`);
    const rot = assertFinite(geom.rotation ?? 0, `${layer.id}.geometry.rotation`);
    if (Math.abs(rot) > 360) {
      throw new SceneGraphValidationError(`Layer '${layer.id}' rotation must be within [-360, 360]`);
    }
    if (geom.scaleX !== undefined) {
      const sx = assertFinitePositive(geom.scaleX, `${layer.id}.geometry.scaleX`);
      if (sx > 100) throw new SceneGraphValidationError("scaleX must be <= 100");
    }
    if (geom.scaleY !== undefined) {
      const sy = assertFinitePositive(geom.scaleY, `${layer.id}.geometry.scaleY`);
      if (sy > 100) throw new SceneGraphValidationError("scaleY must be <= 100");
    }
    if (geom.opacity !== undefined) {
      const op = assertFinite(geom.opacity, `${layer.id}.geometry.opacity`);
      if (op < 0 || op > 1) throw new SceneGraphValidationError("opacity must be within [0, 1]");
    }
    const zIndex = assertFinite(geom.zIndex ?? 0, `${layer.id}.geometry.zIndex`);
    if (zIndex < 0) {
      throw new SceneGraphValidationError("zIndex must be >= 0");
    }

    const content = layer.content as Record<string, unknown> | undefined;
    if (content && typeof content === "object") {
      if (content.assetId !== undefined && content.assetId !== null) {
        if (typeof content.assetId !== "string") {
          throw new SceneGraphValidationError(`Malformed assetId in layer '${layer.id}'`);
        }
        const assetStr = content.assetId.trim();
        const withoutScheme = assetStr.replace(/^(?:asset|stock|element):\/\//, "");
        if (!assetStr || assetStr.includes("..") || withoutScheme.includes("/") || assetStr.includes("\\") || !ASSET_REF_RE.test(assetStr)) {
          throw new SceneGraphValidationError(`Malformed assetId '${assetStr}' in layer '${layer.id}'`);
        }
      }

      const mStart = content.mediaStartMs;
      const mEnd = content.mediaEndMs;
      if (mStart !== undefined && mStart !== null) {
        if (assertFinite(mStart, "mediaStartMs") < 0) throw new SceneGraphValidationError("mediaStartMs must be >= 0");
      }
      if (mEnd !== undefined && mEnd !== null) {
        if (assertFinite(mEnd, "mediaEndMs") < 0) throw new SceneGraphValidationError("mediaEndMs must be >= 0");
      }
      if (typeof mStart === "number" && typeof mEnd === "number" && mEnd < mStart) {
        throw new SceneGraphValidationError("mediaEndMs cannot be earlier than mediaStartMs");
      }

      const cStart = content.clipStartMs;
      const cEnd = content.clipEndMs;
      if (cStart !== undefined && cStart !== null) {
        if (assertFinite(cStart, "clipStartMs") < 0) throw new SceneGraphValidationError("clipStartMs must be >= 0");
      }
      if (cEnd !== undefined && cEnd !== null) {
        if (assertFinite(cEnd, "clipEndMs") < 0) throw new SceneGraphValidationError("clipEndMs must be >= 0");
      }
      if (typeof cStart === "number" && typeof cEnd === "number" && cEnd <= cStart) {
        throw new SceneGraphValidationError("clipEndMs must be > clipStartMs");
      }
      if (graph.kind === "video_composition" && typeof cEnd === "number" && cEnd > durationMs) {
        throw new SceneGraphValidationError(`Layer '${layer.id}' clipEndMs exceeds canvas durationMs`);
      }
    }
  }

  if (graph.kind === "video_composition" && durationMs <= 0) {
    throw new SceneGraphValidationError("video_composition scenes require canvas.durationMs > 0");
  }

  // Group parent + cycle validation
  for (const [id, layer] of layerMap.entries()) {
    const parentId = layer.parentId;
    if (parentId !== undefined && parentId !== null) {
      if (typeof parentId !== "string" || parentId === id) {
        throw new SceneGraphValidationError(`Layer '${id}' has invalid self/non-string parentId`);
      }
      const parent = layerMap.get(parentId);
      if (!parent) {
        throw new SceneGraphValidationError(`Layer '${id}' references unknown parentId '${parentId}'`);
      }
      if (parent.type !== "group") {
        throw new SceneGraphValidationError(`Layer '${id}' parent '${parentId}' must have type 'group'`);
      }
    }
  }

  const visitState = new Map<string, 1 | 2>();
  const checkCycle = (nodeId: string): void => {
    const st = visitState.get(nodeId);
    if (st === 1) {
      throw new SceneGraphValidationError(`Circular group reference detected at layer '${nodeId}'`);
    }
    if (st === 2) return;
    visitState.set(nodeId, 1);
    const parentId = layerMap.get(nodeId)?.parentId;
    if (typeof parentId === "string") {
      checkCycle(parentId);
    }
    visitState.set(nodeId, 2);
  };
  for (const id of layerMap.keys()) {
    checkCycle(id);
  }

  return graph as unknown as SceneGraphV1;
}

export const SYNTHETIC_SCENE_GRAPH_FIXTURE: SceneGraphV1 = {
  schemaVersion: "1.0.0",
  id: "scn_fixture_campaign_square",
  kind: "graphic",
  brandVersionId: "bv_fixture_01",
  canvas: {
    width: 1080,
    height: 1080,
    aspectRatio: "1:1",
    fps: 30,
    durationMs: 0,
    background: { type: "solid", value: "$dna.color.background" },
    safeZonePreset: "square_clean",
  },
  layers: [
    {
      id: "grp_hero_lockup",
      type: "group",
      role: "decorative",
      priority: 1,
      geometry: { x: 64, y: 180, width: 952, height: 420, rotation: 0, zIndex: 1 },
      constraints: {
        pinX: "stretch",
        pinY: "top",
        marginPx: { top: 64, right: 64, bottom: 64, left: 64 },
        preserveAspect: true,
        lockBrandToken: true,
      },
    },
    {
      id: "lyr_headline",
      type: "text",
      role: "headline",
      priority: 1,
      parentId: "grp_hero_lockup",
      geometry: { x: 64, y: 200, width: 952, height: 180, rotation: 0, zIndex: 2 },
      constraints: {
        pinX: "left",
        pinY: "top",
        marginPx: { top: 20, right: 20, bottom: 20, left: 20 },
        minFontSize: 32,
        maxFontSize: 84,
        maxLines: 3,
        preserveAspect: true,
        lockBrandToken: true,
      },
      style: {
        fill: "$dna.color.text_primary",
        fontFamily: "$dna.font.heading",
        fontSize: 64,
        fontWeight: "700",
        lineHeight: 1.15,
        align: "left",
      },
      content: {
        text: "Automate every format with brand governance",
        assetId: null,
      },
    },
  ],
  provenance: {
    sourceTemplateId: "tpl_clean_room_square_01",
    contentHash: "a1b2c3d4e5f60708",
    qualityGateScore: 98,
  },
};

export * from "./snappingAndTimeline";
