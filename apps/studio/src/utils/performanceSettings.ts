/**
 * Creator Engine — Low-Spec Hardware & Preview Quality Preferences
 * Optimized cleanly for ~Core i5-8350U / 8 GB RAM / Intel UHD 620 / limited disk & bandwidth.
 */

export type PreviewQuality = "low" | "balanced" | "high";

export interface PerformanceSettings {
  lowSpecMode: boolean;
  previewQuality: PreviewQuality;
  autoProxyStreaming: boolean;
  assetPageSize: number;
}

const STORAGE_KEY = "ce_perf_settings_v1";

function detectDefaultLowSpec(): boolean {
  try {
    const nav = navigator as Navigator & { deviceMemory?: number };
    const mem = nav.deviceMemory;
    const cores = nav.hardwareConcurrency;
    if (typeof mem === "number" && mem <= 8) return true;
    if (typeof cores === "number" && cores <= 8) return true;
  } catch {
    // ignore
  }
  return false;
}

export function loadPerformanceSettings(): PerformanceSettings {
  const autoLow = detectDefaultLowSpec();
  const defaults: PerformanceSettings = {
    lowSpecMode: autoLow,
    previewQuality: autoLow ? "low" : "balanced",
    autoProxyStreaming: autoLow,
    assetPageSize: autoLow ? 24 : 48,
  };
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return defaults;
    const parsed = JSON.parse(raw) as Partial<PerformanceSettings>;
    return {
      lowSpecMode: typeof parsed.lowSpecMode === "boolean" ? parsed.lowSpecMode : defaults.lowSpecMode,
      previewQuality:
        parsed.previewQuality === "low" || parsed.previewQuality === "balanced" || parsed.previewQuality === "high"
          ? parsed.previewQuality
          : defaults.previewQuality,
      autoProxyStreaming:
        typeof parsed.autoProxyStreaming === "boolean" ? parsed.autoProxyStreaming : defaults.autoProxyStreaming,
      assetPageSize:
        typeof parsed.assetPageSize === "number" && parsed.assetPageSize >= 12 && parsed.assetPageSize <= 120
          ? parsed.assetPageSize
          : defaults.assetPageSize,
    };
  } catch {
    return defaults;
  }
}

export function savePerformanceSettings(next: PerformanceSettings): PerformanceSettings {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    window.dispatchEvent(new CustomEvent("ce:perf-settings-changed", { detail: next }));
  } catch {
    // ignore quota errors
  }
  return next;
}
