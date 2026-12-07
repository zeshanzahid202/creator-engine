import React from "react";
import { Loader2, CheckCircle2, AlertCircle, Clock, Sparkles } from "lucide-react";

export function Badge({
  children,
  variant = "default",
  className = "",
  size = "md"
}) {
  const sizeClasses = {
    sm: "px-2 py-0.5 text-[10px]",
    md: "px-2.5 py-1 text-xs",
    lg: "px-3 py-1 text-sm"
  };

  const variants = {
    default:
      "bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-muted dark:text-obsidian-muted border border-pearl-border dark:border-obsidian-border",
    primary:
      "bg-pearl-accent/15 dark:bg-obsidian-accent/15 text-pearl-accent dark:text-obsidian-accent border border-pearl-accent/25 dark:border-obsidian-accent/25",
    ai:
      "bg-pearl-ai/15 dark:bg-obsidian-ai/15 text-pearl-ai dark:text-obsidian-ai border border-pearl-ai/30 dark:border-obsidian-ai/30",
    success:
      "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/25",
    warning:
      "bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/25",
    danger:
      "bg-red-500/15 text-red-600 dark:text-red-400 border border-red-500/25"
  };

  return (
    <span
      className={`inline-flex items-center gap-1 font-medium rounded-full ${
        sizeClasses[size] || sizeClasses.md
      } ${variants[variant] || variants.default} ${className}`}
    >
      {children}
    </span>
  );
}

export function StateBadge({ state = "waiting", className = "" }) {
  const configs = {
    waiting: { label: "Waiting in Queue", variant: "default", icon: Clock },
    uploading: { label: "Uploading Media", variant: "primary", icon: Loader2, spin: true },
    validating: { label: "Validating Codecs", variant: "default", icon: Loader2, spin: true },
    transcribing: { label: "Transcribing Audio", variant: "ai", icon: Sparkles, spin: false },
    analyzing: { label: "Analyzing Topics", variant: "ai", icon: Sparkles, spin: false },
    detecting_highlights: { label: "Detecting Highlights", variant: "ai", icon: Sparkles, spin: false },
    reframing: { label: "Smart Reframing (9:16)", variant: "ai", icon: Sparkles, spin: false },
    rendering_captions: { label: "Rendering Captions", variant: "primary", icon: Loader2, spin: true },
    ready_for_review: { label: "Ready for Review", variant: "success", icon: CheckCircle2 },
    completed: { label: "Completed", variant: "success", icon: CheckCircle2 },
    failed: { label: "Failed", variant: "danger", icon: AlertCircle },
    cancelled: { label: "Cancelled", variant: "default", icon: AlertCircle }
  };

  const current = configs[state] || { label: state, variant: "default", icon: Clock };
  const IconComponent = current.icon;

  return (
    <Badge variant={current.variant} className={className}>
      <IconComponent className={`w-3 h-3 ${current.spin ? "animate-spin" : ""}`} />
      <span>{current.label}</span>
    </Badge>
  );
}
