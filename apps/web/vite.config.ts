// SPDX-FileCopyrightText: 2026 sia9r
// SPDX-License-Identifier: Apache-2.0
// MORP-Project: MORP
// MORP-File-ID: MORP-FILE-CF2AEFDDA0D963EF

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const apiTarget = process.env.MORP_API_URL || "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/api": {
        target: apiTarget,
        changeOrigin: true,
      },
    },
  },
});
