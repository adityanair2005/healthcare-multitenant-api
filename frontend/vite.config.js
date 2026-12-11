import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/auth": "http://127.0.0.1:8010",
      "/patients": "http://127.0.0.1:8010",
      "/doctors": "http://127.0.0.1:8010",
      "/appointments": "http://127.0.0.1:8010",
      "/branches": "http://127.0.0.1:8010",
      "/health": "http://127.0.0.1:8010"
    }
  }
});
