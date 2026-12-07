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
    "inline-flex items-center justify-center font-medium transition-all duration-200 select-none disabled:opacity-50 disabled:pointer-events-none rounded-xl active:scale-[0.98]";

  const sizeClasses = {
    sm: "px-3 py-1.5 text-xs gap-1.5",
    md: "px-4 py-2 text-sm gap-2",
    lg: "px-5 py-2.5 text-base gap-2.5",
    icon: "p-2 aspect-square"
  };

  const variantClasses = {
    primary:
      "bg-pearl-accent dark:bg-obsidian-accent text-white dark:text-obsidian-bg hover:brightness-110 shadow-lg shadow-purple-500/20 font-semibold",
    ai:
      "bg-gradient-to-r from-pearl-ai to-pearl-accent dark:from-obsidian-ai dark:to-obsidian-accent text-white dark:text-obsidian-bg font-semibold hover:brightness-110 shadow-lg shadow-cyan-500/25 border border-cyan-400/30",
    secondary:
      "bg-pearl-elevated dark:bg-obsidian-elevated text-pearl-text dark:text-obsidian-text hover:bg-pearl-border/40 dark:hover:bg-obsidian-border border border-pearl-border dark:border-obsidian-border",
    outline:
      "border border-pearl-border dark:border-obsidian-border text-pearl-text dark:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-surface",
    ghost:
      "text-pearl-muted dark:text-obsidian-muted hover:text-pearl-text dark:hover:text-obsidian-text hover:bg-pearl-elevated dark:hover:bg-obsidian-surface",
    danger:
      "bg-red-500/10 text-red-600 dark:text-red-400 border border-red-500/20 hover:bg-red-500/20"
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
