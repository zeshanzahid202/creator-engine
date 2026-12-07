import React from "react";
import { Scissors, Film, Subtitles, Smartphone, Sliders, SunMedium, PenTool, Image, Calendar, TrendingUp, Cpu, Users, Shield, ArrowRight } from "lucide-react";
import { Badge, Button } from "@unierax/ui";
import { Link } from "react-router-dom";

export function Features() {
  const featureList = [
    {
      icon: Scissors,
      title: "AI Clipping Studio",
      desc: "Transcript-driven hook identification using Faster-Whisper and text-tiling algorithms. Outputs 30-60s clips ranked by engagement potential.",
      badge: "Core AI"
    },
    {
      icon: Film,
      title: "Creator Canvas Video Editor",
      desc: "Desktop-grade multi-track timeline supporting video, audio, text, and subtitle lanes with live waveform playback.",
      badge: "Signature Editor"
    },
    {
      icon: Subtitles,
      title: "Animated Caption Studio",
      desc: "Word-level synchronization with karaoke style bouncy highlights, glow effects, and custom font hierarchies.",
      badge: "High Retention"
    },
    {
      icon: Smartphone,
      title: "Smart Reframe 9:16",
      desc: "MediaPipe computer vision tracks faces and speakers to automatically center landscape footage into vertical formats.",
      badge: "Computer Vision"
    },
    {
      icon: Sliders,
      title: "Enhancement Lab",
      desc: "Before-and-after canvas grading with real-time brightness, contrast, saturation, temperature, and sharpness adjustments.",
      badge: "Creative Lab"
    },
    {
      icon: PenTool,
      title: "AI Writing Studio",
      desc: "Generates high-converting YouTube descriptions, TikTok hooks, video titles, and SEO hashtags directly from speech transcripts.",
      badge: "Ollama / LLM"
    },
    {
      icon: Image,
      title: "Thumbnail Studio",
      desc: "Fabric.js canvas allowing text outlines, drop shadows, image cutouts, and clickbait badge presets.",
      badge: "Fabric.js"
    },
    {
      icon: Calendar,
      title: "Content Planner",
      desc: "Visual multi-platform scheduling grid supporting scheduled dates, approval statuses, and draft states.",
      badge: "Growth"
    },
    {
      icon: TrendingUp,
      title: "Trend Intelligence",
      desc: "Monitors cross-platform audio trends and formatting signals to keep your content rhythm ahead of algorithmic shifts.",
      badge: "Analytics"
    },
    {
      icon: Cpu,
      title: "Automation Builder",
      desc: "Node-based workflow canvas connecting upload triggers, clipping pipelines, caption styles, and export destinations.",
      badge: "Node Canvas"
    },
    {
      icon: Users,
      title: "Agency Multi-Client Workspace",
      desc: "Dedicated client environments with custom brand kits, shared preview links, and approval sign-off queues.",
      badge: "Multi-Tenant"
    },
    {
      icon: Shield,
      title: "Local Privacy Guard",
      desc: "Your media never leaves your hardware without explicit permission. No forced third-party cloud uploads.",
      badge: "Zero Leaks"
    }
  ];

  return (
    <div className="py-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="text-center max-w-3xl mx-auto mb-16">
        <Badge variant="ai" className="mb-3">Feature Directory</Badge>
        <h1 className="font-heading text-4xl sm:text-5xl font-bold text-pearl-text dark:text-white">
          All-in-One Content Operating System
        </h1>
        <p className="mt-4 text-base text-pearl-muted dark:text-obsidian-muted">
          Explore all 25 modules engineered into UniEraX Creator Engine to streamline every stage of modern video production.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {featureList.map((f, i) => {
          const Icon = f.icon;
          return (
            <div
              key={i}
              className="p-6 rounded-2xl bg-pearl-surface dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border hover:border-obsidian-accent/50 transition-all flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-4">
                  <div className="w-10 h-10 rounded-xl bg-obsidian-accent/15 text-obsidian-accent flex items-center justify-center">
                    <Icon className="w-5 h-5" />
                  </div>
                  <Badge variant="default" size="sm">{f.badge}</Badge>
                </div>
                <h3 className="font-heading text-lg font-bold text-pearl-text dark:text-white">{f.title}</h3>
                <p className="mt-2 text-xs text-pearl-muted dark:text-obsidian-muted leading-relaxed">{f.desc}</p>
              </div>
              <div className="mt-6 pt-4 border-t border-pearl-border/60 dark:border-obsidian-border/60">
                <a
                  href="http://localhost:3001"
                  className="text-xs font-semibold text-pearl-accent dark:text-obsidian-accent flex items-center gap-1 hover:underline"
                >
                  Test In Studio <ArrowRight className="w-3.5 h-3.5" />
                </a>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
