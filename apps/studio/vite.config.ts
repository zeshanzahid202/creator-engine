import path from "path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  base: "./",
  plugins: [react()],
  resolve: {
    alias: {
      "@creator-engine/shared-contracts": path.resolve(__dirname, "../../packages/shared-contracts/src/index.ts"),
      "@creator-engine/scene-engine": path.resolve(__dirname, "../../packages/scene-engine/src/index.ts"),
      "@creator-engine/brand-engine": path.resolve(__dirname, "../../packages/brand-engine/src/index.ts"),
      "@creator-engine/sdk": path.resolve(__dirname, "../../packages/sdk/src/index.ts"),
    },
  },
  server: {
    host: "127.0.0.1",
    port: 3002,
  },
  build: {
    outDir: "dist",
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("node_modules/react/") || id.includes("node_modules/react-dom/")) return "react-vendor";
          if (id.includes("node_modules/konva/")) return "konva-vendor";
          if (id.includes("node_modules/wavesurfer.js/")) return "wavesurfer-vendor";
          if (id.includes("node_modules/@lottiefiles/")) return "lottie-vendor";
          if (id.includes("node_modules/@iconify-json/")) return "iconify-lucide-data";
          if (id.includes("node_modules/marked/")) return "markdown-vendor";
        },
      },
    },
  },
});
