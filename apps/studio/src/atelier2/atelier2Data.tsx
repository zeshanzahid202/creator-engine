import React from "react";

export type AtelierVariation = "editorial" | "precision" | "expression";

export type AtelierScreen =
  | "website"
  | "launcher"
  | "dashboard"
  | "design"
  | "video"
  | "resources"
  | "typography"
  | "templates"
  | "factory"
  | "assistant";

export const ATELIER_SCREEN_ITEMS: Array<{ id: AtelierScreen; label: string; badge?: string }> = [
  { id: "website", label: "Website Home" },
  { id: "launcher", label: "Desktop Welcome" },
  { id: "dashboard", label: "Creative Dashboard" },
  { id: "design", label: "Design Studio" },
  { id: "video", label: "Video Studio" },
  { id: "resources", label: "Stock Library" },
  { id: "typography", label: "Typography" },
  { id: "templates", label: "Template Gallery" },
  { id: "factory", label: "Campaign Factory" },
  { id: "assistant", label: "AI Assistant" },
];

export type BrandKey = "maison" | "forma" | "orbit" | "chapter" | "botanica" | "horizon";

export interface BrandShowcaseProject {
  key: BrandKey;
  name: string;
  sector: string;
  campaignTitle: string;
  brief: string;
  tagline: string;
  kicker: string;
  cta: string;
  palette: { primary: string; secondary: string; bg: string; surface: string; ink: string };
  typography: { display: string; ui: string; sampleRatio: string };
  hash: string;
  qualityScore: number;
  contrast: string;
  formats: Array<{ id: string; label: string; size: string; aspect: "1:1" | "4:5" | "9:16" | "16:9" }>;
  genomePatterns: string[];
  copyExcerpt: string;
}

export const SHOWCASE_BRANDS: BrandShowcaseProject[] = [
  {
    key: "maison",
    name: "Maison",
    sector: "Luxury & Beauty",
    campaignTitle: "Sérum Nocturne No. 09 Global Campaign",
    brief: "Autumn launch for cold-pressed camellia evening elixir — serene silk tones, apothecary typography, 4 synchronized formats.",
    tagline: "Restorative lipid rituals, distilled in glass.",
    kicker: "EDITION NO. 09 · BOTANICAL ELIXIR",
    cta: "Discover Formula",
    palette: { primary: "#1D4ED8", secondary: "#B4925A", bg: "#FAF6EE", surface: "#EFE7D6", ink: "#1B1714" },
    typography: { display: "Georgia Serif Display", ui: "Clean Grotesk + Tabular Mono", sampleRatio: "12.4:1 AAA" },
    hash: "a94c18e2",
    qualityScore: 100,
    contrast: "12.4:1",
    formats: [
      { id: "f1", label: "Square Editorial", size: "1080×1080", aspect: "1:1" },
      { id: "f2", label: "Portrait Feed", size: "1080×1350", aspect: "4:5" },
      { id: "f3", label: "Vertical Reel", size: "1080×1920", aspect: "9:16" },
      { id: "f4", label: "Campaign Film", size: "1920×1080", aspect: "16:9" },
    ],
    genomePatterns: [
      "Warm Ivory 64px Gallery Margins (Approved 6×)",
      "Restrained Cobalt CTA + Brass Hairline Rule",
      "Serif Headline Capped at 7 Words",
    ],
    copyExcerpt: "Formulated without synthetic fragrance. Bottled in UV-shielded amber glass for nightly cellular renewal.",
  },
  {
    key: "forma",
    name: "Forma",
    sector: "Architecture & Interior",
    campaignTitle: "Monolith Pavilion Travertine Monograph",
    brief: "Exhibition announcement & architectural portfolio launch across print-grade square posts, vertical stories, and documentary cover.",
    tagline: "Daylight carved through raw limestone.",
    kicker: "MONOGRAPH IV · ZURICH PAVILION",
    cta: "Inspect Plates",
    palette: { primary: "#1E40AF", secondary: "#78716C", bg: "#F4F1EC", surface: "#E7E2D9", ink: "#171614" },
    typography: { display: "Editorial Serif / Blueprint Caps", ui: "Inter 13px", sampleRatio: "13.2:1 AAA" },
    hash: "f28e710b",
    qualityScore: 100,
    contrast: "13.2:1",
    formats: [
      { id: "f1", label: "Monograph Square", size: "1080×1080", aspect: "1:1" },
      { id: "f2", label: "Exhibition Portrait", size: "1080×1350", aspect: "4:5" },
      { id: "f3", label: "Walkthrough Reel", size: "1080×1920", aspect: "9:16" },
      { id: "f4", label: "Keynote Cover", size: "1280×720", aspect: "16:9" },
    ],
    genomePatterns: [
      "Asymmetric 12-Column Swiss Baseline Grid",
      "Elevation Scale Overlay Preserved",
      "High-Contrast Slate Copy Lockup",
    ],
    copyExcerpt: "Four cantilevered planes intersect natural midday light along the Limmat waterfront promenade.",
  },
  {
    key: "orbit",
    name: "Orbit",
    sector: "Consumer Technology",
    campaignTitle: "Referent-01 Studio Acoustic Hardware",
    brief: "Precision product reveal highlighting milled aluminum earcups, 42h battery, and USB-C lossless telemetry across all channels.",
    tagline: "Zero coloration. Pure reference acoustic path.",
    kicker: "REFERENT-01 · ANODIZED SERIES",
    cta: "Explore Specs",
    palette: { primary: "#2563EB", secondary: "#475569", bg: "#F8FAFC", surface: "#E2E8F0", ink: "#0F172A" },
    typography: { display: "Tight Grotesk + Spec Mono", ui: "Inter + JetBrains Mono", sampleRatio: "14.1:1 AAA" },
    hash: "c31b902d",
    qualityScore: 100,
    contrast: "14.1:1",
    formats: [
      { id: "f1", label: "Hardware Square", size: "1080×1080", aspect: "1:1" },
      { id: "f2", label: "Spec Carousel", size: "1080×1350", aspect: "4:5" },
      { id: "f3", label: "Audio Demo Story", size: "1080×1920", aspect: "9:16" },
      { id: "f4", label: "Launch Film", size: "1920×1080", aspect: "16:9" },
    ],
    genomePatterns: [
      "Monospace Telemetry Badge Row",
      "Cobalt Interactive Primary Accent",
      "Safe-Zone Centered Product Cutout",
    ],
    copyExcerpt: "CNC-milled 6061 aluminum acoustic chambers tuned flat +/-0.6 dB from 12 Hz to 38 kHz.",
  },
  {
    key: "chapter",
    name: "Chapter",
    sector: "Fashion & Lifestyle",
    campaignTitle: "Lookbook 07 — Tailored Merino Outerwear",
    brief: "Seasonal lookbook launch featuring double-faced wool silhouettes, fit notes, and omnichannel editorial frames.",
    tagline: "Architectural tailoring for cold crossings.",
    kicker: "AUTUMN LOOKBOOK · ISSUE 07",
    cta: "View Lookbook",
    palette: { primary: "#1D4ED8", secondary: "#8C7A6B", bg: "#F6F3EE", surface: "#EAE4DA", ink: "#181715" },
    typography: { display: "Classical Serif + Editorial Tracking", ui: "Inter Light", sampleRatio: "11.8:1 AAA" },
    hash: "9d40b712",
    qualityScore: 98,
    contrast: "11.8:1",
    formats: [
      { id: "f1", label: "Lookbook Frame", size: "1080×1080", aspect: "1:1" },
      { id: "f2", label: "Editorial Portrait", size: "1080×1350", aspect: "4:5" },
      { id: "f3", label: "Runway Vertical", size: "1080×1920", aspect: "9:16" },
      { id: "f4", label: "Atelier Film", size: "1280×720", aspect: "16:9" },
    ],
    genomePatterns: [
      "Centered Minimalist Garment Frame",
      "Muted Stone Surface with Ink Type",
    ],
    copyExcerpt: "Unlined double-faced merino woven in Biella with horn buttons and concealed storm placket.",
  },
  {
    key: "botanica",
    name: "Botanica",
    sector: "Organic Products",
    campaignTitle: "First-Harvest Uji Matcha & Ceramic Pantry",
    brief: "Direct-origin organic pantry release focused on stone-milled cultivar notes, ceramic whisk craft, and recipe reels.",
    tagline: "Single-cultivar leaves, milled to order.",
    kicker: "SINGLE ORIGIN · KYOTO HARVEST",
    cta: "Shop Harvest",
    palette: { primary: "#1D4ED8", secondary: "#6E7F6B", bg: "#F9F7F1", surface: "#ECE8DC", ink: "#1C1B18" },
    typography: { display: "Editorial Serif", ui: "Inter 13px", sampleRatio: "12.0:1 AAA" },
    hash: "5b72c83a",
    qualityScore: 100,
    contrast: "12.0:1",
    formats: [
      { id: "f1", label: "Pantry Square", size: "1080×1080", aspect: "1:1" },
      { id: "f2", label: "Recipe Carousel", size: "1080×1350", aspect: "4:5" },
      { id: "f3", label: "whisk Ritual 9:16", size: "1080×1920", aspect: "9:16" },
      { id: "f4", label: "Origin Short", size: "1280×720", aspect: "16:9" },
    ],
    genomePatterns: [
      "Raw Cotton Paper Texture Frame",
      "Clear Harvest Provenance Badge",
    ],
    copyExcerpt: "Shade-grown twenty-eight days prior to May picking, granite-milled in small nitrogen-sealed tins.",
  },
  {
    key: "horizon",
    name: "Horizon",
    sector: "Travel & Cinematic Media",
    campaignTitle: "North Atlantic Crossing 2.39:1 Documentary",
    brief: "Feature documentary premiere kit — festival poster, 16:9 trailer thumbnail, vertical teaser cover, and soundscape notes.",
    tagline: "Three vessels across winter latitudes.",
    kicker: "DOCUMENTARY FEATURE · 4K MASTER",
    cta: "Watch Trailer",
    palette: { primary: "#2563EB", secondary: "#64748B", bg: "#F3F5F8", surface: "#E3E8EF", ink: "#111827" },
    typography: { display: "Cinematic Serif + Widescreen Tracking", ui: "JetBrains Mono", sampleRatio: "13.5:1 AAA" },
    hash: "8e13f4c9",
    qualityScore: 100,
    contrast: "13.5:1",
    formats: [
      { id: "f1", label: "Festival Square", size: "1080×1080", aspect: "1:1" },
      { id: "f2", label: "Poster Portrait", size: "1080×1350", aspect: "4:5" },
      { id: "f3", label: "Teaser Reel", size: "1080×1920", aspect: "9:16" },
      { id: "f4", label: "Trailer Thumb", size: "1920×1080", aspect: "16:9" },
    ],
    genomePatterns: [
      "2.39:1 Letterbox Cinema Framing",
      "Topographic Elevation Coordinate Strip",
    ],
    copyExcerpt: "Filmed on medium-format prime optics across the Faroe trench with spatial field hydrophones.",
  },
];

export interface StudioWorkspaceSpec {
  id: string;
  name: string;
  paradigm: string;
  summary: string;
  status: "Built & Verified" | "Expansion Ready";
}

export const FIFTEEN_STUDIOS: StudioWorkspaceSpec[] = [
  { id: "design", name: "Design Studio", paradigm: "Canvas-First", summary: "Konva SceneGraph v1.0 interactive layers & adaptive layout", status: "Built & Verified" },
  { id: "image", name: "Image Studio", paradigm: "Photography-First", summary: "OpenCV 11 LUTs, Lanczos 2x upscale & GrabCut matte", status: "Built & Verified" },
  { id: "video", name: "Video Studio", paradigm: "Timeline-First", summary: "Multi-clip sequencer, 9 xfade transitions & VP9 WebM", status: "Built & Verified" },
  { id: "audio", name: "Audio Studio", paradigm: "Waveform-First", summary: "WaveSurfer 8.1.2 trim regions, mic VO & LUFS mastering", status: "Built & Verified" },
  { id: "animation", name: "Animation Studio", paradigm: "Keyframe-First", summary: "Motion tracks, cubic curves & VP9 animated render", status: "Built & Verified" },
  { id: "writing", name: "Writing Studio", paradigm: "Document-First", summary: "Markdown live preview, brand voice lint & variant tabs", status: "Built & Verified" },
  { id: "brand", name: "BrandDNA Studio", paradigm: "Governance-First", summary: "WCAG contrast enforcement, lexicon rules & kits", status: "Built & Verified" },
  { id: "factory", name: "Campaign Factory", paradigm: "Output-First", summary: "One brief -> synchronized multi-format Campaign Wall", status: "Built & Verified" },
  { id: "automation", name: "Workflow DAG", paradigm: "Node-First", summary: "7-stage persistent creative DAG with retry/recovery", status: "Built & Verified" },
  { id: "batch", name: "Batch Studio", paradigm: "Matrix-First", summary: "CSV variable substitution across campaign ZIP packs", status: "Built & Verified" },
  { id: "clipping", name: "Smart Clipping", paradigm: "Candidate-First", summary: "PySceneDetect boundaries & vertical clip ZIP export", status: "Built & Verified" },
  { id: "resources", name: "Stock Library", paradigm: "Discovery-First", summary: "Clean-room CC0 photography, SFX stems, SVG & LUTs", status: "Built & Verified" },
  { id: "templates", name: "Template Gallery", paradigm: "Family-First", summary: "Editable multi-format SceneGraph campaign families", status: "Built & Verified" },
  { id: "publishing", name: "Publishing & Approvals", paradigm: "Audit-First", summary: "Version-hash lock, calendar validation & analytics", status: "Built & Verified" },
  { id: "assistant", name: "AI Assistant", paradigm: "Co-Pilot-First", summary: "Rule-bounded assistant + optional Ollama / Gemini", status: "Built & Verified" },
];

export type ResourceCategory =
  | "All"
  | "Photography"
  | "Footage"
  | "Vectors & Textures"
  | "Music & SFX"
  | "Fonts"
  | "Filters & LUTs"
  | "Transitions & Motion";

export interface CreativeResourceItem {
  id: string;
  title: string;
  category: Exclude<ResourceCategory, "All">;
  spec: string;
  collection: string;
  license: string;
  previewBrand: BrandKey;
}

export const CREATIVE_RESOURCES: CreativeResourceItem[] = [
  { id: "res_01", title: "Travertine Sunlit Archway Plate", category: "Photography", spec: "1920×1080 · Clean-Room Studio Render", collection: "Architectural Warmth", license: "Original CC0 (UniEraX)", previewBrand: "forma" },
  { id: "res_02", title: "Amber Apothecary Botanical Still", category: "Photography", spec: "1080×1350 · Specular Glass Render", collection: "Editorial Luxury", license: "Original CC0 (UniEraX)", previewBrand: "maison" },
  { id: "res_03", title: "North Atlantic Fjord Horizon Loop", category: "Footage", spec: "10s · 30fps · VP9 WebM", collection: "Cinematic Nature", license: "Original CC0 (UniEraX)", previewBrand: "horizon" },
  { id: "res_04", title: "Studio Acoustic Macro Pan", category: "Footage", spec: "8s · 30fps · WebM / MP4", collection: "Industrial Precision", license: "Original CC0 (UniEraX)", previewBrand: "orbit" },
  { id: "res_05", title: "Editorial Ivory Paper Grain + Grid", category: "Vectors & Textures", spec: "SVG + 1080×1080 PNG Overlay", collection: "Print Craft", license: "Original CC0 (UniEraX)", previewBrand: "chapter" },
  { id: "res_06", title: "Verified Release Wax / Seal Mark", category: "Vectors & Textures", spec: "SVG Vector · Brand Token Aware", collection: "Governance UI", license: "Original CC0 (UniEraX)", previewBrand: "maison" },
  { id: "res_07", title: "Warm Analog Drone Pad (44.1 kHz)", category: "Music & SFX", spec: "3.0s Stereo WAV · Loop Ready", collection: "Ambient Underscore", license: "Original CC0 (UniEraX)", previewBrand: "botanica" },
  { id: "res_08", title: "Sub-Bass Documentary Riser", category: "Music & SFX", spec: "2.0s Stereo WAV · Transition SFX", collection: "Trailer Foley", license: "Original CC0 (UniEraX)", previewBrand: "horizon" },
  { id: "res_09", title: "Atelier Serif Display + Tabular Mono", category: "Fonts", spec: "Variable Weight · Latin + Extended", collection: "Typography System", license: "OFL-1.1 / System Stack", previewBrand: "forma" },
  { id: "res_10", title: "Cobalt & Charcoal Split Duotone", category: "Filters & LUTs", spec: "OpenCV 32-bit Deterministic Grade", collection: "Atelier Color Grades", license: "Proprietary Clean-Room", previewBrand: "orbit" },
  { id: "res_11", title: "Warm Cinema Film LUT + Vignette", category: "Filters & LUTs", spec: "OpenCV Radial Luminance Grade", collection: "Film Print", license: "Proprietary Clean-Room", previewBrand: "chapter" },
  { id: "res_12", title: "Editorial Slide + Radial Xfade Pack", category: "Transitions & Motion", spec: "FFmpeg xfade + 180ms Spring", collection: "Motion Systems", license: "Proprietary Clean-Room", previewBrand: "horizon" },
];

/**
 * High-craft multi-layer vector studio composition uniquely rendered for each of the 6 brands.
 * Works identically on paper light and charcoal dark surfaces with crisp specular/architectural geometry.
 */
export interface BrandArtworkTypography {
  family?: string;
  weight?: number;
  italic?: boolean;
  letterSpacing?: number;
  direction?: "ltr" | "rtl";
}

export function BrandEditorialArtwork({
  brand,
  aspect = "1:1",
  headlineOverride,
  showSafeZone = false,
  compact = false,
  typography,
}: {
  brand: BrandShowcaseProject;
  aspect?: "1:1" | "4:5" | "9:16" | "16:9";
  headlineOverride?: string;
  showSafeZone?: boolean;
  compact?: boolean;
  typography?: BrandArtworkTypography;
}): React.ReactElement {
  const displayHeadline = headlineOverride || brand.tagline;

  return (
    <div
      style={{
        position: "relative",
        background: brand.palette.bg,
        color: brand.palette.ink,
        border: `1px solid rgba(21,20,18,0.12)`,
        borderRadius: 4,
        overflow: "hidden",
        minHeight: compact ? 186 : aspect === "9:16" ? 390 : 280,
        display: "grid",
        gridTemplateRows: "auto 1fr auto",
        padding: compact ? 14 : 22,
        gap: compact ? 10 : 14,
      }}
    >
      {/* Bespoke Photographic/Architectural Layered SVG Scene per Brand */}
      <svg
        viewBox="0 0 400 260"
        preserveAspectRatio="xMidYMid slice"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", pointerEvents: "none" }}
      >
        <defs>
          <linearGradient id={`bg_${brand.key}`} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor={brand.palette.bg} />
            <stop offset="100%" stopColor={brand.palette.surface} />
          </linearGradient>
        </defs>
        <rect width="400" height="260" fill={`url(#bg_${brand.key})`} />

        {brand.key === "maison" && (
          <g transform="translate(0, 16)" opacity="0.88">
            <ellipse cx="305" cy="175" rx="68" ry="14" fill="#d8cbb6" opacity="0.55" />
            <rect x="278" y="64" width="54" height="110" rx="14" fill="#b4925a" opacity="0.32" stroke="#96743d" strokeWidth="1.2" />
            <rect x="292" y="38" width="26" height="26" rx="4" fill="#1b1714" opacity="0.82" />
            <rect x="288" y="96" width="34" height="44" fill="#faf6ee" opacity="0.92" />
            <circle cx="352" cy="70" r="46" fill="#1d4ed8" opacity="0.08" />
          </g>
        )}

        {brand.key === "forma" && (
          <g transform="translate(0, 14)">
            <polygon points="220,260 220,40 380,40 380,260" fill="#ded7ca" />
            <path d="M258,260 V125 A44,44 0 0,1 346,125 V260 Z" fill="#1d4ed8" opacity="0.14" />
            <line x1="205" y1="0" x2="205" y2="260" stroke="#78716c" strokeWidth="0.8" strokeDasharray="3 3" />
            <rect x="236" y="56" width="126" height="180" fill="none" stroke="#171614" strokeOpacity="0.22" strokeWidth="1" />
          </g>
        )}

        {brand.key === "orbit" && (
          <g transform="translate(0, 12)">
            <circle cx="305" cy="130" r="72" fill="none" stroke="#2563eb" strokeWidth="2.2" opacity="0.28" />
            <circle cx="305" cy="130" r="50" fill="#0f172a" opacity="0.1" />
            <circle cx="305" cy="130" r="34" fill="none" stroke="#0f172a" strokeWidth="8" opacity="0.72" />
            <path d="M252,130 A53,53 0 0,1 358,130" fill="none" stroke="#2563eb" strokeWidth="3.5" strokeLinecap="round" />
            <line x1="16" y1="224" x2="384" y2="224" stroke="#2563eb" strokeOpacity="0.25" strokeWidth="1" />
          </g>
        )}

        {brand.key === "chapter" && (
          <g transform="translate(0, 18)">
            <rect x="235" y="24" width="138" height="210" fill="#dfd7ca" />
            <path d="M276,72 L304,48 L332,72 L348,194 L260,194 Z" fill="#181715" opacity="0.76" />
            <line x1="304" y1="54" x2="304" y2="194" stroke="#eae4da" strokeWidth="1" opacity="0.6" />
            <rect x="220" y="38" width="138" height="190" fill="none" stroke="#1d4ed8" strokeOpacity="0.3" strokeWidth="1" />
          </g>
        )}

        {brand.key === "botanica" && (
          <g transform="translate(0, 14)">
            <path d="M250,152 Q305,212 360,152 Z" fill="#4d6b53" opacity="0.28" />
            <ellipse cx="305" cy="152" rx="55" ry="12" fill="#4d6b53" opacity="0.48" />
            <path d="M322,102 C352,66 376,78 358,118 C344,126 324,116 322,102 Z" fill="#4d6b53" opacity="0.55" />
            <circle cx="268" cy="84" r="24" fill="#1d4ed8" opacity="0.08" />
          </g>
        )}

        {brand.key === "horizon" && (
          <g>
            <rect x="0" y="0" width="400" height="10" fill="#111827" opacity="0.75" />
            <rect x="0" y="244" width="400" height="16" fill="#111827" opacity="0.88" />
            <path d="M0,175 Q90,118 190,158 T400,132 L400,244 L0,244 Z" fill="#1e293b" opacity="0.22" />
            <path d="M0,192 Q130,150 245,180 T400,162 L400,244 L0,244 Z" fill="#2563eb" opacity="0.16" />
          </g>
        )}
      </svg>

      {showSafeZone && (
        <div
          style={{
            position: "absolute",
            inset: aspect === "9:16" ? "34px 18px 46px" : "14px",
            border: "1.5px dashed #2563EB",
            pointerEvents: "none",
            zIndex: 3,
          }}
        />
      )}

      {/* Header Metadata Strip */}
      <div style={{ position: "relative", zIndex: 4, display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, minWidth: 0 }}>
        <span
          style={{
            fontSize: 10,
            fontWeight: 700,
            letterSpacing: "0.08em",
            color: brand.palette.primary,
            overflow: "hidden",
            textOverflow: "ellipsis",
            whiteSpace: "nowrap",
            minWidth: 0,
          }}
        >
          {brand.kicker}
        </span>
        <span
          style={{
            fontFamily: "Consolas, monospace",
            fontSize: 9.5,
            padding: "2px 6px",
            border: "1px solid rgba(21,20,18,0.28)",
            borderRadius: 2,
            background: brand.palette.bg,
            color: brand.palette.ink,
            whiteSpace: "nowrap",
            flexShrink: 0,
            opacity: 0.96,
          }}
        >
          {aspect} · {brand.name.toUpperCase()}
        </span>
      </div>

      {/* Editorial Headline Body */}
      <div style={{ position: "relative", zIndex: 2, maxWidth: "66%", alignSelf: "center", display: "grid", gap: 8 }}>
        <div
          style={{
            fontFamily: typography?.family
              ? `"${typography.family}", Georgia, system-ui, sans-serif`
              : brand.key === "orbit"
              ? "'Segoe UI', system-ui, sans-serif"
              : "Georgia, 'Times New Roman', serif",
            fontSize: compact ? 17 : 25,
            fontWeight: typography?.weight ?? 700,
            fontStyle: typography?.italic ? "italic" : "normal",
            lineHeight: 1.12,
            letterSpacing: typeof typography?.letterSpacing === "number" ? `${typography.letterSpacing}px` : "-0.02em",
            direction: typography?.direction || "ltr",
            textAlign: typography?.direction === "rtl" ? "right" : "left",
          }}
        >
          {displayHeadline}
        </div>
        {!compact && (
          <div style={{ fontSize: 12, lineHeight: 1.45, opacity: 0.78 }}>{brand.copyExcerpt}</div>
        )}
      </div>

      {/* Footer Action + Governance Stamp */}
      <div style={{ position: "relative", zIndex: 2, display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
        <span
          style={{
            background: brand.palette.primary,
            color: "#FFFFFF",
            padding: compact ? "5px 10px" : "7px 14px",
            borderRadius: 2,
            fontSize: compact ? 10.5 : 11.5,
            fontWeight: 700,
          }}
        >
          {brand.cta}
        </span>
        <span style={{ fontFamily: "Consolas, monospace", fontSize: 10, color: brand.palette.primary, fontWeight: 700 }}>
          ✓ #{brand.hash} · {brand.contrast}
        </span>
      </div>
    </div>
  );
}
