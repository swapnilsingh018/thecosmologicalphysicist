/* Interactive lab: two small numerical demos that run entirely in the browser.
   1. Heat conduction: explicit finite differences (FTCS) against the exact solution.
   2. Bayesian inference: Metropolis sampling of a straight-line fit against the analytic posterior. */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs = {}, parent) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (parent) parent.appendChild(n);
    return n;
  };
  const txt = (p, x, y, s, cls = 'plot-note', anchor = 'start') => { const t = el('text', { x, y, class: cls, 'text-anchor': anchor }, p); t.textContent = s; return t; };
  const fmt = (v, d = 2) => v.toFixed(d).replace('-', '−');
  const sci = v => { if (!isFinite(v) || v > 1e6) return 'diverged'; const e = Math.floor(Math.log10(v)); return `${(v / 10 ** e).toFixed(2)} × 10${String(e).replace('-', '⁻').replace(/\d/g, d => '⁰¹²³⁴⁵⁶⁷⁸⁹'[d])}`; };
  const out = (root, k) => root.querySelector(`[data-out="${k}"]`);
  function axes(svg, X, Y, xt, yt, W, L, T, B, xl, yl) {
    el('path', { class: 'plot-axis', d: `M${L} ${T} V${B} H${W - 10}` }, svg);
    for (const [v, s] of xt) { el('path', { class: 'plot-grid', d: `M${X(v)} ${T} V${B}` }, svg); txt(svg, X(v), B + 18, s, 'plot-note', 'middle'); }
    for (const [v, s] of yt) { el('path', { class: 'plot-grid', d: `M${L} ${Y(v)} H${W - 10}` }, svg); txt(svg, L - 8, Y(v) + 4, s, 'plot-note', 'end'); }
    txt(svg, W - 12, B + 36, xl, 'plot-label', 'end'); txt(svg, L - 6, T - 14, yl, 'plot-label');
  }
  const line = (pts) => pts.map(([x, y], i) => (i ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1)).join('');

  /* ---------- 1. Heat conduction ---------- */
  // u_t = u_xx on [0, 1], u(0) = u(1) = 0, u(x, 0) = sin(πx); exact u = exp(−π² t) sin(πx).
  const T_END = 0.1;
  function ftcs(N, r) {
    const dx = 1 / N, dt = r * dx * dx, steps = Math.ceil(T_END / dt), k = T_END / steps / (dx * dx);
    let u = Array.from({ length: N + 1 }, (_, i) => Math.sin(Math.PI * i * dx));
    // a tiny high-frequency seed makes the instability visible when r > 1/2, as round-off would on a real machine
    u = u.map((v, i) => (i > 0 && i < N ? v + 1e-7 * (i % 2 ? 1 : -1) : v));
    for (let s = 0; s < steps; s++) {
      const n = u.slice();
      for (let i = 1; i < N; i++) n[i] = u[i] + k * (u[i + 1] - 2 * u[i] + u[i - 1]);
      u = n;
      if (!isFinite(u[1]) || Math.abs(u[1]) > 1e8) break;
    }
    const exact = i => Math.exp(-Math.PI * Math.PI * T_END) * Math.sin(Math.PI * i * dx);
    let err = 0; u.forEach((v, i) => { err = Math.max(err, Math.abs(v - exact(i))); });
    return { u, dx, steps, k, err };
  }

  function heat(root) {
    const svg = root.querySelector('[data-plot="profile"]'), conv = root.querySelector('[data-plot="conv"]');
    const nIn = root.querySelector('[name="n"]'), rIn = root.querySelector('[name="r"]');
    const W = 600, L = 52, T = 40, B = 292;
    const X = x => L + x * (W - 10 - L), Y = u => B - (u + 0.1) / 0.6 * (B - T);
    axes(svg, X, Y, [[0, '0'], [0.25, '0.25'], [0.5, '0.5'], [0.75, '0.75'], [1, '1']], [[0, '0'], [0.2, '0.2'], [0.4, '0.4']], W, L, T, B, 'x', 'u(x, t = 0.1)');
    const ex = [];
    for (let i = 0; i <= 100; i++) ex.push([X(i / 100), Y(Math.exp(-(Math.PI ** 2) * T_END) * Math.sin(Math.PI * i / 100))]);
    el('path', { class: 'plot-curve soft', d: line(ex) }, svg);
    txt(svg, X(0.5), Y(0.395) - 10, 'exact', 'plot-note', 'middle');
    const num = el('path', { class: 'plot-curve hot', d: '' }, svg);
    const dots = el('g', {}, svg);

    // convergence panel: max error against Δx, log–log
    const CW = 600, CL = 52, CT = 30, CB = 200;
    const lx0 = Math.log10(1 / 128), lx1 = Math.log10(1 / 4), ly0 = -8, ly1 = 0;
    const CX = dx => CL + (Math.log10(dx) - lx0) / (lx1 - lx0) * (CW - 10 - CL);
    const CY = e => CB - (Math.log10(Math.max(e, 1e-8)) - ly0) / (ly1 - ly0) * (CB - CT);
    el('path', { class: 'plot-axis', d: `M${CL} ${CT} V${CB} H${CW - 10}` }, conv);
    for (const n of [4, 8, 16, 32, 64, 128]) { el('path', { class: 'plot-grid', d: `M${CX(1 / n)} ${CT} V${CB}` }, conv); txt(conv, CX(1 / n), CB + 18, `1/${n}`, 'plot-note', 'middle'); }
    for (const p of [-8, -6, -4, -2, 0]) { el('path', { class: 'plot-grid', d: `M${CL} ${CY(10 ** p)} H${CW - 10}` }, conv); txt(conv, CL - 8, CY(10 ** p) + 4, `10${p ? String(p).replace('-', '⁻').replace(/\d/g, d => '⁰¹²³⁴⁵⁶⁷⁸⁹'[d]) : '⁰'}`, 'plot-note', 'end'); }
    txt(conv, CW - 12, CB + 36, 'grid spacing Δx', 'plot-label', 'end'); txt(conv, CL - 6, CT - 12, 'max error at t = 0.1', 'plot-label');
    const ref = el('path', { class: 'plot-curve soft dash', d: '' }, conv);
    const refLab = txt(conv, 0, 0, 'slope 2', 'plot-note', 'start');
    const cl = el('path', { class: 'plot-curve hot', d: '' }, conv), cg = el('g', {}, conv);

    function update() {
      const N = +nIn.value, r = +rIn.value;
      root.querySelector('[data-val="n"]').textContent = N;
      root.querySelector('[data-val="r"]').textContent = r.toFixed(2);
      const s = ftcs(N, r);
      const clip = v => Math.max(-0.1, Math.min(0.5, v));
      num.setAttribute('d', line(s.u.map((v, i) => [X(i * s.dx), Y(clip(v))])));
      dots.replaceChildren(); s.u.forEach((v, i) => { if (N <= 40) el('circle', { class: 'plot-dot', r: 2.6, cx: X(i * s.dx), cy: Y(clip(v)) }, dots); });
      const stable = r <= 0.5;
      out(root, 'err').textContent = sci(s.err);
      out(root, 'steps').textContent = s.steps.toLocaleString('en-GB');
      out(root, 'state').textContent = stable ? 'Stable: r ≤ 1/2, error falls as Δx².' : 'Unstable: r > 1/2 violates the von Neumann condition and the highest mode grows.';
      root.querySelector('[data-out="state"]').classList.toggle('bad', !stable);
      const grid = [4, 8, 16, 32, 64, 128].map(n => [1 / n, ftcs(n, r).err]);
      const ok = grid.filter(([, e]) => isFinite(e) && e < 1);
      cl.setAttribute('d', line(ok.map(([dx, e]) => [CX(dx), CY(e)])));
      cg.replaceChildren(); ok.forEach(([dx, e]) => el('circle', { class: 'plot-dot', r: 3.5, cx: CX(dx), cy: CY(e) }, cg));
      if (stable && ok.length > 1) {
        const [dx0, e0] = ok[ok.length - 1], a = 1 / 4, b = 1 / 128;
        ref.setAttribute('d', `M${CX(a)} ${CY(e0 * (a / dx0) ** 2 * 3)} L${CX(b)} ${CY(e0 * (b / dx0) ** 2 * 3)}`);
        refLab.setAttribute('x', CX(1 / 6) + 6); refLab.setAttribute('y', CY(e0 * ((1 / 6) / dx0) ** 2 * 3) - 8);
        const [d1, e1] = ok[0], [d2, e2] = ok[ok.length - 1];
        out(root, 'order').textContent = fmt(Math.log(e1 / e2) / Math.log(d1 / d2), 2);
      } else { ref.setAttribute('d', ''); refLab.textContent = stable ? 'slope 2' : ''; out(root, 'order').textContent = '—'; }
      if (stable) refLab.textContent = 'slope 2';
    }
    nIn.addEventListener('input', update); rIn.addEventListener('input', update);
    update();
  }

  /* ---------- 2. Bayesian line fit ---------- */
  function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const gauss = r => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());

  function bayes(root) {
    const svg = root.querySelector('[data-plot="fit"]'), hist = root.querySelector('[data-plot="post"]');
    const nIn = root.querySelector('[name="npts"]'), sIn = root.querySelector('[name="sigma"]');
    const A_TRUE = 0.5, B_TRUE = 1.2;
    let seed = 7;
    const W = 600, L = 52, T = 40, B = 292;
    const X = x => L + x / 10 * (W - 10 - L), Y = y => B - (y + 4) / 20 * (B - T);
    axes(svg, X, Y, [[0, '0'], [2, '2'], [4, '4'], [6, '6'], [8, '8'], [10, '10']], [[0, '0'], [5, '5'], [10, '10'], [15, '15']], W, L, T, B, 'x', 'y');
    const draws = el('g', {}, svg), truth = el('path', { class: 'plot-curve soft dash', d: `M${X(0)} ${Y(A_TRUE)} L${X(10)} ${Y(A_TRUE + 10 * B_TRUE)}` }, svg);
    txt(svg, X(9.8), Y(A_TRUE + 9.8 * B_TRUE) + 22, 'true line', 'plot-note', 'end');
    const pts = el('g', {}, svg);

    const HW = 600, HL = 20, HT = 24, HB = 180;
    const hb = el('g', {}, hist), hc = el('path', { class: 'plot-curve soft', d: '' }, hist);
    el('path', { class: 'plot-axis', d: `M${HL} ${HB} H${HW - 10}` }, hist);
    const ticks = el('g', {}, hist), tl = el('path', { class: 'plot-grid strong', d: '' }, hist);
    const legend = txt(hist, HW - 12, HT, '', 'plot-note', 'end');

    function run() {
      const N = +nIn.value, sig = +sIn.value;
      root.querySelector('[data-val="npts"]').textContent = N;
      root.querySelector('[data-val="sigma"]').textContent = sig.toFixed(1);
      const r = rng(seed);
      const xs = Array.from({ length: N }, (_, i) => 0.3 + 9.4 * (i + r()) / N);
      const ys = xs.map(x => A_TRUE + B_TRUE * x + sig * gauss(r));
      // analytic posterior for a flat prior: Gaussian with covariance σ² (XᵀX)⁻¹
      const n = N, sx = xs.reduce((a, b) => a + b, 0), sxx = xs.reduce((a, b) => a + b * b, 0);
      const sy = ys.reduce((a, b) => a + b, 0), sxy = xs.reduce((a, x, i) => a + x * ys[i], 0), det = n * sxx - sx * sx;
      const bHat = (n * sxy - sx * sy) / det, aHat = (sy - bHat * sx) / n, bSd = sig * Math.sqrt(n / det);
      // Metropolis sampler
      const logL = (a, b) => { let s = 0; for (let i = 0; i < n; i++) { const d = ys[i] - a - b * xs[i]; s += d * d; } return -s / (2 * sig * sig); };
      const stepA = sig * Math.sqrt(sxx / det) * 1.4, stepB = bSd * 1.4;
      let a = aHat + 2 * stepA, b = bHat - 2 * stepB, lp = logL(a, b), acc = 0;
      const ITER = 20000, BURN = 2000, chainB = [], keep = [];
      for (let t = 0; t < ITER; t++) {
        const a2 = a + stepA * gauss(r), b2 = b + stepB * gauss(r), lp2 = logL(a2, b2);
        if (Math.log(r()) < lp2 - lp) { a = a2; b = b2; lp = lp2; acc++; }
        if (t >= BURN) { chainB.push(b); if (t % 450 === 0) keep.push([a, b]); }
      }
      const mean = chainB.reduce((s, v) => s + v, 0) / chainB.length;
      const sd = Math.sqrt(chainB.reduce((s, v) => s + (v - mean) ** 2, 0) / chainB.length);

      draws.replaceChildren(); keep.forEach(([a1, b1]) => el('path', { class: 'plot-curve faint', d: `M${X(0)} ${Y(a1)} L${X(10)} ${Y(a1 + 10 * b1)}` }, draws));
      pts.replaceChildren(); xs.forEach((x, i) => el('circle', { class: 'plot-dot', r: 3, cx: X(x), cy: Y(Math.max(-4, Math.min(16, ys[i]))) }, pts));

      // histogram of the slope against the analytic density
      const lo = bHat - 4.5 * bSd, hi = bHat + 4.5 * bSd, bins = 40, w = (hi - lo) / bins, counts = new Array(bins).fill(0);
      chainB.forEach(v => { const k = Math.floor((v - lo) / w); if (k >= 0 && k < bins) counts[k]++; });
      const dens = counts.map(c => c / (chainB.length * w)), peak = 1 / (bSd * Math.sqrt(2 * Math.PI));
      const HX = v => HL + (v - lo) / (hi - lo) * (HW - 10 - HL), HY = d => HB - d / (peak * 1.15) * (HB - HT - 14);
      hb.replaceChildren(); dens.forEach((d, k) => el('rect', { class: 'plot-bar', x: HX(lo + k * w) + 0.5, y: HY(d), width: Math.max(1, HX(lo + w) - HX(lo) - 1), height: HB - HY(d) }, hb));
      const curve = []; for (let i = 0; i <= 120; i++) { const v = lo + (hi - lo) * i / 120; curve.push([HX(v), HY(peak * Math.exp(-0.5 * ((v - bHat) / bSd) ** 2))]); }
      hc.setAttribute('d', line(curve));
      ticks.replaceChildren(); for (let k = -3; k <= 3; k += 1.5) { const v = bHat + k * bSd; txt(ticks, HX(v), HB + 18, fmt(v, 3), 'plot-note', 'middle'); }
      tl.setAttribute('d', B_TRUE > lo && B_TRUE < hi ? `M${HX(B_TRUE)} ${HT + 8} V${HB}` : '');
      legend.textContent = 'bars: MCMC · curve: analytic · line: true slope';

      out(root, 'mcmc').textContent = `${fmt(mean, 3)} ± ${fmt(sd, 3)}`;
      out(root, 'exact').textContent = `${fmt(bHat, 3)} ± ${fmt(bSd, 3)}`;
      out(root, 'acc').textContent = `${Math.round(100 * acc / ITER)}%`;
      out(root, 'pull').textContent = `${fmt((mean - B_TRUE) / sd, 2)}σ`;
    }
    nIn.addEventListener('change', run); sIn.addEventListener('change', run);
    nIn.addEventListener('input', () => { root.querySelector('[data-val="npts"]').textContent = nIn.value; });
    sIn.addEventListener('input', () => { root.querySelector('[data-val="sigma"]').textContent = (+sIn.value).toFixed(1); });
    root.querySelector('[data-redraw]').addEventListener('click', () => { seed += 1; run(); });
    run();
  }

  document.querySelectorAll('[data-lab="heat"]').forEach(heat);
  document.querySelectorAll('[data-lab="bayes"]').forEach(bayes);
})();
