import { defineConfig } from "vite"
import vue from "@vitejs/plugin-vue"
import { fileURLToPath, URL } from "node:url"

const FRONTEND_DIST = fileURLToPath(new URL("../frontend_dist", import.meta.url))

export default defineConfig({
  base: "./",
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url))
    }
  },
  build: {
    outDir: FRONTEND_DIST,
    emptyOutDir: true,
    sourcemap: false,
    assetsDir: "assets"
  },
  plugins: [vue()],
  server: {
    host: "0.0.0.0",
    port: 5173
  }
})
