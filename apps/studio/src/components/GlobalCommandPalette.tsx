import React from "react";
import { Command } from "cmdk";
import {
  BarChart3,
  Bot,
  CalendarClock,
  CheckSquare,
  Download,
  Film,
  Image,
  Keyboard,
  LayoutGrid,
  Mic,
  Palette,
  PenTool,
  Plug,
  Rocket,
  Scissors,
  Settings,
  Sparkles,
  SunMoon,
  Video,
  Workflow,
} from "lucide-react";

const STUDIO_ITEMS: Array<{ id: string; label: string; icon: React.ReactNode }> = [
  { id: "overview", label: "0. Project Launcher & Dashboard", icon: <LayoutGrid size={15} /> },
  { id: "design", label: "1. Design Studio (Konva + SceneGraph)", icon: <PenTool size={15} /> },
  { id: "images", label: "2. Image Studio (OpenCV & LUTs)", icon: <Image size={15} /> },
  { id: "video", label: "3. Video Studio (Multi-Clip NLE & WebM)", icon: <Film size={15} /> },
  { id: "video-gen", label: "4. AI Video Studio (ComfyUI / Gen Registry)", icon: <Video size={15} /> },
  { id: "audio", label: "5. Audio Studio (WaveSurfer & WAV)", icon: <Mic size={15} /> },
  { id: "writing", label: "6. Writing Studio (Briefs & Markdown)", icon: <Bot size={15} /> },
  { id: "animation", label: "7. Animation Studio (Keyframes & VP9)", icon: <Sparkles size={15} /> },
  { id: "brands", label: "8. BrandDNA Studio (WCAG & Lexicon)", icon: <Palette size={15} /> },
  { id: "campaigns", label: "9. Campaign Factory (Multi-Format ZIP)", icon: <Rocket size={15} /> },
  { id: "assets", label: "10. Asset Library (15-Category Unified Stock)", icon: <Download size={15} /> },
  { id: "clipping", label: "11. Clipping Studio (Scene Cut & SRT)", icon: <Scissors size={15} /> },
  { id: "publishing", label: "12. Publishing Studio (Social & .ICS)", icon: <CalendarClock size={15} /> },
  { id: "analytics", label: "13. Analytics Studio (Live DB Telemetry)", icon: <BarChart3 size={15} /> },
  { id: "workflows", label: "14. Automation Studio (7-Step DAG & Batch)", icon: <Workflow size={15} /> },
  { id: "reviews", label: "15. Review & Collaboration Studio", icon: <CheckSquare size={15} /> },
  { id: "integrations", label: "16. Providers & Vault (13 AI/Media Providers)", icon: <Plug size={15} /> },
];

export function GlobalCommandPalette({
  open,
  onClose,
  onSelectTab,
  onToggleTheme,
  onToggleAssistant,
  onOpenRenderQueue,
  onOpenSettings,
  onOpenShortcuts,
}: {
  open: boolean;
  onClose: () => void;
  onSelectTab: (tabId: string) => void;
  onToggleTheme: () => void;
  onToggleAssistant: () => void;
  onOpenRenderQueue: () => void;
  onOpenSettings?: () => void;
  onOpenShortcuts?: () => void;
}): React.ReactElement | null {
  if (!open) return null;

  return (
    <div className="ce-cmdk-overlay" onClick={onClose}>
      <div className="ce-cmdk-dialog" role="dialog" aria-modal="true" aria-label="Global Command Palette" onClick={(e) => e.stopPropagation()}>
        <Command label="Creator Engine Command Palette">
          <Command.Input className="ce-cmdk-input" autoFocus placeholder="Search 15 studios, tools, or commands..." />
          <Command.List className="ce-cmdk-list">
            <Command.Empty style={{ padding: 16, fontSize: 12.5, color: "var(--ce-muted)", textAlign: "center" }}>
              No matching studio or command.
            </Command.Empty>

            <Command.Group heading="Quick Actions">
              <Command.Item
                className="ce-cmdk-item"
                value="Toggle Creative AI Assistant Orb"
                onSelect={() => {
                  onToggleAssistant();
                  onClose();
                }}
              >
                <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <Bot size={15} /> Toggle Creative AI Assistant
                </span>
                <span className="ce-mono" style={{ fontSize: 11, opacity: 0.75 }}>Assistant</span>
              </Command.Item>
              <Command.Item
                className="ce-cmdk-item"
                value="Switch Light Dark Theme"
                onSelect={() => {
                  onToggleTheme();
                  onClose();
                }}
              >
                <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <SunMoon size={15} /> Toggle ATELIER Ivory Light / Graphite Dark Theme
                </span>
                <span className="ce-mono" style={{ fontSize: 11, opacity: 0.75 }}>Theme</span>
              </Command.Item>
              <Command.Item
                className="ce-cmdk-item"
                value="Open Render Queue Drawer"
                onSelect={() => {
                  onOpenRenderQueue();
                  onClose();
                }}
              >
                <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <Mic size={15} /> Open Render Queue &amp; Recent Exports
                </span>
                <span className="ce-mono" style={{ fontSize: 11, opacity: 0.75 }}>Queue</span>
              </Command.Item>
              {onOpenSettings && (
                <Command.Item
                  className="ce-cmdk-item"
                  value="Open Studio Desktop Settings Reduced Motion"
                  onSelect={() => {
                    onOpenSettings();
                    onClose();
                  }}
                >
                  <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <Settings size={15} /> Studio &amp; Desktop Settings
                  </span>
                  <span className="ce-mono" style={{ fontSize: 11, opacity: 0.75 }}>Prefs</span>
                </Command.Item>
              )}
              {onOpenShortcuts && (
                <Command.Item
                  className="ce-cmdk-item"
                  value="Keyboard Shortcuts Reference"
                  onSelect={() => {
                    onOpenShortcuts();
                    onClose();
                  }}
                >
                  <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <Keyboard size={15} /> Keyboard Shortcuts
                  </span>
                  <span className="ce-mono" style={{ fontSize: 11, opacity: 0.75 }}>Ctrl+/</span>
                </Command.Item>
              )}
            </Command.Group>

            <Command.Group heading="All 15 Creative Studios">
              {STUDIO_ITEMS.map((item) => (
                <Command.Item
                  key={item.id}
                  className="ce-cmdk-item"
                  value={item.label}
                  onSelect={() => {
                    onSelectTab(item.id);
                    onClose();
                  }}
                >
                  <span style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    {item.icon} {item.label}
                  </span>
                  <span className="ce-mono" style={{ fontSize: 11, opacity: 0.75 }}>Open</span>
                </Command.Item>
              ))}
            </Command.Group>
          </Command.List>
        </Command>
      </div>
    </div>
  );
}
