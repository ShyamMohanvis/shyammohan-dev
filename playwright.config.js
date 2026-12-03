import { defineConfig } from '@playwright/test';

const base = process.env.SITE_URL ? new URL(process.env.SITE_URL).pathname : '/';
const host = 'http://127.0.0.1:4173';

export default defineConfig({
  testDir: './e2e',
  timeout: 90_000,
  expect: { timeout: 15_000 },
  workers: 1,
  reporter: 'list',
  use: {
    baseURL: new URL(base, host).href,
    trace: 'retain-on-failure',
    launchOptions: { args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] },
  },
  webServer: { command: 'npm run preview -- --host 127.0.0.1 --port 4173 --strictPort', url: new URL(base, host).href },
});
