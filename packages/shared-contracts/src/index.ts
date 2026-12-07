/**
 * Clean-room shared contracts for Creator Engine unified architecture.
 */

export type AspectRatioPreset = "1:1" | "4:5" | "9:16" | "16:9" | "1.91:1";

export type SafeZonePreset =
  | "square_clean"
  | "ig_story"
  | "tiktok_reels"
  | "yt_shorts"
  | "landscape_web";

export interface SafeZoneInsets {
  top: number;
  right: number;
  bottom: number;
  left: number;
}

export const PLATFORM_SAFE_ZONES: Record<SafeZonePreset, SafeZoneInsets> = {
  square_clean: { top: 64, right: 64, bottom: 64, left: 64 },
  ig_story: { top: 220, right: 64, bottom: 280, left: 64 },
  tiktok_reels: { top: 150, right: 140, bottom: 420, left: 64 },
  yt_shorts: { top: 140, right: 140, bottom: 380, left: 64 },
  landscape_web: { top: 56, right: 80, bottom: 56, left: 80 },
};

export const PRESET_DIMENSIONS: Record<AspectRatioPreset, { width: number; height: number }> = {
  "1:1": { width: 1080, height: 1080 },
  "4:5": { width: 1080, height: 1350 },
  "9:16": { width: 1080, height: 1920 },
  "16:9": { width: 1920, height: 1080 },
  "1.91:1": { width: 1200, height: 628 },
};

export interface BrandConfigContract {
  productName: string;
  organizationLabel: string;
  tagline: string;
  primaryAccentHex: string;
  secondaryAccentHex: string;
}

export const DEFAULT_WHITE_LABEL_CONFIG: BrandConfigContract = {
  productName: "Creator Engine",
  organizationLabel: "Studio Workspace",
  tagline: "Brand-Governed Creative Automation Infrastructure",
  primaryAccentHex: "#7650D7",
  secondaryAccentHex: "#49D5DF",
};
