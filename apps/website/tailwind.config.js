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
          bg: "#0B1220",
          surface: "#151D2B",
          elevated: "#1B2538",
          accent: "#0057FF",
          ai: "#00C8E8",
          text: "#F7F9FC",
          muted: "#8C9AAF",
          border: "#253147"
        },
        pearl: {
          bg: "#F7F9FC",
          surface: "#FFFFFF",
          elevated: "#EDF2F8",
          accent: "#0057FF",
          ai: "#00A8C6",
          text: "#0B1220",
          muted: "#526178",
          border: "#D7E0EC"
        }
      },
      fontFamily: {
        heading: ["'Inter'", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        sans: ["'Inter'", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        mono: ["'JetBrains Mono'", "Consolas", "monospace"]
      }
    }
  },
  plugins: []
};
