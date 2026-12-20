import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootAssets = path.resolve(__dirname, '..', '..', 'assets');
const targetAssets = path.resolve(__dirname, '..', 'public', 'assets');

if (!fs.existsSync(rootAssets)) {
  console.warn('[sync-assets] Root assets directory not found:', rootAssets);
  process.exit(0);
}

fs.mkdirSync(path.dirname(targetAssets), { recursive: true });

// Recursive copy with mtime+size skip so rebuilds take < 30ms on Windows/Linux/macOS
function syncDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  const entries = fs.readdirSync(src, { withFileTypes: true });
  for (const entry of entries) {
    if (entry.name.startsWith('.')) continue;
    const s = path.join(src, entry.name);
    const d = path.join(dst, entry.name);
    if (entry.isDirectory()) {
      syncDir(s, d);
    } else if (entry.isFile()) {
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

syncDir(rootAssets, targetAssets);
console.log('[sync-assets] Synced shared assets cleanly into web/public/assets');
