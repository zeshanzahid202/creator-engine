// Real product facts grounded in CREATOR_ENGINE_PROJECT_REPORT.md (zero invented metrics/clients/prices).

export const STUDIO_WEB_URL = "http://127.0.0.1:3002/";

export const REAL_METRICS = [
  { value: "16+1", label: "Modules + Launcher", detail: "13 working · 4 partial · 0 broken" },
  { value: "225", label: "API Operations", detail: "FastAPI v1 across 24 endpoint files" },
  { value: "43", label: "SQLite Tables", detail: "42 app tables + alembic_version" },
  { value: "2", label: "Typed SDKs", detail: "TypeScript & Python client packages" },
];

export const STUDIO_MODULES = [
  { num: "01", id: "design", name: "Design Studio", groupIdx: 0, paradigm: "Canvas-First", status: "WORKING", summary: "Konva interactive stage, SceneGraph v1.0, Boolean ops, cubic SVG path editor, symbols & SVG/PNG/PDF export." },
  { num: "02", id: "images", name: "Image Studio", groupIdx: 0, paradigm: "Grade-First", status: "WORKING", summary: "Upload, metadata strip, luminance/contrast/saturation/temperature controls, histogram & before/after split." },
  { num: "03", id: "video", name: "Video Studio", groupIdx: 1, paradigm: "Timeline-First", status: "WORKING", summary: "Multi-clip timeline, undo/redo, V1 lock, A1 mute/gain, SRT captions, LUT presets & FFmpeg MP4 compose." },
  { num: "04", id: "video-gen", name: "AI Video Studio", groupIdx: 1, paradigm: "Provider-Gated", status: "PARTIAL", summary: "Persistent job queue, paid consent gate & honest fail-closed 503 without configured keys or local ComfyUI." },
  { num: "05", id: "audio", name: "Audio Studio", groupIdx: 2, paradigm: "Waveform-First", status: "WORKING", summary: "WaveSurfer waveform, 6 DSP presets, 2-track WAV mix, undo/redo & local SAPI5 TTS voiceover." },
  { num: "06", id: "writing", name: "Writing Studio", groupIdx: 2, paradigm: "Document-First", status: "WORKING", summary: "Markdown editor, LTR/RTL toggle, Find & Replace, revision restore, DOCX/PPTX/PDF export & Copilot." },
  { num: "07", id: "animation", name: "Animation Studio", groupIdx: 3, paradigm: "Keyframe-First", status: "WORKING", summary: "Motion projects, 15/24/30 FPS, loop, custom keyframes (opacity/x/y/rotation/scaleX) & WebM export." },
  { num: "08", id: "brands", name: "BrandDNA Studio", groupIdx: 3, paradigm: "Governance-First", status: "WORKING", summary: "Versioned BrandDNA v1.0, JSON import/export, QualityGate WCAG checks & cross-studio token transfer." },
  { num: "09", id: "campaigns", name: "Campaign Factory", groupIdx: 4, paradigm: "Matrix-First", status: "WORKING", summary: "Structured briefs → synchronized 1:1 / 9:16 / 16:9 deliverables, provenance ZIP & 7-step pipeline." },
  { num: "10", id: "assets", name: "Asset Library", groupIdx: 4, paradigm: "Unified-Search", status: "WORKING", summary: "19 clean-room stock items, 48 vector elements, 42 templates, optional MP4/WAV packs & 65 font catalog entries." },
  { num: "11", id: "clipping", name: "Clipping Studio", groupIdx: 5, paradigm: "Candidate-First", status: "WORKING", summary: "Candidate queue (approve/reject/remove), smart reframe, timed transcript editor, burn-in captions & batch export." },
  { num: "12", id: "publishing", name: "Publishing Studio", groupIdx: 5, paradigm: "Calendar-First", status: "PARTIAL", summary: "QUEUE/DAY/WEEK/MONTH views, timezone, .ICS export & checklist; live OAuth publish gated (503)." },
  { num: "13", id: "analytics", name: "Analytics Studio", groupIdx: 6, paradigm: "SQLite-Local", status: "PARTIAL", summary: "Real local SQLite operational metrics & CSV/JSON export; external OAuth social insights not yet connected." },
  { num: "14", id: "workflows", name: "Automation Studio", groupIdx: 6, paradigm: "DAG-First", status: "WORKING", summary: "Interactive WorkflowCanvas with typed ports & cycle rejection, recipes, CSV batch ZIP & retry/cancel." },
  { num: "15", id: "reviews", name: "Review & Collab", groupIdx: 7, paradigm: "Approval-First", status: "PARTIAL", summary: "Hashed tokens, coordinate/timecode comment pins, stale-approval 409 guard & RBAC; polling (no WebSockets)." },
  { num: "16", id: "integrations", name: "Providers & Vault", groupIdx: 7, paradigm: "BYOK-Vault", status: "WORKING", summary: "Fernet-encrypted vault, live model discovery, free-tier filter, Offline Mode, webhooks, CLI & Python SDK." },
];

export const SHOWCASE_GROUPS = [
  {
    code: "01",
    title: "Design & Image",
    subtitle: "Interactive SceneGraph authoring paired with deterministic luminance and matte grading.",
    modules: [STUDIO_MODULES[0], STUDIO_MODULES[1]],
    timecode: "00:01:04:00",
    ratio: "1:1 / 4:5 / 16:9",
  },
  {
    code: "02",
    title: "Video & AI Video",
    subtitle: "Multi-clip local FFmpeg timeline alongside a strictly gated, honest AI video provider registry.",
    modules: [STUDIO_MODULES[2], STUDIO_MODULES[3]],
    timecode: "00:02:18:12",
    ratio: "16:9 / 9:16",
  },
  {
    code: "03",
    title: "Audio & Writing",
    subtitle: "WaveSurfer waveform mastering with local TTS and Markdown/DOCX/PDF brand-checked documents.",
    modules: [STUDIO_MODULES[4], STUDIO_MODULES[5]],
    timecode: "00:03:42:08",
    ratio: "PCM WAV / DOCX",
  },
  {
    code: "04",
    title: "Animation & BrandDNA",
    subtitle: "Keyframe motion timelines governed by versioned WCAG contrast rules and lexical locks.",
    modules: [STUDIO_MODULES[6], STUDIO_MODULES[7]],
    timecode: "00:04:55:20",
    ratio: "15 / 24 / 30 FPS",
  },
  {
    code: "05",
    title: "Campaigns & Assets",
    subtitle: "One brief expanded across synchronized channel formats, backed by 42 templates and 19 stock items.",
    modules: [STUDIO_MODULES[8], STUDIO_MODULES[9]],
    timecode: "00:06:12:04",
    ratio: "ZIP + PROVENANCE",
  },
  {
    code: "06",
    title: "Clipping & Publishing",
    subtitle: "Shot-boundary clipping and .ICS editorial calendars — live OAuth publishing held fail-closed.",
    modules: [STUDIO_MODULES[10], STUDIO_MODULES[11]],
    timecode: "00:07:28:16",
    ratio: "9:16 / .ICS",
  },
  {
    code: "07",
    title: "Analytics & Automation",
    subtitle: "Real SQLite operational counters paired with a cycle-checked WorkflowCanvas and CSV batch runner.",
    modules: [STUDIO_MODULES[12], STUDIO_MODULES[13]],
    timecode: "00:08:40:00",
    ratio: "DAG / CSV",
  },
  {
    code: "08",
    title: "Review & Providers",
    subtitle: "Pinned review approvals with stale-hash protection plus an encrypted local Fernet credential vault.",
    modules: [STUDIO_MODULES[14], STUDIO_MODULES[15]],
    timecode: "00:10:00:00",
    ratio: "RBAC / FERNET",
  },
];

export const WORKFLOW_CHECKPOINTS = [
  { step: "01", title: "Workspace Auth", detail: "Local Argon2id registration/login with revocable HS256 JWT stored in SQLite." },
  { step: "02", title: "Project & .ceproj", detail: "Create, rename, duplicate, archive, restore, export or import portable .ceproj bundles." },
  { step: "03", title: "BrandDNA Lock", detail: "Define palette tokens, WCAG contrast floor, tone rules and restricted lexicon terms." },
  { step: "04", title: "Asset Ingestion", detail: "Pull clean-room stock, 48 vector elements, uploads, or optional SHA-256 starter packs." },
  { step: "05", title: "Design & Image", detail: "Compose multi-layer SceneGraph v1.0 layouts on Konva with calibrated image grades." },
  { step: "06", title: "Copy & Voice", detail: "Draft LTR/RTL Markdown briefs, run brand compliance checks, mix WAV audio & local TTS." },
  { step: "07", title: "Motion & Video", detail: "Cut multi-clip timelines, tune speed, add SRT captions, keyframes & FFmpeg renders." },
  { step: "08", title: "Campaign Reflow", detail: "Generate synchronized 1:1, 4:5, 9:16 and 16:9 deliverables in one provenance ZIP." },
  { step: "09", title: "QualityGate Audit", detail: "Deterministic contrast, safe-zone, font and lexicon gate checks before export." },
  { step: "10", title: "Review & Hash Lock", detail: "Pin coordinate/timecode comments with stale-approval 409 guards and role checks." },
  { step: "11", title: "Export & Schedule", detail: "Save portable .ceproj/.zip, .ICS calendars & local operational telemetry (no fake publish)." },
];

export const SAMPLE_CAMPAIGN_WALL = [
  { code: "SPEC-01", sector: "Luxury & Fashion", title: "Maison — Botanical Elixir Launch", ratios: "1:1 · 4:5 · 9:16 · 16:9" },
  { code: "SPEC-02", sector: "Architecture", title: "Forma — Travertine Pavilion Monograph", ratios: "1:1 · 4:5 · 16:9" },
  { code: "SPEC-03", sector: "Technology", title: "Orbit — Referent-01 Acoustic Series", ratios: "1:1 · 9:16 · 16:9" },
  { code: "SPEC-04", sector: "Food & Beverage", title: "Botanica — Uji Matcha Pantry System", ratios: "1:1 · 4:5 · 9:16" },
  { code: "SPEC-05", sector: "Real Estate", title: "Alder & Stone — Hillside Residences", ratios: "1:1 · 16:9" },
  { code: "SPEC-06", sector: "Travel & Cinema", title: "Horizon — North Atlantic Documentary", ratios: "2.39:1 · 16:9 · 9:16" },
];

export const HONEST_LIMITS = [
  { area: "04 · AI Video Studio", state: "PARTIAL", note: "Needs configured external provider API keys or a running local ComfyUI instance; returns fail-closed HTTP 503 otherwise." },
  { area: "12 · Publishing Studio", state: "PARTIAL", note: "Calendar views and .ICS export work offline; live OAuth publishing (YouTube, Meta, LinkedIn, TikTok) awaits approved credentials." },
  { area: "13 · Analytics Studio", state: "PARTIAL", note: "Reports real local SQLite operational counts and CSV/JSON exports only; external social platform insights are not connected." },
  { area: "15 · Review & Collab", state: "PARTIAL", note: "Uses authenticated event polling, not WebSockets or multi-user CRDT live canvas cursors." },
];
