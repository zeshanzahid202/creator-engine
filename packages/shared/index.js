/**
 * Creator Engine - Shared Constants, White-Label Brand Config & Offline Media Previews
 */

export { DEFAULT_PREVIEW_FRAME, DEFAULT_STUDIO_THUMBS } from "./sampleMedia.js";

const _env = typeof import.meta !== "undefined" && import.meta.env ? import.meta.env : {};

export const WHITE_LABEL_BRAND = {
  productName: _env.VITE_BRAND_PRODUCT_NAME || "Creator Engine",
  organizationLabel: _env.VITE_BRAND_ORG_LABEL || "UniEraX",
  tagline: _env.VITE_BRAND_TAGLINE || "One Video. Endless Possibilities.",
  authIssuer: _env.VITE_AUTH_ISSUER || "creator-engine",
};

export const APP_CONFIG = {
  name: _env.VITE_APP_NAME || WHITE_LABEL_BRAND.productName,
  tagline: WHITE_LABEL_BRAND.tagline,
  version: "1.0.0-phase1",
  apiUrl: _env.VITE_API_URL || "http://localhost:8000/api/v1",
  websiteUrl: _env.VITE_WEBSITE_URL || "http://localhost:3000",
  dashboardUrl: _env.VITE_DASHBOARD_URL || "http://localhost:3001"
};

export const THEME_MODES = {
  DARK: "dark",
  LIGHT: "light",
  SYSTEM: "system"
};

export const COLOR_TOKENS = {
  obsidian: {
    bg: "#101116",
    surface: "#191B24",
    elevated: "#20232E",
    accent: "#A18AFF",
    aiAccent: "#49D5DF",
    text: "#F0F0F6",
    secondaryText: "#9698AF",
    border: "#2B2E39"
  },
  pearl: {
    bg: "#F6F6FA",
    surface: "#FFFFFF",
    elevated: "#F0EFF6",
    accent: "#7650D7",
    aiAccent: "#168E9A",
    text: "#212130",
    secondaryText: "#727187",
    border: "#E2E1EA"
  }
};

export const NAVIGATION_SECTIONS = [
  {
    title: "WORKSPACE",
    items: [
      { id: "overview", label: "Overview", path: "/", icon: "LayoutDashboard", badge: null },
      { id: "projects", label: "Projects", path: "/projects", icon: "FolderKanban", badge: "12" },
      { id: "media-library", label: "Media Library", path: "/media-library", icon: "Film", badge: null },
      { id: "brand-kits", label: "Brand Kits", path: "/brand-kits", icon: "Palette", badge: null }
    ]
  },
  {
    title: "CREATION STUDIO",
    items: [
      { id: "clipping", label: "AI Clipping", path: "/clipping", icon: "Scissors", badge: "AI Core" },
      { id: "video-editor", label: "Creator Canvas", path: "/editor", icon: "Sparkles", badge: "Editor" },
      { id: "captions", label: "Caption Studio", path: "/captions", icon: "Subtitles", badge: null },
      { id: "smart-reframe", label: "Smart Reframe", path: "/smart-reframe", icon: "Smartphone", badge: "Auto" },
      { id: "enhancement", label: "Enhancement Lab", path: "/enhancement", icon: "Sliders", badge: null },
      { id: "color-grading", label: "Color Grading", path: "/color-grading", icon: "SunMedium", badge: null },
      { id: "ai-writing", label: "AI Writing Studio", path: "/ai-writing", icon: "PenTool", badge: "GPT/Ollama" },
      { id: "thumbnails", label: "Thumbnail Studio", path: "/thumbnails", icon: "Image", badge: null }
    ]
  },
  {
    title: "GROWTH STUDIO",
    items: [
      { id: "content-planner", label: "Content Planner", path: "/planner", icon: "Calendar", badge: "New" },
      { id: "trends", label: "Trend Intelligence", path: "/trends", icon: "TrendingUp", badge: "Radar" },
      { id: "analytics", label: "Content Analytics", path: "/analytics", icon: "BarChart3", badge: null },
      { id: "publishing", label: "Multi-Publishing", path: "/publishing", icon: "Share2", badge: null },
      { id: "automations", label: "Automation Builder", path: "/automations", icon: "Cpu", badge: "Workflow" }
    ]
  },
  {
    title: "MANAGEMENT",
    items: [
      { id: "agency", label: "Agency Workspace", path: "/agency", icon: "Briefcase", badge: "Pro" },
      { id: "clients", label: "Client Management", path: "/clients", icon: "Users", badge: null },
      { id: "team", label: "Team Collaboration", path: "/team", icon: "UserCheck", badge: null },
      { id: "approvals", label: "Approval Queue", path: "/approvals", icon: "CheckSquare", badge: "3" },
      { id: "billing", label: "Subscription & Billing", path: "/billing", icon: "CreditCard", badge: null },
      { id: "notifications", label: "Notifications", path: "/notifications", icon: "Bell", badge: "5" },
      { id: "admin", label: "Super Admin", path: "/admin", icon: "ShieldAlert", badge: "Admin" },
      { id: "settings", label: "Settings", path: "/settings", icon: "Settings", badge: null }
    ]
  }
];

export const PROCESSING_STATES = {
  WAITING: "waiting",
  UPLOADING: "uploading",
  VALIDATING: "validating",
  TRANSCRIBING: "transcribing",
  ANALYZING: "analyzing",
  DETECTING_HIGHLIGHTS: "detecting_highlights",
  REFRAMING: "reframing",
  RENDERING_CAPTIONS: "rendering_captions",
  READY_FOR_REVIEW: "ready_for_review",
  COMPLETED: "completed",
  FAILED: "failed",
  CANCELLED: "cancelled"
};
