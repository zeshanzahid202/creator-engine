import React, { useState } from "react";
import { ArrowRight, ExternalLink, Layers, Palette } from "lucide-react";

const STUDIO_WEB_URL = "http://127.0.0.1:3002/";

const INDUSTRY_TEMPLATES = [
  { industry: "Luxury & Fashion", brand: "Maison", campaign: "Sérum Nocturne No. 09 Global Launch", formats: "1:1, 4:5, 9:16, 16:9", palette: "#1D4ED8 / #96743D / #FAF8F4" },
  { industry: "Architecture", brand: "Forma", campaign: "Monolith Pavilion Travertine Monograph", formats: "1:1, 4:5, 9:16, 16:9", palette: "#1D4ED8 / #78716C / #F5F2EB" },
  { industry: "Technology", brand: "Orbit", campaign: "Referent-01 Acoustic Hardware Series", formats: "1:1, 4:5, 9:16, 16:9", palette: "#2563EB / #38BDF8 / #0F172A" },
  { industry: "Food & Beverage", brand: "Botanica", campaign: "First-Harvest Uji Matcha & Pantry", formats: "1:1, 4:5, 9:16, 16:9", palette: "#1D4ED8 / #4D6B53 / #F6F7F2" },
  { industry: "Real Estate", brand: "Alder & Stone", campaign: "Alder Hillside Passive Residences", formats: "1:1, 4:5, 16:9", palette: "#1D4ED8 / #8C7853 / #FAF8F4" },
  { industry: "Healthcare", brand: "Verve Clinical", campaign: "Preventive Biomarker Lab Briefing", formats: "1:1, 16:9", palette: "#1D4ED8 / #0E7490 / #F4F8F9" },
  { industry: "Education", brand: "Lyceum Press", campaign: "Applied Computational Design Seminar", formats: "1:1, 4:5, 16:9", palette: "#1D4ED8 / #475569 / #F8F7F4" },
  { industry: "Fitness", brand: "Kinetik Lab", campaign: "VO2 Threshold Endurance Block", formats: "9:16, 1:1", palette: "#2563EB / #EA580C / #121110" },
  { industry: "Finance", brand: "Meridian Treasury", campaign: "Q4 Sovereign Liquidity Audit Brief", formats: "1:1, 16:9", palette: "#1D4ED8 / #0284C7 / #0B131E" },
  { industry: "Travel", brand: "Horizon", campaign: "North Atlantic Crossing Documentary", formats: "2.39:1, 16:9, 9:16", palette: "#2563EB / #38BDF8 / #111827" },
  { industry: "E-Commerce", brand: "Vespera Objects", campaign: "Stoneware Series II Studio Drop", formats: "1:1, 4:5, 9:16", palette: "#1D4ED8 / #B45309 / #FAF6EF" },
  { industry: "Personal Branding", brand: "Soren Studio", campaign: "Founder Engineering Dossier", formats: "1:1, 16:9", palette: "#1D4ED8 / #64748B / #FAF8F4" },
];

const RESOURCE_CATEGORIES = [
  "Photos", "Videos", "Illustrations", "Icons", "Fonts", "Audio", "Sound Effects",
  "Animations", "Shapes", "Gradients", "Textures", "Backgrounds", "Templates", "User Uploads", "AI-Generated",
];

export function ShowcaseGallery() {
  const [filter, setFilter] = useState("All");
  const visible = INDUSTRY_TEMPLATES.filter((t) => filter === "All" || t.industry === filter);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 space-y-14">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
        <div className="space-y-2 max-w-2xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-md text-xs font-mono bg-pearl-accent/10 text-pearl-accent dark:text-obsidian-ai border border-pearl-accent/25">
            12-Industry Template Gallery &amp; 15-Category Resource Overview
          </div>
          <h1 className="font-serif text-3xl sm:text-4xl font-bold text-pearl-text dark:text-white">
            Original Campaign Families &amp; Unified Asset Ecosystem
          </h1>
          <p className="text-sm text-pearl-muted dark:text-obsidian-muted leading-relaxed">
            Every template binds to SceneGraph v1.0 geometry constraints and BrandDNA tokens. Assets combine clean-room local plates/stems with Openverse, Unsplash, Pixabay, Iconify, and offline TypeVault fonts.
          </p>
        </div>

        <a
          href={STUDIO_WEB_URL}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-white shrink-0"
        >
          <span>Open Templates in Studio</span>
          <ExternalLink className="w-4 h-4" />
        </a>
      </div>

      <div className="flex flex-wrap gap-2">
        {["All", ...INDUSTRY_TEMPLATES.map((t) => t.industry)].map((ind) => (
          <button
            key={ind}
            type="button"
            onClick={() => setFilter(ind)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
              filter === ind
                ? "bg-pearl-accent dark:bg-obsidian-accent text-white"
                : "border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface text-pearl-muted dark:text-obsidian-muted"
            }`}
          >
            {ind}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {visible.map((t) => (
          <div key={t.brand} className="p-5 rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-3">
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono text-pearl-accent dark:text-obsidian-ai font-semibold">{t.industry}</span>
              <span className="font-mono text-pearl-muted dark:text-obsidian-muted">{t.formats}</span>
            </div>
            <h3 className="font-serif text-lg font-bold text-pearl-text dark:text-white">{t.brand}</h3>
            <p className="text-xs text-pearl-muted dark:text-obsidian-muted">{t.campaign}</p>
            <div className="pt-2 border-t border-pearl-border dark:border-obsidian-border flex items-center justify-between text-[11px] font-mono">
              <span className="inline-flex items-center gap-1"><Palette className="w-3.5 h-3.5" /> {t.palette}</span>
              <a href={STUDIO_WEB_URL} className="text-pearl-accent dark:text-obsidian-ai font-semibold inline-flex items-center gap-1 hover:underline">
                Use Kit <ArrowRight className="w-3 h-3" />
              </a>
            </div>
          </div>
        ))}
      </div>

      <div className="p-6 rounded-2xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-4">
        <div className="flex items-center gap-2 font-bold text-base text-pearl-text dark:text-white">
          <Layers className="w-4 h-4 text-pearl-accent dark:text-obsidian-ai" />
          <span>15 Unified Asset Categories in Studio</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {RESOURCE_CATEGORIES.map((cat) => (
            <span key={cat} className="px-3 py-1 rounded-md text-xs font-mono border border-pearl-border dark:border-obsidian-border bg-pearl-elevated dark:bg-obsidian-elevated">
              {cat}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
