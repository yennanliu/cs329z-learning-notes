// Browser tests of the built website. Build it first (site/build.sh), then:
//   cd site/e2e && npm ci && npx playwright install chromium && npm test
// The site is served at /cs329z-learning-notes/, the path it has on GitHub
// Pages. PW_CHANNEL=chrome runs the tests in an installed Chrome instead.
import { defineConfig, devices } from '@playwright/test';

const PORT = 8766;
const channel = process.env.PW_CHANNEL || undefined;

export default defineConfig({
  testDir: '.',
  timeout: 60_000,
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [['list'], ['github']] : 'list',
  use: {
    baseURL: `http://127.0.0.1:${PORT}/cs329z-learning-notes/`,
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'], channel } },
    { name: 'phone', use: { ...devices['Pixel 7'], channel } },
  ],
  webServer: {
    command: `node serve.mjs`,
    env: { PORT: String(PORT) },
    url: `http://127.0.0.1:${PORT}/cs329z-learning-notes/`,
    reuseExistingServer: !process.env.CI,
  },
});
