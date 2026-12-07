import React, { useState } from "react";
import { Image, Type, Square, Download, Sparkles, Layers, Sliders, Palette } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function ThumbnailStudio() {
  const [headline, setHeadline] = useState("THE $100K VIDEO SECRET");
  const [headlineColor, setHeadlineColor] = useState("#FACC15");
  const [bgStyle, setBgStyle] = useState("dark");
  const [badgeText, setBadgeText] = useState("VIRAL HOOK");

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <Image className="w-6 h-6 text-obsidian-accent" />
          Thumbnail Studio
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          High-conversion thumbnail composition canvas powered by Fabric.js object layering.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left: Design Inspector (4 cols) */}
        <div className="lg:col-span-4 space-y-6">
          <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
            <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
              <Sliders className="w-4 h-4 text-obsidian-accent" /> Layer Properties
            </h3>

            <div>
              <label className="text-xs text-pearl-muted dark:text-obsidian-muted block mb-1">Headline Text</label>
              <input
                type="text"
                value={headline}
                onChange={(e) => setHeadline(e.target.value)}
                className="w-full text-xs p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none"
              />
            </div>

            <div>
              <label className="text-xs text-pearl-muted dark:text-obsidian-muted block mb-1">Badge Callout</label>
              <input
                type="text"
                value={badgeText}
                onChange={(e) => setBadgeText(e.target.value)}
                className="w-full text-xs p-2.5 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none"
              />
            </div>

            <div>
              <label className="text-xs text-pearl-muted dark:text-obsidian-muted block mb-1">Text Fill Color</label>
              <div className="flex gap-2">
                {["#FACC15", "#FFFFFF", "#49D5DF", "#F87171"].map((c) => (
                  <button
                    key={c}
                    onClick={() => setHeadlineColor(c)}
                    className={`w-7 h-7 rounded-lg border-2 ${headlineColor === c ? "border-white scale-110" : "border-transparent"}`}
                    style={{ backgroundColor: c }}
                  />
                ))}
              </div>
            </div>

            <Button variant="ai" className="w-full">
              <Download className="w-4 h-4 mr-1.5" /> Export 1080x1920 / 1920x1080
            </Button>
          </div>
        </div>

        {/* Right: Fabric.js Interactive Canvas (8 cols) */}
        <div className="lg:col-span-8 space-y-4">
          <div className="p-8 rounded-2xl bg-zinc-950 border border-pearl-border dark:border-obsidian-border shadow-2xl flex flex-col items-center justify-center min-h-[420px]">
            {/* Thumbnail Canvas Frame */}
            <div className="w-[420px] aspect-video bg-obsidian-surface rounded-xl overflow-hidden relative shadow-2xl border-2 border-obsidian-border flex flex-col justify-between p-6">
              <img
                src="https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=800&auto=format&fit=crop&q=80"
                alt="Thumbnail subject"
                className="absolute inset-0 w-full h-full object-cover opacity-60 pointer-events-none"
              />

              {/* Callout badge */}
              <div className="relative z-10 self-start">
                <span className="px-2.5 py-1 rounded bg-red-600 text-white font-mono text-xs font-black uppercase tracking-wider shadow-lg">
                  {badgeText}
                </span>
              </div>

              {/* Heavy Bold Impact Headline */}
              <div className="relative z-10">
                <h2
                  className="font-heading font-black text-2xl uppercase tracking-tight drop-shadow-[0_4px_8px_rgba(0,0,0,0.9)] bg-black/60 p-2 rounded-lg inline-block"
                  style={{ color: headlineColor }}
                >
                  {headline}
                </h2>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
