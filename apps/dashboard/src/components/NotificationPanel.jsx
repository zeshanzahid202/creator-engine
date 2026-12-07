import React from "react";
import { X, CheckCircle2, AlertCircle, Clock, Film, Sparkles } from "lucide-react";
import { useDashboardStore } from "../stores/useDashboardStore.js";
import { Badge } from "@unierax/ui";

const MOCK_NOTIFICATIONS = [
  {
    id: "notif-1",
    title: "AI Clipping Complete",
    desc: "Generated 8 vertical clips from 'Alex Hormozi Podcast Master'.",
    time: "10m ago",
    type: "success",
    icon: Sparkles
  },
  {
    id: "notif-2",
    title: "Client Approval Requested",
    desc: "Acme Growth requested sign-off on 3 scheduled Reels.",
    time: "32m ago",
    type: "info",
    icon: Clock
  },
  {
    id: "notif-3",
    title: "Local Whisper Service Ready",
    desc: "Faster-Whisper INT8 model loaded into memory (1.2 GB RAM).",
    time: "1h ago",
    type: "success",
    icon: CheckCircle2
  },
  {
    id: "notif-4",
    title: "Ollama Engine Optional",
    desc: "No local Ollama daemon found on localhost:11434. Running heuristic fallback.",
    time: "2h ago",
    type: "warning",
    icon: AlertCircle
  }
];

export function NotificationPanel() {
  const { notificationPanelOpen, setNotificationPanelOpen } = useDashboardStore();

  if (!notificationPanelOpen) return null;

  return (
    <div className="fixed inset-y-0 right-0 z-50 w-80 sm:w-96 bg-pearl-surface dark:bg-obsidian-surface border-l border-pearl-border dark:border-obsidian-border shadow-2xl flex flex-col animate-in slide-in-from-right duration-200">
      <div className="p-4 border-b border-pearl-border dark:border-obsidian-border flex items-center justify-between">
        <div className="flex items-center gap-2">
          <h3 className="font-heading font-bold text-sm text-pearl-text dark:text-white">Notifications</h3>
          <Badge variant="primary" size="sm">4 New</Badge>
        </div>
        <button
          onClick={() => setNotificationPanelOpen(false)}
          className="p-1.5 rounded-lg text-pearl-muted dark:text-obsidian-muted hover:bg-pearl-elevated dark:hover:bg-obsidian-elevated"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {MOCK_NOTIFICATIONS.map((n) => {
          const Icon = n.icon;
          return (
            <div
              key={n.id}
              className="p-3 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 space-y-1 hover:border-obsidian-accent/40 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-pearl-text dark:text-white flex items-center gap-1.5">
                  <Icon className="w-3.5 h-3.5 text-obsidian-accent" />
                  {n.title}
                </span>
                <span className="font-mono text-[10px] text-pearl-muted dark:text-obsidian-muted">{n.time}</span>
              </div>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
                {n.desc}
              </p>
            </div>
          );
        })}
      </div>

      <div className="p-3 border-t border-pearl-border dark:border-obsidian-border bg-pearl-elevated/50 dark:bg-obsidian-elevated/50 text-center">
        <button
          onClick={() => setNotificationPanelOpen(false)}
          className="text-xs text-pearl-accent dark:text-obsidian-accent font-semibold hover:underline"
        >
          Mark all as read
        </button>
      </div>
    </div>
  );
}
