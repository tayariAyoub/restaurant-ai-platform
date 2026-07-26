import { defineConfig, devices } from "@playwright/test";

const port = Number(process.env.PLAYWRIGHT_PORT || 3100);
const copyStandaloneAssets =
  "node -e \"const fs=require('node:fs');fs.cpSync('.next/static','.next/standalone/.next/static',{recursive:true});fs.cpSync('public','.next/standalone/public',{recursive:true});\"";

export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  expect: {
    timeout: 8_000,
  },
  fullyParallel: false,
  reporter: process.env.CI ? [["list"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: `http://127.0.0.1:${port}`,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: {
    command: `pnpm build && ${copyStandaloneAssets} && node .next/standalone/server.js`,
    url: `http://127.0.0.1:${port}`,
    reuseExistingServer: false,
    timeout: 180_000,
    env: {
      NEXT_PUBLIC_DEMO_FALLBACK: "true",
      NEXT_PUBLIC_SHOW_DEMO_CREDENTIALS: "false",
      NEXT_PUBLIC_AUTH_COOKIE_ENABLED: "false",
      BACKEND_INTERNAL_URL: "",
      HOSTNAME: "127.0.0.1",
      PORT: String(port),
    },
  },
});
