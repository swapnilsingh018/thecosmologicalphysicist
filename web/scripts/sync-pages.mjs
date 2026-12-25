import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, '..', '..');
const outDir = path.resolve(__dirname, '..', 'src', 'generated');

const SKIP_DIRS = new Set(['tools', 'tests', 'ops', 'web', 'node_modules', 'dist', '.git', '.github', '.astro', '.cloudflare']);

function walkHtml(dir, acc = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name.startsWith('.') || SKIP_DIRS.has(entry.name)) continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walkHtml(full, acc);
    else if (entry.isFile() && entry.name.endsWith('.html')) acc.push(full);
  }
  return acc;
}

/** Resolve any internal relative href/src cleanly to a root-absolute modern route or /assets/... URL. */
function resolveInternalUrl(rawUrl, pageRelDir) {
  if (!rawUrl) return rawUrl;
  const trimmed = rawUrl.trim();
  if (
    trimmed.startsWith('#') ||
    trimmed.startsWith('http://') ||
    trimmed.startsWith('https://') ||
    trimmed.startsWith('mailto:') ||
    trimmed.startsWith('tel:') ||
    trimmed.startsWith('data:') ||
    trimmed.startsWith('javascript:') ||
    trimmed.startsWith('blob:')
  ) {
    return trimmed;
  }

  // Split path, query, hash
  const m = trimmed.match(/^([^?#]*)(\?[^#]*)?(#.*)?$/);
  if (!m) return trimmed;
  const [, rawPath, query = '', hash = ''] = m;
  if (!rawPath) return trimmed;

  const baseDir = pageRelDir ? `/${pageRelDir}/` : '/';
  const normalized = path.posix.normalize(rawPath.startsWith('/') ? rawPath : path.posix.join(baseDir, rawPath));

  // Static assets stay root-absolute (/assets/...)
  if (normalized.startsWith('/assets/') || /\.(?:png|jpe?g|webp|svg|gif|pdf|woff2?|css|js|json|zip|stl|step|bin|xml|txt|ico)$/i.test(normalized)) {
    return `${normalized}${query}${hash}`;
  }

  // Internal HTML pages -> clean modern routes
  if (normalized === '/index.html') return `/${query}${hash}`;
  if (normalized.endsWith('/index.html')) {
    const dirRoute = normalized.slice(0, -'/index.html'.length) || '/';
    return `${dirRoute}${query}${hash}`;
  }
  if (normalized.endsWith('.html')) {
    return `${normalized.slice(0, -'.html'.length)}${query}${hash}`;
  }
  return `${normalized}${query}${hash}`;
}

function rewriteHtmlAttributes(html, pageRelDir) {
  // Rewrite href, src, srcset, poster, and data-* asset/page attributes cleanly to root-absolute URLs
  let out = html.replace(
    /\b(href|src|data-search-index|data-lightbox-src|data-src|data-asset-base|data-bundle|data-real-data|data-twin-bundle|poster)="([^"]*)"/gi,
    (_full, attr, val) => `${attr}="${resolveInternalUrl(val, pageRelDir)}"`
  );
  out = out.replace(
    /\bsrcset="([^"]*)"/gi,
    (_full, val) => {
      const rewritten = val
        .split(',')
        .map((part) => {
          const bits = part.trim().split(/\s+/);
          if (!bits[0]) return part;
          bits[0] = resolveInternalUrl(bits[0], pageRelDir);
          return bits.join(' ');
        })
        .join(', ');
      return `srcset="${rewritten}"`;
    }
  );
  // Rewrite CSS url(assets/...) or url(../assets/...)
  out = out.replace(
    /url\((['"]?)((?:\.\.\/)*assets\/[^)'"]+)\1\)/gi,
    (_full, q, val) => `url(${q}${resolveInternalUrl(val, pageRelDir)}${q})`
  );
  return out;
}

function decodeHtmlEntities(str) {
  return String(str || '')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&mdash;/g, '—')
    .replace(/&ndash;/g, '–')
    .replace(/&nbsp;/g, ' ');
}

const htmlFiles = walkHtml(repoRoot).sort();
const pages = {};
const redirects = {};

for (const file of htmlFiles) {
  const rel = path.relative(repoRoot, file).replace(/\\/g, '/');
  const relDir = path.posix.dirname(rel) === '.' ? '' : path.posix.dirname(rel);
  const raw = fs.readFileSync(file, 'utf-8');

  // Legacy meta-refresh redirect stub
  if (/http-equiv=["']refresh["']/i.test(raw) && !/<main\b/i.test(raw)) {
    const mUrl = raw.match(/url=([^"'>\s]+)/i);
    if (mUrl) {
      const target = resolveInternalUrl(mUrl[1], relDir).split('#')[0] || '/';
      redirects[`/${rel}`] = target;
      const cleanFrom = `/${rel.replace(/\.html$/, '')}`;
      if (cleanFrom !== target) redirects[cleanFrom] = target;
    }
    continue;
  }

  const route =
    rel === 'index.html'
      ? '/'
      : rel.endsWith('/index.html')
        ? `/${rel.slice(0, -'/index.html'.length)}`
        : `/${rel.replace(/\.html$/, '')}`;
  const slug = route === '/' ? '' : route.slice(1);

  const headMatch = raw.match(/<head[^>]*>([\s\S]*?)<\/head>/i);
  const bodyOpenMatch = raw.match(/<body([^>]*)>/i);
  const bodyClassMatch = bodyOpenMatch ? bodyOpenMatch[1].match(/\bclass=["']([^"']*)["']/i) : null;
  const bodyClass = bodyClassMatch ? bodyClassMatch[1].trim() : '';
  const bodyMatch = raw.match(/<body\b[^>]*>([\s\S]*?)<\/body>/i);
  const mainMatch = raw.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i);
  const footerMatch = raw.match(/<footer\b[^>]*>([\s\S]*?)<\/footer>/i);
  const titleMatch = raw.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
  const usesSiteHeader = /<nav\b[^>]*id=["']site-nav["']/i.test(raw);
  const headerTransparent = /<header\b[^>]*data-transparent/i.test(raw);
  const searchIdxMatch = raw.match(/data-search-index="([^"]+)"/i);

  if (!mainMatch && !bodyMatch) continue;

  // Preserve exact <head> metadata, stylesheets, page-specific <style>, JSON-LD, and simulation <script defer>.
  // Strip legacy command-palette.js on header pages because Astro mounts the native React 19 <CommandPalette /> island.
  let headInner = headMatch ? headMatch[1] : '';
  headInner = headInner
    .replace(/<meta\s+charset=[^>]*>/gi, '')
    .replace(/<meta\s+name="viewport"[^>]*>/gi, '')
    .replace(/<title[^>]*>[\s\S]*?<\/title>/gi, '')
    .replace(/<script>\s*try\{var t=localStorage\.getItem\("theme"\)[\s\S]*?<\/script>/gi, '');
  if (usesSiteHeader) {
    headInner = headInner.replace(
      /<script\b[^>]*src="[^"]*command-palette\.js[^"]*"[^>]*><\/script>\s*/gi,
      ''
    );
  }

  // Rewrite relative asset/page URLs inside head, main, body, and footer
  headInner = rewriteHtmlAttributes(headInner, relDir);
  const canonicalTarget = route === '/' ? 'https://www.swapnilsingh.co.in/' : `https://www.swapnilsingh.co.in${route}`;
  headInner = headInner.replace(
    /<link\s+rel="canonical"\s+href="[^"]*">/gi,
    `<link rel="canonical" href="${canonicalTarget}">`
  );
  headInner = headInner.replace(
    /<meta\s+property="og:url"\s+content="[^"]*">/gi,
    `<meta property="og:url" content="${canonicalTarget}">`
  );

  const mainHtml = mainMatch ? rewriteHtmlAttributes(mainMatch[1], relDir) : '';
  const rawBodyHtml = !usesSiteHeader && bodyMatch ? rewriteHtmlAttributes(bodyMatch[1], relDir) : '';
  const footerHtml = usesSiteHeader && footerMatch ? rewriteHtmlAttributes(footerMatch[1], relDir) : '';
  const searchIndex = searchIdxMatch ? resolveInternalUrl(searchIdxMatch[1], relDir) : '/assets/v3/search-index.json';

  pages[route] = {
    route,
    slug,
    legacyRel: rel,
    title: titleMatch ? decodeHtmlEntities(titleMatch[1].trim()) : 'Swapnil Kumar Singh',
    bodyClass,
    usesSiteHeader,
    headerTransparent,
    searchIndex,
    headInner: headInner.trim(),
    mainHtml: mainHtml.trim(),
    rawBodyHtml: rawBodyHtml.trim(),
    footerHtml: footerHtml.trim(),
  };

  // Preserve every legacy .html URL as a clean redirect to the modern route
  if (rel !== 'index.html' && rel !== '404.html') {
    redirects[`/${rel}`] = route;
  }
}

fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, 'pages.json'), JSON.stringify(pages, null, 2), 'utf-8');
fs.writeFileSync(path.join(outDir, 'redirects.json'), JSON.stringify(redirects, null, 2), 'utf-8');
console.log(`[sync-pages] Extracted ${Object.keys(pages).length} real pages & ${Object.keys(redirects).length} legacy redirects into web/src/generated/`);
