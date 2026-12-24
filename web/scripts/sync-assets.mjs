import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, '..', '..');
const webPublic = path.resolve(__dirname, '..', 'public');

function syncDir(src, dst, skipHtml = false) {
  if (!fs.existsSync(src)) return;
  fs.mkdirSync(dst, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.name.startsWith('.')) continue;
    const s = path.join(src, entry.name);
    const d = path.join(dst, entry.name);
    if (entry.isDirectory()) {
      syncDir(s, d, skipHtml);
    } else if (entry.isFile()) {
      if (skipHtml && entry.name.endsWith('.html')) continue;
      let needsCopy = true;
      if (fs.existsSync(d)) {
        const ss = fs.statSync(s);
        const ds = fs.statSync(d);
        if (ss.size === ds.size && Math.abs(ss.mtimeMs - ds.mtimeMs) < 1000) {
          needsCopy = false;
        }
      }
      if (needsCopy) {
        fs.copyFileSync(s, d);
        const ss = fs.statSync(s);
        fs.utimesSync(d, ss.atime, ss.mtime);
      }
    }
  }
}

// 1. Sync all shared site assets (fonts, CSS, 77 simulation JS engines, JSON datasets, encrypted OS vault)
syncDir(path.join(repoRoot, 'assets'), path.join(webPublic, 'assets'), false);

// 2. Sync standalone interactive research monograph assets (e.g. Kähler Stability Wall 3D simulator)
syncDir(
  path.join(repoRoot, 'research', 'kahler-stability-wall'),
  path.join(webPublic, 'research', 'kahler-stability-wall'),
  true
);

// 2b. Sync academic citation metadata and AI crawler llms.txt (clean canonical extensionless URLs)
const citationSrc = path.join(repoRoot, 'CITATION.cff');
const citationDst = path.join(webPublic, 'CITATION.cff');
if (fs.existsSync(citationSrc)) {
  fs.copyFileSync(citationSrc, citationDst);
}
const llmsSrc = path.join(repoRoot, 'llms.txt');
const llmsDst = path.join(webPublic, 'llms.txt');
if (fs.existsSync(llmsSrc)) {
  const llmsClean = fs
    .readFileSync(llmsSrc, 'utf-8')
    .replace(/(https:\/\/www\.swapnilsingh\.co\.in\/[^\s)#?]+)\.html\b/g, '$1');
  fs.writeFileSync(llmsDst, llmsClean, 'utf-8');
}

// 3. Rewrite web/public/assets/v3/search-index.json URLs cleanly to modern routes (no .html hop)
//    Note: SiteShell sets data-root-prefix="/", and command-palette.js prepends prefix to relative hrefs
//    and counts `href.startsWith('workbench/')`, so clean relative paths keep exact 44-solver telemetry.
function cleanPaletteHref(u) {
  if (typeof u !== 'string') return u;
  if (u.startsWith('http://') || u.startsWith('https://') || u.startsWith('mailto:')) return u;
  const m = u.match(/^([^?#]*)(.*)$/);
  if (!m) return u;
  let p = m[1].replace(/^\.\//, '').replace(/^\/+/, '');
  if (p === 'index.html') p = '';
  else if (p.endsWith('/index.html')) p = p.slice(0, -'/index.html'.length);
  else if (p.endsWith('.html')) p = p.slice(0, -'.html'.length);
  else if (p.endsWith('/') && p.length > 1) p = p.slice(0, -1);
  return p + m[2];
}

const searchIdxPath = path.join(webPublic, 'assets', 'v3', 'search-index.json');
if (fs.existsSync(searchIdxPath)) {
  try {
    const raw = JSON.parse(fs.readFileSync(searchIdxPath, 'utf-8'));
    if (Array.isArray(raw)) {
      const cleaned = raw.map((item) => {
        if (!item || typeof item !== 'object') return item;
        const next = { ...item };
        if (typeof next.url === 'string') next.url = '/' + cleanPaletteHref(next.url);
        if (typeof next.href === 'string') next.href = cleanPaletteHref(next.href);
        return next;
      });
      fs.writeFileSync(searchIdxPath, JSON.stringify(cleaned), 'utf-8');
    } else if (raw && Array.isArray(raw.items)) {
      const cleanedItems = raw.items.map((item) => {
        if (!item || typeof item !== 'object') return item;
        const next = { ...item };
        if (typeof next.href === 'string') next.href = cleanPaletteHref(next.href);
        if (typeof next.url === 'string') next.url = '/' + cleanPaletteHref(next.url);
        return next;
      });
      fs.writeFileSync(searchIdxPath, JSON.stringify({ ...raw, items: cleanedItems }), 'utf-8');
    }
  } catch {}
}

// 4. Clean hardcoded .html quick-action link in synced copy of command-palette.js (keeps root repo untouched)
const cmdkPath = path.join(webPublic, 'assets', 'v3', 'command-palette.js');
if (fs.existsSync(cmdkPath)) {
  const cmdkRaw = fs.readFileSync(cmdkPath, 'utf-8');
  const cmdkFixed = cmdkRaw.replace(/href:\s*'services\.html#architecture-matrix'/g, "href: 'services#architecture-matrix'");
  if (cmdkFixed !== cmdkRaw) {
    fs.writeFileSync(cmdkPath, cmdkFixed, 'utf-8');
  }
}

console.log('[sync-assets] Synced shared assets, research monograph assets, and clean search index');
