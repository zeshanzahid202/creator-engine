import React from "react";
import { Sidebar } from "./Sidebar.jsx";
import { Topbar } from "./Topbar.jsx";
import { CommandPalette } from "./CommandPalette.jsx";
import { NotificationPanel } from "./NotificationPanel.jsx";

export function DashboardLayout({ children }) {
  return (
    <div className="flex h-screen bg-pearl-bg dark:bg-obsidian-bg text-pearl-text dark:text-obsidian-text overflow-hidden transition-colors">
      {/* Collapsible Global Sidebar */}
      <Sidebar />

      {/* Main Content Viewport */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Topbar />
        <main className="flex-1 overflow-y-auto overflow-x-hidden p-4 sm:p-6 lg:p-8">
          {children}
        </main>
      </div>

      {/* Global Modals & Drawers */}
      <CommandPalette />
      <NotificationPanel />
    </div>
  );
}
