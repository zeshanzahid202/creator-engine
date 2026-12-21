import React from "react";

export type PrototypeDirection = "atelier" | "nexus" | "spectrum";
export type PrototypeScreen =
  | "website"
  | "launcher"
  | "dashboard"
  | "design"
  | "video"
  | "resources"
  | "factory"
  | "assistant";

export interface SampleCampaignAsset {
  id: string;
  formatLabel: string;
  dimensions: string;
  aspect: string;
  headline: string;
  kicker: string;
  cta: string;
  status: "approved" | "in_review";
  hash: string;
  contrastScore: string;
}

export const PROTOTYPE_SCREEN_LIST: Array<{ id: PrototypeScreen; label: string }> = [
  { id: "website", label: "Website Home" },
  { id: "launcher", label: "Desktop Launcher" },
  { id: "dashboard", label: "Dashboard" },
  { id: "design", label: "Design Studio" },
  { id: "video", label: "Video Studio" },
  { id: "resources", label: "Resource Library" },
  { id: "factory", label: "Campaign Factory" },
  { id: "assistant", label: "AI Assistant" },
];

export const SAMPLE_CAMPAIGNS: Record<
  PrototypeDirection,
  {
    brandName: string;
    industry: string;
    campaignTitle: string;
    briefPrompt: string;
    primaryHex: string;
    accentHex: string;
    surfaceHex: string;
    inkHex: string;
    assets: SampleCampaignAsset[];
    genomeChips: string[];
  }
> = {
  atelier: {
    brandName: "Kinto Roast & Co.",
    industry: "Specialty Coffee Roastery (SAMPLE)",
    campaignTitle: "Autumn Single-Origin Micro-Lot Launch",
    briefPrompt: "Seasonal launch for washed Ethiopian highland beans — calm editorial copy, tasting notes, 4 formats.",
    primaryHex: "#C2410C",
    accentHex: "#B44A22",
    surfaceHex: "#F4EFE6",
    inkHex: "#171614",
    genomeChips: [
      "Serif Display + Uppercase Kicker (approved 4x)",
      "64px Gallery Margin Preservation",
      "Warm Paper Surface 11.4:1 Contrast",
    ],
    assets: [
      { id: "at1", formatLabel: "1:1 Editorial Feed", dimensions: "1080×1080", aspect: "1/1", kicker: "AUTUMN MICRO-LOT", headline: "Highland Harvest. Roasted to Order.", cta: "Reserve Tin", status: "approved", hash: "7c91f4a2", contrastScore: "11.4:1 AA+" },
      { id: "at2", formatLabel: "9:16 Story Cover", dimensions: "1080×1920", aspect: "9/16", kicker: "BREW GUIDE 04", headline: "Jasmine, Bergamot & Clean Honey Finish.", cta: "Read Notes", status: "approved", hash: "7c91f4a2", contrastScore: "9.8:1 AA+" },
      { id: "at3", formatLabel: "16:9 YouTube Cover", dimensions: "1280×720", aspect: "16/9", kicker: "ORIGIN FILM", headline: "From Yirgacheffe Plots To Morning Cup", cta: "Watch 04:12", status: "in_review", hash: "pending", contrastScore: "10.2:1 AA+" },
      { id: "at4", formatLabel: "4:5 Tasting Card", dimensions: "1080×1350", aspect: "4/5", kicker: "LIMITED 400 TINS", headline: "Direct-Trade Transparent Harvest Ledger", cta: "Order Pack", status: "approved", hash: "7c91f4a2", contrastScore: "11.4:1 AA+" },
    ],
  },
  nexus: {
    brandName: "Vektor Audio Systems",
    industry: "Reference Studio Monitors (SAMPLE)",
    campaignTitle: "MK-IV Spatial Monitor Hardware Drop",
    briefPrompt: "Technical launch for calibrated dual-DSP studio monitors — acoustic specs, unboxing reel, keynote thumbnail.",
    primaryHex: "#F59E0B",
    accentHex: "#FF4A1F",
    surfaceHex: "#161B22",
    inkHex: "#F4EEE3",
    genomeChips: [
      "Monospace Telemetry Spec Strip (approved 6x)",
      "SMPTE Safe-Zone Reticle Locked",
      "Amber CTA on Graphite 9.2:1 Contrast",
    ],
    assets: [
      { id: "nx1", formatLabel: "16:9 Keynote Frame", dimensions: "1920×1080", aspect: "16/9", kicker: "VEKTOR MK-IV · +/-0.8 dB", headline: "Phase-Linear Reference Precision.", cta: "View Specs", status: "approved", hash: "e3b08419", contrastScore: "13.1:1 AAA" },
      { id: "nx2", formatLabel: "9:16 Acoustic Reel", dimensions: "1080×1920", aspect: "9/16", kicker: "WAVEFORM BENCH", headline: "Zero Room Resonance Drift At 95 SPL.", cta: "Listen Test", status: "approved", hash: "e3b08419", contrastScore: "12.6:1 AAA" },
      { id: "nx3", formatLabel: "1:1 Spec Card", dimensions: "1080×1080", aspect: "1/1", kicker: "DUAL DAC ARCHITECTURE", headline: "24-Bit / 192 kHz Direct Path.", cta: "Download Datasheet", status: "approved", hash: "e3b08419", contrastScore: "13.1:1 AAA" },
      { id: "nx4", formatLabel: "4:5 Studio Setup", dimensions: "1080×1350", aspect: "4/5", kicker: "MODULAR MOUNT", headline: "Calibrated Desktop Nearfield Kit", cta: "Configure", status: "in_review", hash: "pending", contrastScore: "11.0:1 AAA" },
    ],
  },
  spectrum: {
    brandName: "Solara Mobility",
    industry: "Clean Urban Micro-Transit (SAMPLE)",
    campaignTitle: "Zero-Emission City Commute Series",
    briefPrompt: "Energetic spring launch highlighting 65 km swappable battery, commuter savings, 4 social formats.",
    primaryHex: "#FF4A1F",
    accentHex: "#FF5A36",
    surfaceHex: "#FFFFFF",
    inkHex: "#14110F",
    genomeChips: [
      "Rounded Coral Pill Tag + Bold Type (approved 5x)",
      "Mobile Feed Thumb 14% Text Ratio",
      "Ultramarine CTA 6.4:1 Contrast",
    ],
    assets: [
      { id: "sp1", formatLabel: "9:16 Kinetic Cover", dimensions: "1080×1920", aspect: "9/16", kicker: "SPRING DROP · 65 KM", headline: "Own The Morning Lane.", cta: "Book Ride", status: "approved", hash: "9f2a604c", contrastScore: "8.9:1 AAA" },
      { id: "sp2", formatLabel: "1:1 Bento Post", dimensions: "1080×1080", aspect: "1/1", kicker: "SWAPPABLE PACK", headline: "Charge Any Desk Outlet In 90 Mins.", cta: "See Battery", status: "approved", hash: "9f2a604c", contrastScore: "14.2:1 AAA" },
      { id: "sp3", formatLabel: "4:5 Carousel Hook", dimensions: "1080×1350", aspect: "4/5", kicker: "3 REASONS TO SWITCH", headline: "Zero Fuel. Zero Clutch. Zero Gridlock.", cta: "Swipe Deck", status: "approved", hash: "9f2a604c", contrastScore: "11.7:1 AAA" },
      { id: "sp4", formatLabel: "16:9 Explainer", dimensions: "1280×720", aspect: "16/9", kicker: "RANGE TEST LIVE", headline: "One Charge Across 5 City Districts", cta: "Watch Cut", status: "in_review", hash: "pending", contrastScore: "9.4:1 AAA" },
    ],
  },
};

export function SampleCampaignVisual({
  direction,
  asset,
  compact = false,
}: {
  direction: PrototypeDirection;
  asset: SampleCampaignAsset;
  compact?: boolean;
}): React.ReactElement {
  const brand = SAMPLE_CAMPAIGNS[direction];
  const bg =
    direction === "atelier"
      ? "#F4EFE6"
      : direction === "nexus"
      ? "#14110F"
      : "#FFFFFF";
  const fg = brand.inkHex;

  return (
    <div
      style={{
        position: "relative",
        background: bg,
        color: fg,
        border: direction === "nexus" ? "1px solid #3A322A" : direction === "atelier" ? "1px solid #d6ccbe" : "1px solid #dfe5f1",
        borderRadius: direction === "atelier" ? 3 : direction === "nexus" ? 4 : 14,
        padding: compact ? 12 : 16,
        display: "grid",
        gap: compact ? 6 : 10,
        alignContent: "space-between",
        minHeight: compact ? 155 : 210,
        overflow: "hidden",
      }}
    >
      {/* Procedural Vector Background Motif unique to each direction */}
      <svg
        viewBox="0 0 200 120"
        preserveAspectRatio="none"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: direction === "nexus" ? 0.25 : 0.16, pointerEvents: "none" }}
      >
        {direction === "atelier" && (
          <>
            <circle cx="170" cy="24" r="56" fill={brand.primaryHex} />
            <line x1="0" y1="96" x2="200" y2="96" stroke={brand.inkHex} strokeWidth="1" />
          </>
        )}
        {direction === "nexus" && (
          <>
            <rect x="8" y="8" width="184" height="104" fill="none" stroke={brand.accentHex} strokeWidth="0.8" strokeDasharray="3 3" />
            <path d="M12 96 Q 60 35, 110 75 T 190 40" fill="none" stroke={brand.primaryHex} strokeWidth="2" />
          </>
        )}
        {direction === "spectrum" && (
          <>
            <rect x="128" y="-12" width="84" height="84" rx="22" fill={brand.primaryHex} />
            <circle cx="164" cy="98" r="32" fill={brand.accentHex} />
          </>
        )}
      </svg>

      <div style={{ position: "relative", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
        <span
          style={{
            fontSize: 9.5,
            fontWeight: 700,
            letterSpacing: "0.06em",
            textTransform: "uppercase",
            color: brand.primaryHex,
          }}
        >
          {asset.kicker}
        </span>
        <span
          style={{
            fontSize: 9,
            padding: "2px 6px",
            borderRadius: direction === "spectrum" ? 999 : 2,
            border: "1px solid currentColor",
            opacity: 0.72,
          }}
        >
          SAMPLE
        </span>
      </div>

      <div
        style={{
          position: "relative",
          fontFamily: direction === "atelier" ? "Georgia, serif" : "inherit",
          fontWeight: 800,
          fontSize: compact ? 14 : 17,
          lineHeight: 1.18,
          letterSpacing: "-0.02em",
        }}
      >
        {asset.headline}
      </div>

      <div style={{ position: "relative", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
        <span
          style={{
            padding: compact ? "4px 9px" : "5px 11px",
            borderRadius: direction === "spectrum" ? 999 : 2,
            background: brand.primaryHex,
            color: direction === "nexus" ? "#14110F" : "#FFFFFF",
            fontSize: 10.5,
            fontWeight: 700,
          }}
        >
          {asset.cta}
        </span>
        <span
          style={{
            fontFamily: "Consolas, monospace",
            fontSize: 9.5,
            color: asset.status === "approved" ? "#10B981" : brand.accentHex,
            fontWeight: 700,
          }}
        >
          {asset.status === "approved" ? `✓ ${asset.hash}` : "IN REVIEW"}
        </span>
      </div>
    </div>
  );
}
