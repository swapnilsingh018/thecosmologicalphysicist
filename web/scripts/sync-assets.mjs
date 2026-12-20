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

// 2b. Sync academic citation metadata
const citationSrc = path.join(repoRoot, 'CITATION.cff');
const citationDst = path.join(webPublic, 'CITATION.cff');
if (fs.existsSync(citationSrc)) {
  fs.copyFileSync(citationSrc, citationDst);
}

// 3. Rewrite web/public/assets/v3/search-index.json URLs cleanly to modern routes (no .html hop)
const searchIdxPath = path.join(webPublic, 'assets', 'v3', 'search-index.json');
if (fs.existsSync(searchIdxPath)) {
  try {
    const raw = JSON.parse(fs.readFileSync(searchIdxPath, 'utf-8'));
    if (Array.isArray(raw)) {
      const cleaned = raw.map((item) => {
        if (!item || typeof item.url !== 'string') return item;
        const u = item.url;
        if (u.startsWith('http://') || u.startsWith('https://')) return item;
        const m = u.match(/^([^?#]*)(.*)$/);
        if (!m) return item;
        let p = m[1].replace(/^\.\//, '');
        if (p === 'index.html') p = '/';
        else if (p.endsWith('/index.html')) p = '/' + p.slice(0, -'/index.html'.length);
        else if (p.endsWith('.html')) p = '/' + p.slice(0, -'.html'.length);
        else if (!p.startsWith('/')) p = '/' + p;
        return { ...item, url: p + m[2] };
      });
      fs.writeFileSync(searchIdxPath, JSON.stringify(cleaned), 'utf-8');
    }
  } catch {}
}

console.log('[sync-assets] Synced shared assets, research monograph assets, and clean search index');
