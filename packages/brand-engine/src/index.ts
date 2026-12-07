/**
 * Creator Engine — BrandDNA v1.0 Canonical TypeScript Contract & Deterministic Governance
 * Explicitly separates deterministic enforceable rules from subjective/optional AI guidance.
 */

import { PLATFORM_SAFE_ZONES, type SafeZonePreset } from "@creator-engine/shared-contracts";

export const BRAND_ENGINE_SCHEMA_VERSION = "1.0.0" as const;

export type AllowedCorner = "top-left" | "top-right" | "bottom-left" | "bottom-right";

export interface BrandPalette {
  primary: string;
  secondary: string;
  accent: string;
  background: string;
  surface: string;
  text_primary: string;
  text_inverse: string;
}

export interface FontRoleSpec {
  family: string;
  weights: number[];
  minSizePx: number;
  tracking: number;
}

export interface DeterministicBrandRules {
  enforcementMode: "deterministic";
  palette: BrandPalette;
  typography: {
    heading: FontRoleSpec;
    body: FontRoleSpec;
    caption: FontRoleSpec;
  };
  logoGovernance: {
    logoAssetId: string;
    minWidthPx: number;
    clearSpaceRatio: number;
    allowedCorners: AllowedCorner[];
  };
  lexicalRules: {
    maxHeadlineWords: number;
    restrictedWords: string[];
    requiredDisclaimers: string[];
  };
  minContrastBody: number;
  minContrastLarge: number;
  enforcedSafeZones: SafeZonePreset[];
}

export interface SubjectiveAdvisoryGuidance {
  enforcementMode: "advisory_non_deterministic";
  voiceTone: "authoritative" | "energetic" | "minimal" | "conversational";
  ctaStyle: string;
  creativeDirectionNotes: string[];
  allowOptionalAiCopyRewrite: boolean;
}

export interface BrandDNAV1 {
  schemaVersion: typeof BRAND_ENGINE_SCHEMA_VERSION;
  brandVersionId: string;
  brandName: string;
  deterministicRules: DeterministicBrandRules;
  advisoryGuidance: SubjectiveAdvisoryGuidance;
}

export class BrandDNAValidationError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "BrandDNAValidationError";
  }
}

const HEX_COLOR_RE = /^#[0-9A-Fa-f]{6}$/;

export function relativeLuminance(hexColor: string): number {
  const clean = hexColor.replace("#", "");
  const channel = (hexPair: string): number => {
    const srgb = parseInt(hexPair, 16) / 255;
    return srgb <= 0.03928 ? srgb / 12.92 : Math.pow((srgb + 0.055) / 1.055, 2.4);
  };
  const r = channel(clean.slice(0, 2));
  const g = channel(clean.slice(2, 4));
  const b = channel(clean.slice(4, 6));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

export function contrastRatio(hexA: string, hexB: string): number {
  const la = relativeLuminance(hexA);
  const lb = relativeLuminance(hexB);
  const lighter = Math.max(la, lb);
  const darker = Math.min(la, lb);
  return (lighter + 0.05) / (darker + 0.05);
}

export function findRestrictedTerms(text: string, restrictedWords: string[]): string[] {
  const lowered = text.toLowerCase();
  const hits: string[] = [];
  for (const term of restrictedWords) {
    const cleaned = term.trim().toLowerCase();
    if (!cleaned) continue;
    const escaped = cleaned.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const regex = new RegExp(`\\b${escaped}[a-z]*\\b`, "i");
    if (regex.test(lowered)) {
      hits.push(term);
    }
  }
  return hits;
}

export function validateBrandDNA(input: unknown): BrandDNAV1 {
  if (!input || typeof input !== "object") {
    throw new BrandDNAValidationError("BrandDNA payload must be a JSON object");
  }
  const dna = input as Record<string, unknown>;
  if (dna.schemaVersion !== BRAND_ENGINE_SCHEMA_VERSION) {
    throw new BrandDNAValidationError(
      `Unsupported BrandDNA schemaVersion '${String(dna.schemaVersion)}'; expected '${BRAND_ENGINE_SCHEMA_VERSION}'`
    );
  }
  if (typeof dna.brandVersionId !== "string" || !dna.brandVersionId.trim()) {
    throw new BrandDNAValidationError("brandVersionId must be a non-empty string");
  }
  if (typeof dna.brandName !== "string" || !dna.brandName.trim()) {
    throw new BrandDNAValidationError("brandName must be a non-empty string");
  }

  const det = dna.deterministicRules as Record<string, unknown> | undefined;
  if (!det || det.enforcementMode !== "deterministic") {
    throw new BrandDNAValidationError("deterministicRules.enforcementMode must equal 'deterministic'");
  }

  const palette = det.palette as Record<string, unknown> | undefined;
  const requiredRoles = ["primary", "secondary", "accent", "background", "surface", "text_primary", "text_inverse"];
  if (!palette) {
    throw new BrandDNAValidationError("deterministicRules.palette is required");
  }
  for (const role of requiredRoles) {
    const color = palette[role];
    if (typeof color !== "string" || !HEX_COLOR_RE.test(color)) {
      throw new BrandDNAValidationError(`palette.${role} must be a 6-digit hex color (#RRGGBB)`);
    }
  }

  const logo = det.logoGovernance as Record<string, unknown> | undefined;
  if (!logo || typeof logo.logoAssetId !== "string" || logo.logoAssetId.trim().length < 2) {
    throw new BrandDNAValidationError("logoGovernance.logoAssetId must be non-empty");
  }
  if (typeof logo.minWidthPx !== "number" || logo.minWidthPx < 16) {
    throw new BrandDNAValidationError("logoGovernance.minWidthPx must be >= 16");
  }
  if (typeof logo.clearSpaceRatio !== "number" || logo.clearSpaceRatio < 0 || logo.clearSpaceRatio > 2) {
    throw new BrandDNAValidationError("logoGovernance.clearSpaceRatio must be within [0, 2]");
  }

  const zones = det.enforcedSafeZones;
  if (!Array.isArray(zones) || zones.some((z) => typeof z !== "string" || !(z in PLATFORM_SAFE_ZONES))) {
    throw new BrandDNAValidationError("enforcedSafeZones contains invalid safe zone preset");
  }

  const adv = dna.advisoryGuidance as Record<string, unknown> | undefined;
  if (!adv || adv.enforcementMode !== "advisory_non_deterministic") {
    throw new BrandDNAValidationError(
      "advisoryGuidance.enforcementMode must equal 'advisory_non_deterministic'"
    );
  }

  return dna as unknown as BrandDNAV1;
}

export const SYNTHETIC_BRAND_DNA_FIXTURE: BrandDNAV1 = {
  schemaVersion: "1.0.0",
  brandVersionId: "bv_fixture_01",
  brandName: "Acme Meridian",
  deterministicRules: {
    enforcementMode: "deterministic",
    palette: {
      primary: "#7650D7",
      secondary: "#20232E",
      accent: "#49D5DF",
      background: "#101116",
      surface: "#191B24",
      text_primary: "#F0F0F6",
      text_inverse: "#101116",
    },
    typography: {
      heading: { family: "system-ui", weights: [600, 700, 800], minSizePx: 24, tracking: -0.02 },
      body: { family: "system-ui", weights: [400, 500], minSizePx: 14, tracking: 0.0 },
      caption: { family: "monospace", weights: [500, 700], minSizePx: 12, tracking: 0.02 },
    },
    logoGovernance: {
      logoAssetId: "asset://brand_acme_logo_svg",
      minWidthPx: 96,
      clearSpaceRatio: 0.25,
      allowedCorners: ["top-left", "top-right"],
    },
    lexicalRules: {
      maxHeadlineWords: 12,
      restrictedWords: ["guaranteed", "miracle", "unlimited free"],
      requiredDisclaimers: ["Terms apply."],
    },
    minContrastBody: 4.5,
    minContrastLarge: 3.0,
    enforcedSafeZones: ["tiktok_reels", "ig_story", "square_clean"],
  },
  advisoryGuidance: {
    enforcementMode: "advisory_non_deterministic",
    voiceTone: "authoritative",
    ctaStyle: "direct_action",
    creativeDirectionNotes: [
      "Prefer high-contrast editorial typography over cluttered overlays.",
    ],
    allowOptionalAiCopyRewrite: false,
  },
};
