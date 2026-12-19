/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
    "../../packages/**/*.{js,ts,jsx,tsx}"
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        obsidian: {
          bg: "#111110",
          surface: "#191816",
          elevated: "#23221E",
          accent: "#2563EB",
          ai: "#38BDF8",
          text: "#F4F1EB",
          muted: "#A6A095",
          border: "#312F2A"
        },
        pearl: {
          bg: "#FAF8F4",
          surface: "#FFFFFF",
          elevated: "#EFECE4",
          accent: "#1D4ED8",
          ai: "#0284C7",
          text: "#151412",
          muted: "#6A655E",
          border: "#DFD9CD"
        }
      },
      fontFamily: {
        serif: ["Georgia", "'Times New Roman'", "serif"],
        heading: ["Georgia", "'Times New Roman'", "serif"],
        sans: ["'Inter'", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        mono: ["'JetBrains Mono'", "Consolas", "monospace"]
      }
    }
  },
  plugins: []
};
