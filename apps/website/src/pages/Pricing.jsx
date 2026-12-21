import React from "react";
import { CheckCircle2, ArrowRight } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function Pricing() {
  return (
    <div className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-16">
      <div className="text-center max-w-3xl mx-auto">
        <Badge variant="default" className="mb-3">Transparent Economics</Badge>
        <h1 className="font-heading text-4xl sm:text-5xl font-bold text-pearl-text dark:text-white">
          Predictable Pricing for High-Volume Creators
        </h1>
        <p className="mt-4 text-base text-pearl-muted dark:text-obsidian-muted">
          No credit-draining surprises. Choose local processing or full-featured team and agency infrastructure.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border flex flex-col justify-between">
          <div>
            <span className="text-xs font-mono uppercase text-pearl-muted dark:text-obsidian-muted">Solo / Local</span>
            <h3 className="font-heading text-2xl font-bold mt-2">Local Creator</h3>
            <div className="mt-4 flex items-baseline gap-1">
              <span className="text-4xl font-bold font-mono">$0</span>
              <span className="text-xs text-pearl-muted dark:text-obsidian-muted">/ forever</span>
            </div>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-2">
              Run on your own machine with local INT8 Whisper and MediaPipe.
            </p>
            <ul className="mt-6 space-y-3 text-xs">
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Unlimited local audio transcription</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Full Creator Canvas video editor</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> 9:16 Smart Reframe Studio</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Thumbnail Studio & Caption styles</li>
            </ul>
          </div>
          <a href="http://localhost:3001" className="mt-8">
            <Button variant="secondary" className="w-full">Open Local Workspace</Button>
          </a>
        </div>

        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border-2 border-obsidian-accent shadow-xl flex flex-col justify-between relative">
          <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-0.5 rounded-full bg-obsidian-accent text-obsidian-bg text-[10px] font-bold uppercase tracking-wider">
            Creator Favorite
          </div>
          <div>
            <span className="text-xs font-mono uppercase text-obsidian-accent">Growth</span>
            <h3 className="font-heading text-2xl font-bold mt-2">Creator Pro</h3>
            <div className="mt-4 flex items-baseline gap-1">
              <span className="text-4xl font-bold font-mono">$29</span>
              <span className="text-xs text-pearl-muted dark:text-obsidian-muted">/ month (proposed)</span>
            </div>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-2">
              For active YouTubers and short-form creators requiring cloud sync and multi-platform publishing.
            </p>
            <ul className="mt-6 space-y-3 text-xs">
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Everything in Local Creator</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Multi-Platform Auto Publishing</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Trend Intelligence Radar</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Content Planner Calendar</li>
            </ul>
          </div>
          <a href="http://localhost:3001" className="mt-8">
            <Button variant="primary" className="w-full">Start 14-Day Pro Trial</Button>
          </a>
        </div>

        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border flex flex-col justify-between">
          <div>
            <span className="text-xs font-mono uppercase text-pearl-muted dark:text-obsidian-muted">Agency & Team</span>
            <h3 className="font-heading text-2xl font-bold mt-2">Agency Studio</h3>
            <div className="mt-4 flex items-baseline gap-1">
              <span className="text-4xl font-bold font-mono">$99</span>
              <span className="text-xs text-pearl-muted dark:text-obsidian-muted">/ month (proposed)</span>
            </div>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-2">
              For teams and agencies managing multiple content clients.
            </p>
            <ul className="mt-6 space-y-3 text-xs">
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Unlimited Client Workspaces & Brand Kits</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Client Approval Portals</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Team Permissions & Activity Logs</li>
              <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-pearl-sienna dark:text-obsidian-sand" /> Custom Automation Workflows</li>
            </ul>
          </div>
          <a href="http://localhost:3001/agency" className="mt-8">
            <Button variant="secondary" className="w-full">Explore Agency Suite</Button>
          </a>
        </div>
      </div>
    </div>
  );
}
