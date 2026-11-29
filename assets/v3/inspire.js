/* Live citation counts from INSPIRE-HEP (public API, CORS-enabled).
   Fills [data-cites] next to each paper and the [data-inspire-stats] summary line.
   If the request fails, everything stays hidden: no stale or invented numbers. */
(() => {
  'use strict';

  const AUTHOR = '2052015';
  const KEY = 'inspire-v2';
  const url = 'https://inspirehep.net/api/literature?size=100&q=' +
    encodeURIComponent(`authors.record.$ref:${AUTHOR}`) + '&fields=' +
    encodeURIComponent('citation_count,arxiv_eprints,dois');

  const fromCache = () => {
    try {
      const c = JSON.parse(sessionStorage.getItem(KEY) || 'null');
      return c && Date.now() - c.t < 6 * 3600e3 ? c.d : null;
    } catch { return null; }
  };
  const toCache = d => { try { sessionStorage.setItem(KEY, JSON.stringify({ t: Date.now(), d })); } catch {} };

  const load = () => {
    const cached = fromCache();
    if (cached) return Promise.resolve(cached);
    return fetch(url, { credentials: 'omit' })
      .then(r => (r.ok ? r.json() : Promise.reject(r.status)))
      .then(j => {
        const d = { total: j.hits.total, sum: 0, by: {}, h: 0 };
        const counts = [];
        for (const h of j.hits.hits) {
          const m = h.metadata, n = m.citation_count || 0;
          d.sum += n; counts.push(n);
          for (const a of m.arxiv_eprints || []) d.by[a.value] = n;
          for (const x of m.dois || []) d.by[x.value.toLowerCase()] = n;
        }
        counts.sort((a, b) => b - a);
        d.h = counts.filter((c, i) => c >= i + 1).length;
        toCache(d);
        return d;
      });
  };

  const fmt = n => n.toLocaleString('en-GB');
  const apply = (root = document) => {
    if (!root.querySelector('[data-cites], [data-inspire-stats], [data-live]')) return;
    load().then(d => fill(root, d)).catch(() => {});
  };
  window.InspireLive = apply;
  const fill = (document, d) => {
    document.querySelectorAll('[data-cites]').forEach(el => {
      const n = el.dataset.cites.split(' ').map(k => d.by[k]).find(v => v !== undefined);
      if (n > 0) { el.textContent = n === 1 ? 'Cited once' : `Cited ${fmt(n)} times`; el.hidden = false; }
    });
    // Live figures replace the dated snapshot printed in the page; they only ever move up.
    document.querySelectorAll('[data-live="cites"]').forEach(el => { if (d.sum >= parseInt(el.textContent, 10)) el.textContent = fmt(d.sum); });
    document.querySelectorAll('[data-live="h"]').forEach(el => { if (d.h >= parseInt(el.textContent, 10)) el.textContent = String(d.h); });
    document.querySelectorAll('[data-inspire-stats]').forEach(el => {
      const p = el.querySelector('[data-inspire-papers]'), c = el.querySelector('[data-inspire-cites]');
      if (p) p.textContent = fmt(d.total);
      if (c) c.textContent = fmt(d.sum);
      if (d.total > 0) el.hidden = false;
    });
  };
  apply();
})();
