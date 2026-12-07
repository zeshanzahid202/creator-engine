import React from "react";

export function Card({
  children,
  className = "",
  hover = false,
  glass = false,
  elevated = false,
  onClick,
  ...props
}) {
  const base =
    "rounded-2xl transition-all duration-200 border text-pearl-text dark:text-obsidian-text";

  const surface = elevated
    ? "bg-pearl-elevated dark:bg-obsidian-elevated border-pearl-border dark:border-obsidian-border"
    : "bg-pearl-surface dark:bg-obsidian-surface border-pearl-border dark:border-obsidian-border";

  const glassEffect = glass
    ? "backdrop-blur-md bg-pearl-surface/80 dark:bg-obsidian-surface/75 border-pearl-border/80 dark:border-obsidian-border/80"
    : "";

  const hoverEffect = hover
    ? "hover:border-pearl-accent/40 dark:hover:border-obsidian-accent/40 hover:shadow-xl hover:shadow-purple-500/5 hover:-translate-y-0.5 cursor-pointer"
    : "";

  return (
    <div
      onClick={onClick}
      className={`${base} ${surface} ${glassEffect} ${hoverEffect} ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardHeader({ children, className = "" }) {
  return (
    <div className={`p-5 border-b border-pearl-border/60 dark:border-obsidian-border/60 ${className}`}>
      {children}
    </div>
  );
}

export function CardContent({ children, className = "" }) {
  return <div className={`p-5 ${className}`}>{children}</div>;
}

export function CardFooter({ children, className = "" }) {
  return (
    <div className={`p-4 border-t border-pearl-border/60 dark:border-obsidian-border/60 bg-pearl-elevated/40 dark:bg-obsidian-elevated/40 rounded-b-2xl ${className}`}>
      {children}
    </div>
  );
}
