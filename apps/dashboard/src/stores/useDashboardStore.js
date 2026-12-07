import { create } from "zustand";

export const useDashboardStore = create((set) => ({
  sidebarCollapsed: false,
  toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),

  commandPaletteOpen: false,
  setCommandPaletteOpen: (open) => set({ commandPaletteOpen: open }),

  notificationPanelOpen: false,
  setNotificationPanelOpen: (open) => set({ notificationPanelOpen: open }),

  activeWorkspace: {
    id: "ws-1",
    name: "Apex Media Agency",
    plan: "Agency Pro",
    avatar: "🏢"
  },
  workspaces: [
    { id: "ws-1", name: "Apex Media Agency", plan: "Agency Pro", avatar: "🏢" },
    { id: "ws-2", name: "Personal Podcast Lab", plan: "Local Creator", avatar: "🎙️" },
    { id: "ws-3", name: "Viral Shorts Studio", plan: "Growth", avatar: "⚡" }
  ],
  setActiveWorkspace: (ws) => set({ activeWorkspace: ws }),

  // Local AI Hardware & Service Diagnostic State
  localAiStatus: {
    whisper: { status: "ready", model: "INT8-tiny.en", engine: "Faster-Whisper (CPU)" },
    sceneDetect: { status: "ready", engine: "PySceneDetect (ContentAware)" },
    reframe: { status: "ready", engine: "MediaPipe Vision (Face/Mesh)" },
    ollama: { status: "offline", engine: "Ollama (Optional localhost:11434)" }
  }
}));
