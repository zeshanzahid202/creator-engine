import React from "react";
import { Badge } from "@unierax/ui";

export function Privacy() {
  return (
    <div className="py-20 max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
      <div className="text-center">
        <Badge variant="default" className="mb-3">Due-Diligence Notice</Badge>
        <h1 className="font-heading text-4xl font-bold text-pearl-text dark:text-white">
          Privacy Notice
        </h1>
        <p className="mt-2 text-xs text-pearl-muted dark:text-obsidian-muted">
          Updated: Phase 9 Live Readiness — January 2027 · Not legal advice
        </p>
      </div>

      <div className="space-y-6 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
        <p>
          Creator Engine is designed with a <strong>local-first, single-operator</strong> architecture.
          This notice describes current software behaviour truthfully; final terms are governed by the
          signed exclusive-buyout agreement.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">1. Local Data Processing</h3>
        <p>
          Projects, media assets, SQLite records, and exports stay on the operator&apos;s local machine
          or buyer-controlled server. Core workflows do not require uploading media to external model
          inference vendors.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">2. Bring-Your-Own-Key (BYOK) Credentials</h3>
        <p>
          Optional third-party AI/media provider keys entered in Studio&apos;s Providers &amp; Vault
          module are encrypted at rest using Fernet in local storage. Seller API keys are never shipped.
          If you configure an external provider, requests sent to that provider are governed by the
          provider&apos;s own privacy policy.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">3. Demo Inquiry Form</h3>
        <p>
          The marketing site&apos;s &ldquo;Request a Private Demo&rdquo; form currently operates as a
          static local preview only and does not transmit or store form submissions on a backend server.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">4. Browser Session Storage</h3>
        <p>
          When signed in against a running FastAPI backend, Studio stores the short-lived JWT access
          token (default 60-minute expiry) in browser <code className="font-mono">localStorage</code>.
          No passwords or provider API keys are stored in browser storage.
        </p>
      </div>
    </div>
  );
}

export function Terms() {
  return (
    <div className="py-20 max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
      <div className="text-center">
        <Badge variant="default" className="mb-3">Acquisition &amp; Evaluation Terms</Badge>
        <h1 className="font-heading text-4xl font-bold text-pearl-text dark:text-white">
          Terms Summary
        </h1>
        <p className="mt-2 text-xs text-pearl-muted dark:text-obsidian-muted">
          Updated: Phase 9 Live Readiness — January 2027 · Not legal advice
        </p>
      </div>

      <div className="space-y-6 text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
        <p>
          This summary describes the Creator Engine exclusive-buyout preview perimeter. In all cases,
          the <strong>final executed purchase and IP assignment agreement governs</strong>.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">1. Exclusive Buyout Scope &amp; Exclusions</h3>
        <p>
          Creator Engine is offered as an exclusive one-buyer buyout covering only the documented
          included perimeter (Website, Unified Studio, FastAPI API, worker, clean-room packages/SDKs,
          engines, database migrations, and sale documentation). <strong>UniEraX and all other UniEraX
          products are permanently excluded.</strong> <code className="font-mono">apps/brand-studio/</code>{" "}
          is excluded pending separate rights/licence review, and the legacy dashboard (<code className="font-mono">:3001</code>)
          is archived and withheld by default.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">2. Partial Modules &amp; As-Is Preview Posture</h3>
        <p>
          Four modules are honestly disclosed as <strong>PARTIAL</strong>: AI Video (provider/ComfyUI
          gated), Publishing (offline .ICS calendar only; live OAuth gated), Analytics (local SQLite
          counts only), and Review &amp; Collaboration (HTTP polling, no WebSockets/CRDT). Preview
          software is provided <strong>as-is</strong> without implied warranties prior to final closing.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">3. Host Dependencies, FFmpeg &amp; Unsigned Desktop RC</h3>
        <p>
          The internal Windows desktop release candidate (<code className="font-mono">v1.1.0-RC.3</code>)
          is <strong>unsigned</strong>, predates Phases 3–9, and requires host Python and FFmpeg on
          PATH. Local developer FFmpeg builds are GPLv3 and are <strong>not</strong> bundled in the
          handover package. Commercial installer redistribution requires an audited LGPLv2.1+ FFmpeg
          build and buyer code-signing certificate.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">4. Handover Support Scope</h3>
        <p>
          Included post-closing handover support is <strong>14 days from handover, up to 8 hours total</strong>,
          strictly covering handover questions and defects within the included perimeter. Additional
          feature development, hosting, or custom engineering is outside this scope.
        </p>
        <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">5. Open-Source &amp; Third-Party Notices</h3>
        <p>
          Third-party dependencies (MIT, BSD-3-Clause, Apache-2.0, ISC, MPL-2.0) retain their respective
          licences as inventoried in <code className="font-mono">THIRD_PARTY_NOTICES.md</code> and
          CycloneDX SBOM manifests. Independent legal counsel review is recommended prior to closing.
        </p>
      </div>
    </div>
  );
}
