import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
// In local dev (`npm run dev`) we proxy API calls to the FastAPI service so the
// browser always talks to a same-origin path and never hits CORS. In the Docker
// image these same paths are proxied by nginx instead (see nginx.conf).
export default defineConfig({
    plugins: [react()],
    server: {
        port: 3000,
        proxy: {
            "/v1": { target: "http://localhost:8009", changeOrigin: true },
            "/health": { target: "http://localhost:8009", changeOrigin: true },
        },
    },
});
