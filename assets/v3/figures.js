/* Interactive research figures. Each renderer reads its data from a
   <script type="application/json" data-fig-data> inside the figure container.
   All numbers come from the papers or from the papers' own code. */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const el = (tag, attrs = {}, parent) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (parent) parent.appendChild(n);
    return n;
  };
  const txt = (parent, x, y, s, cls = 'plot-note', anchor = 'start') => { const t = el('text', { x, y, class: cls, 'text-anchor': anchor }, parent); t.textContent = s; return t; };
  const dataOf = root => JSON.parse(root.querySelector('script[data-fig-data]').textContent);
  const fmt = (v, d = 2) => v.toFixed(d).replace('-', '−');

  function axes(svg, X, Y, xt, yt, W, H, L, B, xl, yl) {
    el('path', { class: 'plot-axis', d: `M${L} 40 V${B} H${W - 10}` }, svg);
    for (const [v, s] of xt) { el('path', { class: 'plot-grid', d: `M${X(v)} 40 V${B}` }, svg); txt(svg, X(v), B + 18, s, 'plot-note', 'middle'); }
    for (const [v, s] of yt) { el('path', { class: 'plot-grid', d: `M${L} ${Y(v)} H${W - 10}` }, svg); txt(svg, L - 8, Y(v) + 4, s, 'plot-note', 'end'); }
    txt(svg, W - 12, B + 36, xl, 'plot-label', 'end');
    txt(svg, L - 6, 26, yl, 'plot-label');
  }
  function buttons(root, items, onPick, active = 0) {
    const bar = root.querySelector('[data-controls]');
    items.forEach((label, i) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = label;
      b.setAttribute('aria-pressed', String(i === active));
      b.addEventListener('click', () => {
        bar.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false'));
        b.setAttribute('aria-pressed', 'true'); onPick(i);
      });
      bar.appendChild(b);
    });
  }

  /* 1. Will the Universe recollapse? Scale factor a(t) from the paper's future.py */
  function recollapse(root) {
    const D = dataOf(root), keys = Object.keys(D);
    const svg = root.querySelector('svg'), W = 600, H = 340, L = 52, B = 292;
    const X = t => L + (t + 13) / 26 * (W - 10 - L), Y = a => B - a / 1.7 * (B - 40);
    axes(svg, X, Y, [[-10, '−10'], [-5, '−5'], [0, 'today'], [5, '+5'], [10, '+10']], [[0.5, '0.5'], [1, '1'], [1.5, '1.5']], W, H, L, B, 't  [Gyr from today]', 'a(t)');
    // ΛCDM comparison: flat, Ωm = 0.30, h = 0.68, a(0) = 1
    const Om = 0.30, OL = 0.70, H0 = 0.68 * 100 / 977.8, k = 1.5 * Math.sqrt(OL) * H0;
    const t0 = Math.asinh(Math.sqrt(OL / Om)) / k;
    let dl = '';
    for (let i = 0; i <= 120; i++) { const t = -13 + 26 * i / 120, a = Math.pow(Om / OL, 1 / 3) * Math.pow(Math.sinh(k * (t + t0)), 2 / 3); if (a > 1.7) break; dl += (i ? 'L' : 'M') + X(t).toFixed(1) + ' ' + Y(a).toFixed(1); }
    el('path', { class: 'plot-curve soft dash', d: dl }, svg);
    txt(svg, X(8.2), Y(1.66), 'ΛCDM', 'plot-note', 'end');
    el('path', { class: 'plot-grid strong', d: `M${X(0)} 40 V${B}` }, svg);
    const curve = el('path', { class: 'plot-curve hot', d: '' }, svg);
    const turn = el('circle', { class: 'plot-ring', r: 5 }, svg), crunch = el('circle', { class: 'plot-dot', r: 5.5 }, svg);
    const dot = el('circle', { class: 'plot-dot glow', r: 4 }, svg);
    const out = k => root.querySelector(`[data-out="${k}"]`);
    let raf = 0, vis = true;
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(es => { vis = es[0].isIntersecting; }, { threshold: 0.01 }).observe(root);
    }
    function show(i) {
      const s = D[keys[i]];
      const pts = s.t.map((t, j) => [X(t), Y(s.a[j])]);
      curve.setAttribute('d', pts.map((p, j) => (j ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(''));
      const it = s.a.indexOf(Math.max(...s.a));
      turn.setAttribute('cx', X(s.t[it])); turn.setAttribute('cy', Y(s.a[it]));
      crunch.setAttribute('cx', X(s.t[s.t.length - 1])); crunch.setAttribute('cy', Y(s.a[s.a.length - 1]));
      out('dchi2').textContent = fmt(s.dchi2, 1);
      out('turn').textContent = s.turn.toFixed(1) + ' Gyr';
      out('crunch').textContent = s.crunch.toFixed(1) + ' Gyr';
      out('w').textContent = fmt(s.w_today, 2);
      cancelAnimationFrame(raf);
      const i0 = s.t.findIndex(t => t >= 0);
      if (reduced) { dot.setAttribute('cx', X(0)); dot.setAttribute('cy', Y(1)); return; }
      let j = i0, last = 0;
      const step = now => {
        if (!document.hidden && vis && root.offsetParent !== null && now - last > 32) {
          last = now; j = j + 1 >= s.t.length ? i0 : j + 1;
          dot.setAttribute('cx', pts[j][0]); dot.setAttribute('cy', pts[j][1]);
        }
        raf = requestAnimationFrame(step);
      };
      raf = requestAnimationFrame(step);
    }
    buttons(root, keys.map(k => D[k].label), show, 1);
    show(1);
  }

  /* 2. The rise and fall of little red dots: corrected number density */
  function lrd(root) {
    const D = dataOf(root);
    const svg = root.querySelector('svg'), W = 600, H = 340, L = 60, B = 292;
    const lg = Math.log10, X = z => L + (z - 3.5) / 7 * (W - 10 - L), Y = n => B - (lg(n) + 6.2) / 2.3 * (B - 40);
    axes(svg, X, Y, [[4, '4'], [5, '5'], [6, '6'], [7, '7'], [8, '8'], [9, '9'], [10, '10']], [[1e-6, '10⁻⁶'], [1e-5, '10⁻⁵'], [1e-4, '10⁻⁴']], W, H, L, B, 'redshift z', 'n  [cMpc⁻³]');
    const fit = z => Math.pow(10, D.fit.logn + (z < D.fit.zp ? D.fit.k1 : D.fit.k2) * (z - D.fit.zp));
    let d = ''; for (let i = 0; i <= 140; i++) { const z = 3.8 + 6.4 * i / 140; d += (i ? 'L' : 'M') + X(z).toFixed(1) + ' ' + Y(fit(z)).toFixed(1); }
    const fl = el('path', { class: 'plot-curve hot draw', d }, svg);
    const flat = el('path', { class: 'plot-curve soft dash', d: `M${X(5)} ${Y(D.flat)} H${X(10)}` }, svg);
    const flatLabel = txt(svg, X(9.9), Y(D.flat) - 8, 'constant density: rejected at 4.5σ', 'plot-note', 'end');
    el('path', { class: 'plot-grid strong', d: `M${X(D.fit.zp)} 40 V${B}` }, svg);
    txt(svg, X(D.fit.zp) + 6, 54, `peak z = ${D.fit.zp}`, 'plot-note');
    const tip = root.querySelector('[data-tip]');
    D.points.forEach(p => {
      const zc = (p.z0 + p.z1) / 2, g = el('g', { class: 'pt', tabindex: 0 }, svg);
      el('path', { class: 'plot-curve soft', d: `M${X(p.z0)} ${Y(p.n)} H${X(p.z1)} M${X(zc)} ${Y(p.n - p.lo)} V${Y(p.n + p.hi)}` }, g);
      el('circle', { class: 'plot-dot', cx: X(zc), cy: Y(p.n), r: 5.5 }, g);
      const say = () => { tip.textContent = `${p.z0} ≤ z < ${p.z1}:  n = (${(p.n * 1e5).toFixed(2)} +${(p.hi * 1e5).toFixed(2)} −${(p.lo * 1e5).toFixed(2)}) × 10⁻⁵ cMpc⁻³`; };
      g.addEventListener('mouseenter', say); g.addEventListener('focus', say);
    });
    buttons(root, ['Measured + fit', 'Constant-density test'], i => { flat.style.opacity = i ? 1 : 0; flatLabel.style.opacity = i ? 1 : 0; fl.style.opacity = 1; }, 0);
    flat.style.opacity = 0; flatLabel.style.opacity = 0;
    // field bars
    const bars = root.querySelector('[data-bars]');
    const max = Math.max(...D.fields.map(f => f.n));
    bars.innerHTML = D.fields.map(f => `<li><span>${f.name}</span> <i style="--w:${(f.n / max * 100).toFixed(1)}%"></i> <b>${f.n}</b></li>`).join('');
  }

  /* 3. Wave dark matter: halo suppression and survey reach */
  function wavedm(root) {
    const D = dataOf(root);
    const svg = root.querySelector('svg'), W = 600, H = 300, L = 52, B = 252;
    const lg = Math.log10, X = M => L + (lg(M) - 8) / 4.5 * (W - 10 - L), Y = r => B - r * (B - 40);
    axes(svg, X, Y, [[1e8, '10⁸'], [1e9, '10⁹'], [1e10, '10¹⁰'], [1e11, '10¹¹'], [1e12, '10¹²']], [[0.5, '0.5'], [1, '1']], W, H, L, B, 'halo mass  [M☉]', 'nψ / nCDM');
    const curve = el('path', { class: 'plot-curve hot', d: '' }, svg);
    const half = el('path', { class: 'plot-grid strong', d: '' }, svg);
    const slider = root.querySelector('input[type="range"]'), out = root.querySelector('[data-m22]'), outM = root.querySelector('[data-mhalf]');
    const draw = () => {
      const m22 = Math.pow(10, parseFloat(slider.value)), M0 = 2.4e10 * Math.pow(m22, -4 / 3);
      let d = ''; for (let i = 0; i <= 160; i++) { const M = Math.pow(10, 8 + 4.5 * i / 160), r = 1 / (1 + Math.pow(M / M0, -2)); d += (i ? 'L' : 'M') + X(M).toFixed(1) + ' ' + Y(r).toFixed(1); }
      curve.setAttribute('d', d);
      half.setAttribute('d', `M${X(M0)} 40 V${B}`);
      out.textContent = m22 < 10 ? m22.toFixed(2) : m22.toFixed(1);
      outM.innerHTML = `10<sup>${lg(M0).toFixed(1)}</sup>`;
    };
    slider.addEventListener('input', draw); draw();
    // survey reach
    const depthBar = root.querySelector('[data-depths]'), areaBar = root.querySelector('[data-areas]');
    const res = root.querySelector('[data-reach]'), resN = root.querySelector('[data-n]'), meter = root.querySelector('[data-meter]');
    let depth = '29.0', area = '5000';
    const pick = () => {
      const r = D.surveys[`${area}@${depth}`] || D.surveys[area];
      res.textContent = r.m22.toFixed(2) + ' × 10⁻²² eV';
      resN.textContent = '≈ ' + r.n.toLocaleString('en-GB');
      meter.style.setProperty('--w', (Math.log10(r.m22 / 1.5) / Math.log10(16 / 1.5) * 100).toFixed(1) + '%');
      depthBar.querySelectorAll('button').forEach(b => b.disabled = area.startsWith('clusters'));
    };
    const mk = (bar, items, set, cur) => items.forEach(([v, label]) => {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = label;
      b.setAttribute('aria-pressed', String(v === cur));
      b.addEventListener('click', () => { bar.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false')); b.setAttribute('aria-pressed', 'true'); set(v); pick(); });
      bar.appendChild(b);
    });
    mk(areaBar, [['50', '50 arcmin²'], ['500', '500 arcmin²'], ['5000', '5000 arcmin²'], ['clusters10', '10 lensing clusters'], ['clusters50', '50 lensing clusters']], v => area = v, area);
    mk(depthBar, [['29.0', 'depth 29'], ['30.5', 'depth 30.5'], ['32.0', 'depth 32']], v => depth = v, depth);
    pick();
  }

  const R = { recollapse, lrd, wavedm };
  document.querySelectorAll('[data-figure]').forEach(root => { try { R[root.dataset.figure](root); } catch (e) { root.classList.add('fig-error'); } });

  /* Tabs for the unified observatory / research in motion module */
  document.querySelectorAll('[data-tabs]').forEach(box => {
    const tabs = [...box.querySelectorAll('[role="tab"]')], panels = [...box.querySelectorAll('[role="tabpanel"]')];
    const sel = i => {
      tabs.forEach((t, j) => { t.setAttribute('aria-selected', String(i === j)); t.tabIndex = i === j ? 0 : -1; });
      panels.forEach((p, j) => p.hidden = i !== j);
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => sel(i));
      t.addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const n = (i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length; sel(n); tabs[n].focus(); } });
    });
    const activateFromHash = () => {
      const id = location.hash ? location.hash.slice(1) : '';
      if (!id) return false;
      const idx = tabs.findIndex(t => t.id === id || t.getAttribute('aria-controls') === id);
      if (idx >= 0) {
        sel(idx);
        box.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
        return true;
      }
      return false;
    };
    window.addEventListener('hashchange', activateFromHash);
    if (!activateFromHash()) sel(0);
  });
})();
