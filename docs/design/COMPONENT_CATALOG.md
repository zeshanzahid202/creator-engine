# ATELIER Component Catalog (`docs/design/COMPONENT_CATALOG.md`)

**Step:** 05 | **Date:** 2026-12-21  
**Interactive Gallery:** `?atelier2` (`apps/studio/src/atelier2/AtelierSharedPanels.tsx`)

| Family | Component / File | Responsibility | States & Accessibility |
| :--- | :--- | :--- | :--- |
| Shell & Launcher | `App.tsx`, `WorkspaceFramework.tsx`, `ProjectLauncherHome.tsx` | Sidebar nav, workspace/project switcher, command palette (`Ctrl+K`), keyboard shortcuts (`Ctrl+/`) | Semantic `<aside>`/`<main>`, `role="status"` toast stack, collapsed rail, mobile drawer |
| Design / Vector | `DesignCanvasStudio.tsx`, `KonvaSceneStage.tsx` | Konva 60fps stage, transform, pen/freehand, snap guides, rulers, layer tree | Keyboard delete/undo/redo, safe-zone overlay, `objectURL` cleanup |
| Image / Animation | `ImageAndAnimationPanel.tsx` | Crop/filters/LUTs, keyframe motion presets, WebM export | Loading/error/busy states, `reduced-motion` aware |
| Video / Audio | `ProductionPanels.tsx`, `WaveSurferPanel.tsx` | Multi-clip compose, WaveSurfer waveform & region trim, WAV DSP | Transport ARIA labels, real probed error states |
| Clipping / AI Video | `ClippingAndVideoGenPanel.tsx` | Transcript/scene candidates, batch slice, AI video job queue | Honest unconfigured/external blocker states |
| Assets / Fonts | `UnifiedAssetLibraryPanel.tsx`, `FontLibraryPanel.tsx`, `ExternalDiscoveryPanel.tsx` | Stock PNG/SVG/WAV previews, TypeVault 65 fonts, Openverse/Unsplash/Pixabay | Dark/light SVG `contain` backdrop, `onError` fallback, license badges |
| Copilot | `AssistantDrawer.tsx` | Contextual AI assistant with `Live AI` toggle, provider picker, history | Confirmation gate before mutations, `aria-label` drawer |
| Providers & Vault | `ProviderControlPanel.tsx` | Encrypted Fernet vault, 13-provider diagnostics, fallback chain | 6-state badges (`CONNECTED`, `NOT CONFIGURED`, `OFFLINE`, `DISABLED`, `RATE LIMITED`, `ERROR`) |
