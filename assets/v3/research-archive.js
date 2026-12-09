/* Unified Research Archive Filter & Search (/research.html)
   Filters across all 25 studies (Parts I-IV) and all 33 publication/talk entries (Part V) simultaneously.
*/
(() => {
  'use strict';

  const bar = document.querySelector('[data-research-filter]');
  if (!bar) return;

  const partBtns = [...bar.querySelectorAll('[data-res-part]')];
  const tierBtns = [...bar.querySelectorAll('[data-res-tier]')];
  const qIn = bar.querySelector('[data-res-q]');
  const countEl = bar.querySelector('[data-res-count]');
  const sections = [...document.querySelectorAll('[data-archive-part]')];

  let activePart = 'all';
  let activeTier = 'all';

  function apply() {
    const q = (qIn?.value || '').trim().toLowerCase();
    let shown = 0;
    let total = 0;

    sections.forEach((sec) => {
      const pKey = sec.dataset.archivePart;
      const partOk = activePart === 'all' || pKey === activePart;
      let secShown = 0;

      sec.querySelectorAll('[data-archive-item]').forEach((item) => {
        total++;
        const tier = item.dataset.tier || '';
        const tierOk = activeTier === 'all' || tier === activeTier;
        const textOk = !q || item.textContent.toLowerCase().includes(q);
        const visible = partOk && tierOk && textOk;
        item.hidden = !visible;
        if (visible) {
          shown++;
          secShown++;
        }
      });

      // Also hide empty sub-groups inside publications ledger
      sec.querySelectorAll('[data-pub-sub]').forEach((sub) => {
        const hasVisible = [...sub.querySelectorAll('[data-archive-item]')].some((x) => !x.hidden);
        sub.hidden = !hasVisible;
      });

      sec.hidden = !partOk || secShown === 0;
    });

    if (countEl) {
      countEl.textContent = shown === total
        ? `Showing all ${total} entries (25 studies · 33 publications & talks · 3 notes)`
        : `${shown} of ${total} entries matching`;
    }
  }

  partBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      activePart = btn.dataset.resPart || 'all';
      partBtns.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      apply();
    });
  });

  tierBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      const next = btn.dataset.resTier || 'all';
      activeTier = (activeTier === next && next !== 'all') ? 'all' : next;
      tierBtns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.resTier === activeTier)));
      apply();
    });
  });

  qIn?.addEventListener('input', apply);

  // Support hash jump to a specific part (#theory, #astro, #engineering, #solvers, #publications)
  const h = (location.hash || '').replace(/^#/, '');
  if (h && document.getElementById(h)) {
    setTimeout(() => document.getElementById(h)?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 80);
  }

  apply();
})();
