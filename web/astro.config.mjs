import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import cloudflare from '@astrojs/cloudflare';
import sitemap from '@astrojs/sitemap';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
  site: 'https://www.swapnilsingh.co.in',
  output: 'static',
  session: false,
  adapter: cloudflare({
    imageService: 'compile',
  }),
  integrations: [
    react(),
    sitemap({
      filter: (page) => !page.includes('/os') && !page.includes('/private') && !page.includes('/404'),
    }),
  ],
  vite: {
    plugins: [tailwindcss()],
    build: {
      chunkSizeWarningLimit: 900,
    },
  },
  redirects: {
    '/ai-cooling-cfd.html': '/coolops',
    '/consulting.html': '/services',
    '/cosmology.html': '/research',
    '/computation.html': '/workbench',
    '/engineering.html': '/work',
    '/cv.html': '/about',
    '/ideas.html': '/essays',
    '/impact.html': '/research',
    '/os.html': '/os',
    '/lab.html': '/lab',
    '/research.html': '/research',
    '/publications.html': '/publications',
    '/workbench.html': '/workbench',
    '/studio.html': '/studio',
    '/about.html': '/about',
    '/contact.html': '/contact',
    '/services.html': '/services',
    '/work.html': '/work',
    '/essays.html': '/essays',
    '/research-notes.html': '/research-notes',
    '/coolops.html': '/coolops',
    '/lawbench.html': '/lawbench',
    '/rlvr.html': '/rlvr',
    '/pnn.html': '/pnn',
    '/quantum-worlds.html': '/quantum-worlds',
    '/quantum-lab.html': '/quantum-lab',
    '/quantum-cfd-ml.html': '/quantum-cfd-ml',
    '/fusion-mhd-ml.html': '/fusion-mhd-ml',
    '/gpu-datacenter-physics.html': '/gpu-datacenter-physics',
    '/diligence.html': '/diligence',
    '/solutions.html': '/solutions',
    '/privacy.html': '/privacy',
    '/private.html': '/private',
  },
});
