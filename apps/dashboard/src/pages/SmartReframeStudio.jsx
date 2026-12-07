import React, { useState } from "react";
import { Smartphone, Sparkles, Move, Eye, Check, Sliders } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function SmartReframeStudio() {
  const [format, setFormat] = useState("9:16");
  const [cropX, setCropX] = useState(48); // %
  const [trackingActive, setTrackingActive] = useState(true);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <Smartphone className="w-6 h-6 text-obsidian-accent" />
          Smart Reframe Studio
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Convert landscape 16:9 recordings into vertical formats with MediaPipe face detection and smooth camera pans.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left: Reframe Controls (4 cols) */}
        <div className="lg:col-span-4 space-y-6">
          <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
            <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
              <Sliders className="w-4 h-4 text-obsidian-accent" /> Aspect & Tracking Settings
            </h3>

            <div className="space-y-1.5">
              <label className="text-xs text-pearl-muted dark:text-obsidian-muted">Destination Ratio</label>
              <div className="grid grid-cols-4 gap-2">
                {["9:16", "1:1", "4:5", "16:9"].map((r) => (
                  <button
                    key={r}
                    onClick={() => setFormat(r)}
                    className={`p-2 rounded-xl text-xs font-mono font-bold border transition-colors ${
                      format === r
                        ? "bg-obsidian-accent text-obsidian-bg border-obsidian-accent shadow-sm"
                        : "bg-pearl-elevated dark:bg-obsidian-elevated border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted"
                    }`}
                  >
                    {r}
                  </button>
                ))}
              </div>
            </div>

            {/* Tracking Toggle */}
            <div className="p-3 rounded-xl bg-pearl-elevated/70 dark:bg-obsidian-elevated/70 border border-pearl-border dark:border-obsidian-border flex items-center justify-between">
              <div>
                <div className="text-xs font-bold text-pearl-text dark:text-white">MediaPipe Auto-Tracking</div>
                <div className="text-[10px] text-pearl-muted dark:text-obsidian-muted">Centers active speaker automatically</div>
              </div>
              <button
                onClick={() => setTrackingActive(!trackingActive)}
                className={`w-10 h-6 rounded-full transition-colors p-1 ${
                  trackingActive ? "bg-emerald-500" : "bg-zinc-700"
                }`}
              >
                <div className={`w-4 h-4 rounded-full bg-white transition-transform ${trackingActive ? "translate-x-4" : ""}`} />
              </button>
            </div>

            {/* Manual Crop Slider */}
            <div className="space-y-1.5">
              <div className="flex justify-between text-xs">
                <span className="text-pearl-muted dark:text-obsidian-muted">Horizontal Focal Offset</span>
                <span className="font-mono text-obsidian-accent">{cropX}%</span>
              </div>
              <input
                type="range"
                min="10"
                max="90"
                value={cropX}
                onChange={(e) => setCropX(Number(e.target.value))}
                className="w-full accent-obsidian-accent cursor-pointer"
              />
            </div>

            <Button variant="ai" className="w-full">
              Apply Reframe Coordinates
            </Button>
          </div>
        </div>

        {/* Right: Dual Visual Previews (8 cols) */}
        <div className="lg:col-span-8 space-y-6">
          <div className="p-6 rounded-2xl bg-zinc-950 border border-pearl-border dark:border-obsidian-border shadow-2xl flex flex-col md:flex-row items-center justify-around gap-6">
            {/* 16:9 Landscape Source with Visual Crop Box */}
            <div className="w-full md:w-3/5 space-y-2">
              <div className="text-[11px] font-mono text-zinc-400 flex justify-between">
                <span>SOURCE: 16:9 LANDSCAPE MASTER</span>
                <span>3840x2160</span>
              </div>
              <div className="aspect-video w-full bg-obsidian-surface rounded-xl overflow-hidden relative border border-zinc-800 shadow-md">
                <img
                  src="https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=600&auto=format&fit=crop&q=80"
                  alt="Source 16:9"
                  className="w-full h-full object-cover opacity-75"
                />
                {/* Crop Box Indicator */}
                <div
                  className="absolute top-0 bottom-0 border-2 border-obsidian-ai bg-obsidian-ai/10 shadow-2xl pointer-events-none transition-all duration-150 flex flex-col justify-between p-1"
                  style={{
                    left: `${Math.max(5, cropX - 16)}%`,
                    width: format === "9:16" ? "32%" : format === "1:1" ? "56%" : "100%"
                  }}
                >
                  <span className="text-[8px] font-mono bg-obsidian-ai text-black font-bold px-1 rounded self-start">
                    Active Crop
                  </span>
                  <span className="text-[8px] font-mono text-cyan-300 self-center">
                    Speaker Track
                  </span>
                </div>
              </div>
            </div>

            {/* Destination Vertical 9:16 Output */}
            <div className="w-44 space-y-2 shrink-0">
              <div className="text-[11px] font-mono text-zinc-400 text-center">
                OUTPUT ({format})
              </div>
              <div
                className={`mx-auto rounded-xl bg-obsidian-surface border-2 border-obsidian-ai overflow-hidden relative shadow-2xl ${
                  format === "9:16" ? "w-36 h-64" : format === "1:1" ? "w-44 h-44" : "w-44 h-24"
                }`}
              >
                <img
                  src="https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=600&auto=format&fit=crop&q=80"
                  alt="Output 9:16"
                  className="w-full h-full object-cover"
                  style={{
                    objectPosition: `${cropX}% center`
                  }}
                />
                <span className="absolute bottom-1 right-1 text-[8px] font-mono bg-black/80 text-white px-1 rounded">
                  TikTok Ready
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
