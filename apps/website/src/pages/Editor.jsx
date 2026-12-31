import React from "react";
import { Link } from "react-router-dom";
import { Film, Play, Scissors, Layers, Sliders, Volume2, Move, ArrowRight } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function Editor() {
  return (
    <div className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-16">
      <div className="text-center max-w-3xl mx-auto">
        <Badge variant="primary" className="mb-3">
          <Film className="w-3.5 h-3.5 mr-1" /> Creator Canvas
        </Badge>
        <h1 className="font-heading text-4xl sm:text-5xl font-bold text-pearl-text dark:text-white">
          The Pro Canvas Video Editor
        </h1>
        <p className="mt-4 text-base text-pearl-muted dark:text-obsidian-muted">
          A dedicated desktop workstation combining multi-track audio waveform scrubbing, real-time visual transforms, and social platform safe-zone overlays.
        </p>
      </div>

      {/* Editor Mockup Illustration */}
      <div className="rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface shadow-2xl overflow-hidden">
        {/* Editor Top Bar */}
        <div className="h-12 px-4 bg-pearl-elevated dark:bg-obsidian-elevated border-b border-pearl-border dark:border-obsidian-border flex items-center justify-between text-xs">
          <div className="flex items-center gap-3">
            <span className="font-bold text-pearl-text dark:text-white">Podcast_Master_Clip_01</span>
            <span className="font-mono px-2 py-0.5 rounded bg-obsidian-accent/15 text-obsidian-accent">9:16 Vertical</span>
            <span className="text-pearl-muted dark:text-obsidian-muted">Autosaved</span>
          </div>
          <div className="flex items-center gap-2">
            <Link to="/contact">
              <Button size="sm" variant="ai">Request a Private Demo</Button>
            </Link>
          </div>
        </div>

        {/* Editor Main Canvas Body */}
        <div className="p-8 bg-zinc-950 flex flex-col items-center justify-center min-h-[420px] relative">
          <div className="w-[200px] aspect-[9/16] bg-obsidian-surface border-2 border-dashed border-obsidian-ai/70 rounded-2xl flex flex-col justify-between p-4 relative shadow-2xl">
            <div className="flex justify-between text-[9px] font-mono text-zinc-400">
              <span>CANVAS PREVIEW</span>
              <span>1080x1920</span>
            </div>
            <div className="text-center">
              <p className="text-xs font-black uppercase text-obsidian-sand bg-black/80 px-2 py-1 rounded">
                MULTI-TRACK TIMELINE
              </p>
            </div>
            <div className="text-[9px] font-mono text-center text-zinc-500">
              TikTok / Reels Safe Bounds
            </div>
          </div>
        </div>

        {/* Timeline Tracks Preview */}
        <div className="p-4 bg-pearl-elevated dark:bg-obsidian-elevated border-t border-pearl-border dark:border-obsidian-border space-y-2">
          <div className="text-[11px] font-mono text-pearl-muted dark:text-obsidian-muted flex justify-between">
            <span>TIMELINE TRACKS</span>
            <span>00:00:14 / 00:00:45</span>
          </div>
          <div className="h-8 rounded bg-obsidian-accent/20 border border-obsidian-accent/45 flex items-center px-3 text-[11px] font-mono text-obsidian-sand">
            VIDEO TRACK 1: 4K_Master_Footage.mp4
          </div>
          <div className="h-8 rounded bg-obsidian-elevated border border-obsidian-sienna/45 flex items-center px-3 text-[11px] font-mono text-obsidian-sand">
            AUDIO TRACK 1: Wavesurfer_Audio_Track.wav [Normalized -14 LUFS]
          </div>
          <div className="h-8 rounded bg-obsidian-sienna/20 border border-obsidian-sienna/45 flex items-center px-3 text-[11px] font-mono text-obsidian-sand">
            SUBTITLE TRACK 1: Dynamic_Bouncing_Karaoke.ass
          </div>
        </div>
      </div>
    </div>
  );
}
