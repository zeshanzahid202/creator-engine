import React from "react";

export type IndustryId =
  | "luxury"
  | "technology"
  | "food"
  | "realestate"
  | "healthcare"
  | "education"
  | "fitness"
  | "finance"
  | "travel"
  | "ecommerce"
  | "architecture"
  | "personal";

export interface IndustryBrandKitSpec {
  id: IndustryId;
  brandName: string;
  industryLabel: string;
  campaignTitle: string;
  kicker: string;
  headline: string;
  copyExcerpt: string;
  ctaLabel: string;
  recommendedTemplateId: string;
  voiceTone: "authoritative" | "minimal" | "energetic" | "conversational";
  restrictedWords: string[];
  palette: {
    primary: string;
    secondary: string;
    accent: string;
    background: string;
    surface: string;
    text_primary: string;
    text_inverse: string;
  };
  typography: {
    displayFont: string;
    bodyFont: string;
  };
}

export const TWELVE_INDUSTRY_BRANDS: IndustryBrandKitSpec[] = [
  {
    id: "luxury",
    brandName: "Maison",
    industryLabel: "Luxury & Fashion",
    campaignTitle: "Sérum Nocturne No. 09 Global Launch",
    kicker: "EDITION NO. 09 · BOTANICAL ELIXIR",
    headline: "Restorative lipid rituals, distilled in glass.",
    copyExcerpt: "Formulated without synthetic fragrance in UV-shielded amber apothecary glass.",
    ctaLabel: "Discover Formula",
    recommendedTemplateId: "tpl_editorial_quote",
    voiceTone: "minimal",
    restrictedWords: ["miracle", "overnight cure", "cheap"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#2B2520",
      accent: "#96743D",
      background: "#151412",
      surface: "#22201D",
      text_primary: "#FAF8F4",
      text_inverse: "#151412",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "architecture",
    brandName: "Forma",
    industryLabel: "Architecture",
    campaignTitle: "Monolith Pavilion Travertine Monograph",
    kicker: "MONOGRAPH IV · ZURICH PAVILION",
    headline: "Daylight carved through raw limestone.",
    copyExcerpt: "Spatial studies balancing acoustic silence, thermal mass, and pure structural spans.",
    ctaLabel: "Inspect Plates",
    recommendedTemplateId: "tpl_editorial_quote",
    voiceTone: "authoritative",
    restrictedWords: ["flashy", "trendy", "lowest cost"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#262523",
      accent: "#78716C",
      background: "#171614",
      surface: "#24221F",
      text_primary: "#F5F2EB",
      text_inverse: "#171614",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "technology",
    brandName: "Orbit",
    industryLabel: "Technology",
    campaignTitle: "Referent-01 Acoustic Mastering Hardware",
    kicker: "REFERENT-01 · ANODIZED SERIES",
    headline: "Zero coloration. Pure reference acoustic path.",
    copyExcerpt: "Machined aluminum unibody calibrated to 0.05 dB tolerance across mastering rooms.",
    ctaLabel: "Explore Specs",
    recommendedTemplateId: "tpl_saas_feature",
    voiceTone: "authoritative",
    restrictedWords: ["magic", "unbreakable", "free forever"],
    palette: {
      primary: "#2563EB",
      secondary: "#1E293B",
      accent: "#38BDF8",
      background: "#0F172A",
      surface: "#1E293B",
      text_primary: "#F8FAFC",
      text_inverse: "#0F172A",
    },
    typography: { displayFont: "Inter, system-ui, sans-serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "food",
    brandName: "Botanica",
    industryLabel: "Food & Beverage",
    campaignTitle: "First-Harvest Uji Matcha & Pantry",
    kicker: "SINGLE ORIGIN · KYOTO HARVEST",
    headline: "Single-cultivar leaves, milled to order.",
    copyExcerpt: "Shade-grown tencha stone-milled in small ceramic lots for morning ritual clarity.",
    ctaLabel: "Shop Harvest",
    recommendedTemplateId: "tpl_product_launch",
    voiceTone: "conversational",
    restrictedWords: ["weight loss guarantee", "detox cure"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#1E2821",
      accent: "#4D6B53",
      background: "#131915",
      surface: "#1D2620",
      text_primary: "#F6F7F2",
      text_inverse: "#131915",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "realestate",
    brandName: "Alder & Stone",
    industryLabel: "Real Estate",
    campaignTitle: "Alder Hillside Residences — Portfolio Release",
    kicker: "RESIDENTIAL PORTFOLIO · LOT 04",
    headline: "Timeless alpine timber built for generations.",
    copyExcerpt: "Net-positive passive envelope dwellings positioned along south-facing cedar ridges.",
    ctaLabel: "View Residence",
    recommendedTemplateId: "tpl_product_launch",
    voiceTone: "authoritative",
    restrictedWords: ["guaranteed appreciation", "risk free"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#26231E",
      accent: "#8C7853",
      background: "#161411",
      surface: "#23201B",
      text_primary: "#FAF8F4",
      text_inverse: "#161411",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "healthcare",
    brandName: "Verve Clinical",
    industryLabel: "Healthcare",
    campaignTitle: "Preventive Biomarker Lab Briefing",
    kicker: "CLINICAL PROTOCOL · EVIDENCE GRADE",
    headline: "Clarity across every metabolic marker.",
    copyExcerpt: "Peer-referenced diagnostic panels designed for longitudinal physician consultations.",
    ctaLabel: "Review Protocol",
    recommendedTemplateId: "tpl_webinar_invite",
    voiceTone: "authoritative",
    restrictedWords: ["guaranteed cure", "instant relief", "miracle"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#13292C",
      accent: "#0E7490",
      background: "#0F171A",
      surface: "#172328",
      text_primary: "#F4F8F9",
      text_inverse: "#0F171A",
    },
    typography: { displayFont: "Inter, system-ui, sans-serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "education",
    brandName: "Lyceum Press",
    industryLabel: "Education",
    campaignTitle: "Applied Computational Design Seminar",
    kicker: "AUTUMN SYMPOSIUM · COHORT XII",
    headline: "Rigorous foundations for spatial typographers.",
    copyExcerpt: "Eight-week studio curriculum exploring grid systems, deterministic layouts, and print.",
    ctaLabel: "Read Syllabus",
    recommendedTemplateId: "tpl_webinar_invite",
    voiceTone: "authoritative",
    restrictedWords: ["overnight expert", "guaranteed salary"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#1F2433",
      accent: "#475569",
      background: "#13161E",
      surface: "#1D212C",
      text_primary: "#F8F7F4",
      text_inverse: "#13161E",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "fitness",
    brandName: "Kinetik Lab",
    industryLabel: "Fitness",
    campaignTitle: "VO2 Threshold Endurance Block",
    kicker: "PERFORMANCE LAB · BLOCK 03",
    headline: "Structured intervals measured in watts, not hype.",
    copyExcerpt: "Twelve-week progressive threshold training backed by physiological lactate curves.",
    ctaLabel: "Start Block",
    recommendedTemplateId: "tpl_story_spotlight",
    voiceTone: "energetic",
    restrictedWords: ["instant six pack", "effortless"],
    palette: {
      primary: "#2563EB",
      secondary: "#1C1917",
      accent: "#EA580C",
      background: "#121110",
      surface: "#1E1C1A",
      text_primary: "#FAFAF9",
      text_inverse: "#121110",
    },
    typography: { displayFont: "Inter, system-ui, sans-serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "finance",
    brandName: "Meridian Treasury",
    industryLabel: "Finance",
    campaignTitle: "Q4 Sovereign Liquidity & Audit Ledger",
    kicker: "TREASURY BRIEF · GOVERNANCE SERIES",
    headline: "Disciplined treasury visibility across entities.",
    copyExcerpt: "Real-time cash reconciliations built for regulated cross-border operating teams.",
    ctaLabel: "Inspect Ledger",
    recommendedTemplateId: "tpl_saas_feature",
    voiceTone: "authoritative",
    restrictedWords: ["risk-free return", "guaranteed yield", "100x"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#0F1E2E",
      accent: "#0284C7",
      background: "#0B131E",
      surface: "#132030",
      text_primary: "#F4F7FA",
      text_inverse: "#0B131E",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "travel",
    brandName: "Horizon",
    industryLabel: "Travel",
    campaignTitle: "North Atlantic Crossing 2.39:1 Documentary",
    kicker: "DOCUMENTARY FEATURE · 4K MASTER",
    headline: "Three vessels across winter latitudes.",
    copyExcerpt: "Filmed on medium-format cinema prime glass between Bergen, Torshavn, and Seydisfjordur.",
    ctaLabel: "Watch Trailer",
    recommendedTemplateId: "tpl_youtube_thumb",
    voiceTone: "conversational",
    restrictedWords: ["secret hack", "once in lifetime clickbait"],
    palette: {
      primary: "#2563EB",
      secondary: "#1E293B",
      accent: "#38BDF8",
      background: "#111827",
      surface: "#1E293B",
      text_primary: "#F8FAFC",
      text_inverse: "#111827",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "ecommerce",
    brandName: "Vespera Objects",
    industryLabel: "E-Commerce",
    campaignTitle: "Stoneware Series II — Studio Drop",
    kicker: "CERAMIC OBJECTS · EDITION 200",
    headline: "Wheel-thrown stoneware glazed in ash.",
    copyExcerpt: "Small-batch tableware fired at 1,300°C and shipped in molded mycelium packaging.",
    ctaLabel: "Shop Edition",
    recommendedTemplateId: "tpl_social_promo",
    voiceTone: "minimal",
    restrictedWords: ["hurry buy now", "99% off", "limited fake timer"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#2A241E",
      accent: "#B45309",
      background: "#181512",
      surface: "#241F1A",
      text_primary: "#FAF6EF",
      text_inverse: "#181512",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
  {
    id: "personal",
    brandName: "Soren Studio",
    industryLabel: "Personal Branding",
    campaignTitle: "Founder Engineering Notes — Annual Dossier",
    kicker: "EDITORIAL LETTER · ISSUE 14",
    headline: "Independent software craft without noise.",
    copyExcerpt: "Long-form essays on deterministic interfaces, visual systems, and software longevity.",
    ctaLabel: "Read Dossier",
    recommendedTemplateId: "tpl_editorial_quote",
    voiceTone: "conversational",
    restrictedWords: ["10x hustle", "secret blueprint"],
    palette: {
      primary: "#1D4ED8",
      secondary: "#1F1E1B",
      accent: "#64748B",
      background: "#151412",
      surface: "#211F1C",
      text_primary: "#FAF8F4",
      text_inverse: "#151412",
    },
    typography: { displayFont: "Georgia, serif", bodyFont: "Inter, system-ui, sans-serif" },
  },
];

export function BrandPlateArtwork({
  spec,
  aspect = "16:9",
  compact = false,
}: {
  spec: IndustryBrandKitSpec;
  aspect?: "1:1" | "4:5" | "9:16" | "16:9";
  compact?: boolean;
}): React.ReactElement {
  return (
    <div
      style={{
        position: "relative",
        borderRadius: 8,
        overflow: "hidden",
        border: `1px solid ${spec.palette.accent}44`,
        background: spec.palette.background,
        color: spec.palette.text_primary,
        padding: compact ? 12 : 16,
        minHeight: compact ? 132 : 168,
        display: "grid",
        gridTemplateRows: "auto 1fr auto",
        gap: 8,
      }}
    >
      <svg
        viewBox="0 0 360 180"
        preserveAspectRatio="xMidYMid slice"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", pointerEvents: "none", opacity: 0.45 }}
      >
        <circle cx="305" cy="108" r="56" fill="none" stroke={spec.palette.primary} strokeWidth="2" opacity="0.55" />
        <circle cx="305" cy="108" r="32" fill={spec.palette.accent} opacity="0.24" />
        <line x1="210" y1="0" x2="210" y2="180" stroke={spec.palette.accent} strokeOpacity="0.35" strokeDasharray="3 4" />
        <rect x="242" y="42" width="102" height="122" rx="6" fill="none" stroke={spec.palette.text_primary} strokeOpacity="0.16" />
      </svg>

      <div style={{ position: "relative", zIndex: 2, display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, minWidth: 0 }}>
        <span style={{ fontSize: 9.5, fontWeight: 700, letterSpacing: "0.08em", color: spec.palette.accent, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
          {spec.kicker}
        </span>
        <span
          className="ce-mono"
          style={{
            fontSize: 9.5,
            padding: "2px 6px",
            borderRadius: 4,
            background: spec.palette.surface,
            border: `1px solid ${spec.palette.accent}55`,
            whiteSpace: "nowrap",
            flexShrink: 0,
          }}
        >
          {aspect} · {spec.brandName.toUpperCase()}
        </span>
      </div>

      <div style={{ position: "relative", zIndex: 2, maxWidth: "74%", alignSelf: "center" }}>
        <div
          style={{
            fontFamily: spec.typography.displayFont,
            fontSize: compact ? 15 : 18,
            fontWeight: 700,
            lineHeight: 1.15,
          }}
        >
          {spec.headline}
        </div>
      </div>

      <div style={{ position: "relative", zIndex: 2, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <span style={{ fontSize: 10, fontWeight: 700, padding: "4px 9px", borderRadius: 4, background: spec.palette.primary, color: "#FFFFFF" }}>
          {spec.ctaLabel}
        </span>
        <span className="ce-mono" style={{ fontSize: 10, opacity: 0.8 }}>{spec.industryLabel}</span>
      </div>
    </div>
  );
}
