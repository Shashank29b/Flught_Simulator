import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vitest/config'

// Runs paper/scripts/*.export.ts with the same aliases as the unit tests: `npx vitest run -c paper/vitest.paper.config.ts`
export default defineConfig({
  resolve: {
    alias: {
      '~~': fileURLToPath(new URL('../', import.meta.url)),
      '#shared': fileURLToPath(new URL('../shared', import.meta.url)),
    },
  },
  test: { include: ['paper/scripts/**/*.export.ts'], environment: 'node', testTimeout: 600000 },
})
