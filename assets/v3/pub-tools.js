/* Publications & Research Ledger Tools:
   1-Click Copy BibTeX, Plain-English Takeaways Toggle, plus Section / Domain / Year / Search filtering.
*/
(() => {
  'use strict';

  document.querySelectorAll('[data-copy-bib]').forEach(btn => {
    const orig = btn.textContent;
    btn.addEventListener('click', async () => {
      const bib = btn.dataset.copyBib || '';
      try {
        await navigator.clipboard.writeText(bib);
        btn.textContent = 'BibTeX copied ✓';
      } catch {
        btn.textContent = 'Copy blocked';
      }
      setTimeout(() => { btn.textContent = orig; }, 1800);
    });
  });

  const plainBtn = document.querySelector('[data-toggle-plain]');
  if (plainBtn) {
    plainBtn.addEventListener('click', () => {
      const next = plainBtn.getAttribute('aria-pressed') !== 'true';
      plainBtn.setAttribute('aria-pressed', String(next));
      document.querySelectorAll('[data-pub-plain]').forEach(el => { el.hidden = !next; });
    });
  }

  const bar = document.querySelector('[data-research-filter]');
  if (!bar) return;

  const secBtns = [...bar.querySelectorAll('[data-pub-section-filter]')];
  const domBtns = [...bar.querySelectorAll('[data-pub-domain-filter]')];
  const yearSel = bar.querySelector('[data-pub-year-filter]');
  const qInput = bar.querySelector('[data-pub-search]');
  const countEl = bar.querySelector('[data-pub-count]');
  const sections = [...document.querySelectorAll('[data-pub-section]')];

  let activeSec = 'all';
  let activeDom = 'all';

  function applyFilters() {
    const year = yearSel ? yearSel.value : 'all';
    const q = (qInput ? qInput.value : '').trim().toLowerCase();
    let shown = 0;

    sections.forEach(sec => {
      const secKey = sec.dataset.pubSection;
      const secMatch = activeSec === 'all' || activeSec === 'solo' || activeSec === secKey;
      let secShown = 0;

      sec.querySelectorAll('li.ref').forEach(li => {
        const soloOk = activeSec !== 'solo' || li.dataset.solo === '1';
        const domOk = activeDom === 'all' || (li.dataset.domain || '').split(' ').includes(activeDom);
        const yearOk = year === 'all' || (li.dataset.year || '') === year;
        const qOk = !q || li.textContent.toLowerCase().includes(q);
        const vis = secMatch && soloOk && domOk && yearOk && qOk;
        li.hidden = !vis;
        if (vis) { secShown++; shown++; }
      });

      sec.hidden = !secMatch || secShown === 0;
    });

    if (countEl) {
      countEl.textContent = `Showing ${shown} verified ${shown === 1 ? 'entry' : 'entries'}`;
    }
  }

  secBtns.forEach(b => b.addEventListener('click', () => {
    activeSec = b.dataset.pubSectionFilter;
    secBtns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    applyFilters();
  }));
  domBtns.forEach(b => b.addEventListener('click', () => {
    activeDom = b.dataset.pubDomainFilter;
    domBtns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    applyFilters();
  }));
  yearSel?.addEventListener('change', applyFilters);
  qInput?.addEventListener('input', applyFilters);
  applyFilters();
})();
