// Structural checks for the v3 site & Periastra Labs. Run after `python3 tools/build.py`.
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import assert from 'node:assert/strict';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const read = f => readFileSync(join(root, f), 'utf8');
const projects = JSON.parse(read('content/projects.json')).projects;
const pubs = JSON.parse(read('content/publications.json'));
const labCfg = JSON.parse(read('content/periastra_lab.json'));

const pages = ['index.html', 'services.html', 'impact.html', 'quantum-lab.html', 'gpu-datacenter-physics.html', 'quantum-cfd-ml.html', 'fusion-mhd-ml.html', 'work.html', 'research.html', 'quantum-worlds.html', 'publications.html', 'about.html', 'contact.html', 'lab.html', 'lawbench.html', 'privacy.html',
  ...projects.filter(p => !p.href).map(p => `projects/${p.slug}.html`)];

for (const page of pages) {
  const html = read(page);
  const pre = page.includes('/') ? '../' : '';
  assert.ok(html.includes(`href="${pre}assets/v3/site.css?v=`), `${page}: shared stylesheet, versioned`);
  assert.ok(html.includes(`src="${pre}assets/v3/site.js?v=`), `${page}: shared script, versioned`);
  assert.match(html, /class="site-header"/, `${page}: header`);
  assert.match(html, /<footer class="site-footer" id="contact">/, `${page}: footer with contact`);
  assert.doesNotMatch(html, /data-visitor|unique visitors/i, `${page}: no visitor counter`);
  assert.match(html, /· Florence, Italy<\/span>/, `${page}: footer location`);
  assert.match(html, /<a class="skip-link" href="#main">/, `${page}: skip link`);
  assert.equal((html.match(/<h1[\s>]/g) || []).length, 1, `${page}: exactly one h1`);
  // No third-party fonts, chat or trackers.
  assert.doesNotMatch(html, /fonts\.googleapis|fonts\.gstatic|tawk\.to|google-analytics|googletagmanager/, `${page}: no third-party fonts or trackers`);
  // Every action control uses the single shared button component.
  for (const block of html.match(/<div class="actions[^"]*">[\s\S]*?<\/div>/g) || [])
    for (const a of block.match(/<(a|button)\b[^>]*>/g) || []) assert.match(a, /class="btn( btn-primary)?"/, `${page}: uniform button ${a}`);
}

// Every page carries the streamlined 4-route nav (Research · Periastra Labs · About · Contact)
for (const page of pages) {
  const html = read(page);
  assert.match(html, /class="btn btn-primary nav-cta"/, `${page}: header Contact CTA`);
  assert.match(html, /href="(?:\.\.\/)?research\.html"/, `${page}: Research nav link`);
  assert.match(html, /href="(?:\.\.\/)?lab\.html"/, `${page}: Periastra Labs nav link`);
  assert.match(html, /href="(?:\.\.\/)?about\.html"/, `${page}: About nav link`);
}

// Case studies carry results and an approach
for (const p of projects.filter(p => !p.href && p.results && p.results.length))
  assert.match(read(`projects/${p.slug}.html`), /class="results results-head"/, `${p.slug}: results strip`);

// Homepage essentials
const home = read('index.html');
assert.match(home, /id="blackhole-gateway-canvas"/, 'homepage keeps the black-hole render');
assert.match(home, /id="cold-plate-twin"/, 'homepage embeds the live Cold-Plate Digital Twin');
assert.match(home, /class="metrics "/, 'homepage shows the numbers band');
assert.match(home, /Periastra Labs/, 'homepage links to Periastra Labs');

// Research & Publications: every listed article, preprint and manuscript appears
const pubPage = read('publications.html');
const resPage = read('research.html');
for (const p of [...pubs.articles, ...pubs.preprints]) {
  assert.ok(pubPage.includes(p.title.replace(/&/g, '&amp;')), `publications lists: ${p.title}`);
  assert.ok(resPage.includes(p.title.replace(/&/g, '&amp;')), `research archive lists: ${p.title}`);
}
for (const p of pubs.in_review) {
  assert.ok(pubPage.includes(p.title.replace(/&/g, '&amp;')), `publications lists manuscript: ${p.title}`);
}
assert.ok((pubPage.match(/<b>S\. K\. Singh<\/b>/g) || []).length >= 10, 'author lists show the owner in bold');

// Fonts are self-hosted and present
for (const f of ['lm-roman-10', 'lm-roman-10-italic', 'lm-math', 'crimson-pro', 'crimson-pro-italic', 'crimson-pro-bold', 'fira-sans', 'fira-sans-medium'])
  assert.ok(existsSync(join(root, `assets/fonts/${f}.woff`)), `font ${f}`);

// Retired pages redirect
for (const old of ['world.html', 'news.html', 'ideas.html', 'projects.html', 'quiet-hours.html', 'sprints.html', 'cv.html', 'consulting.html', 'ai-cooling-cfd.html', 'scientific-ai.html'])
  assert.match(read(old), /http-equiv="refresh"/, `${old} redirects`);

// Generated pages are up to date with content/ (build is deterministic)
assert.ok(readdirSync(join(root, 'projects')).length >= projects.filter(p => !p.href).length, 'all project pages built');
console.log(`PASS: ${pages.length} pages share one system; publications complete; fonts self-hosted; redirects in place.`);

// Contact brief, copy button, Periastra Labs neural tree & animated portals, structured data.
{
  const contact = read('contact.html'), lab = read('lab.html'), lawbench = read('lawbench.html'), services = read('services.html');
  assert.match(contact, /id="inquire" data-brief/, 'contact: project brief form');
  assert.match(contact, /data-copy="swapnilsingh.ph@gmail.com"/, 'contact: copy email button');
  assert.match(lab, /id="pl-tree-data"/, 'lab: data-driven Periastra neural tree payload');
  assert.match(lab, /data-pl-tree-stage/, 'lab: interactive neural connectome canvas');
  assert.equal((lab.match(/class="pl-box"/g) || []).length, labCfg.portals.length, 'lab: all portal boxes rendered');
  assert.match(lawbench, /data-lawbench/, 'lawbench: arena root');
  assert.match(lawbench, /data-lb-stress/, 'lawbench: OOD stress slider');
  assert.match(lawbench, /assets\/og-lawbench\.png/, 'lawbench: dedicated OpenGraph card');
  assert.match(services, /"@type": "ProfessionalService"/, 'services: ProfessionalService JSON-LD');
  assert.match(services, /class="case-study"/, 'services: case studies');
  console.log('PASS: brief form, copy button, Periastra Labs neural tree & portals, JSON-LD, case studies.');
}

// Entity SEO: one connected graph, crawler access, sitemap metadata.
{
  const homeHtml = read('index.html'), robots = read('robots.txt'), sitemap = read('sitemap.xml');
  assert.match(homeHtml, /"@graph"/, 'home: JSON-LD @graph');
  for (const t of ['"Person"', '"ProfessionalService"', '"ScholarlyArticle"', '"WebSite"']) assert.ok(homeHtml.includes(t), `home: ${t} in graph`);
  assert.match(homeHtml, /og-card\.png/, 'home: OpenGraph card');
  assert.ok(!existsSync(join(root, 'press.html')), 'no press page');
  assert.match(homeHtml, /Computational Physicist &amp; Multiphysics Engineer/, 'home: calibrated role title');
  for (const b of ['GPTBot', 'ClaudeBot', 'PerplexityBot', 'OAI-SearchBot', 'Googlebot', 'Bingbot']) assert.ok(robots.includes(`User-agent: ${b}`), `robots: ${b}`);
  assert.match(sitemap, /<lastmod>\d{4}-\d\d-\d\d<\/lastmod><changefreq>\w+<\/changefreq><priority>[\d.]+<\/priority>/, 'sitemap: lastmod, changefreq, priority');
  assert.doesNotMatch(sitemap, /press\.html/, 'sitemap: no press page');
  const titles = new Set();
  for (const p of pages) { const t = read(p).match(/<title>([^<]+)<\/title>/)[1]; assert.ok(!titles.has(t), `${p}: unique title`); titles.add(t); }
  console.log('PASS: @graph, role title, robots, sitemap metadata, unique titles.');
}
