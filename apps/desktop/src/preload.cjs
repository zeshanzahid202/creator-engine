/**
 * Hardened Electron Preload Bridge (`apps/desktop/src/preload.cjs`)
 * Context-isolated & sandboxed — exposes strictly typed narrow desktop capabilities
 * rather than generic filesystem or shell passthroughs.
 */

const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("creatorDesktop", {
  isDesktop: true,
  platform: process.platform,
  getDesktopInfo: () => ipcRenderer.invoke("desktop:get-info"),
  selectOpenProject: () => ipcRenderer.invoke("desktop:open-project"),
  saveProjectAs: (payload) => ipcRenderer.invoke("desktop:save-project-as", payload),
  selectExportFolder: () => ipcRenderer.invoke("desktop:select-export-folder"),
  selectExportDirectory: () => ipcRenderer.invoke("desktop:select-export-folder"),
  selectAssetFiles: () => ipcRenderer.invoke("desktop:select-asset-files"),
  writeRecoverySnapshot: (payload) => ipcRenderer.invoke("desktop:write-recovery", payload),
  readRecoverySnapshot: () => ipcRenderer.invoke("desktop:read-recovery"),
  getRecentProjects: () => ipcRenderer.invoke("desktop:get-recent-projects"),
  openRecentProject: (filePath) => ipcRenderer.invoke("desktop:open-recent-project", filePath),
  windowAction: (action) => ipcRenderer.invoke("desktop:window-action", action),
  toggleFullscreen: () => ipcRenderer.invoke("desktop:toggle-fullscreen"),
  onMenuAction: (callback) => {
    const handler = (_event, action) => callback(action);
    ipcRenderer.on("desktop:menu-action", handler);
    return () => ipcRenderer.removeListener("desktop:menu-action", handler);
  },
});
