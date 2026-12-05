import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const backend = { target: process.env.DORMIE_API_TARGET || "http://127.0.0.1:8000", changeOrigin: false };

export default defineConfig({
  plugins: [react()],
  build: { assetsDir: "react-assets" },
  server: { host: "127.0.0.1", proxy: { "/api": backend, "/static": backend } },
});
