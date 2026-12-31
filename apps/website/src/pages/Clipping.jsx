import React from "react";
import { Link } from "react-router-dom";
import { Scissors, Sparkles, CheckCircle2, ArrowRight, ShieldCheck, Cpu } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function Clipping() {
  return (
    <div className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-16">
      <div className="text-center max-w-3xl mx-auto">
        <Badge variant="ai" className="mb-3">
          <Scissors className="w-3.5 h-3.5 mr-1" /> AI Clipping Architecture
        </Badge>
        <h1 className="font-heading text-4xl sm:text-5xl font-bold text-pearl-text dark:text-white">
          Transcript-Driven Video Highlight Extraction
        </h1>
        <p className="mt-4 text-base text-pearl-muted dark:text-obsidian-muted">
          Extract 10+ high-retention clips from any 60-minute long-form video using semantic topic boundary detection and local INT8 Whisper.
        </p>
      </div>

      {/* Architecture Deep Dive */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-center">
        <div className="space-y-6">
          <h2 className="font-heading text-2xl font-bold text-pearl-text dark:text-white">
            How UniEraX Evaluates Viral Potential
          </h2>
          <p className="text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Rather than relying on arbitrary audio volume spikes or black-box third-party clouds, UniEraX implements a deterministic three-stage evaluation pipeline:
          </p>
          <div className="space-y-4">
            <div className="p-4 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface">
              <h4 className="font-bold text-sm text-pearl-text dark:text-white">1. Acoustic Silence & Cut Analysis</h4>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
                PySceneDetect identifies clean cut points so your shorts never start mid-breath or mid-sentence.
              </p>
            </div>
            <div className="p-4 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface">
              <h4 className="font-bold text-sm text-pearl-text dark:text-white">2. Semantic Hook Strength</h4>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
                Natural Language boundary scoring evaluates the opening 3 seconds of each segment against proven curiosity and contrarian structures.
              </p>
            </div>
            <div className="p-4 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface">
              <h4 className="font-bold text-sm text-pearl-text dark:text-white">3. Smooth 9:16 Visual Centering</h4>
              <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
                MediaPipe computer vision tracks active speakers, smoothly adjusting framing with zero pan-and-scan jitter.
              </p>
            </div>
          </div>
        </div>

        {/* Visual Preview Box */}
        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border shadow-2xl space-y-4">
          <div className="flex items-center justify-between pb-4 border-b border-pearl-border/60 dark:border-obsidian-border/60">
            <span className="font-mono text-xs font-semibold">Clipping Engine Pipeline</span>
            <span className="text-xs text-pearl-sienna dark:text-obsidian-sand font-mono">STATUS: OPERATIONAL</span>
          </div>
          <div className="space-y-3 font-mono text-xs">
            <div className="flex justify-between p-2 rounded bg-pearl-elevated dark:bg-obsidian-elevated">
              <span className="text-pearl-muted dark:text-obsidian-muted">Input Resolution:</span>
              <span>3840 x 2160 (4K UHD)</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-pearl-elevated dark:bg-obsidian-elevated">
              <span className="text-pearl-muted dark:text-obsidian-muted">Target Aspect Ratio:</span>
              <span className="text-obsidian-accent font-bold">9:16 (1080 x 1920)</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-pearl-elevated dark:bg-obsidian-elevated">
              <span className="text-pearl-muted dark:text-obsidian-muted">Local Model:</span>
              <span className="text-obsidian-sand">Faster-Whisper (INT8 quantized)</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-pearl-elevated dark:bg-obsidian-elevated">
              <span className="text-pearl-muted dark:text-obsidian-muted">Output Formats:</span>
              <span>TikTok, YouTube Shorts, Reels</span>
            </div>
          </div>
          <div className="pt-4">
            <Link to="/contact">
              <Button variant="ai" className="w-full">
                Request a Private Demo
              </Button>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
