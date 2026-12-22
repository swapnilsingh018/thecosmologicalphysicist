import { defineConfig, defineWorker } from '@cloudflare/config';

export default defineConfig({
  worker: defineWorker({
    name: 'swapnilsingh-web',
    compatibilityDate: '2026-12-20',
    compatibilityFlags: ['nodejs_compat'],
    domains: ['swapnilsingh.co.in', 'www.swapnilsingh.co.in'],
    observability: {
      enabled: true,
      traces: {
        enabled: true,
      },
    },
  }),
});
