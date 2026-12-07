import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import path from "node:path";

export default defineConfig({
  root: path.resolve(__dirname, "client"),
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: {
      "@hatch/space-sdk/client": path.resolve(__dirname, "sdk/client.tsx"),
      "@hatch/space-sdk/fields": path.resolve(__dirname, "sdk/fields.ts"),
      "@hatch/space-sdk": path.resolve(__dirname, "sdk/index.ts"),
    },
  },
  server: {
    port: 5173,
    proxy: {
      "/actions": "http://localhost:4003",
      "/api": "http://localhost:4003",
      "/blobs": "http://localhost:4003",
    },
  },
  build: {
    outDir: "dist",
    emptyOutDir: true,
  },
});
