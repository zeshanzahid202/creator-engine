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
          bg: "#14110F",
          surface: "#211B16",
          elevated: "#2A231C",
          accent: "#FF4A1F",
          "accent-hover": "#E63E14",
          ai: "#B44A22",
          sienna: "#B44A22",
          clay: "#8A7B6B",
          sand: "#E7DCC8",
          text: "#F4EEE3",
          muted: "#A89B8A",
          border: "#3A322A",
          danger: "#EF4444",
          warn: "#F59E0B",
          ok: "#10B981"
        },
        pearl: {
          bg: "#F4EEE3",
          surface: "#FFFFFF",
          elevated: "#EAE1D2",
          accent: "#E63E14",
          "accent-hover": "#B44A22",
          ai: "#B44A22",
          sienna: "#B44A22",
          clay: "#8A7B6B",
          sand: "#E7DCC8",
          text: "#14110F",
          muted: "#6E6152",
          border: "#DDD2BE",
          danger: "#EF4444",
          warn: "#F59E0B",
          ok: "#10B981"
        }
      },
      fontFamily: {
        serif: ["'Clash Display'", "system-ui", "-apple-system", "sans-serif"],
        heading: ["'Clash Display'", "system-ui", "-apple-system", "sans-serif"],
        sans: ["'Inter'", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        mono: ["'JetBrains Mono'", "Consolas", "monospace"]
      }
    }
  },
  plugins: []
};
