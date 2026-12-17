import React from "react";
import { Command } from "cmdk";
import {
  Bot,
  Film,
  FolderKanban,
  Image,
  LayoutGrid,
  Mic,
  Palette,
  PenTool,
  Rocket,
  Scissors,
  Sparkles,
  SunMoon,
  Workflow,
  BarChart3,
  CheckSquare,
} from "lucide-react";

export interface CommandItemDef {
  id: string;
  label: string;
  group: "Studios" | "Actions";
  shortcut?: string;
}

const STUDIO_ITEMS: Array<{ id: string; label: string; icon: React.ReactNode }> = [
  { id: "overview", label: "Creative Project Launcher", icon: <LayoutGrid size={15} /> },
  { id: "brands", label: "BrandDNA Inspector Studio", icon: <Palette size={15} /> },
  { id: "images", label: "Image Processing Studio", icon: <Image size={15} /> },
  { id: "design", label: "Design Studio (Konva + SceneGraph)", icon: <PenTool size={15} /> },
  { id: "animation", label: "Animation Studio (Motion Keyframes)", icon: <Sparkles size={15} /> },
  { id: "campaigns", label: "One-Click Campaign Factory", icon: <Rocket size={15} /> },
  { id: "workflows", label: "Automation Workflow DAG", icon: <Workflow size={15} /> },
  { id: "batch", label: "Batch CSV / JSON Automation", icon: <FolderKanban size={15} /> },
  { id: "writing", label: "Writing & Markdown AI Hub", icon: <Bot size={15} /> },
  { id: "assets", label: "Video Timeline, WaveSurfer & Assets", icon: <Film size={15} /> },
  { id: "clipping", label: "Smart Clipping & AI Video Registry", icon: <Scissors size={15} /> },
  { id: "analytics", label: "Creator Analytics & Social Publishing", icon: <BarChart3 size={15} /> },
  { id: "reviews", label: "Review & Approvals", icon: <CheckSquare size={15} /> },
];

export function GlobalCommandPalette({
  open,
  onClose,
  onSelectTab,
  onToggleTheme,
  onToggleAssistant,
  onOpenRenderQueue,
}: {
  open: boolean;
  onClose: () => void;
  onSelectTab: (tabId: string) => void;
  onToggleTheme: () => void;
  onToggleAssistant: () => void;
  onOpenRenderQueue: () => void;
}): React.ReactElement | null {
  if (!open) return null;

  return (
    <div className="ce-cmdk-overlay" onClick={onClose}>
      <div className="ce-cmdk-dialog" role="dialog" aria-modal="true" aria-label="Global Command Palette" onClick={(e) => e.stopPropagation()}>
        <Command label="Creator Engine Command Palette">
          <Command.Input className="ce-cmdk-input" autoFocus placeholder="Search studios, tools, or commands..." />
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
                  <SunMoon size={15} /> Toggle Arctic Light / Midnight Dark Theme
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
            </Command.Group>

            <Command.Group heading="Creative Studios">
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
