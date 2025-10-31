import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Cấu hình Vite cho React + CSS thuần
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173, 
    open: true, // tự mở trình duyệt khi chạy npm run dev
  },
  build: {
    outDir: "dist",
    sourcemap: false,
  },
});
