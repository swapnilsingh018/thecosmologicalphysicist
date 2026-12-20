import { defineConfig } from 'vitest/config';
import path from 'node:path';

export default defineConfig({
  test: {
    environment: 'node',
    include: ['tests/**/*.test.ts'],
  },
  resolve: {
    alias: {
      '@': path.resolve(import.meta.dirname, 'src'),
      '@components': path.resolve(import.meta.dirname, 'src/components'),
      '@kernels': path.resolve(import.meta.dirname, 'src/kernels'),
      '@lib': path.resolve(import.meta.dirname, 'src/lib'),
    },
  },
});
