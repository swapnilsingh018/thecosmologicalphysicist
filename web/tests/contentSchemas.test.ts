import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  loadConsulting,
  loadDailyTelemetry,
  loadPeriastraLab,
  loadProfile,
  loadProjects,
  loadPublications,
  loadResearchDispatches,
} from '../src/lib/content';
import { FLAGSHIP_SOLVERS, TOTAL_SOLVER_COUNT, WORKBENCH_SOLVERS } from '../src/lib/workbenchCatalog';

describe('Zod Content Schemas, Canonical 44-Solver Registry & 101-Page Lossless Parity', () => {
  it('validates all live content/*.json files cleanly against Zod schemas', () => {
    const profile = loadProfile();
    expect(profile.name).toBe('Swapnil Kumar Singh');
    expect(loadPublications().articles.length).toBeGreaterThan(5);
    expect(loadProjects().projects.length).toBeGreaterThan(15);
    expect(loadResearchDispatches().dispatches.length).toBeGreaterThan(0);
    expect(Object.keys(loadDailyTelemetry().engines).length).toBe(4);
    expect(loadConsulting().services.length).toBeGreaterThan(3);
    expect(loadPeriastraLab().portals.length).toBeGreaterThan(5);
  });

  it('enforces canonical 44-solver count (4 flagship + 40 workbench)', () => {
    expect(FLAGSHIP_SOLVERS).toHaveLength(4);
    expect(WORKBENCH_SOLVERS).toHaveLength(40);
    expect(TOTAL_SOLVER_COUNT).toBe(44);
    const uniqueSlugs = new Set(WORKBENCH_SOLVERS.map((s) => s.slug));
    expect(uniqueSlugs.size).toBe(40);
  });

  it('guarantees lossless extraction of all 101 real pages and original physics engines', () => {
    const pagesPath = path.resolve(import.meta.dirname, '..', 'src', 'generated', 'pages.json');
    expect(fs.existsSync(pagesPath)).toBe(true);
    const pages = JSON.parse(fs.readFileSync(pagesPath, 'utf-8')) as Record<
      string,
      { title: string; headInner: string; mainHtml: string; usesSiteHeader: boolean; bodyClass?: string }
    >;

    expect(Object.keys(pages).length).toBeGreaterThanOrEqual(101);
    expect(pages['/'].headInner).toContain('blackhole-gateway-v3.js');
    expect(pages['/studio'].headInner).toContain('periastra-studio.js');
    expect(pages['/studio'].mainHtml).toContain('st-shell');
    expect(pages['/coolops'].headInner).toContain('assets/coolops-v2/styles.css');
    expect(pages['/coolops/physics']).toBeDefined();
    expect(pages['/coolops/platform']).toBeDefined();
    expect(pages['/coolops/validation']).toBeDefined();
    expect(pages['/coolops/deployment']).toBeDefined();
    expect(pages['/lawbench'].headInner).toContain('lawbench.js');
    expect(pages['/rlvr'].headInner).toContain('rlvr.js');
    expect(pages['/pnn'].headInner).toContain('pnn.js');
    expect(pages['/quantum-worlds'].headInner).toContain('quantum-worlds.js');
    expect(pages['/quantum-cfd-ml'].headInner).toContain('quantum-cfd.js');
    expect(pages['/fusion-mhd-ml'].headInner).toContain('fusion-mhd.js');
    expect(pages['/gpu-datacenter-physics'].headInner).toContain('gpu-datacenter.js');
    expect(pages['/os'].headInner).toContain('skilltree-os.js');

    // Standalone research monograph preserves its bespoke header and simulation-page body class
    const kahler = pages['/research/kahler-stability-wall'];
    expect(kahler).toBeDefined();
    expect(kahler.usesSiteHeader).toBe(false);
    expect(kahler.bodyClass).toBe('simulation-page');
    expect(kahler.headInner).toContain('/research/kahler-stability-wall/app.js');

    // Zero double-escaped HTML entities in any page title
    for (const [route, p] of Object.entries(pages)) {
      expect(p.title, `Double-escaped entity in title of ${route}`).not.toContain('&amp;');
    }
  });

  it('includes production robots.txt, CITATION.cff, edge headers, and sitemap redirect', () => {
    const webRoot = path.resolve(import.meta.dirname, '..');
    const robots = fs.readFileSync(path.join(webRoot, 'public', 'robots.txt'), 'utf-8');
    expect(robots).toContain('Disallow: /os');
    expect(robots).toContain('Disallow: /coolops-vault');
    expect(robots).toContain('Sitemap: https://www.swapnilsingh.co.in/sitemap-index.xml');

    const headers = fs.readFileSync(path.join(webRoot, 'public', '_headers'), 'utf-8');
    expect(headers).toContain('X-Content-Type-Options: nosniff');
    expect(headers).toContain('X-Robots-Tag: noindex, nofollow');
    expect(headers).toContain('/coolops-vault');
    expect(headers).toContain('/assets/private/*');

    expect(fs.existsSync(path.join(webRoot, 'public', 'CITATION.cff'))).toBe(true);
    const llmsTxt = fs.readFileSync(path.join(webRoot, 'public', 'llms.txt'), 'utf-8');
    expect(llmsTxt).toContain('Periastra Labs');
    expect(llmsTxt).not.toContain('.html');

    const astroCfg = fs.readFileSync(path.join(webRoot, 'astro.config.mjs'), 'utf-8');
    expect(astroCfg).toContain("'/sitemap.xml': '/sitemap-index.xml'");
    expect(astroCfg).toContain('prefetch:');

    // Search index has zero internal .html href hops while preserving exact 40 workbench entries
    const searchIdx = JSON.parse(
      fs.readFileSync(path.join(webRoot, 'public', 'assets', 'v3', 'search-index.json'), 'utf-8')
    ) as { items: Array<{ href?: string }> };
    expect(Array.isArray(searchIdx.items)).toBe(true);
    const wbItems = searchIdx.items.filter((i) => typeof i.href === 'string' && i.href.startsWith('workbench/'));
    expect(wbItems.length).toBe(40);
    for (const item of searchIdx.items) {
      if (item.href && !item.href.startsWith('http://') && !item.href.startsWith('https://')) {
        expect(item.href, `Internal .html leak in search-index.json: ${item.href}`).not.toContain('.html');
      }
    }

    // Zero .html suffixes in og:url across all compiled pages, and legacy command-palette.js replaced by React island
    const pages = JSON.parse(
      fs.readFileSync(path.join(webRoot, 'src', 'generated', 'pages.json'), 'utf-8')
    ) as Record<string, { headInner: string; usesSiteHeader: boolean }>;
    for (const [route, p] of Object.entries(pages)) {
      const ogUrl = p.headInner.match(/<meta\s+property="og:url"\s+content="([^"]*)"/i);
      if (ogUrl) {
        expect(ogUrl[1], `Legacy .html in og:url of ${route}`).not.toContain('.html');
      }
      if (p.usesSiteHeader) {
        expect(p.headInner, `Duplicate legacy command-palette.js on ${route}`).not.toContain('command-palette.js');
      }
    }

    // Verify hydrated React 19 islands in SiteShell and zero double-listener guard in site.js
    const shell = fs.readFileSync(path.join(webRoot, 'src', 'layouts', 'SiteShell.astro'), 'utf-8');
    expect(shell).toContain('<SiteHeader client:load');
    expect(shell).toContain('<CommandPalette client:idle');

    const siteJs = fs.readFileSync(path.resolve(webRoot, '..', 'assets', 'v3', 'site.js'), 'utf-8');
    expect(siteJs).toContain('reactManaged');
    expect(siteJs).toContain('revealNearViewport()');

    // Dual-machine (Windows + macOS) hygiene: LF gitattributes, serialized CI concurrency, and Mac sync script
    const repoRoot = path.resolve(webRoot, '..');
    const gitattributes = fs.readFileSync(path.join(repoRoot, '.gitattributes'), 'utf-8');
    expect(gitattributes).toContain('*.astro text eol=lf');
    expect(gitattributes).toContain('*.tsx text eol=lf');
    expect(gitattributes).toContain('*.html text eol=lf');
    expect(gitattributes).toContain('*.sh text eol=lf');

    const webCi = fs.readFileSync(path.join(repoRoot, '.github', 'workflows', 'web-framework-ci.yml'), 'utf-8');
    expect(webCi).toContain('concurrency:');
    expect(webCi).toContain('cancel-in-progress: false');

    const cronCi = fs.readFileSync(path.join(repoRoot, '.github', 'workflows', 'deploy-cron-worker.yml'), 'utf-8');
    expect(cronCi).toContain('concurrency:');
    expect(cronCi).toContain('cancel-in-progress: false');

    const macSync = fs.readFileSync(path.join(repoRoot, 'tools', 'mac_sync.sh'), 'utf-8');
    expect(macSync).not.toContain('\r');
    expect(macSync).toContain('git pull --rebase --autostash origin main');
  });
});
