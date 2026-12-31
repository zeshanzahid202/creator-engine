import React from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Clock } from "lucide-react";
import { STUDIO_WEB_URL } from "../data/productFacts.js";

const PROPOSED_TIERS = [
  {
    code: "TIER-01",
    label: "Solo / Local-First",
    title: "Local Creator",
    status: "Proposed · Pricing TBD",
    desc: "Intended for individual creators running FastAPI, SQLite and Electron locally on their own hardware with no mandatory paid cloud APIs.",
    scope: [
      "Project Launcher + local SQLite workspace",
      "SceneGraph v1.0, BrandDNA v1.0 & QualityGate",
      "Portable .ceproj / .zip project bundles",
      "BYOK optional AI providers (bring your own keys)",
    ],
  },
  {
    code: "TIER-02",
    label: "Growth / Multi-Channel",
    title: "Creator Pro",
    status: "Coming Soon · Pricing TBD",
    desc: "Proposed scope once OAuth platform integrations and optional managed cloud features are completed and approved by the founder.",
    scope: [
      "Everything in Local Creator scope",
      "Live OAuth publishing (pending app approvals)",
      "External social insights (not yet built)",
      "Optional cloud sync / backup (not yet built)",
    ],
  },
  {
    code: "TIER-03",
    label: "Teams & Agencies",
    title: "Agency Studio",
    status: "Coming Soon · Pricing TBD",
    desc: "Proposed team tier for multi-client workspaces, RBAC governance and custom workflow automation once commercial licensing is finalized.",
    scope: [
      "Multi-workspace RBAC & review approvals",
      "CSV batch rendering & WorkflowCanvas DAG",
      "TypeScript + Python SDK integration",
      "Commercial terms & SLA to be determined",
    ],
  },
];

export function Pricing() {
  return (
    <div className="dw-page">
      <section className="dw-band" style={{ borderBottom: "1px solid var(--dw-border)" }}>
        <div className="dw-container">
          <div className="dw-kicker">Exclusive Buyout Candidate · No Public Pricing</div>
          <h1 className="dw-h2" style={{ fontSize: "clamp(2.4rem, 5vw, 4.2rem)", marginTop: 12 }}>
            No Public <span style={{ color: "var(--dw-accent)" }}>Pricing</span> or Checkout.
          </h1>
          <p style={{ marginTop: 16, maxWidth: 680, fontSize: 15, lineHeight: 1.65, color: "var(--dw-muted)" }}>
            Creator Engine is evaluated as an exclusive one-buyer buyout — not a public subscription
            SaaS. There are no public prices, active plans, trials, discounts, or payment flows.
            Handover support is <strong>14 days from handover, up to 8 hours total</strong>, limited
            to handover questions and defects within the included perimeter. UniEraX and all other
            UniEraX products are excluded from the deal.
          </p>
        </div>
      </section>

      <section className="dw-band dw-band-surface">
        <div className="dw-container">
          <div className="dw-wall-grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))" }}>
            {PROPOSED_TIERS.map((tier) => (
              <div key={tier.code} className="dw-wall-cell" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", gap: 20 }}>
                <div style={{ display: "grid", gap: 12 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 10.5, color: "var(--dw-muted)" }}>
                    <span>{tier.code}</span>
                    <span className="dw-status-tag dw-status-partial">
                      <Clock className="w-3 h-3 mr-1" /> {tier.status}
                    </span>
                  </div>
                  <div style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-accent)", textTransform: "uppercase", letterSpacing: "0.08em" }}>
                    {tier.label}
                  </div>
                  <h2 style={{ margin: 0, fontFamily: "Clash Display, system-ui, sans-serif", fontSize: 28, fontWeight: 700, color: "var(--dw-text)" }}>
                    {tier.title}
                  </h2>
                  <p style={{ margin: 0, fontSize: 13.5, lineHeight: 1.6, color: "var(--dw-muted)" }}>
                    {tier.desc}
                  </p>
                  <ul style={{ margin: "6px 0 0", paddingLeft: 16, display: "grid", gap: 8, fontSize: 12.5, color: "var(--dw-text)" }}>
                    {tier.scope.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </div>

                <div style={{ paddingTop: 16, borderTop: "1px solid var(--dw-border)" }}>
                  <span style={{ fontFamily: "JetBrains Mono, Consolas, monospace", fontSize: 11, color: "var(--dw-muted)" }}>
                    No checkout · No trial active
                  </span>
                </div>
              </div>
            ))}
          </div>

          <div className="dw-cta-row" style={{ marginTop: 36 }}>
            <Link to="/contact" className="dw-btn dw-btn-primary">
              Request a Private Demo <ArrowRight className="w-4 h-4" />
            </Link>
            <Link to="/features" className="dw-btn">
              Review Module Scope
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
