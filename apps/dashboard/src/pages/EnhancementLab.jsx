import React, { useState } from "react";
import { Sliders, Sun, Eye, Sparkles, Wand2, RefreshCw } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function EnhancementLab() {
  const [sliderPos, setSliderPos] = useState(50);
  const [brightness, setBrightness] = useState(105);
  const [contrast, setContrast] = useState(110);
  const [saturation, setSaturation] = useState(120);
  const [exposure, setExposure] = useState(100);
  const [sharpness, setSharpness] = useState(15);
  const [selectedPreset, setSelectedPreset] = useState("cinematic");

  const presets = [
    { id: "cinematic", name: "Cinematic Teal & Orange", b: 105, c: 115, s: 125 },
    { id: "moody", name: "Moody Obsidian", b: 95, c: 125, s: 90 },
    { id: "punch", name: "High Retention Punch", b: 110, c: 120, s: 135 },
    { id: "natural", name: "Clean Natural", b: 100, c: 100, s: 100 }
  ];

  const applyPreset = (p) => {
    setSelectedPreset(p.id);
    setBrightness(p.b);
    setContrast(p.c);
    setSaturation(p.s);
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <Sliders className="w-6 h-6 text-obsidian-accent" />
          Video Enhancement Lab
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Apply real-time canvas color grading, dynamic exposure correction, and preview planned AI super-resolution upscaling.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left: Tuning Sliders (5 cols) */}
        <div className="lg:col-span-5 space-y-6">
          <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
            <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
              <Wand2 className="w-4 h-4 text-obsidian-accent" /> Color & Contrast Grading
            </h3>

            {/* Presets */}
            <div className="space-y-1.5">
              <label className="text-xs text-pearl-muted dark:text-obsidian-muted">Style Presets</label>
              <div className="grid grid-cols-2 gap-2">
                {presets.map((p) => (
                  <button
                    key={p.id}
                    onClick={() => applyPreset(p)}
                    className={`p-2 rounded-xl text-left text-xs border transition-colors ${
                      selectedPreset === p.id
                        ? "bg-obsidian-accent/15 border-obsidian-accent text-obsidian-accent font-bold"
                        : "bg-pearl-elevated dark:bg-obsidian-elevated border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted"
                    }`}
                  >
                    {p.name}
                  </button>
                ))}
              </div>
            </div>

            {/* Sliders */}
            <div className="space-y-3 pt-2">
              <div>
                <div className="flex justify-between text-xs">
                  <span className="text-pearl-muted dark:text-obsidian-muted">Brightness</span>
                  <span className="font-mono text-obsidian-accent">{brightness}%</span>
                </div>
                <input
                  type="range"
                  min="70"
                  max="140"
                  value={brightness}
                  onChange={(e) => setBrightness(Number(e.target.value))}
                  className="w-full accent-obsidian-accent cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs">
                  <span className="text-pearl-muted dark:text-obsidian-muted">Contrast</span>
                  <span className="font-mono text-obsidian-accent">{contrast}%</span>
                </div>
                <input
                  type="range"
                  min="70"
                  max="150"
                  value={contrast}
                  onChange={(e) => setContrast(Number(e.target.value))}
                  className="w-full accent-obsidian-accent cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs">
                  <span className="text-pearl-muted dark:text-obsidian-muted">Saturation</span>
                  <span className="font-mono text-obsidian-accent">{saturation}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="200"
                  value={saturation}
                  onChange={(e) => setSaturation(Number(e.target.value))}
                  className="w-full accent-obsidian-accent cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs">
                  <span className="text-pearl-muted dark:text-obsidian-muted">Sharpness</span>
                  <span className="font-mono text-obsidian-accent">{sharpness}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="50"
                  value={sharpness}
                  onChange={(e) => setSharpness(Number(e.target.value))}
                  className="w-full accent-obsidian-accent cursor-pointer"
                />
              </div>
            </div>

            {/* Planned Feature Label */}
            <div className="p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs space-y-1">
              <div className="font-bold flex items-center gap-1.5 text-obsidian-ai">
                <Sparkles className="w-3.5 h-3.5" /> Planned Feature: Real-ESRGAN Upscaling
              </div>
              <p className="text-[11px] text-pearl-muted dark:text-obsidian-muted leading-tight">
                Scheduled for Phase 02 with INT8 local ONNX acceleration.
              </p>
            </div>
          </div>
        </div>

        {/* Right: Before & After Split Slider (7 cols) */}
        <div className="lg:col-span-7 space-y-4">
          <div className="p-4 rounded-2xl bg-zinc-950 border border-pearl-border dark:border-obsidian-border shadow-2xl relative overflow-hidden select-none">
            <div className="relative aspect-video w-full overflow-hidden rounded-xl bg-black">
              {/* BEFORE (Raw) */}
              <div className="absolute inset-0">
                <img
                  src="https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=800&auto=format&fit=crop&q=80"
                  alt="Raw footage"
                  className="w-full h-full object-cover"
                />
                <span className="absolute top-3 left-3 px-2 py-1 rounded bg-black/80 font-mono text-[10px] text-white">
                  BEFORE (RAW)
                </span>
              </div>

              {/* AFTER (Graded) */}
              <div
                className="absolute inset-y-0 left-0 overflow-hidden border-r-2 border-obsidian-ai"
                style={{ width: `${sliderPos}%` }}
              >
                <div className="w-full h-full relative" style={{ width: "100%", minWidth: "100%" }}>
                  <img
                    src="https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=800&auto=format&fit=crop&q=80"
                    alt="Graded footage"
                    className="w-full h-full object-cover max-w-none"
                    style={{
                      width: "100%",
                      filter: `brightness(${brightness}%) contrast(${contrast}%) saturate(${saturation}%)`
                    }}
                  />
                  <span className="absolute top-3 left-3 px-2 py-1 rounded bg-obsidian-ai text-black font-bold font-mono text-[10px]">
                    AFTER (ENHANCED)
                  </span>
                </div>
              </div>

              {/* Input Controller */}
              <input
                type="range"
                min="0"
                max="100"
                value={sliderPos}
                onChange={(e) => setSliderPos(Number(e.target.value))}
                className="absolute inset-0 w-full h-full opacity-0 cursor-ew-resize z-20"
              />
            </div>

            <div className="mt-3 flex items-center justify-between text-xs text-zinc-400 font-mono">
              <span>← Raw Sensor Data (0%)</span>
              <span className="text-obsidian-ai font-bold">{sliderPos}% Comparison</span>
              <span>UniEraX Enhanced (100%) →</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
