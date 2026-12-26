import { defineConfig } from '@playwright/test'
process.env.RUN_REAL_E2E = '1'
process.env.LAB_ISOLATED = '1'
export default defineConfig({
  testDir: '.',
  testMatch: ['**/acceptance/*.spec.ts', '**/tests/workspace.spec.ts'],
  grep: /autonomous studio|reproduction studio|advanced research|real API:|workspace to source-backed/,
  timeout: 60000,
  workers: 1,
  use: {
    baseURL: 'http://127.0.0.1:5186',
    viewport: { width: 1440, height: 960 },
    reducedMotion: 'reduce',
    trace: 'retain-on-failure',
  },
  webServer: [
    {
      command: 'cd .. && "${REPLICAI_TEST_PYTHON:-.venv/bin/python}" -m backend.tests.browser_server',
      url: 'http://127.0.0.1:8016/ready',
    },
    {
      command: 'npm run dev -- --port 5186 --strictPort',
      url: 'http://127.0.0.1:5186',
      env: { LAB_BACKEND: 'http://127.0.0.1:8016' },
    },
  ],
})
