/* Focused Laboratory Workspace selector with lazy iframe loading
   Drives lab.html sidebar/tab switching across the 4 cosmology/physics simulators + heat/MCMC.
*/
(() => {
  'use strict';

  const ws = document.querySelector('[data-lab-workspace]');
  if (!ws) return;

  const btns = [...ws.querySelectorAll('[data-lab-pick]')];
  const panels = [...ws.querySelectorAll('[data-lab-panel]')];
  if (!btns.length || !panels.length) return;

  function show(id, pushHash = false) {
    let matched = false;
    panels.forEach((p) => {
      const on = p.dataset.labPanel === id;
      p.hidden = !on;
      if (on) {
        matched = true;
        // Lazy-load embedded 3D iframes only when panel becomes visible
        p.querySelectorAll('iframe[data-lazy-src]').forEach((fr) => {
          if (!fr.getAttribute('src')) {
            fr.setAttribute('src', fr.dataset.lazySrc);
          }
        });
      }
    });
    if (!matched) {
      id = panels[0].dataset.labPanel;
      panels[0].hidden = false;
    }
    btns.forEach((b) => {
      const active = b.dataset.labPick === id;
      b.setAttribute('aria-selected', String(active));
      b.setAttribute('aria-pressed', String(active));
    });
    if (pushHash && history.replaceState) {
      history.replaceState(null, '', '#' + id);
    }
  }

  btns.forEach((btn, idx) => {
    btn.addEventListener('click', () => show(btn.dataset.labPick, true));
    btn.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowRight' || ev.key === 'ArrowUp' || ev.key === 'ArrowLeft') {
        ev.preventDefault();
        const dir = (ev.key === 'ArrowDown' || ev.key === 'ArrowRight') ? 1 : -1;
        const nxt = btns[(idx + dir + btns.length) % btns.length];
        nxt.focus();
        show(nxt.dataset.labPick, true);
      }
    });
  });

  // Support direct hash navigation (#recollapse, #lrd, #wavedm, #kahler, #heat, #bayes)
  const hashMap = {
    'sim-recollapse': 'recollapse',
    'sim-lrd': 'lrd',
    'sim-wavedm': 'wavedm',
    'sim-kahler': 'kahler',
    'recollapse': 'recollapse',
    'lrd': 'lrd',
    'wavedm': 'wavedm',
    'kahler': 'kahler',
    'heat': 'heat',
    'bayes': 'bayes',
  };
  const applyHash = () => {
    const h = (location.hash || '').replace(/^#/, '');
    if (h && hashMap[h]) show(hashMap[h], false);
    else show(panels[0].dataset.labPanel, false);
  };
  window.addEventListener('hashchange', applyHash);
  applyHash();
})();
