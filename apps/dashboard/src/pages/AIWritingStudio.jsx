import React, { useState } from "react";
import { PenTool, Sparkles, Copy, Check, Hash, FileText, Lightbulb, RefreshCw } from "lucide-react";
import { Badge, Button } from "@unierax/ui";

export function AIWritingStudio() {
  const [activeTab, setActiveTab] = useState("hooks");
  const [topic, setTopic] = useState("The $100k Video Distribution Strategy");
  const [copiedIndex, setCopiedIndex] = useState(null);

  const hooks = [
    { type: "Contrarian", text: "Stop posting 5 videos a day. Here is the single distribution system top 1% creators use." },
    { type: "Curiosity Gap", text: "Most people think YouTube Shorts are random. But we tested 100 clips with local AI, and this happened." },
    { type: "Story Hook", text: "In 2024, our client had 200 followers and $0 in sales. 90 days later, this one short-form framework made $48k." }
  ];

  const titles = [
    "How to Scale a Short-Form Content Engine from Scratch (2026 Guide)",
    "The Zero-To-$100K Video Distribution System Nobody Talks About",
    "Why 99% of Content Creators Fail in Their First 90 Days"
  ];

  const hashtags = ["#contentcreator", "#videoediting", "#saasgrowth", "#aiworkflow", "#podcastexcerpts", "#marketingstrategy"];

  const handleCopy = (text, idx) => {
    navigator.clipboard?.writeText(text);
    setCopiedIndex(idx);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="font-heading text-2xl font-bold text-pearl-text dark:text-white flex items-center gap-2">
          <PenTool className="w-6 h-6 text-obsidian-accent" />
          AI Writing Studio
        </h1>
        <p className="text-xs text-pearl-muted dark:text-obsidian-muted mt-1">
          Generate viral opening hooks, SEO descriptions, titles, and hashtags from your spoken video transcript.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left: Topic & Generator Controls (5 cols) */}
        <div className="lg:col-span-5 space-y-6">
          <div className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-4">
            <h3 className="font-heading text-sm font-bold text-pearl-text dark:text-white">
              Content Brief & Input
            </h3>

            <div>
              <label className="text-xs text-pearl-muted dark:text-obsidian-muted block mb-1">Core Subject or Transcript Excerpt</label>
              <textarea
                rows={4}
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                className="w-full text-xs p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-white focus:outline-none"
              />
            </div>

            <div className="flex gap-2">
              <Button variant="ai" className="flex-1">
                <Sparkles className="w-4 h-4 mr-1.5" />
                Generate Assets
              </Button>
            </div>

            {/* Local Engine Banner */}
            <div className="p-3 rounded-xl bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-[11px] text-pearl-muted dark:text-obsidian-muted space-y-1">
              <span className="font-bold text-obsidian-ai">Engine Mode: Local Heuristic NLP + Ollama Bridge</span>
              <p>Supports optional local Ollama (Llama 3 / Mistral) when daemon is active on port 11434.</p>
            </div>
          </div>
        </div>

        {/* Right: Generated Variations (7 cols) */}
        <div className="lg:col-span-7 space-y-6">
          {/* Tabs */}
          <div className="flex items-center gap-2 border-b border-pearl-border dark:border-obsidian-border pb-2">
            {[
              { id: "hooks", label: "Opening Hooks" },
              { id: "titles", label: "Video Titles" },
              { id: "hashtags", label: "Hashtags & Tags" }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
                  activeTab === tab.id
                    ? "bg-obsidian-accent/15 text-obsidian-accent"
                    : "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-white"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Results Output */}
          <div className="space-y-3">
            {activeTab === "hooks" && (
              hooks.map((h, i) => (
                <div
                  key={i}
                  className="p-4 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface space-y-2"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-obsidian-accent/15 text-obsidian-accent font-bold">
                      {h.type}
                    </span>
                    <button
                      onClick={() => handleCopy(h.text, i)}
                      className="text-xs text-pearl-muted dark:text-obsidian-muted hover:text-obsidian-accent flex items-center gap-1"
                    >
                      {copiedIndex === i ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                      <span>{copiedIndex === i ? "Copied" : "Copy"}</span>
                    </button>
                  </div>
                  <p className="text-xs text-pearl-text dark:text-white font-medium leading-relaxed">
                    "{h.text}"
                  </p>
                </div>
              ))
            )}

            {activeTab === "titles" && (
              titles.map((t, i) => (
                <div
                  key={i}
                  className="p-4 rounded-xl border border-pearl-border dark:border-obsidian-border bg-pearl-surface dark:bg-obsidian-surface flex items-center justify-between gap-3 text-xs"
                >
                  <span className="font-bold text-pearl-text dark:text-white">{t}</span>
                  <button
                    onClick={() => handleCopy(t, i)}
                    className="text-pearl-muted dark:text-obsidian-muted hover:text-obsidian-accent shrink-0"
                  >
                    {copiedIndex === i ? <Check className="w-4 h-4 text-emerald-400" /> : <Copy className="w-4 h-4" />}
                  </button>
                </div>
              ))
            )}

            {activeTab === "hashtags" && (
              <div className="p-5 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border space-y-3">
                <div className="flex flex-wrap gap-2">
                  {hashtags.map((tag, i) => (
                    <span
                      key={i}
                      className="px-2.5 py-1 rounded-lg bg-pearl-elevated dark:bg-obsidian-elevated border border-pearl-border dark:border-obsidian-border text-xs font-mono text-obsidian-ai"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
                <Button size="sm" variant="secondary" onClick={() => handleCopy(hashtags.join(" "), 99)}>
                  <Copy className="w-3.5 h-3.5 mr-1" /> Copy All Hashtags
                </Button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
