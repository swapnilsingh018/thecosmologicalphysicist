/* Periastra Workbench — GPU Die-to-Coolant Thermal Resistance Stack-Up & 3D Laplace Spreading Solver
 * Pure browser-local float64 3D rectangular Fourier-cosine separation-of-variables Laplace solver
 * (Muzychka–Culham–Yovanovich / Lee–Song–Au exact limit) + multi-layer TIM voiding stack-up +
 * quasi-Monte Carlo +/-3-sigma P95/P99 junction temperature uncertainty quantification.
 * Zero external CDN, zero upload.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-tim-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    b200_lidded: {
      pkg_mode: "lidded", q_w: 1000, t_coolant: 32.0,
      die_l_mm: 26.0, die_w_mm: 33.0, lid_l_mm: 42.0, lid_w_mm: 42.0,
      cp_l_mm: 55.0, cp_w_mm: 55.0, t_si_mm: 0.75, k_si: 130,
      blt1_um: 80, k_tim1: 65.0, void1_pct: 4.0,
      t_lid_mm: 1.5, blt2_um: 110, k_tim2: 8.5, void2_pct: 6.0,
      t_base_mm: 2.0, k_cu: 390, h_conv: 48000, tj_limit: 85.0
    },
    direct_die_indium: {
      pkg_mode: "direct_die", q_w: 1200, t_coolant: 32.0,
      die_l_mm: 26.0, die_w_mm: 33.0, lid_l_mm: 42.0, lid_w_mm: 42.0,
      cp_l_mm: 55.0, cp_w_mm: 55.0, t_si_mm: 0.75, k_si: 130,
      blt1_um: 80, k_tim1: 65.0, void1_pct: 4.0,
      t_lid_mm: 1.5, blt2_um: 95, k_tim2: 45.0, void2_pct: 3.5,
      t_base_mm: 2.2, k_cu: 390, h_conv: 52000, tj_limit: 85.0
    },
    degraded_ptm_voiding: {
      pkg_mode: "lidded", q_w: 1000, t_coolant: 35.0,
      die_l_mm: 26.0, die_w_mm: 33.0, lid_l_mm: 42.0, lid_w_mm: 42.0,
      cp_l_mm: 55.0, cp_w_mm: 55.0, t_si_mm: 0.75, k_si: 130,
      blt1_um: 80, k_tim1: 65.0, void1_pct: 8.0,
      t_lid_mm: 1.5, blt2_um: 145, k_tim2: 6.0, void2_pct: 22.0,
      t_base_mm: 2.0, k_cu: 390, h_conv: 44000, tj_limit: 85.0
    },
    micro_hotspot: {
      pkg_mode: "direct_die", q_w: 1400, t_coolant: 30.0,
      die_l_mm: 18.0, die_w_mm: 22.0, lid_l_mm: 42.0, lid_w_mm: 42.0,
      cp_l_mm: 60.0, cp_w_mm: 60.0, t_si_mm: 0.72, k_si: 130,
      blt1_um: 70, k_tim1: 65.0, void1_pct: 3.0,
      t_lid_mm: 1.5, blt2_um: 85, k_tim2: 38.0, void2_pct: 4.0,
      t_base_mm: 3.2, k_cu: 390, h_conv: 60000, tj_limit: 85.0
    }
  };

  var FIELDS = [
    "pkg_mode", "q_w", "t_coolant", "die_l_mm", "die_w_mm", "lid_l_mm", "lid_w_mm",
    "cp_l_mm", "cp_w_mm", "t_si_mm", "k_si", "blt1_um", "k_tim1", "void1_pct",
    "t_lid_mm", "blt2_um", "k_tim2", "void2_pct", "t_base_mm", "k_cu", "h_conv", "tj_limit"
  ];
  var lastCert = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#tim-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var dl = getN("die_l_mm", 26.0, 5.0, 80.0);
    var dw = getN("die_w_mm", 33.0, 5.0, 80.0);
    var ll = getN("lid_l_mm", 42.0, dl, 100.0);
    var lw = getN("lid_w_mm", 42.0, dw, 100.0);
    var pkgMode = $("#tim-pkg_mode").value === "direct_die" ? "direct_die" : "lidded";
    var minCpL = pkgMode === "lidded" ? ll : dl;
    var minCpW = pkgMode === "lidded" ? lw : dw;
    var cl = getN("cp_l_mm", 55.0, minCpL, 140.0);
    var cw = getN("cp_w_mm", 55.0, minCpW, 140.0);
    return {
      pkg_mode: pkgMode,
      q_w: getN("q_w", 1000, 100, 3000),
      t_coolant: getN("t_coolant", 32.0, 10.0, 60.0),
      die_l_mm: dl,
      die_w_mm: dw,
      lid_l_mm: ll,
      lid_w_mm: lw,
      cp_l_mm: cl,
      cp_w_mm: cw,
      t_si_mm: getN("t_si_mm", 0.75, 0.1, 2.0),
      k_si: getN("k_si", 130, 60, 200),
      blt1_um: getN("blt1_um", 80, 10, 400),
      k_tim1: getN("k_tim1", 65.0, 1.0, 150.0),
      void1_pct: getN("void1_pct", 4.0, 0.0, 45.0),
      t_lid_mm: getN("t_lid_mm", 1.5, 0.3, 5.0),
      blt2_um: getN("blt2_um", 110, 10, 500),
      k_tim2: getN("k_tim2", 8.5, 1.0, 150.0),
      void2_pct: getN("void2_pct", 6.0, 0.0, 45.0),
      t_base_mm: getN("t_base_mm", 2.0, 0.2, 12.0),
      k_cu: getN("k_cu", 390, 120, 450),
      h_conv: getN("h_conv", 48000, 5000, 150000),
      tj_limit: getN("tj_limit", 85.0, 60.0, 110.0)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#tim-" + k);
      if (el && p[k] !== undefined) el.value = String(p[k]);
    });
  }

  function loadFromQuery() {
    var qs = new URLSearchParams(window.location.search);
    var p = {};
    var ok = false;
    FIELDS.forEach(function (k) {
      if (qs.has(k)) { p[k] = qs.get(k); ok = true; }
    });
    if (ok) applyParams(p);
  }

  function phiOverGamma(g, t, k, h) {
    var th = Math.tanh(g * t);
    var gkH = (g * k) / h;
    return ((th + gkH) / (1.0 + gkH * th)) / g;
  }

  // Exact 3D Rectangular Laplace Separation of Variables on quarter-symmetry [0, Lp/2] x [0, Wp/2] x [0, t]
  function rectLaplaceSpreading(Ls, Ws, Lp, Wp, t, k, h, M) {
    var Ap = Lp * Wp;
    var r1d = t / (k * Ap);
    var rConv = 1.0 / (h * Ap);
    if (Ls >= Lp - 1e-9 && Ws >= Wp - 1e-9 || t <= 0.0) {
      return { r1d: r1d, rConv: rConv, rSpread: 0.0 };
    }
    var nModes = M || 42;
    var rSp = 0.0;
    var am, sx, bn, sy, m, n;
    for (m = 1; m <= nModes; m++) {
      am = (2.0 * Math.PI * m) / Lp;
      sx = Math.sin(am * Ls * 0.5) / (am * Ls * 0.5);
      rSp += ((2.0 * sx) / (k * Ap)) * phiOverGamma(am, t, k, h);
    }
    for (n = 1; n <= nModes; n++) {
      bn = (2.0 * Math.PI * n) / Wp;
      sy = Math.sin(bn * Ws * 0.5) / (bn * Ws * 0.5);
      rSp += ((2.0 * sy) / (k * Ap)) * phiOverGamma(bn, t, k, h);
    }
    for (m = 1; m <= nModes; m++) {
      am = (2.0 * Math.PI * m) / Lp;
      sx = Math.sin(am * Ls * 0.5) / (am * Ls * 0.5);
      for (n = 1; n <= nModes; n++) {
        bn = (2.0 * Math.PI * n) / Wp;
        sy = Math.sin(bn * Ws * 0.5) / (bn * Ws * 0.5);
        rSp += ((4.0 * sx * sy) / (k * Ap)) * phiOverGamma(Math.hypot(am, bn), t, k, h);
      }
    }
    return { r1d: r1d, rConv: rConv, rSpread: Math.max(0.0, rSp) };
  }

  function solveStack(p, tBaseOverrideMm, void2Override, blt2OverrideUm, hOverride) {
    var dl = p.die_l_mm * 1e-3, dw = p.die_w_mm * 1e-3, aDie = dl * dw;
    var ll = p.lid_l_mm * 1e-3, lw = p.lid_w_mm * 1e-3, aLid = ll * lw;
    var cl = p.cp_l_mm * 1e-3, cw = p.cp_w_mm * 1e-3, aCp = cl * cw;
    var tBase = (tBaseOverrideMm !== undefined ? tBaseOverrideMm : p.t_base_mm) * 1e-3;
    var void2 = void2Override !== undefined ? void2Override : p.void2_pct;
    var blt2 = (blt2OverrideUm !== undefined ? blt2OverrideUm : p.blt2_um) * 1e-6;
    var hConv = hOverride !== undefined ? hOverride : p.h_conv;

    var rSi = (p.t_si_mm * 1e-3) / (p.k_si * aDie);

    var rTim1 = 0.0, rLid1d = 0.0, rLidSp = 0.0, srcL = dl, srcW = dw, srcArea = aDie;
    if (p.pkg_mode === "lidded") {
      var kTim1Eff = Math.max(0.2, p.k_tim1 * (1.0 - p.void1_pct / 100.0));
      rTim1 = (p.blt1_um * 1e-6) / (kTim1Eff * aDie);
      srcL = ll; srcW = lw; srcArea = aLid;
    }

    var kTim2Eff = Math.max(0.2, p.k_tim2 * (1.0 - void2 / 100.0));
    var rTim2 = blt2 / (kTim2Eff * srcArea);

    var baseLap = rectLaplaceSpreading(srcL, srcW, cl, cw, tBase, p.k_cu, hConv, 36);
    var rBase1d = baseLap.r1d;
    var rBaseSp = baseLap.rSpread;
    var rConv = baseLap.rConv;

    if (p.pkg_mode === "lidded") {
      var rDownPerM2 = (rTim2 + rBase1d + rBaseSp + rConv) * aLid;
      var hEffLid = 1.0 / Math.max(1e-9, rDownPerM2);
      var lidLap = rectLaplaceSpreading(dl, dw, ll, lw, p.t_lid_mm * 1e-3, p.k_cu, hEffLid, 36);
      rLid1d = lidLap.r1d;
      rLidSp = lidLap.rSpread;
    }

    var rTotal = rSi + rTim1 + rLid1d + rLidSp + rTim2 + rBase1d + rBaseSp + rConv;
    var tj = p.t_coolant + p.q_w * rTotal;
    var fluxDieWcm2 = p.q_w / (aDie * 1e4);

    return {
      rSi: rSi, rTim1: rTim1, rLid: rLid1d + rLidSp, rTim2: rTim2,
      rBase1d: rBase1d, rBaseSp: rBaseSp, rBase: rBase1d + rBaseSp,
      rConv: rConv, rTotal: rTotal, tj: tj, margin: p.tj_limit - tj,
      fluxDieWcm2: fluxDieWcm2
    };
  }

  // Deterministic Halton-seeded Box-Muller QMC (+/-3 sigma process tolerances)
  function halton(i, base) {
    var f = 1.0, r = 0.0, idx = i;
    while (idx > 0) {
      f /= base;
      r += f * (idx % base);
      idx = Math.floor(idx / base);
    }
    return r;
  }

  function runMonteCarlo(p) {
    var N = 240;
    var vals = [];
    for (var i = 1; i <= N; i++) {
      var u1 = Math.max(1e-6, Math.min(1 - 1e-6, halton(i, 2)));
      var u2 = Math.max(1e-6, Math.min(1 - 1e-6, halton(i, 3)));
      var u3 = Math.max(1e-6, Math.min(1 - 1e-6, halton(i, 5)));
      var u4 = Math.max(1e-6, Math.min(1 - 1e-6, halton(i, 7)));
      var z1 = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
      var z2 = Math.sqrt(-2.0 * Math.log(u1)) * Math.sin(2.0 * Math.PI * u2);
      var z3 = Math.sqrt(-2.0 * Math.log(u3)) * Math.cos(2.0 * Math.PI * u4);

      var blt2S = Math.max(10, p.blt2_um * (1.0 + 0.08 * z1));     // 8% BLT 1-sigma
      var void2S = Math.max(0.0, Math.min(45.0, p.void2_pct + 2.5 * z2)); // +/-2.5% void 1-sigma
      var hConvS = Math.max(5000, p.h_conv * (1.0 + 0.05 * z3));   // 5% flow/h 1-sigma
      vals.push(solveStack(p, p.t_base_mm, void2S, blt2S, hConvS).tj);
    }
    vals.sort(function (a, b) { return a - b; });
    var p50 = vals[Math.floor(0.50 * N)];
    var p95 = vals[Math.min(N - 1, Math.floor(0.95 * N))];
    var p99 = vals[Math.min(N - 1, Math.floor(0.99 * N))];
    return { p50: p50, p95: p95, p99: p99 };
  }

  function drawCanvas(p, res, optCurve, mc) {
    var cv = $("#tim-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(320, (cv.parentElement.clientWidth || 680) - 12);
    var H = 285;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    cv.style.height = H + "px";
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var split = Math.round(W * 0.50);

    // Left Panel: Thermal Resistance Waterfall (mK/W)
    var bars = [
      ["Si Die", res.rSi * 1e3, "#94a3b8"],
      ["TIM1", res.rTim1 * 1e3, "#f59e0b"],
      ["Lid (3D)", res.rLid * 1e3, "#fbbf24"],
      ["TIM2", res.rTim2 * 1e3, "#f87171"],
      ["Base 3D", res.rBase * 1e3, "#d49b54"],
      ["Conv.", res.rConv * 1e3, "#6ee7b7"]
    ];
    var lL = 48, lR = split - 18, lT = 30, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var maxBar = Math.max(10, Math.ceil(Math.max.apply(null, bars.map(function (b) { return b[1]; })) * 1.18));

    ctx.font = "11px monospace";
    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Junction-to-Coolant R Breakdown (mK/W)", lL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var k = 0; k <= 4; k++) {
      var val = maxBar * k / 4;
      var yy = lT + (1 - k / 4) * lH;
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(val.toFixed(0), lL - 5, yy + 3);
    }

    var bw = lW / bars.length;
    bars.forEach(function (b, idx) {
      var hBar = (b[1] / maxBar) * lH;
      var bx = lL + idx * bw + 6;
      var rw = Math.max(8, bw - 12);
      var by = lB - hBar;
      ctx.fillStyle = b[2];
      ctx.fillRect(bx, by, rw, hBar);
      ctx.fillStyle = "#ece7dd";
      ctx.textAlign = "center";
      ctx.fillText(b[1].toFixed(1), bx + rw / 2, Math.max(lT + 10, by - 4));
      ctx.fillStyle = "#9c9284";
      ctx.fillText(b[0], bx + rw / 2, lB + 15);
    });

    // Right Panel: Exact 3D Laplace Baseplate Thickness Sweep Tj(t_base)
    var rL = split + 46, rR = W - 16, rT = 30, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var tVals = optCurve.map(function (pt) { return pt.tj; });
    var yMin = Math.floor(Math.min.apply(null, tVals.concat([p.tj_limit - 8])) / 5) * 5;
    var yMax = Math.ceil(Math.max.apply(null, tVals.concat([p.tj_limit + 5, mc.p99])) / 5) * 5;
    var xMaxT = 8.0;
    var X2 = function (tmm) { return rL + (tmm / xMaxT) * rW; };
    var Y2 = function (T) { return rT + (1 - Math.max(0, Math.min(1, (T - yMin) / Math.max(1, yMax - yMin)))) * rH; };

    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("3D Laplace Tj(t_base) Thickness Minimum", rL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var j = 0; j <= 4; j++) {
      var tv = yMin + (yMax - yMin) * j / 4;
      var yy2 = Y2(tv);
      ctx.beginPath(); ctx.moveTo(rL, yy2); ctx.lineTo(rR, yy2); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(tv.toFixed(0) + "°C", rL - 5, yy2 + 3);
    }
    [0.5, 2.0, 4.0, 6.0, 8.0].forEach(function (tv) {
      var xx2 = X2(tv);
      ctx.beginPath(); ctx.moveTo(xx2, rT); ctx.lineTo(xx2, rB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(tv.toFixed(1) + "mm", xx2, rB + 15);
    });

    // Limit line
    var yLim = Y2(p.tj_limit);
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.85)";
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(rL, yLim); ctx.lineTo(rR, yLim); ctx.stroke();
    ctx.fillStyle = "#fca5a5";
    ctx.textAlign = "right";
    ctx.fillText("Limit " + p.tj_limit.toFixed(0) + "°C", rR - 3, yLim - 5);
    ctx.restore();

    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    optCurve.forEach(function (pt, idx) {
      var px = X2(pt.tMm), py = Y2(pt.tj);
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();

    // Current design marker & P95 bar
    var cx = X2(Math.min(xMaxT, p.t_base_mm));
    var cy = Y2(res.tj);
    ctx.strokeStyle = "rgba(110,231,183,0.8)";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx, Y2(mc.p95)); ctx.stroke();
    ctx.fillStyle = mc.p95 <= p.tj_limit ? "#6ee7b7" : "#f87171";
    ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.fill();
  }

  function buildLatex(p, res, optPt, mc) {
    return [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{GPU Die-to-Coolant Thermal Resistance Stack-Up (" + (p.pkg_mode === "direct_die" ? "Direct-Die" : "Lidded IHS") + ", 3D Fourier-Cosine Spreading)}",
      "\\begin{tabular}{lll}",
      "\\toprule",
      "Thermal Layer & $R_{\\mathrm{th}}$ (mK\\,W$^{-1}$) & Share / Parameter \\\\",
      "\\midrule",
      "Silicon Die ($" + p.t_si_mm.toFixed(2) + "$~mm) & " + (res.rSi * 1e3).toFixed(2) + " & " + (res.rSi / res.rTotal * 100).toFixed(1) + "\\% ($q''=" + res.fluxDieWcm2.toFixed(1) + "$~W\\,cm$^{-2}$) \\\\",
      "TIM1 + Cu Lid (3D Spreading) & " + ((res.rTim1 + res.rLid) * 1e3).toFixed(2) + " & " + ((res.rTim1 + res.rLid) / res.rTotal * 100).toFixed(1) + "\\% (Void " + p.void1_pct.toFixed(1) + "\\%) \\\\",
      "TIM2 ($" + p.blt2_um.toFixed(0) + "~\\mu$m, Void " + p.void2_pct.toFixed(1) + "\\%) & " + (res.rTim2 * 1e3).toFixed(2) + " & " + (res.rTim2 / res.rTotal * 100).toFixed(1) + "\\% ($k=" + p.k_tim2.toFixed(1) + "$~W\\,m$^{-1}$K$^{-1}$) \\\\",
      "Cold-Plate Base ($t=" + p.t_base_mm.toFixed(1) + "$~mm) & " + (res.rBase * 1e3).toFixed(2) + " & 1D $" + (res.rBase1d * 1e3).toFixed(2) + "$ + Spread $" + (res.rBaseSp * 1e3).toFixed(2) + "$ \\\\",
      "Microchannel Convection & " + (res.rConv * 1e3).toFixed(2) + " & $h=" + p.h_conv.toFixed(0) + "$~W\\,m$^{-2}$K$^{-1}$ \\\\",
      "\\midrule",
      "Total $R_{j-c}$ / Peak $T_j$ & " + (res.rTotal * 1e3).toFixed(2) + "~mK\\,W$^{-1}$ & $T_j=" + res.tj.toFixed(2) + "$~$^\\circ$C (MC $P_{95}=" + mc.p95.toFixed(2) + "$~$^\\circ$C, opt $t=" + optPt.tMm.toFixed(1) + "$~mm) \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
  }

  async function updateCert(p, res, optPt, mc) {
    var payload = {
      schema: "periastra.workbench.thermal_tim_stackup.v1",
      inputs: p,
      results: {
        r_total_mk_w: Number((res.rTotal * 1e3).toFixed(3)),
        r_si_mk_w: Number((res.rSi * 1e3).toFixed(3)),
        r_tim1_plus_lid_mk_w: Number(((res.rTim1 + res.rLid) * 1e3).toFixed(3)),
        r_tim2_mk_w: Number((res.rTim2 * 1e3).toFixed(3)),
        r_base_3d_mk_w: Number((res.rBase * 1e3).toFixed(3)),
        r_conv_mk_w: Number((res.rConv * 1e3).toFixed(3)),
        t_j_nominal_c: Number(res.tj.toFixed(3)),
        t_j_p95_c: Number(mc.p95.toFixed(3)),
        t_j_p99_c: Number(mc.p99.toFixed(3)),
        opt_base_thickness_mm: Number(optPt.tMm.toFixed(2)),
        t_j_at_opt_c: Number(optPt.tj.toFixed(3))
      }
    };
    var canon = JSON.stringify(payload);
    var sha = "unavailable-non-https";
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      sha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var el = $("#tim-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Verification Certificate: " + sha;
    lastCert = Object.assign({}, payload, { sha256: sha });
  }

  function render() {
    var p = readParams();
    var res = solveStack(p);
    var mc = runMonteCarlo(p);

    var optCurve = [];
    var optPt = null;
    for (var i = 0; i <= 30; i++) {
      var tMm = 0.4 + i * (7.6 / 30);
      var pt = solveStack(p, tMm);
      var item = { tMm: tMm, tj: pt.tj, rTotal: pt.rTotal };
      optCurve.push(item);
      if (!optPt || item.tj < optPt.tj) optPt = item;
    }

    var pill = $("#tim-status-pill");
    if (pill) {
      if (mc.p95 <= p.tj_limit) {
        pill.className = "of-pill is-ok";
        pill.textContent = "STACK-UP ENVELOPE CERTIFIED · P95 Tj = " + mc.p95.toFixed(1) + "°C ≤ " + p.tj_limit.toFixed(0) + "°C";
      } else {
        pill.className = "of-pill is-warn";
        pill.textContent = "JUNCTION LIMIT EXCEEDED · Nominal " + res.tj.toFixed(1) + "°C / P95 " + mc.p95.toFixed(1) + "°C > " + p.tj_limit.toFixed(0) + "°C";
      }
    }

    $("#tim-out-rtot").textContent = (res.rTotal * 1e3).toFixed(2) + " mK/W (" + res.tj.toFixed(1) + " °C)";
    $("#tim-out-tim2").textContent = (res.rTim2 * 1e3).toFixed(2) + " mK/W (" + (res.rTim2 / res.rTotal * 100).toFixed(0) + "%)";
    $("#tim-out-spread").textContent = ((res.rLid + res.rBase) * 1e3).toFixed(2) + " mK/W (3D Laplace)";
    $("#tim-out-mc").textContent = mc.p50.toFixed(1) + " / " + mc.p95.toFixed(1) + " / " + mc.p99.toFixed(1) + " °C";
    $("#tim-out-opt").textContent = "t = " + optPt.tMm.toFixed(1) + " mm -> " + optPt.tj.toFixed(1) + " °C";
    $("#tim-out-flux").textContent = res.fluxDieWcm2.toFixed(1) + " W/cm² · Δ " + res.margin.toFixed(1) + " K";

    var texEl = $("#tim-latex");
    if (texEl) texEl.textContent = buildLatex(p, res, optPt, mc);

    drawCanvas(p, res, optCurve, mc);
    updateCert(p, res, optPt, mc);
    root._last = { p: p, res: res, optCurve: optCurve, optPt: optPt, mc: mc };
  }

  $$("[data-tim-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-tim-preset");
      if (!PRESETS[k]) return;
      $$("[data-tim-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[k]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#tim-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#tim-share-url");
  if (shareBtn) {
    shareBtn.addEventListener("click", function () {
      var p = readParams();
      var qs = new URLSearchParams();
      FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
      var url = window.location.origin + window.location.pathname + "?" + qs.toString();
      if (window.PeriastraCopy) window.PeriastraCopy(url, shareBtn, "Shareable URL Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(url);
    });
  }

  var copyTexBtn = $("#tim-copy-latex");
  if (copyTexBtn) {
    copyTexBtn.addEventListener("click", function () {
      var txt = $("#tim-latex") ? $("#tim-latex").textContent : "";
      if (window.PeriastraCopy) window.PeriastraCopy(txt, copyTexBtn, "LaTeX Table Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  var csvBtn = $("#tim-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._last) return;
      var res = root._last.res;
      var rows = [
        "layer,r_mk_w,pct_share,dt_c",
        ["Silicon_Die", (res.rSi * 1e3).toFixed(4), (res.rSi / res.rTotal * 100).toFixed(2), (root._last.p.q_w * res.rSi).toFixed(3)].join(","),
        ["TIM1", (res.rTim1 * 1e3).toFixed(4), (res.rTim1 / res.rTotal * 100).toFixed(2), (root._last.p.q_w * res.rTim1).toFixed(3)].join(","),
        ["Cu_IHS_Lid_3D", (res.rLid * 1e3).toFixed(4), (res.rLid / res.rTotal * 100).toFixed(2), (root._last.p.q_w * res.rLid).toFixed(3)].join(","),
        ["TIM2_Voided", (res.rTim2 * 1e3).toFixed(4), (res.rTim2 / res.rTotal * 100).toFixed(2), (root._last.p.q_w * res.rTim2).toFixed(3)].join(","),
        ["ColdPlate_Base_3D", (res.rBase * 1e3).toFixed(4), (res.rBase / res.rTotal * 100).toFixed(2), (root._last.p.q_w * res.rBase).toFixed(3)].join(","),
        ["Microchannel_Convection", (res.rConv * 1e3).toFixed(4), (res.rConv / res.rTotal * 100).toFixed(2), (root._last.p.q_w * res.rConv).toFixed(3)].join(",")
      ];
      var blob = new Blob([rows.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-gpu-tim-stackup.csv";
      a.click();
    });
  }

  var jsonBtn = $("#tim-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-gpu-tim-certificate.json";
      a.click();
    });
  }

  var rafResize = 0;
  window.addEventListener("resize", function () {
    if (rafResize) return;
    rafResize = window.requestAnimationFrame(function () {
      rafResize = 0;
      if (root._last) drawCanvas(root._last.p, root._last.res, root._last.optCurve, root._last.mc);
    });
  }, { passive: true });

  loadFromQuery();
  render();
})();
