import React, { useState } from "react";
import { Link } from "react-router-dom";
import {
  Sparkles,
  ArrowRight,
  Play,
  Pause,
  Scissors,
  Film,
  Subtitles,
  Smartphone,
  Sliders,
  SunMedium,
  PenTool,
  Image,
  Calendar,
  TrendingUp,
  Cpu,
  CheckCircle2,
  ChevronDown,
  Layers,
  Zap,
  Shield,
  Volume2,
  Eye,
  Share2
} from "lucide-react";
import { Badge, Button, Card, CardContent } from "@unierax/ui";

export function Home() {
  // Before / After slider state
  const [sliderPos, setSliderPos] = useState(50);
  const [isPlaying, setIsPlaying] = useState(false);
  const [selectedCaptionStyle, setSelectedCaptionStyle] = useState("karaoke");
  const [faqOpen, setFaqOpen] = useState(null);

  // Demo clip selection
  const [activeClipIndex, setActiveClipIndex] = useState(0);

  const sampleClips = [
    {
      title: "The Zero-To-$100k Distribution Secret",
      duration: "0:42",
      viralScore: 94,
      hook: "If you have 10 followers or 100,000, this one algorithmic shift...",
      topic: "Growth Strategy",
      viewsEst: "140K - 280K"
    },
    {
      title: "Why 99% Of Creators Burn Out In Month 3",
      duration: "0:56",
      viralScore: 89,
      hook: "The biggest bottleneck isn't filming—it's formatting for 5 apps.",
      topic: "Creator Psychology",
      viewsEst: "95K - 180K"
    },
    {
      title: "How Multi-Agent AI Edits Raw 4K Footage",
      duration: "0:38",
      viralScore: 92,
      hook: "Instead of spending 6 hours in Premiere, let local AI reframe it.",
      topic: "Tech & Workflow",
      viewsEst: "110K - 220K"
    }
  ];

  const captionStyles = [
    {
      id: "karaoke",
      name: "Viral Karaoke",
      previewText: "ONE VIDEO. ENDLESS POSSIBILITIES.",
      highlightColor: "text-amber-400 font-extrabold tracking-wide uppercase bg-black/60 px-2 py-0.5 rounded shadow-lg",
      description: "Word-by-word bouncing highlight made famous by top tech YouTubers."
    },
    {
      id: "neon",
      name: "Cyber Neon Glow",
      previewText: "SCALE YOUR CONTENT EMPIRE",
      highlightColor: "text-cyan-400 drop-shadow-[0_0_12px_rgba(73,213,223,0.9)] uppercase font-mono tracking-widest",
      description: "Futuristic glow typography tuned for tech and gaming channels."
    },
    {
      id: "minimal",
      name: "Modern Editorial",
      previewText: "The modern content operating system.",
      highlightColor: "text-purple-300 font-serif italic tracking-normal underline decoration-purple-500",
      description: "Elegant, documentary-style subtitles for podcasts and long-form breakdowns."
    }
  ];

  const faqs = [
    {
      q: "How does UniEraX differ from generic clipping dashboards?",
      a: "UniEraX is a full creative operating system, not just an API wrapper. It unifies local AI transcription (Faster-Whisper INT8), computer vision speaker tracking (MediaPipe), a multi-track Creator Canvas timeline editor, and agency team governance in one seamless privacy-first workspace."
    },
    {
      q: "Can I run UniEraX completely on local hardware without cloud subscriptions?",
      a: "Yes. Our architecture prioritizes local-first processing. With Faster-Whisper, PySceneDetect, and MediaPipe CPU models, you can run transcriptions and reframing locally on an 8GB RAM machine without paying per-minute API fees."
    },
    {
      q: "What video formats and aspect ratios are supported?",
      a: "UniEraX supports all major formats (MP4, MOV, MKV, WebM) and provides instant smart conversions between 16:9 Landscape, 9:16 Vertical (TikTok/Reels/Shorts), 1:1 Square (LinkedIn/Instagram), and 4:5 Portrait."
    },
    {
      q: "Is there multi-client workspace support for agencies?",
      a: "Yes. The Agency Studio provides multi-tenant spaces, per-client brand kits, team permissions, approval queues, and white-label report exports for client sign-offs."
    }
  ];

  return (
    <div className="flex flex-col min-h-screen">
      {/* 1. CINEMATIC HERO SECTION */}
      <section className="relative overflow-hidden pt-24 pb-20 lg:pt-32 lg:pb-32">
        {/* Ambient Gradient Glows */}
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[700px] h-[450px] bg-gradient-to-tr from-obsidian-accent/20 via-obsidian-ai/15 to-transparent blur-3xl pointer-events-none rounded-full" />

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 text-center">
          {/* Phase 01 Live Badge */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-pearl-elevated dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-xs font-medium text-pearl-muted dark:text-obsidian-muted mb-8 shadow-sm">
            <span className="w-2 h-2 rounded-full bg-obsidian-ai animate-pulse" />
            <span className="text-pearl-text dark:text-white font-semibold">Phase 01 Active</span>
            <span>•</span>
            <span>Local AI-Powered Content Operating System</span>
          </div>

          {/* Main Headline */}
          <h1 className="font-heading text-4xl sm:text-6xl lg:text-7xl font-bold tracking-tight text-pearl-text dark:text-white max-w-5xl mx-auto leading-[1.1]">
            One Video.{" "}
            <span className="bg-gradient-to-r from-pearl-accent via-purple-500 to-pearl-ai dark:from-obsidian-accent dark:via-purple-400 dark:to-obsidian-ai bg-clip-text text-transparent">
              Endless Possibilities.
            </span>
          </h1>

          {/* Subtitle */}
          <p className="mt-6 text-lg sm:text-xl text-pearl-muted dark:text-obsidian-muted max-w-3xl mx-auto leading-relaxed">
            Transform long-form podcasts, webinars, and masterclasses into dozens of viral, studio-grade vertical clips with automated speech alignment, smart subject tracking, and multi-track canvas editing.
          </p>

          {/* CTA Buttons */}
          <div className="mt-10 flex flex-col sm:flex-row items-center justify-center gap-4">
            <a
              href="http://localhost:3001"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3.5 rounded-xl font-semibold text-base bg-gradient-to-r from-pearl-accent to-purple-600 dark:from-obsidian-accent dark:to-purple-500 text-white dark:text-obsidian-bg shadow-xl shadow-purple-500/25 hover:brightness-110 active:scale-95 transition-all"
            >
              <Sparkles className="w-5 h-5" />
              <span>Launch Creator Studio (Port 3001)</span>
              <ArrowRight className="w-4 h-4 ml-1" />
            </a>
            <Link
              to="/editor"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl font-medium text-base bg-pearl-elevated dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-obsidian-text hover:bg-pearl-border/40 dark:hover:bg-obsidian-elevated transition-colors"
            >
              <Film className="w-5 h-5 text-pearl-accent dark:text-obsidian-accent" />
              <span>Explore Creator Canvas</span>
            </Link>
          </div>

          {/* Quick Value Metrics (Labeled Demonstration Baseline) */}
          <div className="mt-14 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto">
            <div className="p-4 rounded-xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-center">
              <div className="font-heading text-2xl font-bold text-pearl-text dark:text-white">INT8 Whisper</div>
              <div className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">4x Faster Local CPU Transcripts</div>
            </div>
            <div className="p-4 rounded-xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-center">
              <div className="font-heading text-2xl font-bold text-pearl-text dark:text-white">9:16 Vision</div>
              <div className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">Automatic MediaPipe Speaker Focus</div>
            </div>
            <div className="p-4 rounded-xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-center">
              <div className="font-heading text-2xl font-bold text-pearl-text dark:text-white">Multi-Track</div>
              <div className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">Full In-Browser Canvas Timeline</div>
            </div>
            <div className="p-4 rounded-xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-center">
              <div className="font-heading text-2xl font-bold text-pearl-text dark:text-white">Zero API Fees</div>
              <div className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">Private Local AI Processing</div>
            </div>
          </div>
        </div>
      </section>

      {/* 2. INTERACTIVE PRODUCT PREVIEW SHOWCASE */}
      <section className="py-12 border-y border-pearl-border/60 dark:border-obsidian-border/60 bg-pearl-surface/40 dark:bg-obsidian-surface/30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-10">
            <Badge variant="ai" className="mb-3">
              <Sparkles className="w-3.5 h-3.5 mr-1" /> Creator Operating System
            </Badge>
            <h2 className="font-heading text-3xl font-bold text-pearl-text dark:text-white">
              A Unified Creative Command Center
            </h2>
            <p className="mt-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              Everything from speech detection and highlight ranking to dynamic subtitles and canvas timelines in a single reactive interface.
            </p>
          </div>

          {/* Interactive Workspace Mockup Frame */}
          <div className="rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface shadow-2xl overflow-hidden">
            {/* Window Header */}
            <div className="h-10 px-4 bg-pearl-elevated dark:bg-obsidian-elevated flex items-center justify-between border-b border-pearl-border dark:border-obsidian-border">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full bg-red-500/80" />
                <span className="w-3 h-3 rounded-full bg-amber-500/80" />
                <span className="w-3 h-3 rounded-full bg-emerald-500/80" />
                <span className="ml-3 font-mono text-xs text-pearl-muted dark:text-obsidian-muted">
                  UniEraX Studio OS — Alex_Hormozi_Interview_4K.mp4
                </span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-obsidian-ai/15 text-obsidian-ai">
                  Local Whisper INT8 Active
                </span>
              </div>
            </div>

            {/* Simulated 3-Column Studio Interface */}
            <div className="grid grid-cols-1 lg:grid-cols-12 min-h-[500px]">
              {/* Left Column: Clips & Highlights */}
              <div className="lg:col-span-3 border-r border-pearl-border dark:border-obsidian-border p-4 bg-pearl-bg/50 dark:bg-obsidian-bg/50 space-y-3">
                <div className="flex items-center justify-between text-xs font-semibold">
                  <span>Detected Viral Clips (3)</span>
                  <span className="text-obsidian-ai font-mono">1080x1920</span>
                </div>
                {sampleClips.map((clip, idx) => (
                  <div
                    key={idx}
                    onClick={() => setActiveClipIndex(idx)}
                    className={`p-3 rounded-xl border transition-all cursor-pointer ${
                      activeClipIndex === idx
                        ? "bg-pearl-elevated dark:bg-obsidian-elevated border-obsidian-accent shadow-md"
                        : "bg-pearl-surface dark:bg-obsidian-surface border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent/40"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-obsidian-accent">{clip.duration}</span>
                      <span className="text-[11px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-500">
                        Score: {clip.viralScore}/100
                      </span>
                    </div>
                    <p className="text-xs font-medium text-pearl-text dark:text-white mt-1.5 line-clamp-2">
                      {clip.title}
                    </p>
                    <p className="text-[11px] text-pearl-muted dark:text-obsidian-muted mt-1 italic line-clamp-1">
                      "{clip.hook}"
                    </p>
                  </div>
                ))}
              </div>

              {/* Center Column: 9:16 Vertical Preview Player */}
              <div className="lg:col-span-6 p-6 flex flex-col items-center justify-center bg-black/40 relative">
                <div className="w-[240px] aspect-[9/16] bg-obsidian-surface rounded-2xl border-2 border-obsidian-border shadow-2xl relative overflow-hidden flex flex-col justify-between p-4">
                  {/* Speaker Face Tracking Box */}
                  <div className="absolute top-10 left-8 right-8 h-32 border border-obsidian-ai/60 rounded-lg pointer-events-none flex items-start justify-end p-1">
                    <span className="text-[9px] font-mono bg-obsidian-ai/80 text-obsidian-bg px-1 rounded">
                      Speaker Center
                    </span>
                  </div>

                  {/* Top Overlay */}
                  <div className="flex justify-between items-center text-[10px] text-white/70">
                    <span className="bg-black/60 px-2 py-0.5 rounded-full">Sample Demonstration</span>
                    <span className="bg-emerald-500/80 text-black px-1.5 py-0.5 rounded font-bold">94%</span>
                  </div>

                  {/* Dynamic Caption Overlay */}
                  <div className="text-center z-10 my-auto">
                    <p className="text-xs font-extrabold uppercase text-amber-300 drop-shadow-[0_2px_4px_rgba(0,0,0,0.9)] bg-black/70 px-2 py-1 rounded inline-block">
                      ONE VIDEO. ENDLESS POSSIBILITIES.
                    </p>
                  </div>

                  {/* Social Platform Safe Zone Guides */}
                  <div className="border-t border-dashed border-white/20 pt-2 flex justify-between text-[9px] text-white/50 font-mono">
                    <span>TikTok Safe Zone</span>
                    <span>1080x1920</span>
                  </div>
                </div>

                <div className="mt-4 flex items-center gap-3">
                  <Button size="sm" variant="ai" onClick={() => setIsPlaying(!isPlaying)}>
                    {isPlaying ? <Pause className="w-4 h-4 mr-1" /> : <Play className="w-4 h-4 mr-1" />}
                    {isPlaying ? "Pause Preview" : "Play Sample"}
                  </Button>
                  <a href="http://localhost:3001/editor">
                    <Button size="sm" variant="secondary">
                      Open in Creator Canvas
                    </Button>
                  </a>
                </div>
              </div>

              {/* Right Column: AI Inspector & Caption Controls */}
              <div className="lg:col-span-3 border-l border-pearl-border dark:border-obsidian-border p-4 bg-pearl-bg/50 dark:bg-obsidian-bg/50 space-y-4">
                <div className="text-xs font-semibold text-pearl-text dark:text-white">
                  Active Clip Inspector
                </div>
                <div className="space-y-2">
                  <label className="text-[11px] text-pearl-muted dark:text-obsidian-muted">Target Aspect Ratio</label>
                  <div className="grid grid-cols-3 gap-1">
                    <button className="px-2 py-1 text-xs rounded bg-obsidian-accent text-obsidian-bg font-bold">9:16</button>
                    <button className="px-2 py-1 text-xs rounded bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border">1:1</button>
                    <button className="px-2 py-1 text-xs rounded bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border">16:9</button>
                  </div>
                </div>

                <div className="space-y-2">
                  <label className="text-[11px] text-pearl-muted dark:text-obsidian-muted">Caption Animation</label>
                  <select
                    value={selectedCaptionStyle}
                    onChange={(e) => setSelectedCaptionStyle(e.target.value)}
                    className="w-full text-xs p-2 rounded-lg bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border"
                  >
                    <option value="karaoke">Viral Karaoke (Bounce)</option>
                    <option value="neon">Cyber Neon Glow</option>
                    <option value="minimal">Modern Editorial</option>
                  </select>
                </div>

                <div className="p-3 rounded-xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-2">
                  <div className="text-[11px] font-semibold">Predicted Metrics (Sample Baseline)</div>
                  <div className="flex justify-between text-xs">
                    <span className="text-pearl-muted dark:text-obsidian-muted">Potential Views:</span>
                    <span className="font-mono text-emerald-400">{sampleClips[activeClipIndex].viewsEst}</span>
                  </div>
                  <div className="flex justify-between text-xs">
                    <span className="text-pearl-muted dark:text-obsidian-muted">Topic:</span>
                    <span>{sampleClips[activeClipIndex].topic}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3. BEFORE & AFTER INTERACTIVE VIDEO COMPARISON */}
      <section className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-3xl mx-auto mb-12">
          <Badge variant="primary" className="mb-3">
            <Smartphone className="w-3.5 h-3.5 mr-1" /> Smart Reframe & Enhancement
          </Badge>
          <h2 className="font-heading text-3xl sm:text-4xl font-bold text-pearl-text dark:text-white">
            See the Transformation: Raw 16:9 to Viral 9:16
          </h2>
          <p className="mt-3 text-base text-pearl-muted dark:text-obsidian-muted">
            Drag the interactive slider to compare raw unedited footage against UniEraX AI-reframed, color-graded, and auto-captioned output.
          </p>
        </div>

        <div className="max-w-4xl mx-auto rounded-2xl overflow-hidden border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface shadow-2xl relative select-none">
          {/* Comparison Container */}
          <div className="relative aspect-[16/9] w-full overflow-hidden bg-black">
            {/* BEFORE LAYER (Raw Footage) */}
            <div className="absolute inset-0 flex items-center justify-center bg-gradient-to-br from-zinc-900 to-zinc-950">
              <div className="text-center space-y-3 p-6 opacity-70">
                <span className="px-3 py-1 rounded bg-zinc-800 text-zinc-300 font-mono text-xs uppercase tracking-wider">
                  Before: Raw 16:9 Master
                </span>
                <p className="text-lg font-heading text-zinc-400 max-w-md">
                  Horizontal wide shot, no speaker tracking, zero captions, flat camera color profile.
                </p>
              </div>
            </div>

            {/* AFTER LAYER (Enhanced, Reframed, Captioned) */}
            <div
              className="absolute inset-y-0 left-0 overflow-hidden bg-gradient-to-tr from-obsidian-bg via-obsidian-surface to-purple-950 border-r-2 border-obsidian-ai shadow-2xl"
              style={{ width: `${sliderPos}%` }}
            >
              <div className="w-full h-full flex items-center justify-center p-6 relative">
                {/* Simulated 9:16 active window inside */}
                <div className="w-[180px] aspect-[9/16] rounded-xl border-2 border-obsidian-ai bg-black/80 flex flex-col justify-between p-3 shadow-2xl">
                  <span className="text-[9px] font-mono bg-obsidian-ai text-black font-bold px-1.5 py-0.5 rounded self-start">
                    After: UniEraX 9:16
                  </span>
                  <div className="text-center">
                    <span className="text-[10px] font-black uppercase text-amber-300 bg-black/80 px-2 py-0.5 rounded shadow">
                      ALGORITHM BREAKTHROUGH
                    </span>
                  </div>
                  <div className="text-[8px] font-mono text-emerald-400">
                    LUT: Cinematic Teal & Orange
                  </div>
                </div>

                <div className="absolute top-4 left-4">
                  <span className="px-3 py-1 rounded bg-obsidian-ai/20 text-obsidian-ai border border-obsidian-ai/40 font-mono text-xs uppercase tracking-wider">
                    After: AI Reframe + Dynamic Captions + LUT
                  </span>
                </div>
              </div>
            </div>

            {/* Range Input Slider Control */}
            <input
              type="range"
              min="0"
              max="100"
              value={sliderPos}
              onChange={(e) => setSliderPos(Number(e.target.value))}
              className="absolute inset-0 w-full h-full opacity-0 cursor-ew-resize z-30"
              aria-label="Comparison slider"
            />

            {/* Divider Handle Visual */}
            <div
              className="absolute top-0 bottom-0 pointer-events-none z-20 flex items-center justify-center"
              style={{ left: `${sliderPos}%` }}
            >
              <div className="w-8 h-8 rounded-full bg-obsidian-ai text-obsidian-bg flex items-center justify-center shadow-lg -ml-4 font-bold text-xs">
                ↔
              </div>
            </div>
          </div>

          {/* Bottom legend */}
          <div className="p-4 bg-pearl-elevated dark:bg-obsidian-elevated flex items-center justify-between text-xs text-pearl-muted dark:text-obsidian-muted">
            <span>← Raw Unedited Video (0%)</span>
            <span className="font-mono font-semibold text-pearl-accent dark:text-obsidian-accent">
              Slider Position: {sliderPos}%
            </span>
            <span>UniEraX Enhanced Studio Output (100%) →</span>
          </div>
        </div>
      </section>

      {/* 4. FEATURE BENTO GRID */}
      <section className="py-20 border-t border-pearl-border/60 dark:border-obsidian-border/60 bg-pearl-surface/30 dark:bg-obsidian-surface/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <Badge variant="ai" className="mb-3">
              <Layers className="w-3.5 h-3.5 mr-1" /> Full Creative Stack
            </Badge>
            <h2 className="font-heading text-3xl sm:text-4xl font-bold text-pearl-text dark:text-white">
              Built for Modern Creators & Content Engines
            </h2>
            <p className="mt-3 text-base text-pearl-muted dark:text-obsidian-muted">
              Every tool engineered to work seamlessly together under one unified design system.
            </p>
          </div>

          {/* Bento Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Bento Card 1: AI Clipping Studio (Large 2-col) */}
            <div className="md:col-span-2 p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent/40 transition-all flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 rounded-xl bg-obsidian-accent/15 flex items-center justify-center text-obsidian-accent mb-6">
                  <Scissors className="w-6 h-6" />
                </div>
                <h3 className="font-heading text-2xl font-bold text-pearl-text dark:text-white">
                  Intelligent Clip Extraction & Scoring
                </h3>
                <p className="mt-3 text-pearl-muted dark:text-obsidian-muted leading-relaxed">
                  Our dual-pass algorithm evaluates Whisper transcripts for punchy hooks and topic coherence, while PySceneDetect flags natural camera cuts. Generates 30–60 second vertical clips with zero hallucinated edits.
                </p>
              </div>
              <div className="mt-8 pt-6 border-t border-pearl-border/60 dark:border-obsidian-border/60 flex items-center justify-between text-xs font-mono text-pearl-muted dark:text-obsidian-muted">
                <span>Modules: Faster-Whisper + PySceneDetect</span>
                <Link to="/clipping" className="text-obsidian-accent font-semibold flex items-center gap-1 hover:underline">
                  Explore Studio <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>

            {/* Bento Card 2: Smart Reframe */}
            <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-obsidian-ai/40 transition-all flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 rounded-xl bg-obsidian-ai/15 flex items-center justify-center text-obsidian-ai mb-6">
                  <Smartphone className="w-6 h-6" />
                </div>
                <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">
                  Smart Reframe 9:16
                </h3>
                <p className="mt-3 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
                  Active speaker detection powered by MediaPipe. Never lose the speaker outside the 9:16 crop window with smoothed camera pans.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-pearl-border/60 dark:border-obsidian-border/60 text-xs font-mono text-obsidian-ai">
                Safe-zone guides for TikTok & Reels
              </div>
            </div>

            {/* Bento Card 3: Creator Canvas Video Editor */}
            <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-purple-500/40 transition-all flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 rounded-xl bg-purple-500/15 flex items-center justify-center text-purple-400 mb-6">
                  <Film className="w-6 h-6" />
                </div>
                <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">
                  Creator Canvas Editor
                </h3>
                <p className="mt-3 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
                  Multi-track timeline with interactive audio waveforms (WaveSurfer.js), video trimming, text overlays, and layer transforms.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-pearl-border/60 dark:border-obsidian-border/60 text-xs font-mono text-purple-400">
                Desktop-first professional editing
              </div>
            </div>

            {/* Bento Card 4: AI Writing Studio */}
            <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-emerald-500/40 transition-all flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 rounded-xl bg-emerald-500/15 flex items-center justify-center text-emerald-400 mb-6">
                  <PenTool className="w-6 h-6" />
                </div>
                <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">
                  AI Writing Studio
                </h3>
                <p className="mt-3 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
                  Generate viral hooks, YouTube descriptions, TikTok captions, hashtags, and complete scripts from your spoken transcript.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-pearl-border/60 dark:border-obsidian-border/60 text-xs font-mono text-emerald-400">
                Supports Local Ollama models
              </div>
            </div>

            {/* Bento Card 5: Thumbnail Studio (Fabric.js) */}
            <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-amber-500/40 transition-all flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 rounded-xl bg-amber-500/15 flex items-center justify-center text-amber-400 mb-6">
                  <Image className="w-6 h-6" />
                </div>
                <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">
                  Thumbnail Studio
                </h3>
                <p className="mt-3 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
                  Interactive canvas design suite with text shadows, background cutout overlays, sticker badges, and high-DPI export.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-pearl-border/60 dark:border-obsidian-border/60 text-xs font-mono text-amber-400">
                Fabric.js Object Canvas
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 5. PRODUCT WORKFLOW PIPELINE */}
      <section className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-3xl mx-auto mb-16">
          <Badge variant="default" className="mb-3">
            <Zap className="w-3.5 h-3.5 mr-1" /> End-to-End Pipeline
          </Badge>
          <h2 className="font-heading text-3xl sm:text-4xl font-bold text-pearl-text dark:text-white">
            From Raw Master to Distributed Content in 4 Steps
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 relative">
          {[
            {
              step: "01",
              title: "Ingest & Transcribe",
              desc: "Upload long-form 4K/1080p video. Faster-Whisper transcribes with word-level timestamps on local CPU."
            },
            {
              step: "02",
              title: "Topic Segmentation",
              desc: "ClipsAI algorithms detect semantic shifts and calculate viral potential scores based on hook strength."
            },
            {
              step: "03",
              title: "Smart Reframe & Style",
              desc: "MediaPipe centers the active speaker in 9:16. Dynamic animated captions are baked with customized brand typography."
            },
            {
              step: "04",
              title: "Canvas Polish & Export",
              desc: "Fine-tune in Creator Canvas editor, schedule to multi-platform calendar, or send to agency approval queue."
            }
          ].map((item, idx) => (
            <div
              key={idx}
              className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border relative"
            >
              <span className="font-mono text-3xl font-bold text-pearl-accent/40 dark:text-obsidian-accent/40">
                {item.step}
              </span>
              <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white mt-4">
                {item.title}
              </h3>
              <p className="mt-2 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
                {item.desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* 6. CAPTION STYLES SHOWCASE */}
      <section className="py-20 border-t border-pearl-border/60 dark:border-obsidian-border/60 bg-pearl-surface/40 dark:bg-obsidian-surface/30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-12">
            <Badge variant="primary" className="mb-3">
              <Subtitles className="w-3.5 h-3.5 mr-1" /> Dynamic Subtitles
            </Badge>
            <h2 className="font-heading text-3xl font-bold text-pearl-text dark:text-white">
              Studio Caption Styles That Hook Retention
            </h2>
            <p className="mt-2 text-sm text-pearl-muted dark:text-obsidian-muted">
              Choose from high-retention caption animations optimized for mobile feeds.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {captionStyles.map((style) => (
              <div
                key={style.id}
                onClick={() => setSelectedCaptionStyle(style.id)}
                className={`p-6 rounded-2xl border transition-all cursor-pointer ${
                  selectedCaptionStyle === style.id
                    ? "border-obsidian-accent bg-pearl-elevated dark:bg-obsidian-elevated shadow-xl"
                    : "border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface hover:border-obsidian-accent/40"
                }`}
              >
                <div className="h-32 rounded-xl bg-black flex items-center justify-center p-4 text-center">
                  <span className={style.highlightColor}>{style.previewText}</span>
                </div>
                <h4 className="font-heading text-base font-bold text-pearl-text dark:text-white mt-4">
                  {style.name}
                </h4>
                <p className="mt-1 text-xs text-pearl-muted dark:text-obsidian-muted">
                  {style.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 7. PROPOSED PRICING SECTION (Transparent Model) */}
      <section className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-3xl mx-auto mb-16">
          <Badge variant="default" className="mb-3">Transparent Plans</Badge>
          <h2 className="font-heading text-3xl sm:text-4xl font-bold text-pearl-text dark:text-white">
            Simple, Scalable Creator Architecture
          </h2>
          <p className="mt-3 text-base text-pearl-muted dark:text-obsidian-muted">
            Start with local AI processing on your own computer, or scale with collaborative team and agency workspaces.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Plan 1: Local Creator */}
          <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border flex flex-col justify-between">
            <div>
              <span className="text-xs font-mono font-semibold uppercase text-pearl-muted dark:text-obsidian-muted">
                Solo Edition
              </span>
              <h3 className="font-heading text-2xl font-bold mt-2">Local Creator</h3>
              <div className="mt-4 flex items-baseline gap-1">
                <span className="text-4xl font-bold font-mono">$0</span>
                <span className="text-xs text-pearl-muted dark:text-obsidian-muted">/ forever local</span>
              </div>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-2">
                Ideal for solo YouTubers & podcasters running on local hardware.
              </p>
              <ul className="mt-6 space-y-3 text-xs text-pearl-text dark:text-obsidian-text">
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Unlimited local Faster-Whisper transcribing</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Creator Canvas video editor</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> 9:16 Smart Reframe with MediaPipe</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Thumbnail Studio & Caption presets</li>
              </ul>
            </div>
            <a href="http://localhost:3001" className="mt-8">
              <Button variant="secondary" className="w-full">
                Use Local Studio
              </Button>
            </a>
          </div>

          {/* Plan 2: Pro Creator (Featured) */}
          <div className="p-8 rounded-2xl bg-gradient-to-b from-pearl-elevated to-pearl-surface dark:from-obsidian-elevated dark:to-obsidian-surface border-2 border-obsidian-accent shadow-2xl relative flex flex-col justify-between">
            <div className="absolute -top-3.5 left-1/2 -translate-x-1/2 px-3 py-1 rounded-full bg-obsidian-accent text-obsidian-bg text-[11px] font-bold uppercase tracking-wider">
              Most Popular
            </div>
            <div>
              <span className="text-xs font-mono font-semibold uppercase text-obsidian-accent">
                Growth Edition
              </span>
              <h3 className="font-heading text-2xl font-bold mt-2">Creator Pro</h3>
              <div className="mt-4 flex items-baseline gap-1">
                <span className="text-4xl font-bold font-mono">$29</span>
                <span className="text-xs text-pearl-muted dark:text-obsidian-muted">/ month (proposed)</span>
              </div>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-2">
                Cloud sync, scheduled multi-platform publishing, and advanced analytics.
              </p>
              <ul className="mt-6 space-y-3 text-xs text-pearl-text dark:text-obsidian-text">
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Everything in Local Creator</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Multi-Platform Auto Publishing (YouTube, TikTok, IG)</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Trend Intelligence Radar</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Content Planner Calendar</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> 1080p 60fps Batch Render Queue</li>
              </ul>
            </div>
            <a href="http://localhost:3001" className="mt-8">
              <Button variant="primary" className="w-full">
                Start 14-Day Pro Trial
              </Button>
            </a>
          </div>

          {/* Plan 3: Agency & Studio */}
          <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border flex flex-col justify-between">
            <div>
              <span className="text-xs font-mono font-semibold uppercase text-pearl-muted dark:text-obsidian-muted">
                Enterprise & Agency
              </span>
              <h3 className="font-heading text-2xl font-bold mt-2">Agency Scale</h3>
              <div className="mt-4 flex items-baseline gap-1">
                <span className="text-4xl font-bold font-mono">$99</span>
                <span className="text-xs text-pearl-muted dark:text-obsidian-muted">/ month (proposed)</span>
              </div>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-2">
                Multi-client workspaces, approval workflows, and brand kit management.
              </p>
              <ul className="mt-6 space-y-3 text-xs text-pearl-text dark:text-obsidian-text">
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Multi-Client Workspaces & Brand Kits</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Client Approval Portals & Shared Previews</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Team RBAC Roles (Editor, Approver, Admin)</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-500" /> Custom Automation Flow Builder</li>
              </ul>
            </div>
            <a href="http://localhost:3001" className="mt-8">
              <Button variant="secondary" className="w-full">
                Explore Agency Suite
              </Button>
            </a>
          </div>
        </div>
      </section>

      {/* 8. FAQ SECTION */}
      <section className="py-20 border-t border-pearl-border/60 dark:border-obsidian-border/60 bg-pearl-surface/30 dark:bg-obsidian-surface/20">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl font-bold text-pearl-text dark:text-white">
              Frequently Asked Questions
            </h2>
          </div>
          <div className="space-y-4">
            {faqs.map((faq, idx) => (
              <div
                key={idx}
                className="rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface overflow-hidden"
              >
                <button
                  onClick={() => setFaqOpen(faqOpen === idx ? null : idx)}
                  className="w-full p-5 text-left font-medium text-sm flex items-center justify-between text-pearl-text dark:text-white"
                >
                  <span>{faq.q}</span>
                  <ChevronDown
                    className={`w-4 h-4 text-pearl-muted dark:text-obsidian-muted transition-transform ${
                      faqOpen === idx ? "rotate-180" : ""
                    }`}
                  />
                </button>
                {faqOpen === idx && (
                  <div className="px-5 pb-5 text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed border-t border-pearl-border/60 dark:border-obsidian-border/60 pt-3">
                    {faq.a}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 9. BOTTOM CALL TO ACTION */}
      <section className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <div className="p-12 sm:p-16 rounded-3xl bg-gradient-to-tr from-purple-950 via-obsidian-surface to-obsidian-bg border border-obsidian-accent/30 shadow-2xl relative overflow-hidden">
          <div className="relative z-10 max-w-3xl mx-auto space-y-6">
            <h2 className="font-heading text-3xl sm:text-5xl font-bold text-white">
              Ready to Turn One Video Into an Entire Content Engine?
            </h2>
            <p className="text-base text-zinc-300">
              Launch the local workstation now on Port 3001 and experience all 25 creative studios.
            </p>
            <div className="pt-2">
              <a
                href="http://localhost:3001"
                className="inline-flex items-center gap-2 px-8 py-4 rounded-xl font-bold text-base bg-obsidian-accent text-obsidian-bg shadow-2xl shadow-purple-500/40 hover:brightness-110 active:scale-95 transition-all"
              >
                <Sparkles className="w-5 h-5" />
                <span>Launch Creator Studio (Port 3001)</span>
              </a>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
