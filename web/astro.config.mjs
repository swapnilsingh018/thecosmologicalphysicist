import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import cloudflare from '@astrojs/cloudflare';
import sitemap from '@astrojs/sitemap';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const redirectsFile = path.join(__dirname, 'src', 'generated', 'redirects.json');
const generatedRedirects = fs.existsSync(redirectsFile)
  ? JSON.parse(fs.readFileSync(redirectsFile, 'utf-8'))
  : {};

export default defineConfig({
  site: 'https://www.swapnilsingh.co.in',
  output: 'static',
  session: false,
  trailingSlash: 'never',
  prefetch: {
    prefetchAll: false,
    defaultStrategy: 'hover',
  },
  adapter: cloudflare({
    imageService: 'compile',
  }),
  integrations: [
    react(),
    sitemap({
      filter: (page) =>
        !page.includes('/os') &&
        !page.includes('/private') &&
        !page.includes('/coolops-vault') &&
        !page.includes('/404'),
    }),
  ],
  redirects: {
    ...generatedRedirects,
    '/lab/coolops.html': '/coolops',
    '/lab/coolops': '/coolops',
    '/lab/fusion-mhd-ml.html': '/fusion-mhd-ml',
    '/lab/quantum-cfd-ml.html': '/quantum-cfd-ml',
    '/lab/workbench/hbm4-thermal.html': '/workbench/hbm4-thermal',
    '/coolops/coolops.html': '/coolops',
    '/coolops/index.html': '/coolops',
    '/sitemap.xml': '/sitemap-index.xml',
  },
});
