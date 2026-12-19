import React, { useEffect, useState } from "react";
import { Moon, Sun, Monitor } from "lucide-react";

export function useTheme() {
  const [theme, setTheme] = useState(() => {
    return localStorage.getItem("unierax_theme") || "dark";
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === "system") {
      const systemDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      if (systemDark) {
        root.classList.add("dark");
      } else {
        root.classList.remove("dark");
      }
    } else if (theme === "dark") {
      root.classList.add("dark");
    } else {
      root.classList.remove("dark");
    }
    localStorage.setItem("unierax_theme", theme);
  }, [theme]);

  return { theme, setTheme };
}

export function ThemeToggle({ className = "" }) {
  const { theme, setTheme } = useTheme();

  return (
    <div className={`inline-flex items-center p-1 rounded-xl bg-pearl-elevated dark:bg-obsidian-surface border border-pearl-border dark:border-obsidian-border text-pearl-muted dark:text-obsidian-muted ${className}`}>
      <button
        onClick={() => setTheme("dark")}
        title="Atelier Graphite Dark"
        aria-label="Dark Mode"
        className={`p-1.5 rounded-lg transition-all ${
          theme === "dark"
            ? "bg-obsidian-elevated text-obsidian-accent shadow-sm"
            : "hover:text-pearl-text dark:hover:text-obsidian-text"
        }`}
      >
        <Moon className="w-4 h-4" />
      </button>
      <button
        onClick={() => setTheme("light")}
        title="Atelier Ivory Light"
        aria-label="Light Mode"
        className={`p-1.5 rounded-lg transition-all ${
          theme === "light"
            ? "bg-white text-pearl-accent shadow-sm"
            : "hover:text-pearl-text dark:hover:text-obsidian-text"
        }`}
      >
        <Sun className="w-4 h-4" />
      </button>
      <button
        onClick={() => setTheme("system")}
        title="System Preference"
        aria-label="System Theme"
        className={`p-1.5 rounded-lg transition-all ${
          theme === "system"
            ? "bg-white dark:bg-obsidian-elevated text-pearl-accent dark:text-obsidian-accent shadow-sm"
            : "hover:text-pearl-text dark:hover:text-obsidian-text"
        }`}
      >
        <Monitor className="w-4 h-4" />
      </button>
    </div>
  );
}
