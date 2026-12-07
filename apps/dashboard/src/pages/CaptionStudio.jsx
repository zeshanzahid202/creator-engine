import React, { useState } from "react";
import { Subtitles, Sparkles, Play, Type, Palette, Clock, Check, Sliders } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function CaptionStudio() {
  const [selectedStyle, setSelectedStyle] = useState("karaoke");
  const [highlightColor, setHighlightColor] = useState("#FACC15"); // Amber
  const [fontSize, setFontSize] = useState(28);
  const [wordAnimation, setWordAnimation] = useState("bounce");

  const [transcriptLines, setTranscriptLines] = useState([
    { id: 1, start: "00:00.12", end: "00:02.40", text: "If you have 10 followers or 100,000," },
    { id: 2, start: "00:02.50", end: "00:04.80", text: "this one algorithmic shift changes the entire game." },
    { id: 3, start: "00:04.90", end: "00:07.10", text: "Stop filming new videos until you fix this." }
  ]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <Subtitles className="w-6 h-6 text-obsidian-accent" />
          Animated Caption Studio
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Customize high-retention animated subtitles with synchronized word-by-word highlights and responsive mobile typography.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left: Style & Animation Controls (5 cols) */}
        <div className="lg:col-span-5 space-y-6">
          {/* Preset Selection */}
          <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
            <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-obsidian-accent" /> Style Presets
            </h3>
            <div className="grid grid-cols-2 gap-3">
              {[
                { id: "karaoke", name: "Viral Karaoke", desc: "Bouncy active word box" },
                { id: "neon", name: "Cyber Neon", desc: "Intense drop shadow glow" },
                { id: "editorial", name: "Documentary", desc: "Serif clean italic" },
                { id: "minimal", name: "Minimal Clean", desc: "Monochrome underline" }
              ].map((style) => (
                <button
                  key={style.id}
                  onClick={() => setSelectedStyle(style.id)}
                  className={`p-3 rounded-xl border text-left transition-all ${
                    selectedStyle === style.id
                      ? "bg-obsidian-accent/15 border-obsidian-accent text-obsidian-accent shadow-sm"
                      : "bg-pearl-elevated dark:bg-obsidian-elevated border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                  }`}
                >
                  <div className="font-bold text-xs">{style.name}</div>
                  <div className="text-[10px] mt-0.5">{style.desc}</div>
                </button>
              ))}
            </div>

            {/* Typography & Animations */}
            <div className="space-y-4 pt-3 border-t border-pearl-border/60 dark:border-obsidian-border/60">
              <div className="space-y-1.5">
                <div className="flex justify-between text-xs">
                  <span className="text-pearl-muted dark:text-obsidian-muted">Font Size</span>
                  <span className="font-mono text-obsidian-accent">{fontSize}px</span>
                </div>
                <input
                  type="range"
                  min="18"
                  max="44"
                  value={fontSize}
                  onChange={(e) => setFontSize(Number(e.target.value))}
                  className="w-full accent-obsidian-accent cursor-pointer"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs text-pearl-muted dark:text-obsidian-muted">Active Word Highlight Color</label>
                <div className="flex items-center gap-3">
                  {["#FACC15", "#49D5DF", "#A18AFF", "#34D399", "#F87171"].map((c) => (
                    <button
                      key={c}
                      onClick={() => setHighlightColor(c)}
                      className={`w-7 h-7 rounded-full border-2 transition-transform ${
                        highlightColor === c ? "scale-110 border-white shadow-md" : "border-transparent"
                      }`}
                      style={{ backgroundColor: c }}
                    />
                  ))}
                </div>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs text-pearl-muted dark:text-obsidian-muted">Word Motion Dynamics</label>
                <div className="grid grid-cols-3 gap-2">
                  {["bounce", "scale", "fade"].map((m) => (
                    <button
                      key={m}
                      onClick={() => setWordAnimation(m)}
                      className={`p-2 rounded-xl text-xs uppercase font-mono border ${
                        wordAnimation === m
                          ? "bg-obsidian-accent text-obsidian-bg font-bold"
                          : "bg-pearl-elevated dark:bg-obsidian-elevated border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted"
                      }`}
                    >
                      {m}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Live Preview & Transcript Editor (7 cols) */}
        <div className="lg:col-span-7 space-y-6">
          {/* Live 9:16 Canvas Simulation */}
          <div className="p-8 rounded-2xl bg-zinc-950 flex flex-col items-center justify-center border border-pearl-border dark:border-obsidian-border shadow-2xl relative min-h-[360px]">
            <div className="w-[200px] h-[340px] rounded-xl bg-obsidian-surface border border-obsidian-border relative overflow-hidden flex flex-col justify-center items-center p-3 text-center shadow-xl">
              <span
                className="font-heading font-black uppercase tracking-wide px-2 py-1 rounded shadow-lg transition-all"
                style={{
                  fontSize: `${fontSize * 0.55}px`,
                  color: highlightColor,
                  backgroundColor: "rgba(0,0,0,0.75)"
                }}
              >
                ONE VIDEO. ENDLESS POSSIBILITIES.
              </span>
              <span className="absolute bottom-2 text-[9px] font-mono text-zinc-500">
                Live Subtitle Synchronizer
              </span>
            </div>
          </div>

          {/* Transcript Lines Table */}
          <div className="p-5 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
            <h4 className="font-heading text-xs font-bold uppercase tracking-wider text-pearl-text dark:text-white">
              Editable Transcript Lines
            </h4>
            <div className="space-y-2">
              {transcriptLines.map((line) => (
                <div
                  key={line.id}
                  className="p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border flex items-center justify-between gap-3 text-xs"
                >
                  <span className="font-mono text-[10px] text-pearl-muted dark:text-obsidian-muted shrink-0">
                    {line.start} → {line.end}
                  </span>
                  <input
                    type="text"
                    value={line.text}
                    onChange={(e) => {
                      const updated = transcriptLines.map(l => l.id === line.id ? { ...l, text: e.target.value } : l);
                      setTranscriptLines(updated);
                    }}
                    className="flex-1 bg-transparent border-b border-transparent focus:border-obsidian-accent focus:outline-none text-pearl-text dark:text-white"
                  />
                  <Button size="sm" variant="ghost">Play Segment</Button>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
