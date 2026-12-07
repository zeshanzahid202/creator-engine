import React, { useState } from "react";
import { SunMedium, Palette, Sparkles, Sliders, Check } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function ColorGradingStudio() {
  const [lut, setLut] = useState("cyberpunk");
  const [lift, setLift] = useState(0);
  const [gamma, setGamma] = useState(0);
  const [gain, setGain] = useState(0);

  const luts = [
    { id: "cyberpunk", name: "Obsidian Cyberpunk", color: "from-cyan-500 to-purple-600" },
    { id: "kodak", name: "Kodak Portra 400 Warm", color: "from-amber-500 to-orange-600" },
    { id: "fuji", name: "Fuji Eterna Cinema", color: "from-emerald-500 to-teal-700" },
    { id: "monochrome", name: "High Contrast Noir", color: "from-zinc-400 to-zinc-900" }
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <SunMedium className="w-6 h-6 text-obsidian-accent" />
          Color Grading Studio
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Apply cinema 3D LUTs, three-way color balance (Lift, Gamma, Gain), and match brand aesthetic tones.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left: 3D LUT Library (5 cols) */}
        <div className="lg:col-span-5 space-y-6">
          <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
            <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white">
              Signature 3D LUT Presets
            </h3>
            <div className="space-y-2">
              {luts.map((l) => (
                <div
                  key={l.id}
                  onClick={() => setLut(l.id)}
                  className={`p-3 rounded-xl border flex items-center justify-between cursor-pointer transition-all ${
                    lut === l.id
                      ? "bg-obsidian-accent/15 border-obsidian-accent text-obsidian-accent"
                      : "bg-pearl-elevated dark:bg-obsidian-elevated border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white hover:border-obsidian-accent/40"
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <div className={`w-8 h-8 rounded-lg bg-gradient-to-tr ${l.color} shadow-sm`} />
                    <span className="text-xs font-bold">{l.name}</span>
                  </div>
                  {lut === l.id && <Check className="w-4 h-4 text-obsidian-accent" />}
                </div>
              ))}
            </div>

            {/* Three Way Color Balance Wheels */}
            <div className="pt-4 border-t border-pearl-border/60 dark:border-obsidian-border/60 space-y-3">
              <h4 className="text-xs font-bold text-pearl-text dark:text-white">Three-Way Wheels (Lift, Gamma, Gain)</h4>
              <div className="grid grid-cols-3 gap-2 text-center text-xs font-mono">
                <div className="p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border">
                  <span className="text-[10px] text-pearl-muted dark:text-obsidian-muted">LIFT (Shadows)</span>
                  <div className="my-2 w-10 h-10 rounded-full border border-dashed border-obsidian-accent mx-auto flex items-center justify-center">
                    <div className="w-2 h-2 rounded-full bg-obsidian-accent" />
                  </div>
                  <span>{lift}</span>
                </div>
                <div className="p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border">
                  <span className="text-[10px] text-pearl-muted dark:text-obsidian-muted">GAMMA (Mids)</span>
                  <div className="my-2 w-10 h-10 rounded-full border border-dashed border-obsidian-ai mx-auto flex items-center justify-center">
                    <div className="w-2 h-2 rounded-full bg-obsidian-ai" />
                  </div>
                  <span>{gamma}</span>
                </div>
                <div className="p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border">
                  <span className="text-[10px] text-pearl-muted dark:text-obsidian-muted">GAIN (Highs)</span>
                  <div className="my-2 w-10 h-10 rounded-full border border-dashed border-amber-400 mx-auto flex items-center justify-center">
                    <div className="w-2 h-2 rounded-full bg-amber-400" />
                  </div>
                  <span>{gain}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Color Canvas Preview (7 cols) */}
        <div className="lg:col-span-7 space-y-4">
          <div className="p-6 rounded-2xl bg-zinc-950 border border-pearl-border dark:border-obsidian-border shadow-2xl flex flex-col items-center justify-center">
            <div className="w-full aspect-video rounded-xl overflow-hidden relative shadow-2xl">
              <img
                src="https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=800&auto=format&fit=crop&q=80"
                alt="Color Graded"
                className="w-full h-full object-cover"
                style={{
                  filter: lut === "cyberpunk"
                    ? "hue-rotate(280deg) saturate(140%)"
                    : lut === "kodak"
                    ? "sepia(25%) contrast(110%)"
                    : lut === "fuji"
                    ? "hue-rotate(40deg) saturate(95%)"
                    : "grayscale(100%) contrast(140%)"
                }}
              />
              <span className="absolute bottom-3 left-3 px-2 py-1 rounded bg-black/80 font-mono text-[10px] text-white">
                Active Look: {lut.toUpperCase()}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
