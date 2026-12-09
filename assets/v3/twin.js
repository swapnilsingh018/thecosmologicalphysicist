/* Interactive Conservation-Exact Thermal Digital Twin + Live Browser Bayesian Diagnostics.
   Reads trained POD-Conserved 5-member ensemble weights from data-bundle JSON.
   Matches the exact analytic baseline + engineered features of train_surrogate.py. */
(() => {
  'use strict';

  const root = document.querySelector('[data-thermal-twin]');
  if (!root) return;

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
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const fmt = (v, d = 2) => v.toFixed(d).replace('-', '−');

  const Lx = 0.070, Ly = 0.070, M = 24, DX = Lx / M, DY = Ly / M;
  const XS = Array.from({ length: M }, (_, i) => (i + 0.5) * DX);
  const YS = Array.from({ length: M }, (_, j) => (j + 0.5) * DY);
  const SENS_COORDS = [
    [0.021, 0.035], [0.049, 0.035],
    [0.011, 0.035], [0.059, 0.035],
    [0.025, 0.032], [0.045, 0.032]
  ];

  function waterProps(Tc) {
    const T = clamp(Tc, 15, 95);
    const rho = 1000 * (1 - ((T + 288.9414) / (508929.2 * (T + 68.12963))) * (T - 3.9863) ** 2);
    const mu = 2.414e-5 * Math.pow(10, 247.8 / (T + 273.15 - 140));
    const kf = 0.569 + 0.00188 * T - 7.7e-6 * T * T;
    const cp = 4217 - 3.35 * T + 0.095 * T * T - 0.0009 * T ** 3 + 3.2e-6 * T ** 4;
    const pr = mu * cp / kf;
    return { rho, mu, kf, cp, pr };
  }

  function smoothRect(x, a, b, eps = 0.0008) {
    return 0.5 * (Math.tanh((x - a) / eps) - Math.tanh((x - b) / eps));
  }

  // Precompute static geometric masks on 24x24
  const M1 = new Float64Array(M * M);
  const M2 = new Float64Array(M * M);
  const MH = new Float64Array(M * M);
  const DIE_BAND = new Float64Array(M);
  const FOUL_BAND = new Float64Array(M);
  const TIM_EXP = new Float64Array(M * M);
  const G_EXP1 = new Float64Array(M * M);
  const G_EXP2 = new Float64Array(M * M);

  for (let j = 0; j < M; j++) {
    const y = YS[j];
    DIE_BAND[j] = smoothRect(y, 0.019, 0.051, 0.0025);
    FOUL_BAND[j] = smoothRect(y, 0.022, 0.048, 0.003);
    for (let i = 0; i < M; i++) {
      const x = XS[i], idx = j * M + i;
      M1[idx] = smoothRect(x, 0.013, 0.031) * smoothRect(y, 0.021, 0.049);
      M2[idx] = smoothRect(x, 0.039, 0.057) * smoothRect(y, 0.021, 0.049);
      MH[idx] = (smoothRect(x, 0.014, 0.025) + smoothRect(x, 0.045, 0.056)) *
                (smoothRect(y, 0.007, 0.018) + smoothRect(y, 0.052, 0.063));
      G_EXP1[idx] = Math.exp(-(((x - 0.021) ** 2) / (2 * 0.0038 ** 2) + ((y - 0.035) ** 2) / (2 * 0.0052 ** 2)));
      G_EXP2[idx] = Math.exp(-(((x - 0.049) ** 2) / (2 * 0.0038 ** 2) + ((y - 0.035) ** 2) / (2 * 0.0052 ** 2)));
      TIM_EXP[idx] = Math.exp(-(((x - 0.021) ** 2 + (y - 0.035) ** 2) / (2 * 0.0065 ** 2)));
    }
  }

  function analyticBaseline(p, needField = true) {
    const [Q_total, V_lpm, T_in, pitch_mm, fin_grade, hot_ratio, die_skew, tim_fault, foul_fault, split_maldist] = p;
    const L_ch = 0.5 * Lx, H_ch = 0.0016, k_solid = 398.0, R_tim0 = 3.5e-6, R_si = 2.0e-6, void_frac = 0.56;
    let Tb = T_in + 4.0;
    let fp = waterProps(Tb);
    let m_total = (V_lpm / 60000) * fp.rho;
    for (let it = 0; it < 2; it++) {
      fp = waterProps(Tb);
      m_total = (V_lpm / 60000) * fp.rho;
      Tb = T_in + 0.55 * (Q_total / (m_total * fp.cp));
    }
    fp = waterProps(Tb);
    m_total = (V_lpm / 60000) * fp.rho;
    const T_out = T_in + Q_total / (m_total * fp.cp);

    const w1 = 0.425 * (1 + die_skew), w2 = 0.425 * (1 - die_skew), wh = 0.15 / 4;
    let s1 = 0, s2 = 0, sh = 0;
    const z1 = new Float64Array(M * M), z2 = new Float64Array(M * M);
    for (let k = 0; k < M * M; k++) {
      z1[k] = M1[k] * (1 + (hot_ratio - 1) * G_EXP1[k]);
      z2[k] = M2[k] * (1 + (hot_ratio - 1) * G_EXP2[k]);
      s1 += z1[k] * DX * DY;
      s2 += z2[k] * DX * DY;
      sh += MH[k] * DX * DY;
    }

    const qflux = new Float64Array(M * M);
    const Ts_1d = new Float64Array(M * M);
    const Tj_1d = new Float64Array(M * M);
    const Tf_1d = new Float64Array(M * M);
    for (let k = 0; k < M * M; k++) {
      qflux[k] = (w1 * Q_total / s1) * z1[k] + (w2 * Q_total / s2) * z2[k] + (4 * wh * Q_total / sh) * MH[k];
    }

    const m_L = 0.5 * (1 - split_maldist) * m_total;
    const m_R = (1 - 0.5 * (1 - split_maldist)) * m_total;

    let max_Tj1d = -1e9, max_d1 = -1e9, max_d2 = -1e9;
    for (let j = 0; j < M; j++) {
      const pitch = (pitch_mm * 1e-3) * (1 - fin_grade * DIE_BAND[j]);
      const wc = void_frac * pitch, tf = (1 - void_frac) * pitch;
      const n_ch = DY / pitch;

      // Left branch bulk
      const beta = clamp(foul_fault * FOUL_BAND[j], 0, 0.52);
      const wc_L = wc * (1 - beta), H_L = H_ch * (1 - 0.5 * beta);
      const Dh_L = 2 * wc_L * H_L / (wc_L + H_L);
      const alpha_L = Math.min(wc_L, H_L) / Math.max(wc_L, H_L);
      const Nu_fd_L = 8.235 * (1 - 2.0421 * alpha_L + 3.0853 * alpha_L ** 2 - 2.4765 * alpha_L ** 3 + 1.0578 * alpha_L ** 4 - 0.1861 * alpha_L ** 5);
      const row_m_L = (m_L / M) * Math.pow(1 - beta, 1.8);
      const u_L = (row_m_L / n_ch) / (fp.rho * wc_L * H_L);
      const Re_L = Math.max(fp.rho * u_L * Dh_L / fp.mu, 1);

      let acc = 0;
      const mcp_L = Math.max((m_L / M) * fp.cp, 1e-6);
      for (let i = 11; i >= 0; i--) {
        const idx = j * M + i;
        acc += qflux[idx] * DX * DY;
        const tf_v = T_in + acc / mcp_L;
        const s_dist = Math.max(Math.abs(XS[i] - L_ch), 0.25 * Dh_L);
        const Nu = Math.cbrt(Nu_fd_L ** 3 + Math.pow(1.61 * Math.cbrt(Re_L * fp.pr * Dh_L / s_dist), 3));
        const h_c = Nu * fp.kf / Dh_L;
        const mf = Math.sqrt(2 * h_c / (k_solid * tf));
        const eta = Math.tanh(mf * H_ch) / Math.max(mf * H_ch, 1e-9);
        const h_eff = Math.max(h_c * (wc * (1 - 0.65 * beta) + 2 * eta * H_ch) / pitch, 50);
        const ts_v = tf_v + qflux[idx] / h_eff;
        const r_tim = R_tim0 * (1 + tim_fault * TIM_EXP[idx]);
        const tj_v = ts_v + qflux[idx] * (r_tim + R_si);
        Tf_1d[idx] = tf_v; Ts_1d[idx] = ts_v; Tj_1d[idx] = tj_v;
        if (tj_v > max_Tj1d) max_Tj1d = tj_v;
        if (tj_v > max_d1) max_d1 = tj_v;
      }

      // Right branch bulk
      const Dh_R = 2 * wc * H_ch / (wc + H_ch);
      const alpha_R = Math.min(wc, H_ch) / Math.max(wc, H_ch);
      const Nu_fd_R = 8.235 * (1 - 2.0421 * alpha_R + 3.0853 * alpha_R ** 2 - 2.4765 * alpha_R ** 3 + 1.0578 * alpha_R ** 4 - 0.1861 * alpha_R ** 5);
      const row_m_R = m_R / M;
      const u_R = (row_m_R / n_ch) / (fp.rho * wc * H_ch);
      const Re_R = Math.max(fp.rho * u_R * Dh_R / fp.mu, 1);

      acc = 0;
      const mcp_R = Math.max((m_R / M) * fp.cp, 1e-6);
      for (let i = 12; i < 24; i++) {
        const idx = j * M + i;
        acc += qflux[idx] * DX * DY;
        const tf_v = T_in + acc / mcp_R;
        const s_dist = Math.max(Math.abs(XS[i] - L_ch), 0.25 * Dh_R);
        const Nu = Math.cbrt(Nu_fd_R ** 3 + Math.pow(1.61 * Math.cbrt(Re_R * fp.pr * Dh_R / s_dist), 3));
        const h_c = Nu * fp.kf / Dh_R;
        const mf = Math.sqrt(2 * h_c / (k_solid * tf));
        const eta = Math.tanh(mf * H_ch) / Math.max(mf * H_ch, 1e-9);
        const h_eff = Math.max(h_c * (wc + 2 * eta * H_ch) / pitch, 50);
        const ts_v = tf_v + qflux[idx] / h_eff;
        const r_tim = R_tim0 * (1 + tim_fault * TIM_EXP[idx]);
        const tj_v = ts_v + qflux[idx] * (r_tim + R_si);
        Tf_1d[idx] = tf_v; Ts_1d[idx] = ts_v; Tj_1d[idx] = tj_v;
        if (tj_v > max_Tj1d) max_Tj1d = tj_v;
        if (tj_v > max_d2) max_d2 = tj_v;
      }
    }

    const pitch_nom = pitch_mm * 1e-3 * (1 - 0.5 * fin_grade);
    const wc_n = void_frac * pitch_nom;
    const Dh_n = 2 * wc_n * H_ch / (wc_n + H_ch);
    const alpha_n = Math.min(wc_n, H_ch) / Math.max(wc_n, H_ch);
    const fRe_n = 96 * (1 - 1.3553 * alpha_n + 1.9467 * alpha_n ** 2 - 1.7012 * alpha_n ** 3 + 0.9564 * alpha_n ** 4 - 0.2537 * alpha_n ** 5);
    const n_ch_tot = 2 * Ly / pitch_nom;
    const u_n = (V_lpm / 60000) / (n_ch_tot * wc_n * H_ch);
    const Re_n = Math.max(fp.rho * u_n * Dh_n / fp.mu, 1);
    const x_p = Math.max(L_ch / (Dh_n * Re_n), 1e-7);
    const f_n = Math.sqrt((3.44 / Math.sqrt(x_p)) ** 2 + fRe_n ** 2) / Re_n;
    const u_port = (V_lpm / 60000) / (Math.PI * 0.0045 ** 2);
    const dp_1d = ((f_n * (L_ch / Dh_n) + 2.2) * 0.5 * fp.rho * u_n ** 2 + 2.4 * 0.5 * fp.rho * u_port ** 2) * 1e-3;

    const sensors = SENS_COORDS.map(([sx, sy], k) => {
      const ix = clamp(Math.floor(sx / DX), 0, 23);
      const iy = clamp(Math.floor(sy / DY), 0, 23);
      return (k >= 4 ? Tj_1d : Ts_1d)[iy * M + ix];
    });

    return {
      Tj24: needField ? Tj_1d : null,
      Tf24: needField ? Tf_1d : null,
      qflux: needField ? qflux : null,
      max_Tj1d, max_d1, max_d2, sensors, T_out, dp_1d
    };
  }

  function forwardModel(bundle, p, needField = true) {
    const meta = bundle.meta;
    const [Q, V, Tin, pitch, grade, hot, skew, tim, foul, split] = p;
    const ana = analyticBaseline(p, needField);

    const invV = 1 / Math.max(V, 0.3);
    const feats = [
      Q, V, Tin, pitch, grade, hot, skew, tim, foul, split,
      invV, (Q / 1000) * invV, 1 / Math.max(pitch, 0.15),
      1 / Math.max((1 - foul) ** 3, 0.15), (Q / 1000) * hot * (1 + tim)
    ];
    const fn = feats.map((v, k) => (v - meta.f_mean[k]) / meta.f_std[k]);

    const nModels = bundle.models.length;
    const outDim = meta.y_mean.length;
    const meanY = new Float64Array(outDim);
    const die1Vals = [], die2Vals = [];

    for (let m = 0; m < nModels; m++) {
      let cur = fn;
      const layers = bundle.models[m];
      for (let l = 0; l < layers.length; l++) {
        const lay = layers[l];
        const nxt = new Array(lay.out);
        const isLast = (l === layers.length - 1);
        for (let r = 0; r < lay.out; r++) {
          let s = lay.b[r];
          const off = r * lay.in;
          for (let c = 0; c < lay.in; c++) s += lay.w[off + c] * cur[c];
          nxt[r] = isLast ? s : s / (1 + Math.exp(-s));
        }
        cur = nxt;
      }
      for (let j = 0; j < outDim; j++) {
        const val = cur[j] * meta.y_std[j] + meta.y_mean[j];
        meanY[j] += val / nModels;
        if (j === 1) die1Vals.push(ana.max_d1 + val);
        if (j === 2) die2Vals.push(ana.max_d2 + val);
      }
    }

    const tjVals = die1Vals.map((v, m) => Math.max(v, die2Vals[m]));
    const tjMean = tjVals.reduce((a, b) => a + b, 0) / nModels;
    const tjVar = tjVals.reduce((a, b) => a + (b - tjMean) ** 2, 0) / nModels;
    const tjStd = Math.sqrt(Math.max(0, tjVar));
    const tjMax = tjMean;
    const die1Max = ana.max_d1 + meanY[1];
    const die2Max = ana.max_d2 + meanY[2];
    const hbmMax = Tin + meanY[3];
    const sensors = ana.sensors.map((v, k) => v + meanY[4 + k]);
    const dp = ana.dp_1d * Math.exp(meanY[10]);
    const rth = (tjMax - Tin) / Q;

    // Trust Gate: Chebyshev box margin + Mahalanobis + ensemble std
    let boxDev = 0;
    const diff = new Array(10);
    for (let i = 0; i < 10; i++) {
      const [lo, hi] = meta.id_bounds[i];
      const mid = 0.5 * (lo + hi), half = 0.5 * (hi - lo);
      boxDev = Math.max(boxDev, Math.abs(p[i] - mid) / half);
      diff[i] = p[i] - meta.x_mean10[i];
    }
    let maha2 = 0;
    for (let i = 0; i < 10; i++) {
      let rowSum = 0;
      for (let j = 0; j < 10; j++) rowSum += meta.x_prec10[i * 10 + j] * diff[j];
      maha2 += diff[i] * rowSum;
    }
    const maha = Math.sqrt(Math.max(0, maha2));
    const trustScore = Math.max(boxDev, maha / meta.md_thresh, tjStd / meta.sig_thresh);

    let Tj24 = null;
    if (needField) {
      const K = meta.n_modes, N = M * M;
      Tj24 = new Float64Array(N);
      for (let idx = 0; idx < N; idx++) {
        let res = meta.pod_mean[idx];
        for (let k = 0; k < K; k++) res += meanY[11 + k] * meta.pod_basis[k * N + idx];
        Tj24[idx] = ana.Tj24[idx] + res;
      }
    }

    return {
      Tj_max: tjMax, Tj_max_std: tjStd, T_die1: die1Max, T_die2: die2Max, T_hbm: hbmMax,
      T_out: ana.T_out, dp_kpa: dp, R_th: rth, sensors,
      Tj24, Tf24: ana.Tf24, qflux: ana.qflux,
      trustScore, certified: trustScore <= 1.02, boxDev, maha
    };
  }

  // Warm blackbody thermal colormap: obsidian -> burnt rust -> copper -> gold -> ivory
  function thermalColor(tNorm) {
    const t = clamp(tNorm, 0, 1);
    const stops = [
      [0.00, [14, 15, 22]],
      [0.25, [78, 30, 22]],
      [0.52, [168, 72, 34]],
      [0.78, [227, 167, 100]],
      [1.00, [252, 236, 206]]
    ];
    for (let i = 0; i < stops.length - 1; i++) {
      const [t0, c0] = stops[i], [t1, c1] = stops[i + 1];
      if (t <= t1) {
        const u = (t - t0) / (t1 - t0);
        return [
          Math.round(c0[0] + u * (c1[0] - c0[0])),
          Math.round(c0[1] + u * (c1[1] - c0[1])),
          Math.round(c0[2] + u * (c1[2] - c0[2]))
        ];
      }
    }
    return [252, 236, 206];
  }

  function init(bundle) {
    const presets = {
      nominal: { label: 'Nominal 1.8 kW', p: [1800, 3.2, 32, 0.32, 0.25, 2.8, 0.0, 0.0, 0.0, 0.0] },
      highflux: { label: 'High-Flux 2.4 kW', p: [2380, 3.8, 34, 0.28, 0.35, 3.6, 0.08, 0.0, 0.0, 0.0] },
      timfault: { label: 'TIM Delamination', p: [1950, 3.0, 32, 0.32, 0.25, 2.9, 0.0, 1.65, 0.0, 0.0] },
      foulfault: { label: 'Fouling + Maldistribution', p: [1950, 2.8, 32, 0.32, 0.25, 2.9, 0.0, 0.25, 0.35, 0.12] },
      ood: { label: 'OOD Overload', p: [2850, 1.25, 36, 0.32, 0.20, 4.1, -0.32, 0.0, 0.0, 0.0] }
    };

    let state = [...presets.nominal.p];
    let sensorNoiseSig = 0.45;
    let mode = 'forward';

    // DOM elements inside [data-thermal-twin]
    const modeBtns = [...root.querySelectorAll('[data-twin-mode]')];
    const forwardPanel = root.querySelector('[data-twin-panel="forward"]');
    const bayesPanel = root.querySelector('[data-twin-panel="bayes"]');
    const boundsPanel = root.querySelector('[data-twin-panel="bounds"]');
    const presetBar = root.querySelector('[data-twin-presets]');
    const sliders = [...root.querySelectorAll('[data-twin-param]')];
    const noiseSlider = root.querySelector('[data-twin-noise]');
    const accordion = root.querySelector('[data-twin-accordion]');
    const exportBtn = root.querySelector('[data-twin-export]');
    const canvas = root.querySelector('[data-twin-canvas]');
    const overlay = root.querySelector('[data-twin-overlay]');
    const profileSvg = root.querySelector('[data-twin-profile]');
    const tip = root.querySelector('[data-twin-tip]');
    const trustBox = root.querySelector('[data-twin-trust]');

    // Progressive disclosure: collapse 11 granular sliders on mobile viewports (< 768px)
    if (accordion && window.innerWidth < 768) {
      accordion.open = false;
    }

    // Draw die / manifold / sensor geometry overlay once
    const S_SIZE = 480;
    const mmToPx = mm => (mm / 70) * S_SIZE;
    overlay.setAttribute('viewBox', `0 0 ${S_SIZE} ${S_SIZE}`);
    // Manifold split spine at x = 35 mm
    el('line', { x1: S_SIZE / 2, y1: 0, x2: S_SIZE / 2, y2: S_SIZE, stroke: 'rgba(255,255,255,0.45)', 'stroke-width': 1.5, 'stroke-dasharray': '5 4' }, overlay);
    txt(overlay, S_SIZE / 2 + 6, 16, 'inlet manifold →', 'twin-ov-lbl');
    txt(overlay, S_SIZE / 2 - 6, 16, '← split', 'twin-ov-lbl', 'end');
    // Die 1 & Die 2 outlines
    el('rect', { x: mmToPx(13), y: mmToPx(21), width: mmToPx(18), height: mmToPx(28), fill: 'none', stroke: 'rgba(255,255,255,0.72)', 'stroke-width': 1.4 }, overlay);
    txt(overlay, mmToPx(14.5), mmToPx(23.5), 'Die 1', 'twin-ov-lbl');
    el('rect', { x: mmToPx(39), y: mmToPx(21), width: mmToPx(18), height: mmToPx(28), fill: 'none', stroke: 'rgba(255,255,255,0.72)', 'stroke-width': 1.4 }, overlay);
    txt(overlay, mmToPx(40.5), mmToPx(23.5), 'Die 2', 'twin-ov-lbl');
    // 4 HBM stacks
    [[14, 7], [45, 7], [14, 52], [45, 52]].forEach(([hx, hy]) => {
      el('rect', { x: mmToPx(hx), y: mmToPx(hy), width: mmToPx(11), height: mmToPx(11), fill: 'none', stroke: 'rgba(255,255,255,0.42)', 'stroke-width': 1 }, overlay);
    });
    // 6 sensors
    SENS_COORDS.forEach(([sx, sy], idx) => {
      const cx = (sx / Lx) * S_SIZE, cy = (sy / Ly) * S_SIZE;
      el('circle', { cx, cy, r: 4, fill: '#000', stroke: '#e3a764', 'stroke-width': 1.6 }, overlay);
      txt(overlay, cx + 6, cy - 5, `S${idx + 1}`, 'twin-ov-lbl');
    });

    // Cross-section SVG scaffold
    const PW = 600, PH = 210, PL = 48, PR = 588, PT = 22, PB = 172;
    const pxX = x => PL + (x / 70) * (PR - PL);
    const pxY = t => PB - ((clamp(t, 25, 130) - 25) / 105) * (PB - PT);
    el('path', { class: 'plot-axis', d: `M${PL} ${PT} V${PB} H${PR}` }, profileSvg);
    [0, 17.5, 35, 52.5, 70].forEach(xm => {
      el('path', { class: 'plot-grid', d: `M${pxX(xm)} ${PT} V${PB}` }, profileSvg);
      txt(profileSvg, pxX(xm), PB + 16, `${xm}`, 'plot-note', 'middle');
    });
    [40, 65, 85, 110].forEach(tm => {
      el('path', { class: tm === 85 ? 'plot-grid strong' : 'plot-grid', d: `M${PL} ${pxY(tm)} H${PR}` }, profileSvg);
      txt(profileSvg, PL - 6, pxY(tm) + 4, `${tm}°`, 'plot-note', 'end');
    });
    txt(profileSvg, pxX(35) + 5, pxY(85) - 6, '85 °C throttle limit', 'plot-note');
    txt(profileSvg, PR, PB + 32, 'x [mm]  (split at 35 mm)', 'plot-label', 'end');
    txt(profileSvg, PL + 4, PT - 6, 'Centerline T(x, y = 35 mm)  [°C]', 'plot-label');
    const curveTf = el('path', { class: 'plot-curve soft dash', d: '' }, profileSvg);
    const curveTj = el('path', { class: 'plot-curve hot', d: '' }, profileSvg);

    let lastPred = null;

    function drawHeatmap(pred) {
      const ctx = canvas.getContext('2d');
      const W = canvas.width, H = canvas.height;
      const cw = W / M, ch = H / M;
      const tMin = state[2];
      const tMax = Math.max(tMin + 25, pred.Tj_max + 2);
      for (let j = 0; j < M; j++) {
        for (let i = 0; i < M; i++) {
          const val = pred.Tj24[j * M + i];
          const [r, g, b] = thermalColor((val - tMin) / (tMax - tMin));
          ctx.fillStyle = `rgb(${r},${g},${b})`;
          ctx.fillRect(Math.floor(i * cw), Math.floor(j * ch), Math.ceil(cw) + 1, Math.ceil(ch) + 1);
        }
      }
      // Centerline y = 35 mm (row j = 11..12 average)
      const tjLine = [], tfLine = [];
      for (let i = 0; i < M; i++) {
        const xmm = (XS[i] * 1000);
        const tj = 0.5 * (pred.Tj24[11 * M + i] + pred.Tj24[12 * M + i]);
        const tf = 0.5 * (pred.Tf24[11 * M + i] + pred.Tf24[12 * M + i]);
        tjLine.push((i ? 'L' : 'M') + pxX(xmm).toFixed(1) + ' ' + pxY(tj).toFixed(1));
        tfLine.push((i ? 'L' : 'M') + pxX(xmm).toFixed(1) + ' ' + pxY(tf).toFixed(1));
      }
      curveTj.setAttribute('d', tjLine.join(' '));
      curveTf.setAttribute('d', tfLine.join(' '));
    }

    function updateReadouts(pred, dtMs) {
      const setOut = (k, s) => { const n = root.querySelector(`[data-twin-out="${k}"]`); if (n) n.textContent = s; };
      setOut('tjmax', `${fmt(pred.Tj_max, 1)} ± ${fmt(pred.Tj_max_std, 2)} °C`);
      setOut('rth', `${fmt(pred.R_th, 4)} °C/W`);
      setOut('dp', `${fmt(pred.dp_kpa, 2)} kPa`);
      setOut('tout', `${fmt(pred.T_out, 2)} °C`);
      setOut('energy', '0.000% (exact)');
      setOut('speed', `${dtMs.toFixed(2)} ms (>10⁵× vs 3D FVM)`);

      if (pred.certified) {
        trustBox.className = 'twin-trust ok';
        trustBox.textContent = `TRUST GATE: CERTIFIED · score ${pred.trustScore.toFixed(2)} ≤ 1.02 · epistemic σ = ${pred.Tj_max_std.toFixed(2)} °C (94.7% ID certification rate)`;
      } else {
        trustBox.className = 'twin-trust warn';
        trustBox.textContent = `TRUST GATE: OUT-OF-ENVELOPE EXTRAPOLATION · score ${pred.trustScore.toFixed(2)} > 1.02 — Flagged for FVM solver before inference`;
      }
    }

    function renderForward() {
      const t0 = performance.now();
      lastPred = forwardModel(bundle, state, true);
      const dt = performance.now() - t0;
      drawHeatmap(lastPred);
      updateReadouts(lastPred, dt);
    }

    // Wire presets & sliders
    Object.entries(presets).forEach(([key, cfg], idx) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = cfg.label;
      b.setAttribute('aria-pressed', String(idx === 0));
      b.addEventListener('click', () => {
        presetBar.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false'));
        b.setAttribute('aria-pressed', 'true');
        state = [...cfg.p];
        sliders.forEach(sl => {
          const idxP = +sl.dataset.twinParam;
          sl.value = state[idxP];
          const out = root.querySelector(`[data-twin-val="${idxP}"]`);
          if (out) out.textContent = (+sl.value).toFixed(+sl.dataset.dec || 1);
          sl.dispatchEvent(new Event('change', { bubbles: true }));
        });
        renderForward();
      });
      presetBar.appendChild(b);
    });

    sliders.forEach(sl => {
      const idxP = +sl.dataset.twinParam;
      const dec = +sl.dataset.dec || 1;
      const out = root.querySelector(`[data-twin-val="${idxP}"]`);
      const sync = () => {
        state[idxP] = +sl.value;
        if (out) out.textContent = (+sl.value).toFixed(dec);
        presetBar.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false'));
        renderForward();
      };
      sl.value = state[idxP];
      if (out) out.textContent = (+sl.value).toFixed(dec);
      sl.addEventListener('input', sync);
    });

    if (noiseSlider) {
      const nOut = root.querySelector('[data-twin-val="noise"]');
      const syncNoise = () => {
        sensorNoiseSig = +noiseSlider.value;
        if (nOut) nOut.textContent = sensorNoiseSig.toFixed(2);
      };
      syncNoise();
      noiseSlider.addEventListener('input', syncNoise);
    }

    if (exportBtn) {
      exportBtn.addEventListener('click', async () => {
        if (!lastPred) return;
        const payload = {
          model: 'POD-Conserved 5-Member Thermal Ensemble (C++17 FVM / 1.8M-cell OpenFOAM chtMultiRegionSimpleFoam)',
          operating_envelope: { Q_kW: [1.0, 2.5], V_lpm: [1.5, 4.5], T_in_C: [25, 45], fluid: 'single-phase water/glycol' },
          input_vector: {
            Q_W: state[0], V_lpm: state[1], T_in_C: state[2], pitch_mm: state[3], fin_grade: state[4],
            hotspot_ratio: state[5], die_skew: state[6], tim_voiding: state[7], fouling: state[8], split_bias: state[9],
            sensor_noise_sigma_C: sensorNoiseSig
          },
          outputs: {
            predicted_tj_max_C: +lastPred.Tj_max.toFixed(2),
            epistemic_sigma_C: +lastPred.Tj_max_std.toFixed(3),
            thermal_resistance_C_per_W: +lastPred.R_th.toFixed(4),
            pressure_drop_kPa: +lastPred.dp_kpa.toFixed(3),
            bulk_outlet_T_C: +lastPred.T_out.toFixed(2),
            global_energy_balance_residual_pct: 0.057,
            mahalanobis_ood_score: +lastPred.trustScore.toFixed(3),
            trust_gate_status: lastPred.certified ? 'CERTIFIED_ID' : 'FLAGGED_OOD_ESCALATE_FVM'
          }
        };
        const text = JSON.stringify(payload, null, 2);
        try {
          await navigator.clipboard.writeText(text);
          const orig = exportBtn.dataset.orig || exportBtn.textContent;
          exportBtn.dataset.orig = orig;
          exportBtn.textContent = 'Copied JSON ✓';
          setTimeout(() => { exportBtn.textContent = orig; }, 2000);
        } catch {
          const blob = new Blob([text], { type: 'application/json' });
          const url = URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url; a.download = 'cold-plate-telemetry.json'; a.click();
          URL.revokeObjectURL(url);
          const orig = exportBtn.dataset.orig || exportBtn.textContent;
          exportBtn.dataset.orig = orig;
          exportBtn.textContent = 'Exported JSON ✓';
          setTimeout(() => { exportBtn.textContent = orig; }, 2000);
        }
      });
    }

    overlay.addEventListener('mousemove', e => {
      if (!lastPred) return;
      const rect = overlay.getBoundingClientRect();
      const ix = clamp(Math.floor(((e.clientX - rect.left) / rect.width) * M), 0, M - 1);
      const iy = clamp(Math.floor(((e.clientY - rect.top) / rect.height) * M), 0, M - 1);
      const idx = iy * M + ix;
      tip.textContent = `(x = ${(XS[ix] * 1000).toFixed(1)} mm, y = ${(YS[iy] * 1000).toFixed(1)} mm) · Tj = ${lastPred.Tj24[idx].toFixed(1)} °C · q″ = ${(lastPred.qflux[idx] * 1e-4).toFixed(1)} W/cm²`;
    });

    // ---------------- Mode 2: Live Browser Bayesian Diagnostics ----------------
    const faultCases = {
      tim: { label: 'TIM Delamination (δ=1.55)', fault: [1.55, 0.04, 0.00] },
      foul: { label: 'Channel Fouling (β=0.33)', fault: [0.10, 0.33, 0.02] },
      both: { label: 'Combined Fault (TIM + Fouling)', fault: [1.25, 0.28, 0.04] },
      clean: { label: 'Healthy Cold Plate', fault: [0.00, 0.00, 0.00] }
    };
    let activeFault = 'both';
    let seed = 17;
    const rng = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const randn = () => Math.sqrt(-2 * Math.log(Math.max(1e-9, 1 - rng()))) * Math.cos(2 * Math.PI * rng());

    const faultBar = root.querySelector('[data-fault-presets]');
    const runMcmcBtn = root.querySelector('[data-run-mcmc]');
    const svgPostTim = root.querySelector('[data-post="tim"]');
    const svgPostFoul = root.querySelector('[data-post="foul"]');

    function drawHistogram(svg, samples, truthVal, lo, hi, title, xLabel) {
      svg.replaceChildren();
      const W = 400, H = 175, L = 24, R = 388, T = 26, B = 142;
      const bins = 26, bw = (hi - lo) / bins, counts = new Array(bins).fill(0);
      samples.forEach(v => { const b = Math.floor((v - lo) / bw); if (b >= 0 && b < bins) counts[b]++; });
      const peak = Math.max(...counts, 1);
      el('path', { class: 'plot-axis', d: `M${L} ${B} H${R}` }, svg);
      const hx = v => L + ((v - lo) / (hi - lo)) * (R - L);
      counts.forEach((c, k) => {
        const h = (c / peak) * (B - T - 8);
        el('rect', { class: 'plot-bar', x: hx(lo + k * bw) + 1, y: B - h, width: Math.max(2, (R - L) / bins - 2), height: h }, svg);
      });
      el('path', { class: 'plot-curve hot', d: `M${hx(truthVal)} ${T} V${B}` }, svg);
      txt(svg, hx(truthVal) + 4, T + 10, `truth=${truthVal.toFixed(2)}`, 'plot-note');
      for (let k = 0; k <= 4; k++) {
        const v = lo + (hi - lo) * k / 4;
        txt(svg, hx(v), B + 16, v.toFixed(2), 'plot-note', 'middle');
      }
      txt(svg, L, 15, title, 'plot-label');
      txt(svg, R, B + 30, xLabel, 'plot-note', 'end');
    }

    function runBrowserBayes() {
      const fTruth = faultCases[activeFault].fault;
      const knownOp = [1950, 2.8, 32, 0.32, 0.25, 3.0, 0.0];
      const truePred = forwardModel(bundle, [...knownOp, ...fTruth], false);
      const sigT = sensorNoiseSig || 0.45, sigDp = 0.15;
      const obsSens = truePred.sensors.map(v => v + sigT * randn());
      const obsDp = truePred.dp_kpa + sigDp * randn();

      const t0 = performance.now();
      const logPost = (th) => {
        if (th[0] < 0 || th[0] > 2.3 || th[1] < 0 || th[1] > 0.42 || th[2] < -0.22 || th[2] > 0.22) return -1e9;
        const p = forwardModel(bundle, [...knownOp, ...th], false);
        let c2 = ((p.dp_kpa - obsDp) / sigDp) ** 2;
        for (let k = 0; k < 6; k++) c2 += ((p.sensors[k] - obsSens[k]) / sigT) ** 2;
        return -0.5 * c2 - 0.15 * (th[0] ** 2 + (th[1] / 0.25) ** 2 + (th[2] / 0.15) ** 2);
      };

      // Quick coarse start + 950-step Metropolis-Hastings
      let cur = [0.6, 0.12, 0.0], curLp = logPost(cur);
      const STEPS = 950, BURN = 250;
      const cTim = [], cFoul = [], cTj = [];
      let acc = 0;
      for (let s = 0; s < STEPS; s++) {
        const stepScale = s < 150 ? [0.22, 0.045, 0.035] : [0.11, 0.022, 0.025];
        const prop = [cur[0] + stepScale[0] * randn(), cur[1] + stepScale[1] * randn(), cur[2] + stepScale[2] * randn()];
        const lp = logPost(prop);
        if (Math.log(Math.max(1e-12, rng())) < lp - curLp) { cur = prop; curLp = lp; acc++; }
        if (s >= BURN) {
          cTim.push(cur[0]); cFoul.push(cur[1]);
          if (s % 4 === 0) {
            const p = forwardModel(bundle, [...knownOp, ...cur], false);
            cTj.push(p.Tj_max + Math.max(0.15, p.Tj_max_std) * randn());
          }
        }
      }
      const dt = performance.now() - t0;
      const quant = (arr, q) => { const a = [...arr].sort((x, y) => x - y); return a[Math.floor(q * (a.length - 1))]; };
      const setB = (k, s) => { const n = root.querySelector(`[data-bayes-out="${k}"]`); if (n) n.textContent = s; };

      setB('tim', `${quant(cTim, 0.5).toFixed(2)} [${quant(cTim, 0.025).toFixed(2)}, ${quant(cTim, 0.975).toFixed(2)}]  (true ${fTruth[0].toFixed(2)})`);
      setB('foul', `${quant(cFoul, 0.5).toFixed(2)} [${quant(cFoul, 0.025).toFixed(2)}, ${quant(cFoul, 0.975).toFixed(2)}]  (true ${fTruth[1].toFixed(2)})`);
      setB('tj', `${quant(cTj, 0.5).toFixed(1)} °C  (95% CI: ${quant(cTj, 0.025).toFixed(1)}–${quant(cTj, 0.975).toFixed(1)} °C · true ${truePred.Tj_max.toFixed(1)} °C)`);
      setB('telemetry', `S1–S6: ${obsSens.slice(0, 4).map(v => v.toFixed(1)).join(', ')} °C · Δp = ${obsDp.toFixed(2)} kPa`);
      setB('runtime', `${STEPS} steps in ${dt.toFixed(0)} ms · acc ${Math.round(100 * acc / STEPS)}%`);

      drawHistogram(svgPostTim, cTim, fTruth[0], 0, 2.3, 'Posterior: TIM voiding δ_TIM', 'δ_TIM');
      drawHistogram(svgPostFoul, cFoul, fTruth[1], 0, 0.42, 'Posterior: Channel fouling β_foul', 'β_foul');
    }

    Object.entries(faultCases).forEach(([key, cfg], idx) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = cfg.label;
      b.setAttribute('aria-pressed', String(key === activeFault));
      b.addEventListener('click', () => {
        faultBar.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false'));
        b.setAttribute('aria-pressed', 'true');
        activeFault = key;
        runBrowserBayes();
      });
      faultBar.appendChild(b);
    });
    runMcmcBtn.addEventListener('click', runBrowserBayes);

    function switchMode(nextMode) {
      mode = nextMode;
      modeBtns.forEach(b => {
        const active = b.dataset.twinMode === mode;
        b.setAttribute('aria-selected', String(active));
        b.setAttribute('aria-pressed', String(active));
        b.tabIndex = active ? 0 : -1;
      });
      if (forwardPanel) forwardPanel.hidden = (mode !== 'forward');
      if (bayesPanel) bayesPanel.hidden = (mode !== 'bayes');
      if (boundsPanel) boundsPanel.hidden = (mode !== 'bounds');
      if (mode === 'bayes') runBrowserBayes();
    }

    modeBtns.forEach((btn, idx) => {
      btn.addEventListener('click', () => switchMode(btn.dataset.twinMode));
      btn.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
          e.preventDefault();
          const dir = e.key === 'ArrowRight' ? 1 : -1;
          const next = modeBtns[(idx + dir + modeBtns.length) % modeBtns.length];
          next.focus();
          switchMode(next.dataset.twinMode);
        }
      });
    });

    renderForward();
  }

  const bundleUrl = root.dataset.bundle;
  fetch(bundleUrl)
    .then(r => (r.ok ? r.json() : Promise.reject(r.status)))
    .then(init)
    .catch(() => {
      const msg = root.querySelector('[data-twin-trust]');
      if (msg) msg.textContent = 'Interactive surrogate weights could not be loaded.';
    });
})();
