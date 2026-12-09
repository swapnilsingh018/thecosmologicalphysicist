/* Publications Power Tools: 1-Click Copy BibTeX & Plain-English Takeaways Toggle. */
(() => {
  'use strict';

  document.querySelectorAll('[data-copy-bib]').forEach(btn => {
    const orig = btn.textContent;
    btn.addEventListener('click', async () => {
      const bib = btn.dataset.copyBib || '';
      try {
        await navigator.clipboard.writeText(bib);
        btn.textContent = 'BibTeX copied';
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
})();
