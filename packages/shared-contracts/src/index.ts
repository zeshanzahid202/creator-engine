/**
 * Clean-room shared contracts for Creator Engine unified architecture.
 */

export type AspectRatioPreset = "1:1" | "4:5" | "3:4" | "9:16" | "16:9" | "1.91:1" | "1.75:1" | "21:9" | "custom";

export type SafeZonePreset =
  | "square_clean"
  | "portrait_feed"
  | "ig_story"
  | "tiktok_reels"
  | "yt_shorts"
  | "yt_thumbnail"
  | "youtube_banner"
  | "landscape_web"
  | "presentation_slide"
  | "print_poster"
  | "business_card"
  | "instagram_square"
  | "instagram_4_5"
  | "tiktok_9_16"
  | "youtube_16_9";

export type AdaptiveLayoutFormat =
  | "square_post"
  | "portrait_post"
  | "story"
  | "reel"
  | "youtube_thumbnail"
  | "youtube_banner"
  | "landscape_ad"
  | "presentation_slide"
  | "print_poster"
  | "business_card"
  | "website_banner"
  | "custom";

export interface SafeZoneInsets {
  top: number;
  right: number;
  bottom: number;
  left: number;
}

export interface AdaptiveLayoutProfileSpec {
  id: AdaptiveLayoutFormat;
  label: string;
  aspectRatio: AspectRatioPreset;
  width: number;
  height: number;
  safeZonePreset: SafeZonePreset;
  category: string;
  minHeadlinePx: number;
  minBodyPx: number;
  ctaReservedBottom: number;
}

export const PLATFORM_SAFE_ZONES: Record<SafeZonePreset, SafeZoneInsets> = {
  square_clean: { top: 64, right: 64, bottom: 64, left: 64 },
  portrait_feed: { top: 72, right: 64, bottom: 96, left: 64 },
  ig_story: { top: 220, right: 64, bottom: 280, left: 64 },
  tiktok_reels: { top: 150, right: 140, bottom: 420, left: 64 },
  yt_shorts: { top: 140, right: 140, bottom: 380, left: 64 },
  yt_thumbnail: { top: 48, right: 64, bottom: 104, left: 64 },
  youtube_banner: { top: 180, right: 320, bottom: 180, left: 320 },
  landscape_web: { top: 56, right: 80, bottom: 56, left: 80 },
  presentation_slide: { top: 72, right: 96, bottom: 80, left: 96 },
  print_poster: { top: 84, right: 84, bottom: 96, left: 84 },
  business_card: { top: 44, right: 56, bottom: 44, left: 56 },
  instagram_square: { top: 64, right: 64, bottom: 64, left: 64 },
  instagram_4_5: { top: 72, right: 64, bottom: 96, left: 64 },
  tiktok_9_16: { top: 150, right: 140, bottom: 420, left: 64 },
  youtube_16_9: { top: 56, right: 80, bottom: 56, left: 80 },
};

export const PRESET_DIMENSIONS: Record<Exclude<AspectRatioPreset, "custom">, { width: number; height: number }> = {
  "1:1": { width: 1080, height: 1080 },
  "4:5": { width: 1080, height: 1350 },
  "3:4": { width: 1080, height: 1440 },
  "9:16": { width: 1080, height: 1920 },
  "16:9": { width: 1920, height: 1080 },
  "1.91:1": { width: 1200, height: 628 },
  "1.75:1": { width: 1050, height: 600 },
  "21:9": { width: 1920, height: 822 },
};

export const ADAPTIVE_FORMAT_PROFILES: Record<AdaptiveLayoutFormat, AdaptiveLayoutProfileSpec> = {
  square_post: {
    id: "square_post",
    label: "Square Post",
    aspectRatio: "1:1",
    width: 1080,
    height: 1080,
    safeZonePreset: "square_clean",
    category: "social_feed",
    minHeadlinePx: 44,
    minBodyPx: 22,
    ctaReservedBottom: 0,
  },
  portrait_post: {
    id: "portrait_post",
    label: "Portrait Post",
    aspectRatio: "4:5",
    width: 1080,
    height: 1350,
    safeZonePreset: "portrait_feed",
    category: "social_feed",
    minHeadlinePx: 46,
    minBodyPx: 24,
    ctaReservedBottom: 0,
  },
  story: {
    id: "story",
    label: "Story",
    aspectRatio: "9:16",
    width: 1080,
    height: 1920,
    safeZonePreset: "ig_story",
    category: "vertical_story",
    minHeadlinePx: 52,
    minBodyPx: 26,
    ctaReservedBottom: 180,
  },
  reel: {
    id: "reel",
    label: "Reel / Short",
    aspectRatio: "9:16",
    width: 1080,
    height: 1920,
    safeZonePreset: "tiktok_reels",
    category: "vertical_video",
    minHeadlinePx: 52,
    minBodyPx: 26,
    ctaReservedBottom: 260,
  },
  youtube_thumbnail: {
    id: "youtube_thumbnail",
    label: "YouTube Thumbnail",
    aspectRatio: "16:9",
    width: 1280,
    height: 720,
    safeZonePreset: "yt_thumbnail",
    category: "video_cover",
    minHeadlinePx: 56,
    minBodyPx: 24,
    ctaReservedBottom: 40,
  },
  landscape_ad: {
    id: "landscape_ad",
    label: "Landscape Ad",
    aspectRatio: "1.91:1",
    width: 1200,
    height: 628,
    safeZonePreset: "landscape_web",
    category: "display_ad",
    minHeadlinePx: 38,
    minBodyPx: 18,
    ctaReservedBottom: 0,
  },
  presentation_slide: {
    id: "presentation_slide",
    label: "Presentation Slide",
    aspectRatio: "16:9",
    width: 1920,
    height: 1080,
    safeZonePreset: "presentation_slide",
    category: "presentation",
    minHeadlinePx: 54,
    minBodyPx: 26,
    ctaReservedBottom: 0,
  },
  youtube_banner: {
    id: "youtube_banner",
    label: "YouTube Channel Banner",
    aspectRatio: "16:9",
    width: 2560,
    height: 1440,
    safeZonePreset: "youtube_banner",
    category: "channel_art",
    minHeadlinePx: 64,
    minBodyPx: 28,
    ctaReservedBottom: 0,
  },
  print_poster: {
    id: "print_poster",
    label: "Print Poster",
    aspectRatio: "3:4",
    width: 1080,
    height: 1440,
    safeZonePreset: "print_poster",
    category: "print",
    minHeadlinePx: 52,
    minBodyPx: 22,
    ctaReservedBottom: 0,
  },
  business_card: {
    id: "business_card",
    label: "Business Card",
    aspectRatio: "1.75:1",
    width: 1050,
    height: 600,
    safeZonePreset: "business_card",
    category: "print",
    minHeadlinePx: 34,
    minBodyPx: 16,
    ctaReservedBottom: 0,
  },
  website_banner: {
    id: "website_banner",
    label: "Website Hero Banner",
    aspectRatio: "21:9",
    width: 1920,
    height: 822,
    safeZonePreset: "landscape_web",
    category: "web_header",
    minHeadlinePx: 54,
    minBodyPx: 24,
    ctaReservedBottom: 0,
  },
  custom: {
    id: "custom",
    label: "Custom Dimensions",
    aspectRatio: "custom",
    width: 1080,
    height: 1080,
    safeZonePreset: "square_clean",
    category: "custom",
    minHeadlinePx: 32,
    minBodyPx: 16,
    ctaReservedBottom: 0,
  },
};

export interface BrandConfigContract {
  productName: string;
  organizationLabel: string;
  tagline: string;
  primaryAccentHex: string;
  secondaryAccentHex: string;
}

export const DEFAULT_WHITE_LABEL_CONFIG: BrandConfigContract = {
  productName: "Creator Engine",
  organizationLabel: "Studio Workspace",
  tagline: "Brand-Governed Creative Automation Infrastructure",
  primaryAccentHex: "#7650D7",
  secondaryAccentHex: "#49D5DF",
};

export const MODULE_MANIFEST_VERSION = "1.0.0";

export type ModuleCategory = "launcher" | "authoring" | "brand_assets_ops";

export interface ModuleManifestEntry {
  id: string;
  number: number;
  title: string;
  route: string;
  category: ModuleCategory;
  independent: boolean;
  capabilities: readonly string[];
  supportedInputMimes: readonly string[];
  supportedExportFormats: readonly string[];
  requiredPermission: "viewer" | "editor" | "admin";
  dependencies: readonly string[];
  docPath: string;
}

export const CREATOR_MODULE_MANIFEST: readonly ModuleManifestEntry[] = [
  { id: "overview", number: 0, title: "Project Launcher", route: "#/studio/overview", category: "launcher", independent: true, capabilities: ["create", "open", "recent"], supportedInputMimes: ["application/json"], supportedExportFormats: ["ceproj"], requiredPermission: "viewer", dependencies: [], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "design", number: 1, title: "1. Design Studio", route: "#/studio/design", category: "authoring", independent: true, capabilities: ["create", "open", "import", "export", "reflow"], supportedInputMimes: ["image/png", "image/jpeg", "image/svg+xml"], supportedExportFormats: ["svg", "png", "jpeg", "pdf", "zip"], requiredPermission: "editor", dependencies: ["scene-engine", "creative_renderer"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "images", number: 2, title: "2. Image Studio", route: "#/studio/images", category: "authoring", independent: true, capabilities: ["open", "import", "process", "export"], supportedInputMimes: ["image/png", "image/jpeg", "image/webp"], supportedExportFormats: ["png", "jpeg", "webp"], requiredPermission: "editor", dependencies: ["image_studio", "opencv"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "video", number: 3, title: "3. Video Studio", route: "#/studio/video", category: "authoring", independent: true, capabilities: ["open", "import", "compose", "export"], supportedInputMimes: ["video/webm", "video/mp4", "audio/wav"], supportedExportFormats: ["webm", "mp4"], requiredPermission: "editor", dependencies: ["video_composer", "ffmpeg"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "video-gen", number: 4, title: "4. AI Video Studio", route: "#/studio/video-gen", category: "authoring", independent: true, capabilities: ["create", "poll", "cancel", "export"], supportedInputMimes: ["image/png", "video/mp4"], supportedExportFormats: ["mp4", "webm"], requiredPermission: "editor", dependencies: ["video_gen_registry"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "audio", number: 5, title: "5. Audio Studio", route: "#/studio/audio", category: "authoring", independent: true, capabilities: ["open", "import", "process", "mix", "export"], supportedInputMimes: ["audio/wav", "audio/mpeg", "audio/ogg"], supportedExportFormats: ["wav"], requiredPermission: "editor", dependencies: ["audio_processor", "wavesurfer"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "writing", number: 6, title: "6. Writing Studio", route: "#/studio/writing", category: "authoring", independent: true, capabilities: ["create", "open", "generate", "export"], supportedInputMimes: ["text/plain", "text/markdown"], supportedExportFormats: ["txt", "md", "docx", "pdf"], requiredPermission: "editor", dependencies: ["provider_registry", "office_exporter"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "animation", number: 7, title: "7. Animation Studio", route: "#/studio/animation", category: "authoring", independent: false, capabilities: ["open", "animate", "export"], supportedInputMimes: ["image/svg+xml", "image/png"], supportedExportFormats: ["webm"], requiredPermission: "editor", dependencies: ["animation_exporter", "ffmpeg"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "brands", number: 8, title: "8. BrandDNA Studio", route: "#/studio/brands", category: "brand_assets_ops", independent: true, capabilities: ["create", "open", "validate", "export"], supportedInputMimes: ["application/json"], supportedExportFormats: ["json"], requiredPermission: "editor", dependencies: ["brand_dna", "quality_gate"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "campaigns", number: 9, title: "9. Campaign Factory", route: "#/studio/campaigns", category: "brand_assets_ops", independent: true, capabilities: ["create", "open", "orchestrate", "export"], supportedInputMimes: ["application/json"], supportedExportFormats: ["zip"], requiredPermission: "editor", dependencies: ["campaign_factory"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "assets", number: 10, title: "10. Asset Library", route: "#/studio/assets", category: "brand_assets_ops", independent: true, capabilities: ["browse", "import", "handoff", "export"], supportedInputMimes: ["image/png", "image/svg+xml", "audio/wav", "video/mp4"], supportedExportFormats: ["png", "svg", "wav", "zip"], requiredPermission: "viewer", dependencies: ["stock_library", "creative_elements", "font_library"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "clipping", number: 11, title: "11. Clipping Studio", route: "#/studio/clipping", category: "brand_assets_ops", independent: true, capabilities: ["import", "transcribe", "slice", "export"], supportedInputMimes: ["video/mp4", "video/webm"], supportedExportFormats: ["webm", "mp4", "srt"], requiredPermission: "editor", dependencies: ["faster_whisper", "scenedetect", "video_composer"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "publishing", number: 12, title: "12. Publishing Studio", route: "#/studio/publishing", category: "brand_assets_ops", independent: true, capabilities: ["create", "schedule", "export"], supportedInputMimes: ["image/png", "video/mp4", "video/webm"], supportedExportFormats: ["json"], requiredPermission: "editor", dependencies: ["publishing"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "analytics", number: 13, title: "13. Analytics Studio", route: "#/studio/analytics", category: "brand_assets_ops", independent: true, capabilities: ["inspect", "export"], supportedInputMimes: [], supportedExportFormats: ["json", "csv"], requiredPermission: "viewer", dependencies: ["usage"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "workflows", number: 14, title: "14. Automation Studio", route: "#/studio/workflows", category: "brand_assets_ops", independent: true, capabilities: ["create", "open", "execute", "retry", "export"], supportedInputMimes: ["text/csv", "application/json"], supportedExportFormats: ["zip", "json"], requiredPermission: "editor", dependencies: ["workflow_engine", "batch_engine"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "reviews", number: 15, title: "15. Review & Collab", route: "#/studio/reviews", category: "brand_assets_ops", independent: true, capabilities: ["open", "comment", "approve"], supportedInputMimes: [], supportedExportFormats: ["json"], requiredPermission: "viewer", dependencies: ["publishing"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
  { id: "integrations", number: 16, title: "16. Providers & Vault", route: "#/studio/integrations", category: "brand_assets_ops", independent: true, capabilities: ["configure", "diagnose", "revoke"], supportedInputMimes: [], supportedExportFormats: [], requiredPermission: "admin", dependencies: ["vault", "external_providers"], docPath: "docs/PRODUCT_FEATURE_MATRIX.csv" },
];

export interface AssetHandoffPayload {
  assetId: string;
  revisionId?: string;
  sourceModule: string;
  targetModule: string;
  mimeType: string;
  license?: string;
  sha256?: string;
  handoffMode: "link" | "duplicate";
}

export interface DocumentLifecycleState {
  documentId: string;
  revisionNo: number;
  contentHash: string;
  autosavedAt?: string;
  dirty: boolean;
}
