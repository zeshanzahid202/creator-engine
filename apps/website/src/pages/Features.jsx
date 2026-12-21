import React from "react";
import {
  Activity,
  ArrowRight,
  Bot,
  CalendarClock,
  CheckSquare,
  Download,
  Film,
  Image,
  Mic,
  Palette,
  PenTool,
  Rocket,
  Scissors,
  Sparkles,
  Video,
  Workflow,
} from "lucide-react";

const STUDIO_WEB_URL = "http://127.0.0.1:3002/";

export function Features() {
  const studioList = [
    { icon: PenTool, title: "1. Design Studio", paradigm: "Canvas-First", desc: "Interactive Konva stage, SceneGraph v1.0 layers, smart snap guides, safe-zone overlays, and simultaneous PNG/JPEG/SVG/PDF/ZIP export." },
    { icon: Image, title: "2. Image Studio", paradigm: "Photography-First", desc: "OpenCV & NumPy luminance/contrast/saturation grading, LUT presets, Lanczos 2x upscaling, GrabCut matte cut & direct SceneGraph injection." },
    { icon: Film, title: "3. Video Studio", paradigm: "Timeline-First", desc: "Multi-clip non-linear timeline with split at playhead, per-clip speed (0.5x–2.0x), 9 FFmpeg xfade transitions, audio mux & WebM VP9 export." },
    { icon: Video, title: "4. AI Video Studio", paradigm: "Provider-Registry", desc: "Modular dispatch across local ComfyUI or configured external video synthesis endpoints with strict fail-closed truthfulness." },
    { icon: Mic, title: "5. Audio Studio", paradigm: "Waveform-First", desc: "WaveSurfer interactive regions, browser microphone capture, 96-bin PCM peak analysis, noise high-pass filtering & lossless WAV export." },
    { icon: Bot, title: "6. Writing Studio", paradigm: "Document-First", desc: "Markdown authoring (`marked`), brand compliance validation, creative brief synthesis & session-isolated AI routing." },
    { icon: Sparkles, title: "7. Animation Studio", paradigm: "Keyframe-First", desc: "Property keyframe scrubbing across opacity, translation, scale & rotation tracks with VP9 motion WebM output." },
    { icon: Palette, title: "8. BrandDNA Studio", paradigm: "Identity-First", desc: "Deterministic color palettes, WCAG contrast enforcement, 12-industry kits, and lexical blocklists across copy & layouts." },
    { icon: Rocket, title: "9. Campaign Factory", paradigm: "Campaign-Wall-First", desc: "One-click generation of synchronized 1:1, 4:5, 9:16 & 16:9 deliverables, QualityGate scoring & verified ZIP bundles." },
    { icon: Download, title: "10. Asset Library", paradigm: "Discovery-First", desc: "Unified 15-category browser combining clean-room CC0 stock, Openverse, Unsplash, Pixabay, Iconify & offline TypeVault fonts." },
    { icon: Scissors, title: "11. Clipping Studio", paradigm: "Candidate-First", desc: "PySceneDetect shot boundary detection, Whisper STT readiness reporting, SRT caption sidecars & batch vertical clip ZIP exports." },
    { icon: CalendarClock, title: "12. Publishing Studio", paradigm: "Calendar-First", desc: "Multi-platform aspect/caption validation, OAuth connection status visibility & portable `.ICS` editorial calendar downloads." },
    { icon: Activity, title: "13. Analytics Studio", paradigm: "Telemetry-First", desc: "Authentic SQLite event counts for projects, exports, storage footprint & render failure diagnostics with CSV reporting." },
    { icon: Workflow, title: "14. Automation Studio", paradigm: "Pipeline-First", desc: "Stateful 7-step production Workflow DAG with retry/cancel controls alongside spreadsheet-driven CSV Batch rendering." },
    { icon: CheckSquare, title: "15. Review & Collab", paradigm: "Audit-First", desc: "Stakeholder approval queues secured by SHA-256 token prefixes, threaded comments, and final release sign-off." },
    { icon: Activity, title: "16. Providers & Vault", paradigm: "BYOK & Vault", desc: "Encrypted Fernet local credential vault, 13-provider diagnostics, free-tier routing, and offline mode controls." },
  ];

  return (
    <div className="py-16 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
      <div className="text-center max-w-3xl mx-auto space-y-3">
        <span className="inline-block px-3 py-1 rounded-md text-xs font-mono bg-pearl-accent/10 text-pearl-accent dark:text-obsidian-sand border border-pearl-accent/25">
          COMPLETE SUITE · 15 CREATIVE STUDIOS + PROVIDERS &amp; VAULT
        </span>
        <h1 className="font-serif text-4xl sm:text-5xl font-bold text-pearl-text dark:text-white">
          Fifteen Purpose-Built Studios Under One Clean-Room OS
        </h1>
        <p className="text-base text-pearl-muted dark:text-obsidian-muted">
          Every studio connects directly to Creator Engine&apos;s FastAPI v1 endpoints, SQLite workspace store, and ATELIER Precision chrome.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {studioList.map((f) => {
          const Icon = f.icon;
          return (
            <div
              key={f.title}
              className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-pearl-accent/60 transition-all flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-4">
                  <div className="w-10 h-10 rounded-xl bg-pearl-accent/12 text-pearl-accent dark:text-obsidian-sand flex items-center justify-center">
                    <Icon className="w-5 h-5" />
                  </div>
                  <span className="font-mono text-[11px] px-2.5 py-0.5 rounded border border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted">
                    {f.paradigm}
                  </span>
                </div>
                <h3 className="font-serif text-lg font-bold text-pearl-text dark:text-white">{f.title}</h3>
                <p className="mt-2 text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">{f.desc}</p>
              </div>
              <div className="mt-6 pt-4 border-t border-pearl-border/60 dark:border-obsidian-border/60">
                <a
                  href={STUDIO_WEB_URL}
                  className="text-xs font-semibold text-pearl-accent dark:text-obsidian-sand inline-flex items-center gap-1 hover:underline"
                >
                  Open in Live Studio <ArrowRight className="w-3.5 h-3.5" />
                </a>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
