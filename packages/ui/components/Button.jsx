import React from "react";

export function Button({
  children,
  variant = "primary",
  size = "md",
  className = "",
  disabled = false,
  onClick,
  type = "button",
  icon: Icon,
  ...props
}) {
  const baseClasses =
    "inline-flex items-center justify-center font-medium transition-all duration-150 motion-reduce:transition-none motion-reduce:transform-none select-none disabled:opacity-50 disabled:pointer-events-none rounded-xl active:scale-[0.985] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-pearl-accent/70 dark:focus-visible:ring-obsidian-accent/70 focus-visible:ring-offset-2 focus-visible:ring-offset-pearl-bg dark:focus-visible:ring-offset-obsidian-bg";

  const sizeClasses = {
    sm: "px-3 py-1.5 text-xs gap-1.5",
    md: "px-4 py-2 text-sm gap-2",
    lg: "px-5 py-2.5 text-base gap-2.5",
    icon: "p-2 aspect-square"
  };

  const variantClasses = {
    primary:
      "bg-pearl-accent dark:bg-obsidian-accent text-white hover:bg-blue-800 dark:hover:bg-blue-500 border border-pearl-accent dark:border-obsidian-accent font-semibold shadow-sm",
    ai:
      "bg-pearl-surface dark:bg-obsidian-elevated text-pearl-accent dark:text-obsidian-ai border border-pearl-accent/45 dark:border-obsidian-ai/45 font-semibold hover:border-pearl-accent dark:hover:border-obsidian-ai shadow-sm",
    secondary:
      "bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-text dark:text-obsidian-text hover:border-pearl-accent/40 dark:hover:border-obsidian-accent/40 border border-pearl-border dark:border-obsidian-border",
    outline:
      "border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-surface hover:border-pearl-accent/45 dark:hover:border-obsidian-accent/45",
    ghost:
      "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-surface",
    danger:
      "bg-red-500/10 text-red-700 dark:text-red-400 border border-red-500/25 hover:bg-red-500/15"
  };

  return (
    <button
      type={type}
      disabled={disabled}
      onClick={onClick}
      className={`${baseClasses} ${sizeClasses[size] || sizeClasses.md} ${
        variantClasses[variant] || variantClasses.primary
      } ${className}`}
      {...props}
    >
      {Icon && <Icon className="w-4 h-4 shrink-0" />}
      {children}
    </button>
  );
}
