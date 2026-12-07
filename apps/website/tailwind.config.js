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
          bg: "#101116",
          surface: "#191B24",
          elevated: "#20232E",
          accent: "#A18AFF",
          ai: "#49D5DF",
          text: "#F0F0F6",
          muted: "#9698AF",
          border: "#2B2E39"
        },
        pearl: {
          bg: "#F6F6FA",
          surface: "#FFFFFF",
          elevated: "#F0EFF6",
          accent: "#7650D7",
          ai: "#168E9A",
          text: "#212130",
          muted: "#727187",
          border: "#E2E1EA"
        }
      },
      fontFamily: {
        heading: ["'Space Grotesk'", "sans-serif"],
        sans: ["'Inter'", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"]
      }
    }
  },
  plugins: []
};
