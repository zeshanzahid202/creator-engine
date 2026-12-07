import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext.jsx";
import { WorkspaceProvider } from "./contexts/WorkspaceContext.jsx";
import { DashboardLayout } from "./components/DashboardLayout.jsx";
import { OnboardingModal } from "./components/OnboardingModal.jsx";
import { AuthModal } from "./components/AuthModal.jsx";

// Studio Pages
import { DashboardOverview } from "./pages/DashboardOverview.jsx";
import { Projects } from "./pages/Projects.jsx";
import { MediaLibrary, BrandKits } from "./pages/MediaLibrary.jsx";
import { ClippingStudio } from "./pages/ClippingStudio.jsx";
import { VideoEditor } from "./pages/VideoEditor.jsx";
import { CaptionStudio } from "./pages/CaptionStudio.jsx";
import { SmartReframeStudio } from "./pages/SmartReframeStudio.jsx";
import { EnhancementLab } from "./pages/EnhancementLab.jsx";
import { ColorGradingStudio } from "./pages/ColorGradingStudio.jsx";
import { AIWritingStudio } from "./pages/AIWritingStudio.jsx";
import { ThumbnailStudio } from "./pages/ThumbnailStudio.jsx";
import { ContentPlanner, TrendIntelligence, ContentAnalytics } from "./pages/ContentPlanner.jsx";
import { MultiPublishing, AutomationBuilder } from "./pages/MultiPublishing.jsx";
import {
  AgencyWorkspace,
  ClientManagement,
  TeamCollaboration,
  ApprovalManagement
} from "./pages/AgencySuite.jsx";
import {
  BillingSubscriptions,
  NotificationsCenter,
  SuperAdmin,
  Settings
} from "./pages/ManagementSuite.jsx";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <WorkspaceProvider>
          <DashboardLayout>
            <Routes>
              {/* Workspace */}
              <Route path="/" element={<DashboardOverview />} />
              <Route path="/projects" element={<Projects />} />
              <Route path="/media-library" element={<MediaLibrary />} />
              <Route path="/brand-kits" element={<BrandKits />} />

              {/* Creation Studio */}
              <Route path="/clipping" element={<ClippingStudio />} />
              <Route path="/editor" element={<VideoEditor />} />
              <Route path="/captions" element={<CaptionStudio />} />
              <Route path="/smart-reframe" element={<SmartReframeStudio />} />
              <Route path="/enhancement" element={<EnhancementLab />} />
              <Route path="/color-grading" element={<ColorGradingStudio />} />
              <Route path="/ai-writing" element={<AIWritingStudio />} />
              <Route path="/thumbnails" element={<ThumbnailStudio />} />

              {/* Growth Studio */}
              <Route path="/planner" element={<ContentPlanner />} />
              <Route path="/trends" element={<TrendIntelligence />} />
              <Route path="/analytics" element={<ContentAnalytics />} />
              <Route path="/publishing" element={<MultiPublishing />} />
              <Route path="/automations" element={<AutomationBuilder />} />

              {/* Management Suite */}
              <Route path="/agency" element={<AgencyWorkspace />} />
              <Route path="/clients" element={<ClientManagement />} />
              <Route path="/team" element={<TeamCollaboration />} />
              <Route path="/approvals" element={<ApprovalManagement />} />
              <Route path="/billing" element={<BillingSubscriptions />} />
              <Route path="/notifications" element={<NotificationsCenter />} />
              <Route path="/admin" element={<SuperAdmin />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </DashboardLayout>
          <OnboardingModal />
          <AuthModal />
        </WorkspaceProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
