/**
 * Typed Optional Bridge to Electron Desktop Shell (`window.creatorDesktop`).
 * Gracefully degrades to `undefined` when Creator Engine runs in standard Web Browser mode.
 */

export interface CreatorDesktopBridge {
  isDesktop: boolean;
  platform: string;
  getDesktopInfo: () => Promise<{
    version: string;
    apiBaseUrl: string;
    exportDirectory: string;
    platform: string;
    isPackaged: boolean;
  }>;
  selectOpenProject: () => Promise<{ canceled: boolean; filePath?: string; data?: Record<string, unknown> }>;
  saveProjectAs: (payload: Record<string, unknown>) => Promise<{ canceled: boolean; filePath?: string }>;
  selectExportDirectory: () => Promise<{ canceled: boolean; exportDirectory?: string }>;
  selectAssetFiles: () => Promise<{ canceled: boolean; filePaths: string[] }>;
  writeRecoverySnapshot: (payload: Record<string, unknown>) => Promise<{ ok: boolean; recPath: string }>;
  readRecoverySnapshot: () => Promise<Record<string, unknown> | null>;
  getRecentProjects?: () => Promise<Array<{ filePath: string; title: string; updatedAt: string }>>;
  openRecentProject?: (filePath: string) => Promise<{ canceled: boolean; filePath?: string; data?: Record<string, unknown> }>;
  windowAction?: (action: "minimize" | "maximize" | "close") => Promise<{ isMaximized: boolean }>;
  toggleFullscreen: () => Promise<boolean>;
  onMenuAction: (callback: (action: string) => void) => () => void;
}

export function getDesktopBridge(): CreatorDesktopBridge | undefined {
  if (typeof window === "undefined") return undefined;
  return (window as unknown as { creatorDesktop?: CreatorDesktopBridge }).creatorDesktop;
}
