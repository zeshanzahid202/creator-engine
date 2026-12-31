import React from "react";
import { Link } from "react-router-dom";
import { Users, Briefcase, CheckSquare, Palette, Shield, ArrowRight } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function AgencySolutions() {
  return (
    <div className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-16">
      <div className="text-center max-w-3xl mx-auto">
        <Badge variant="primary" className="mb-3">For Agencies & Media Houses</Badge>
        <h1 className="font-heading text-4xl sm:text-5xl font-bold text-pearl-text dark:text-white">
          Scale 20+ Client Accounts Without Scaling Headcount
        </h1>
        <p className="mt-4 text-base text-pearl-muted dark:text-obsidian-muted">
          Provide your editors and account managers with isolated client workspaces, custom brand kits, approval sign-off queues, and white-label review links.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
          <Palette className="w-8 h-8 text-obsidian-accent" />
          <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">Per-Client Brand Kits</h3>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Store unique client color palettes, custom typography, watermarks, intro stings, and signature caption animation presets to ensure 100% brand consistency.
          </p>
        </div>

        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
          <CheckSquare className="w-8 h-8 text-obsidian-sand" />
          <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">Interactive Approval Portals</h3>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Generate private, password-protected review links where clients can approve, reject, or comment on clips before they go live on social feeds.
          </p>
        </div>

        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
          <Users className="w-8 h-8 text-obsidian-accent" />
          <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">Role-Based Team Access</h3>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Assign Editors, Copywriters, Account Strategists, and Client Viewers with granular permission levels to prevent accidental exports or brand mismatches.
          </p>
        </div>

        <div className="p-8 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
          <Shield className="w-8 h-8 text-obsidian-sand" />
          <h3 className="font-heading text-xl font-bold text-pearl-text dark:text-white">Client Data Isolation</h3>
          <p className="text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Media storage, transcripts, and draft projects are isolated at the workspace layer, ensuring client confidentiality and compliance with enterprise NDAs.
          </p>
        </div>
      </div>

      <div className="text-center pt-8">
        <Link to="/contact">
          <Button variant="primary" size="lg">
            Request a Private Demo
          </Button>
        </Link>
      </div>
    </div>
  );
}
