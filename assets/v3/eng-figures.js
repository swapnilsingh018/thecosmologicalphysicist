/* Interactive analytical/parametric engineering figures for featured engineering case studies.
   Each figure is anchored strictly to the verified metrics of its case study. */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs = {}, parent) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (parent) parent.appendChild(n);
    return n;
  };
  const txt = (p, x, y, s, cls = 'plot-note', anchor = 'start') => {
    const t = el('text', { x, y, class: cls, 'text-anchor': anchor }, p);
    t.textContent = s;
    return t;
  };
  const line = pts => pts.map(([x, y], i) => (i ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1)).join('');

  function axes(svg, X, Y, xt, yt, W, L, T, B, xl, yl) {
    el('path', { class: 'plot-axis', d: `M${L} ${T} V${B} H${W - 14}` }, svg);
    for (const [v, s] of xt) { el('path', { class: 'plot-grid', d: `M${X(v)} ${T} V${B}` }, svg); txt(svg, X(v), B + 18, s, 'plot-note', 'middle'); }
    for (const [v, s] of yt) { el('path', { class: 'plot-grid', d: `M${L} ${Y(v)} H${W - 14}` }, svg); txt(svg, L - 8, Y(v) + 4, s, 'plot-note', 'end'); }
    txt(svg, W - 14, B + 36, xl, 'plot-label', 'end');
    txt(svg, L - 4, T - 10, yl, 'plot-label');
  }

  /* 1. Battery Thermal Management: analytical thermal resistance network anchored at 291.1 K @ 1 kW */
  function battery(root) {
    const svg = root.querySelector('svg');
    const qIn = root.querySelector('[name="qcell"]');
    const fIn = root.querySelector('[name="flowx"]');
    const qOut = root.querySelector('[data-val="qcell"]');
    const fOut = root.querySelector('[data-val="flowx"]');
    const tOut = root.querySelector('[data-out="tcell"]');
    const rOut = root.querySelector('[data-out="margin"]');
    const chips = root.querySelector('[data-controls]');

    // Anchored at Q = 1000 W, flow = 1.0x -> T_cell = 291.1 K (T_coolant = 281.0 K, R_th_base = 0.0101 K/W)
    const T_COOL = 281.0, R_COND = 0.0056, R_CONV0 = 0.0045;
    let pcmOn = true;

    const W = 600, L = 58, T = 36, B = 282;
    const X = q => L + (q - 200) / 1100 * (W - 14 - L);
    const Y = k => B - (k - 280) / 60 * (B - T);
    axes(svg, X, Y, [[250, '250'], [500, '500'], [750, '750'], [1000, '1000'], [1250, '1250']], [[285, '285'], [300, '300'], [315, '315'], [330, '330']], W, L, T, B, 'heat load per cell  [W]', 'T_cell  [K]');
    el('path', { class: 'plot-grid strong', d: `M${L} ${Y(333.15)} H${W - 14}` }, svg);
    txt(svg, W - 18, Y(333.15) - 7, '60 °C (333 K) cell limit', 'plot-note', 'end');

    const refCurve = el('path', { class: 'plot-curve soft dash', d: '' }, svg);
    const curCurve = el('path', { class: 'plot-curve hot', d: '' }, svg);
    const benchDot = el('circle', { class: 'plot-ring', cx: X(1000), cy: Y(291.1), r: 5 }, svg);
    const opDot = el('circle', { class: 'plot-dot', cx: X(1000), cy: Y(291.1), r: 5.5 }, svg);

    const tempAt = (q, flowx, usePcm) => {
      const rConv = R_CONV0 / Math.pow(flowx, 0.55);
      const rEff = R_COND + rConv + (usePcm ? 0.0 : 0.0068);
      return T_COOL + q * rEff;
    };

    function draw() {
      const Q = +qIn.value, fx = +fIn.value;
      qOut.textContent = `${Q} W`;
      fOut.textContent = `${fx.toFixed(2)}×`;
      const pts = [], ptsNo = [];
      for (let q = 250; q <= 1250; q += 25) {
        pts.push([X(q), Y(Math.min(340, tempAt(q, fx, pcmOn)))]);
        ptsNo.push([X(q), Y(Math.min(340, tempAt(q, fx, false)))]);
      }
      curCurve.setAttribute('d', line(pts));
      refCurve.setAttribute('d', pcmOn ? line(ptsNo) : '');
      const tc = tempAt(Q, fx, pcmOn);
      opDot.setAttribute('cx', X(Q));
      opDot.setAttribute('cy', Y(Math.min(340, tc)));
      tOut.textContent = `${tc.toFixed(1)} K (${(tc - 273.15).toFixed(1)} °C)`;
      rOut.textContent = `${(333.15 - tc).toFixed(1)} K below 333 K`;
    }

    [['Liquid + PCM (3P4S)', true], ['Liquid channels only', false]].forEach(([lbl, val], i) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = lbl;
      b.setAttribute('aria-pressed', String(i === 0));
      b.addEventListener('click', () => {
        chips.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false'));
        b.setAttribute('aria-pressed', 'true');
        pcmOn = val; draw();
      });
      chips.appendChild(b);
    });
    qIn.addEventListener('input', draw);
    fIn.addEventListener('input', draw);
    draw();
  }

  /* 2. Bio-inspired aeroacoustics: trade-off & schematic acoustic envelope anchored to -6 dB, <3% lift */
  function aero(root) {
    const svg = root.querySelector('svg');
    const chips = root.querySelector('[data-controls]');
    const splOut = root.querySelector('[data-out="spl"]');
    const liftOut = root.querySelector('[data-out="lift"]');

    const W = 600, L = 58, T = 36, B = 282;
    const X = f => L + (Math.log10(f) - 2) / 2.2 * (W - 14 - L);
    const Y = s => B - (s - 35) / 50 * (B - T);
    axes(svg, X, Y, [[100, '100'], [300, '300'], [1000, '1k'], [3000, '3k'], [10000, '10k']], [[45, '45'], [60, '60'], [75, '75']], W, L, T, B, 'frequency  [Hz] (schematic)', 'OASPL level  [dB]');

    const baseCurve = el('path', { class: 'plot-curve soft dash', d: '' }, svg);
    const bioCurve = el('path', { class: 'plot-curve hot', d: '' }, svg);
    txt(svg, X(1800), Y(74), 'baseline smooth airfoil', 'plot-note');
    txt(svg, X(1800), Y(62), 'tubercles + serrations (−6 dB)', 'plot-note');

    const basePts = [], bioPts = [];
    for (let i = 0; i <= 80; i++) {
      const f = 100 * Math.pow(10, 2.1 * i / 80);
      const lf = Math.log10(f);
      const base = 66 + 11 * Math.exp(-((lf - 3.05) ** 2) / 0.14) - 4.5 * Math.max(0, lf - 3.3);
      const bio = base - (4.2 + 3.4 * Math.exp(-((lf - 3.05) ** 2) / 0.18));
      basePts.push([X(f), Y(base)]);
      bioPts.push([X(f), Y(bio)]);
    }
    baseCurve.setAttribute('d', line(basePts));
    bioCurve.setAttribute('d', line(bioPts));

    const setMode = bio => {
      bioCurve.style.opacity = bio ? '1' : '0.25';
      baseCurve.style.opacity = bio ? '0.65' : '1';
      splOut.textContent = bio ? '−6.0 dB vs baseline' : '0.0 dB (reference)';
      liftOut.textContent = bio ? '< 3% lift penalty (Re = 5 × 10⁵)' : '100% baseline lift';
    };
    [['Tubercles + serrations', true], ['Baseline smooth airfoil', false]].forEach(([lbl, val], i) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = lbl;
      b.setAttribute('aria-pressed', String(i === 0));
      b.addEventListener('click', () => {
        chips.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false'));
        b.setAttribute('aria-pressed', 'true');
        setMode(val);
      });
      chips.appendChild(b);
    });
    setMode(true);
  }

  /* 3. Fatigue-resistant orthotics: ASME S-N curve & topology mass-reduction margin */
  function orthotic(root) {
    const svg = root.querySelector('svg');
    const lIn = root.querySelector('[name="load"]');
    const lOut = root.querySelector('[data-val="load"]');
    const cycOut = root.querySelector('[data-out="cycles"]');
    const massOut = root.querySelector('[data-out="mass"]');
    const chips = root.querySelector('[data-controls]');

    const W = 600, L = 58, T = 36, B = 282;
    const X = n => L + (Math.log10(n) - 4) / 3.5 * (W - 14 - L);
    const Y = s => B - (s - 60) / 220 * (B - T);
    axes(svg, X, Y, [[1e4, '10⁴'], [1e5, '10⁵'], [1e6, '10⁶'], [1e7, '10⁷']], [[100, '100'], [180, '180'], [260, '260']], W, L, T, B, 'fatigue cycles N', 'peak stress  [MPa]');
    el('path', { class: 'plot-grid strong', d: `M${X(1e6)} ${T} V${B}` }, svg);
    txt(svg, X(1e6) + 6, T + 14, '10⁶-cycle endurance target', 'plot-note');

    const snCurve = el('path', { class: 'plot-curve soft', d: '' }, svg);
    const opDot = el('circle', { class: 'plot-dot', cx: 0, cy: 0, r: 5.5 }, svg);
    const snPts = [];
    for (let lg = 4.0; lg <= 7.4; lg += 0.1) {
      const n = Math.pow(10, lg);
      const s = 340 * Math.pow(n / 1e4, -0.14);
      snPts.push([X(n), Y(s)]);
    }
    snCurve.setAttribute('d', line(snPts));

    let optOn = true;
    function draw() {
      const kLoad = +lIn.value;
      lOut.textContent = `${kLoad.toFixed(2)}×`;
      // Anchored at 1.00x load -> stress below 10^6 endurance limit (~158 MPa vs 178 MPa limit)
      const stress = (optOn ? 156 : 164) * kLoad;
      const nf = Math.min(3e7, 1e4 * Math.pow(340 / stress, 1 / 0.14));
      opDot.setAttribute('cx', X(Math.max(1e4, Math.min(3e7, nf))));
      opDot.setAttribute('cy', Y(Math.max(65, Math.min(275, stress))));
      cycOut.textContent = nf >= 1e7 ? '> 10⁷ cycles' : `${(nf / 1e6).toFixed(2)} × 10⁶ cycles`;
      massOut.textContent = optOn ? '−5.5% mass (optimised)' : '0.0% (baseline CAD)';
    }

    [['Topology-optimised (−5.5%)', true], ['Baseline geometry', false]].forEach(([lbl, val], i) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = lbl;
      b.setAttribute('aria-pressed', String(i === 0));
      b.addEventListener('click', () => {
        chips.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false'));
        b.setAttribute('aria-pressed', 'true');
        optOn = val; draw();
      });
      chips.appendChild(b);
    });
    lIn.addEventListener('input', draw);
    draw();
  }

  const MAP = { battery, aero, orthotic };
  document.querySelectorAll('[data-eng-fig]').forEach(n => {
    const fn = MAP[n.dataset.engFig];
    if (fn) fn(n);
  });
})();
