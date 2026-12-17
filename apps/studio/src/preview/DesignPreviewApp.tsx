import React from "react";
import "./previewStyles.css";
import { DownloadCenterPreview, WebsiteHomePreview } from "./WebsiteDownloadPreviews";
import { DesktopWelcomePreview, ProjectLauncherDashboardPreview } from "./DesktopDashboardPreviews";
import {
  AssistantWorkspacePreview,
  DarkThemeAutomationPreview,
  DesignStudioPreview,
  LightThemeStudioPreview,
  VideoStudioPreview,
} from "./StudioWorkspacesPreviews";

export const PREVIEW_SCREENS = [
  { id: "website-home", label: "1. Website Home" },
  { id: "desktop-welcome", label: "2. Desktop Welcome" },
  { id: "dashboard", label: "3. Project Launcher" },
  { id: "design-studio", label: "4. Design Studio" },
  { id: "video-studio", label: "5. Video Studio" },
  { id: "assistant-workspace", label: "6. AI Assistant" },
  { id: "theme-light", label: "7. Light Theme" },
  { id: "theme-dark", label: "8. Dark Theme" },
  { id: "download-center", label: "9. Download Center" },
] as const;

export function DesignPreviewApp(): React.ReactElement {
  const params = new URLSearchParams(window.location.search);
  const current = params.get("preview") || "website-home";
  const clean = params.get("clean") === "1";
  const theme = current === "theme-light" ? "light" : "dark";

  const renderScreen = () => {
    switch (current) {
      case "website-home":
        return <WebsiteHomePreview />;
      case "desktop-welcome":
        return <DesktopWelcomePreview />;
      case "dashboard":
        return <ProjectLauncherDashboardPreview />;
      case "design-studio":
        return <DesignStudioPreview />;
      case "video-studio":
        return <VideoStudioPreview />;
      case "assistant-workspace":
        return <AssistantWorkspacePreview />;
      case "theme-light":
        return <LightThemeStudioPreview />;
      case "theme-dark":
        return <DarkThemeAutomationPreview />;
      case "download-center":
        return <DownloadCenterPreview />;
      default:
        return <WebsiteHomePreview />;
    }
  };

  return (
    <div className="ce-pv-root" data-pv-theme={theme}>
      {renderScreen()}

      {!clean && (
        <div
          role="navigation"
          aria-label="Design Approval Preview Switcher"
          style={{
            position: "fixed",
            bottom: 36,
            left: "50%",
            transform: "translateX(-50%)",
            background: "rgba(11, 18, 32, 0.94)",
            border: "1px solid rgba(0, 200, 232, 0.45)",
            borderRadius: 999,
            padding: "6px 10px",
            display: "flex",
            gap: 5,
            flexWrap: "wrap",
            justifyContent: "center",
            boxShadow: "0 12px 32px rgba(0,0,0,0.5)",
            zIndex: 99,
            maxWidth: "96vw",
          }}
        >
          {PREVIEW_SCREENS.map((s) => (
            <a
              key={s.id}
              href={`?preview=${s.id}`}
              style={{
                padding: "4px 9px",
                borderRadius: 999,
                fontSize: 11,
                fontWeight: current === s.id ? 700 : 500,
                textDecoration: "none",
                background: current === s.id ? "#0057FF" : "transparent",
                color: current === s.id ? "#FFFFFF" : "#8C9AAF",
              }}
            >
              {s.label}
            </a>
          ))}
        </div>
      )}
    </div>
  );
}
