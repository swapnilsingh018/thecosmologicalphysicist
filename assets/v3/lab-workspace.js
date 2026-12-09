/* Focused Laboratory Workspace (/lab)
   Sidebar selector + true lazy-loading of the 4 migrated cosmology/astrophysics simulators
   plus classical PDE convergence & Bayesian MCMC benchmarks.
*/
(() => {
  'use strict';

  const root = document.querySelector('[data-lab-workspace]');
  if (!root) return;

  const btns = [...root.querySelectorAll('[data-lab-select]')];
  const panels = [...root.querySelectorAll('[data-lab-panel]')];
  const loadedScripts = new Set();

  function loadScriptOnce(src) {
    if (!src || loadedScripts.has(src)) return Promise.resolve();
    loadedScripts.add(src);
    return new Promise((resolve) => {
      const s = document.createElement('script');
      s.src = src;
      s.defer = true;
      s.onload = resolve;
      s.onerror = resolve;
      document.body.appendChild(s);
    });
  }

  function selectModule(id, pushHash = false) {
    const targetPanel = panels.find((p) => p.dataset.labPanel === id) || panels[0];
    if (!targetPanel) return;
    const activeId = targetPanel.dataset.labPanel;

    btns.forEach((b) => {
      const on = b.dataset.labSelect === activeId;
      b.setAttribute('aria-selected', String(on));
      b.tabIndex = on ? 0 : -1;
    });
    panels.forEach((p) => {
      p.hidden = p !== targetPanel;
    });

    // Lazy-load iframe src if deferred via data-src
    targetPanel.querySelectorAll('iframe[data-src]').forEach((fr) => {
      if (!fr.getAttribute('src')) {
        fr.setAttribute('src', fr.dataset.src);
      }
    });

    // Lazy-load simulator script only when this module is selected
    const scripts = (targetPanel.dataset.lazyScripts || '').split(',').map((s) => s.trim()).filter(Boolean);
    scripts.forEach((src) => loadScriptOnce(src));

    if (pushHash) {
      try { history.replaceState(null, '', '#' + activeId); } catch {}
    }
  }

  btns.forEach((btn, idx) => {
    btn.addEventListener('click', () => selectModule(btn.dataset.labSelect, true));
    btn.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        const dir = e.key === 'ArrowDown' ? 1 : -1;
        const next = btns[(idx + dir + btns.length) % btns.length];
        next.focus();
        selectModule(next.dataset.labSelect, true);
      }
    });
  });

  const initial = location.hash ? location.hash.slice(1) : (btns[0]?.dataset.labSelect || 'recollapse');
  selectModule(initial, false);
})();
