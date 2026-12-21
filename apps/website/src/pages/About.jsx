import React from "react";
import { Badge } from "@unierax/ui";
import { ShieldCheck, Cpu, Code2, Globe } from "lucide-react";

export function About() {
  return (
    <div className="py-20 max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
      <div className="text-center">
        <Badge variant="ai" className="mb-3">Engineering Manifesto</Badge>
        <h1 className="font-heading text-4xl font-bold text-pearl-text dark:text-white">
          About UniEraX Creator Engine
        </h1>
        <p className="mt-4 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
          Built from the ground up to restore ownership, privacy, and desktop-level performance to digital content creators and modern media agencies.
        </p>
      </div>

      <div className="space-y-6 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
        <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
          <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <Cpu className="w-5 h-5 text-obsidian-accent" /> The Problem with Fragile Cloud Wrappers
          </h3>
          <p>
            Most modern "AI video clippers" are thin wrappers around costly third-party cloud APIs. They charge exorbitant per-minute processing fees, send private footage to unverified remote servers, and break whenever upstream API schemas change.
          </p>
        </div>

        <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
          <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-obsidian-sand" /> The UniEraX Philosophy: Local-First Power
          </h3>
          <p>
            UniEraX harnesses optimized open-source foundations—Faster-Whisper INT8 quantization, PySceneDetect, MediaPipe computer vision, and standard FFmpeg codecs. By running computation locally on standard personal computers, you retain total data sovereignty and zero per-minute bills.
          </p>
        </div>
      </div>
    </div>
  );
}
