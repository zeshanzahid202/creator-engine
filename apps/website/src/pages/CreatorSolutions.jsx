import React from "react";
import { Sparkles, Video, Clock, TrendingUp, CheckCircle2, ArrowRight } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function CreatorSolutions() {
  return (
    <div className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-16">
      <div className="text-center max-w-3xl mx-auto">
        <Badge variant="ai" className="mb-3">For Solo Creators & Podcasters</Badge>
        <h1 className="font-heading text-4xl sm:text-5xl font-bold text-pearl-text dark:text-white">
          Turn Every Episode Into a Month of Short-Form Growth
        </h1>
        <p className="mt-4 text-base text-pearl-muted dark:text-obsidian-muted">
          Stop spending entire weekends cutting videos manually. Upload your master recording and let UniEraX extract, reframe, subtitle, and script your short-form distribution.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
          <Clock className="w-8 h-8 text-obsidian-accent" />
          <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">Save 10+ Hours Per Week</h3>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Eliminate tedious manual transcript reading and cropping. Your clips are ready for fine-tuning in minutes.
          </p>
        </div>
        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
          <TrendingUp className="w-8 h-8 text-obsidian-sand" />
          <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">Boost Algorithm Retention</h3>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            High-contrast, animated word-level subtitles and instant visual hooks capture attention within the first 3 seconds.
          </p>
        </div>
        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
          <Video className="w-8 h-8 text-obsidian-sand" />
          <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">Multi-Platform Publishing</h3>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Schedule approved clips directly across YouTube Shorts, TikTok, Instagram Reels, and LinkedIn from your calendar.
          </p>
        </div>
      </div>

      <div className="text-center pt-8">
        <a href="http://localhost:3001">
          <Button variant="ai" size="lg">
            Launch Solo Creator Studio
          </Button>
        </a>
      </div>
    </div>
  );
}
