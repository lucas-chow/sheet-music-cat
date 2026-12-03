import { defineConfig, devices } from "@playwright/test";

/**
 * The end-to-end configuration.
 *
 * The suite runs against the real stack: the API on port 8000 and the web
 * server on port 5173, both from `make dev`. The web server proxies `/api`
 * to the API, so the browser only ever sees one origin (DEV-SEC-06).
 */
export default defineConfig({
  testDir: "./e2e",
  // The suite talks to one stack; the workers must not fight over it.
  workers: 1,
  fullyParallel: false,
  forbidOnly: Boolean(process.env.CI),
  retries: 0,
  reporter: [["list"]],
  timeout: 60_000,
  expect: { timeout: 10_000 },
  use: {
    baseURL: process.env.SMC_E2E_BASE_URL ?? "http://127.0.0.1:5173",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [
    {
      name: "pc",
      use: { ...devices["Desktop Chrome"], viewport: { width: 1440, height: 900 } },
    },
    {
      name: "ipad",
      use: { ...devices["Desktop Chrome"], viewport: { width: 1024, height: 768 } },
    },
  ],
});
