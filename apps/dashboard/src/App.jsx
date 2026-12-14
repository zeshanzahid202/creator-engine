import React, { Suspense, lazy } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext.jsx";
import { WorkspaceProvider } from "./contexts/WorkspaceContext.jsx";
import { DashboardLayout } from "./components/DashboardLayout.jsx";
import { OnboardingModal } from "./components/OnboardingModal.jsx";
import { AuthModal } from "./components/AuthModal.jsx";

const lazyNamed = (loader, name) => lazy(() => loader().then((m) => ({ default: m[name] })));

// Lazy-loaded Studio Pages for route-level bundle splitting
const DashboardOverview = lazyNamed(() => import("./pages/DashboardOverview.jsx"), "DashboardOverview");
const Projects = lazyNamed(() => import("./pages/Projects.jsx"), "Projects");
const MediaLibrary = lazyNamed(() => import("./pages/MediaLibrary.jsx"), "MediaLibrary");
const BrandKits = lazyNamed(() => import("./pages/MediaLibrary.jsx"), "BrandKits");
const ClippingStudio = lazyNamed(() => import("./pages/ClippingStudio.jsx"), "ClippingStudio");
const VideoEditor = lazyNamed(() => import("./pages/VideoEditor.jsx"), "VideoEditor");
const CaptionStudio = lazyNamed(() => import("./pages/CaptionStudio.jsx"), "CaptionStudio");
const SmartReframeStudio = lazyNamed(() => import("./pages/SmartReframeStudio.jsx"), "SmartReframeStudio");
const EnhancementLab = lazyNamed(() => import("./pages/EnhancementLab.jsx"), "EnhancementLab");
const ColorGradingStudio = lazyNamed(() => import("./pages/ColorGradingStudio.jsx"), "ColorGradingStudio");
const AIWritingStudio = lazyNamed(() => import("./pages/AIWritingStudio.jsx"), "AIWritingStudio");
const ThumbnailStudio = lazyNamed(() => import("./pages/ThumbnailStudio.jsx"), "ThumbnailStudio");
const ContentPlanner = lazyNamed(() => import("./pages/ContentPlanner.jsx"), "ContentPlanner");
const TrendIntelligence = lazyNamed(() => import("./pages/ContentPlanner.jsx"), "TrendIntelligence");
const ContentAnalytics = lazyNamed(() => import("./pages/ContentPlanner.jsx"), "ContentAnalytics");
const MultiPublishing = lazyNamed(() => import("./pages/MultiPublishing.jsx"), "MultiPublishing");
const AutomationBuilder = lazyNamed(() => import("./pages/MultiPublishing.jsx"), "AutomationBuilder");
const AgencyWorkspace = lazyNamed(() => import("./pages/AgencySuite.jsx"), "AgencyWorkspace");
const ClientManagement = lazyNamed(() => import("./pages/AgencySuite.jsx"), "ClientManagement");
const TeamCollaboration = lazyNamed(() => import("./pages/AgencySuite.jsx"), "TeamCollaboration");
const ApprovalManagement = lazyNamed(() => import("./pages/AgencySuite.jsx"), "ApprovalManagement");
const BillingSubscriptions = lazyNamed(() => import("./pages/ManagementSuite.jsx"), "BillingSubscriptions");
const NotificationsCenter = lazyNamed(() => import("./pages/ManagementSuite.jsx"), "NotificationsCenter");
const SuperAdmin = lazyNamed(() => import("./pages/ManagementSuite.jsx"), "SuperAdmin");
const Settings = lazyNamed(() => import("./pages/ManagementSuite.jsx"), "Settings");

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <WorkspaceProvider>
          <DashboardLayout>
            <Suspense fallback={<div style={{ padding: 24, color: "#94a3b8" }}>Loading studio module...</div>}>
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
            </Suspense>
          </DashboardLayout>
          <OnboardingModal />
          <AuthModal />
        </WorkspaceProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
