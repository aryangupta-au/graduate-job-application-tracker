import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The Python API runs on port 8765; proxy keeps the dashboard same-origin in dev.
export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": { target: "http://127.0.0.1:8765", rewrite: (p) => p.replace(/^\/api/, "") } } },
});
