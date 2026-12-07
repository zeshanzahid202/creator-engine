import React from "react";
import { Badge } from "@unierax/ui";
import { ShieldCheck } from "lucide-react";

export function Privacy() {
  return (
    <div className="py-20 max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
      <div className="text-center">
        <Badge variant="default" className="mb-3">Governance</Badge>
        <h1 className="font-heading text-4xl font-bold text-pearl-text dark:text-white">
          Privacy Policy
        </h1>
        <p className="mt-2 text-xs text-pearl-muted dark:text-obsidian-muted">
          Last updated: Phase 01 Baseline — November 2026
        </p>
      </div>

      <div className="space-y-6 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
        <p>
          UniEraX Creator Engine is fundamentally designed with a <strong>privacy-first, local-first</strong> architecture.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">1. Local Processing Default</h3>
        <p>
          When you process media through local AI engines (Faster-Whisper, MediaPipe, FFmpeg), your audio tracks, video frames, and transcripts remain strictly on your local device filesystem. No unencrypted footage is uploaded to third-party model inference vendors.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">2. Workspace Boundaries</h3>
        <p>
          Multi-client workspaces within the Agency Studio maintain strict cryptographic tenant isolation. Client assets and brand kits are never shared across tenant boundaries.
        </p>
      </div>
    </div>
  );
}

export function Terms() {
  return (
    <div className="py-20 max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
      <div className="text-center">
        <Badge variant="default" className="mb-3">Legal</Badge>
        <h1 className="font-heading text-4xl font-bold text-pearl-text dark:text-white">
          Terms of Service
        </h1>
        <p className="mt-2 text-xs text-pearl-muted dark:text-obsidian-muted">
          Last updated: Phase 01 Baseline — November 2026
        </p>
      </div>

      <div className="space-y-6 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">1. Authorized Use</h3>
        <p>
          You agree to use UniEraX Creator Engine only with video and audio content for which you possess proper intellectual property rights or licensing. Automated downloading of unauthorized copyrighted materials is strictly prohibited.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">2. Open-Source Attributions</h3>
        <p>
          Components of UniEraX utilize approved permissive open-source libraries (Apache 2.0, MIT, BSD 3-Clause). All respective copyright notices are preserved within the platform distribution repository.
        </p>
      </div>
    </div>
  );
}
