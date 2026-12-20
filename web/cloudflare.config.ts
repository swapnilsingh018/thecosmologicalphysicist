import { defineConfig, defineWorker } from '@cloudflare/config';

export default defineConfig({
  worker: defineWorker({
    name: 'swapnilsingh-web',
    compatibilityDate: '2026-12-20',
    compatibilityFlags: ['nodejs_compat'],
    observability: {
      enabled: true,
      traces: {
        enabled: true,
      },
    },
  }),
});
