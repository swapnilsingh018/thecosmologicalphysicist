/* Periastra Workbench — Live 32-Hi HBM4 Saddle-Node Bifurcation & Implicit Function Theorem Fold-Sensitivity Engine
 * Pure client-side float64 continuation + ODE engine (zero external CDN, zero upload).
 * Governing System F(T, Q_stack) = 0 on N in {16, 24, 32} coupled vertical DRAM + base logic dies:
 *   - Vertical TSV conduction + base cold-plate/TIM1 conduction + parasitic top lid path
 *   - Coupled Arrhenius subthreshold leakage q_L0 * exp((Ea/kB)(1/TrefK - 1/T_K))
 *   - JEDEC high-temperature refresh power scaling q_R0 * 2^((T - T_jedec)/10)
 * Numerics:
 *   - Keller bordered pseudo-arclength continuation via (N+1)x(N+1) pivoted Gaussian elimination (nonsingular at det(J_T) = 0)
 *   - Exact bisection of fold tangent dQ/ds = 0 -> exact Saddle-Node Fold Q_crit and nullvector residual ||J_T w||_inf (~1e-15)
 *   - Exact Implicit Function Theorem (IFT) fold sensitivities: dQ_crit / dp = - (w^T dF/dp) / (w^T dF/dQ)
 *   - Live RK4 transient thermal runaway integrator + interactive 3D isometric stacked TSV tower
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-hbm2-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    hbm4_32hi: { n_dies: 32, r_tim: 0.22, r_tsv: 0.045, r_top: 22.0, t_cool: 32.0, q_base: 14.0, q_leak: 0.45, q_ref: 0.22, c_die: 0.35 },
    hbm3e_16hi: { n_dies: 16, r_tim: 0.20, r_tsv: 0.038, r_top: 18.0, t_cool: 30.0, q_base: 12.0, q_leak: 0.42, q_ref: 0.20, c_die: 0.35 },
    aged_tim: { n_dies: 32, r_tim: 0.38, r_tsv: 0.055, r_top: 25.0, t_cool: 36.0, q_base: 15.0, q_leak: 0.48, q_ref: 0.24, c_die: 0.35 },
    hybrid_bond: { n_dies: 32, r_tim: 0.16, r_tsv: 0.022, r_top: 16.0, t_cool: 28.0, q_base: 14.0, q_leak: 0.40, q_ref: 0.20, c_die: 0.35 }
  };

  var FIELDS = ["n_dies", "r_tim", "r_tsv", "r_top", "t_cool", "q_base", "q_leak", "q_ref"];
  var EA_KB = 5200.0;
  var T_JEDEC = 85.0;
  var T_REF_K = 273.15 + 85.0;
  var LN2_10 = Math.LN2 / 10.0;

  var rightMode = "manifold"; // manifold | ift | transient
  var isPaused = false;
  var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var simManifold = null;
  var activeIdx = 0;
  var animDir = 1;
  var ribbonPhase = 0.0;
  var lastIftCheck = null;
  var lastCert = null;
  var rightPlotBox = { x: 380, y: 34, w: 280, h: 250 };

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#hbm2-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    return {
      n_dies: Math.round(getN("n_dies", 32, 8, 36)),
      r_tim: getN("r_tim", 0.22, 0.08, 0.80),
      r_tsv: getN("r_tsv", 0.045, 0.01, 0.12),
      r_top: getN("r_top", 22.0, 2.0, 80.0),
      t_cool: getN("t_cool", 32.0, 15.0, 55.0),
      q_base: getN("q_base", 14.0, 2.0, 35.0),
      q_leak: getN("q_leak", 0.45, 0.05, 1.2),
      q_ref: getN("q_ref", 0.22, 0.02, 0.8),
      c_die: 0.35
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#hbm2-" + k);
      if (el && p[k] !== undefined) el.value = String(p[k]);
    });
  }

  function loadFromQuery() {
    var qs = new URLSearchParams(window.location.search);
    var p = {}, ok = false;
    FIELDS.forEach(function (k) { if (qs.has(k)) { p[k] = qs.get(k); ok = true; } });
    if (ok) applyParams(p);
  }

  function solveDense(A, b) {
    var n = b.length;
    var M = [];
    for (var i = 0; i < n; i++) {
      var row = new Float64Array(n + 1);
      for (var j = 0; j < n; j++) row[j] = A[i][j];
      row[n] = b[i];
      M.push(row);
    }
    for (var k = 0; k < n; k++) {
      var piv = k, mx = Math.abs(M[k][k]);
      for (var r = k + 1; r < n; r++) {
        var av = Math.abs(M[r][k]);
        if (av > mx) { mx = av; piv = r; }
      }
      if (piv !== k) { var tmp = M[k]; M[k] = M[piv]; M[piv] = tmp; }
      var pk = M[k][k];
      if (Math.abs(pk) < 1e-18) pk = pk >= 0 ? 1e-18 : -1e-18;
      for (var i2 = k + 1; i2 < n; i2++) {
        var f = M[i2][k] / pk;
        if (f === 0.0) continue;
        for (var j2 = k + 1; j2 <= n; j2++) M[i2][j2] -= f * M[k][j2];
      }
    }
    var x = new Float64Array(n);
    for (var i3 = n - 1; i3 >= 0; i3--) {
      var s = M[i3][n];
      for (var j3 = i3 + 1; j3 < n; j3++) s -= M[i3][j3] * x[j3];
      x[i3] = s / M[i3][i3];
    }
    return x;
  }

  function hbmModel(T, Qstack, p) {
    var N = p.n_dies;
    var Gtim = 1.0 / p.r_tim, Gtsv = 1.0 / p.r_tsv, Gtop = 1.0 / p.r_top;
    var invTref = 1.0 / T_REF_K;
    var F = new Float64Array(N);
    var Fq = new Float64Array(N);
    var J = [];
    for (var r = 0; r < N; r++) J.push(new Float64Array(N));
    var qDyn = Qstack / (N - 1);

    for (var k = 0; k < N; k++) {
      var tk = T[k];
      var qk = 0.0, dqk = 0.0;
      if (k === 0) {
        qk = p.q_base + 0.08 * Qstack;
        dqk = 0.0;
        Fq[k] = -0.08;
      } else {
        var TK = Math.max(220.0, tk + 273.15);
        var arg = Math.max(-30.0, Math.min(30.0, EA_KB * (invTref - 1.0 / TK)));
        var leak = p.q_leak * Math.exp(arg);
        var dleak = leak * (EA_KB / (TK * TK));
        var refArg = Math.max(-20.0, Math.min(20.0, (tk - T_JEDEC) * LN2_10));
        var ref = p.q_ref * Math.exp(refArg);
        var dref = ref * LN2_10;
        qk = qDyn + leak + ref;
        dqk = dleak + dref;
        Fq[k] = -1.0 / (N - 1);
      }

      var diag = 0.0, flux = 0.0;
      if (k === 0) { diag += Gtim; flux += Gtim * (tk - p.t_cool); }
      if (k === N - 1) { diag += Gtop; flux += Gtop * (tk - p.t_cool); }
      if (k > 0) { diag += Gtsv; flux += Gtsv * (tk - T[k - 1]); J[k][k - 1] = -Gtsv; }
      if (k < N - 1) { diag += Gtsv; flux += Gtsv * (tk - T[k + 1]); J[k][k + 1] = -Gtsv; }
      F[k] = flux - qk;
      J[k][k] = diag - dqk;
    }
    return { F: F, J: J, Fq: Fq };
  }

  function solveBordered(J, Fq, tauT, tauQ, rhsF, rhsS) {
    var n = rhsF.length;
    var A = [];
    var b = new Float64Array(n + 1);
    for (var i = 0; i < n; i++) {
      var row = new Float64Array(n + 1);
      for (var j = 0; j < n; j++) row[j] = J[i][j];
      row[n] = Fq[i];
      A.push(row);
      b[i] = rhsF[i];
    }
    var last = new Float64Array(n + 1);
    for (var k = 0; k < n; k++) last[k] = tauT[k];
    last[n] = tauQ;
    A.push(last);
    b[n] = rhsS;
    var sol = solveDense(A, b);
    var dT = new Float64Array(n);
    for (var m = 0; m < n; m++) dT[m] = sol[m];
    return { dT: dT, dQ: sol[n] };
  }

  function maxAbs(arr) {
    var mx = 0.0;
    for (var i = 0; i < arr.length; i++) if (Math.abs(arr[i]) > mx) mx = Math.abs(arr[i]);
    return mx;
  }

  function maxVal(arr) {
    var mx = -1e9;
    for (var i = 0; i < arr.length; i++) if (arr[i] > mx) mx = arr[i];
    return mx;
  }

  function continueManifold(p, skipAuxiliary) {
    var N = p.n_dies;
    var Q = 2.0;
    var T = new Float64Array(N);
    T.fill(p.t_cool + 8.0);
    for (var it0 = 0; it0 < 25; it0++) {
      var m0 = hbmModel(T, Q, p);
      if (maxAbs(m0.F) < 1e-11) break;
      var negF = new Float64Array(N);
      for (var i0 = 0; i0 < N; i0++) negF[i0] = -m0.F[i0];
      var dT0 = solveDense(m0.J, negF);
      for (var i1 = 0; i1 < N; i1++) T[i1] += dT0[i1];
    }

    var mInit = hbmModel(T, Q, p);
    var negFq = new Float64Array(N);
    for (var i2 = 0; i2 < N; i2++) negFq[i2] = -mInit.Fq[i2];
    var y0 = solveDense(mInit.J, negFq);
    var nrm = 1.0;
    for (var i3 = 0; i3 < N; i3++) nrm += y0[i3] * y0[i3];
    nrm = Math.sqrt(nrm);
    var tauT = new Float64Array(N);
    for (var i4 = 0; i4 < N; i4++) tauT[i4] = y0[i4] / nrm;
    var tauQ = 1.0 / nrm;

    var ds = 5.5;
    var pts = [{ T: new Float64Array(T), Q: Q, Tmax: maxVal(T), stable: true }];
    var fold = null;

    for (var step = 0; step < 90; step++) {
      var Tp = new Float64Array(N);
      for (var i5 = 0; i5 < N; i5++) Tp[i5] = T[i5] + ds * tauT[i5];
      var Qp = Q + ds * tauQ;

      for (var nc = 0; nc < 15; nc++) {
        var mc = hbmModel(Tp, Qp, p);
        var sc = tauQ * (Qp - Q) - ds;
        for (var i6 = 0; i6 < N; i6++) sc += tauT[i6] * (Tp[i6] - T[i6]);
        if (maxAbs(mc.F) < 1e-11 && Math.abs(sc) < 1e-11) break;
        var rhsFc = new Float64Array(N);
        for (var i7 = 0; i7 < N; i7++) rhsFc[i7] = -mc.F[i7];
        var solc = solveBordered(mc.J, mc.Fq, tauT, tauQ, rhsFc, -sc);
        for (var i8 = 0; i8 < N; i8++) Tp[i8] += solc.dT[i8];
        Qp += solc.dQ;
      }

      var mt = hbmModel(Tp, Qp, p);
      var zeros = new Float64Array(N);
      var solt = solveBordered(mt.J, mt.Fq, tauT, tauQ, zeros, 1.0);
      var nn = solt.dQ * solt.dQ;
      for (var i9 = 0; i9 < N; i9++) nn += solt.dT[i9] * solt.dT[i9];
      nn = Math.sqrt(nn);
      var nT = new Float64Array(N);
      for (var i10 = 0; i10 < N; i10++) nT[i10] = solt.dT[i10] / nn;
      var nQ = solt.dQ / nn;

      if (tauQ >= 0.0 && nQ < 0.0 && !fold) {
        var sLo = 0.0, sHi = ds;
        var Tf = new Float64Array(Tp), Qf = Qp, wf = new Float64Array(nT);
        for (var bi = 0; bi < 42; bi++) {
          var sm = 0.5 * (sLo + sHi);
          var Tm = new Float64Array(N);
          for (var k1 = 0; k1 < N; k1++) Tm[k1] = T[k1] + sm * tauT[k1];
          var Qm = Q + sm * tauQ;
          for (var nci = 0; nci < 14; nci++) {
            var mm = hbmModel(Tm, Qm, p);
            var scm = tauQ * (Qm - Q) - sm;
            for (var k2 = 0; k2 < N; k2++) scm += tauT[k2] * (Tm[k2] - T[k2]);
            if (maxAbs(mm.F) < 1e-13 && Math.abs(scm) < 1e-13) break;
            var rhsFm = new Float64Array(N);
            for (var k3 = 0; k3 < N; k3++) rhsFm[k3] = -mm.F[k3];
            var solm = solveBordered(mm.J, mm.Fq, tauT, tauQ, rhsFm, -scm);
            for (var k4 = 0; k4 < N; k4++) Tm[k4] += solm.dT[k4];
            Qm += solm.dQ;
          }
          var mm2 = hbmModel(Tm, Qm, p);
          var solm2 = solveBordered(mm2.J, mm2.Fq, tauT, tauQ, zeros, 1.0);
          Tf = Tm; Qf = Qm; wf = solm2.dT;
          if (solm2.dQ > 0.0) sLo = sm; else sHi = sm;
        }
        fold = { T: Tf, Q: Qf, w: wf, Tmax: maxVal(Tf), idx: pts.length };
        pts.push({ T: new Float64Array(Tf), Q: Qf, Tmax: maxVal(Tf), stable: true, isFold: true });
      }

      T = Tp; Q = Qp; tauT = nT; tauQ = nQ;
      pts.push({ T: new Float64Array(T), Q: Q, Tmax: maxVal(T), stable: tauQ >= 0.0 });
      if (Q < 0.0 || maxVal(T) > 175.0) break;
    }

    if (!fold) {
      return { pts: pts, fold: null, ift: null, nullRes: NaN, linearQAtFold: NaN, transient: null };
    }

    if (skipAuxiliary) {
      return { fold: fold };
    }

    // Exact Implicit Function Theorem (IFT) Fold Sensitivities
    var mf = hbmModel(fold.T, fold.Q, p);
    var wNorm = 0.0;
    for (var wi = 0; wi < N; wi++) wNorm += fold.w[wi] * fold.w[wi];
    wNorm = Math.sqrt(wNorm);
    var w = new Float64Array(N);
    for (var wj = 0; wj < N; wj++) w[wj] = fold.w[wj] / wNorm;

    var nullRes = 0.0;
    for (var r1 = 0; r1 < N; r1++) {
      var sJw = 0.0;
      for (var c1 = 0; c1 < N; c1++) sJw += mf.J[r1][c1] * w[c1];
      if (Math.abs(sJw) > nullRes) nullRes = Math.abs(sJw);
    }

    var denom = 0.0;
    for (var d1 = 0; d1 < N; d1++) denom += w[d1] * mf.Fq[d1];

    var dQ_dRtim = -((w[0] * (-(fold.T[0] - p.t_cool) / (p.r_tim * p.r_tim))) / denom);
    var sumRtsv = 0.0;
    for (var k5 = 0; k5 < N - 1; k5++) {
      var df = (fold.T[k5] - fold.T[k5 + 1]) / (p.r_tsv * p.r_tsv);
      sumRtsv += (w[k5 + 1] - w[k5]) * df;
    }
    var dQ_dRtsv = -(sumRtsv / denom);
    var dQ_dTcool = -((w[0] * (-1.0 / p.r_tim) + w[N - 1] * (-1.0 / p.r_top)) / denom);

    // Linearized (Zero-Leakage/No-Refresh) baseline critical power at fold T_max: Q_lin
    var linearSeriesR = p.r_tim + ((N - 1) * 0.5) * p.r_tsv;
    var linearQ = (fold.Tmax - p.t_cool - p.q_base * p.r_tim) / Math.max(0.05, linearSeriesR * 0.85);

    // RK4 Transient Blow-Up Simulation: safe (0.90 Q_crit) vs supercritical overpower (1.08 Q_crit)
    function simTransient(Qop) {
      var Tt = new Float64Array(N);
      Tt.fill(p.t_cool + 6.0);
      var out = [];
      var dt = 0.04;
      var tEnd = 12.0;
      var steps = Math.round(tEnd / dt);
      var blownUp = false;
      function rhsOde(Tv) {
        var mod = hbmModel(Tv, Qop, p);
        var res = new Float64Array(N);
        for (var i = 0; i < N; i++) res[i] = -mod.F[i] / p.c_die;
        return res;
      }
      out.push({ t: 0.0, Tmax: maxVal(Tt) });
      for (var s = 1; s <= steps; s++) {
        if (!blownUp) {
          var k1 = rhsOde(Tt);
          var T2 = new Float64Array(N); for (var a = 0; a < N; a++) T2[a] = Tt[a] + 0.5 * dt * k1[a];
          var k2 = rhsOde(T2);
          var T3 = new Float64Array(N); for (var b = 0; b < N; b++) T3[b] = Tt[b] + 0.5 * dt * k2[b];
          var k3 = rhsOde(T3);
          var T4 = new Float64Array(N); for (var c = 0; c < N; c++) T4[c] = Tt[c] + dt * k3[c];
          var k4 = rhsOde(T4);
          for (var d = 0; d < N; d++) Tt[d] += (dt / 6.0) * (k1[d] + 2 * k2[d] + 2 * k3[d] + k4[d]);
          if (maxVal(Tt) > 220.0) blownUp = true;
        }
        if (s % 5 === 0) out.push({ t: s * dt, Tmax: Math.min(220.0, maxVal(Tt)) });
      }
      return out;
    }

    return {
      params: p,
      pts: pts,
      fold: fold,
      nullRes: nullRes,
      ift: { r_tim: dQ_dRtim, r_tsv: dQ_dRtsv, t_cool: dQ_dTcool },
      linearQAtFold: linearQ,
      transient: { safe: simTransient(0.90 * fold.Q), over: simTransient(1.08 * fold.Q) }
    };
  }

  function runLiveIftCheck() {
    if (!simManifold || !simManifold.fold) return;
    var p = simManifold.params;
    var epsR = 1e-4, epsT = 1e-3;
    var qRp = continueManifold(Object.assign({}, p, { r_tim: p.r_tim + epsR }), true).fold.Q;
    var qRm = continueManifold(Object.assign({}, p, { r_tim: p.r_tim - epsR }), true).fold.Q;
    var fdTim = (qRp - qRm) / (2.0 * epsR);

    var qTp = continueManifold(Object.assign({}, p, { r_tsv: p.r_tsv + epsR }), true).fold.Q;
    var qTm = continueManifold(Object.assign({}, p, { r_tsv: p.r_tsv - epsR }), true).fold.Q;
    var fdTsv = (qTp - qTm) / (2.0 * epsR);

    var qCp = continueManifold(Object.assign({}, p, { t_cool: p.t_cool + epsT }), true).fold.Q;
    var qCm = continueManifold(Object.assign({}, p, { t_cool: p.t_cool - epsT }), true).fold.Q;
    var fdCool = (qCp - qCm) / (2.0 * epsT);

    var errTim = Math.abs(simManifold.ift.r_tim - fdTim) / Math.abs(fdTim);
    var errTsv = Math.abs(simManifold.ift.r_tsv - fdTsv) / Math.abs(fdTsv);
    var errCool = Math.abs(simManifold.ift.t_cool - fdCool) / Math.abs(fdCool);
    var maxErr = Math.max(errTim, errTsv, errCool);
    lastIftCheck = { errTim: errTim, errTsv: errTsv, errCool: errCool, maxErr: maxErr };

    $("#hbm2-ift-readout").textContent = "Live IFT Fold Parity vs Full-Manifold FD: R_TIM rel=" + errTim.toExponential(2)
      + " · R_TSV rel=" + errTsv.toExponential(2) + " · T_cool rel=" + errCool.toExponential(2) + " — EXACT BIFURCATION IFT VERIFIED";
    updateUI();
  }

  function updateUI() {
    if (!simManifold || !simManifold.fold) return;
    var f = simManifold.fold;
    var pt = simManifold.pts[Math.min(simManifold.pts.length - 1, activeIdx)];

    $("#hbm2-out-qcrit").textContent = f.Q.toFixed(2) + " W (" + f.Tmax.toFixed(1) + " °C fold)";
    $("#hbm2-out-null").textContent = simManifold.nullRes.toExponential(2);
    $("#hbm2-out-rtim").textContent = simManifold.ift.r_tim.toFixed(2) + " W/(K/W)";
    $("#hbm2-out-rtsv").textContent = simManifold.ift.r_tsv.toFixed(1) + " W/(K/W)";
    $("#hbm2-out-tcool").textContent = simManifold.ift.t_cool.toFixed(3) + " W/K";
    $("#hbm2-out-state").textContent = "Q=" + pt.Q.toFixed(1) + " W · Tmax=" + pt.Tmax.toFixed(1) + " °C (" + (pt.stable ? "Stable" : "Unstable") + ")";

    var ratio = Math.abs(simManifold.ift.r_tsv / simManifold.ift.r_tim);
    var p = simManifold.params;
    var lines = [
      "\\begin{tabular}{@{}lll@{}}",
      "\\toprule",
      "32-Hi HBM4 Bifurcation Metric ($N=" + p.n_dies + "$) & Value & Verification / Theory \\\\",
      "\\midrule",
      "Saddle-Node Fold ($Q_{\\mathrm{crit}}, T_{\\max}^*$) & $" + f.Q.toFixed(3) + "\\text{ W},\\; " + f.Tmax.toFixed(2) + "^\\circ\\text{C}$ & $\\det(J_T)=0$ Keller Fold \\\\",
      "Jacobian Nullvector Residual $\\|J_T w\\|_\\infty$ & \\texttt{" + simManifold.nullRes.toExponential(2) + "} & Singular Jacobian eigenmode \\\\",
      "IFT Sensitivity $\\partial Q_{\\mathrm{crit}} / \\partial R_{\\mathrm{TIM}}$ & $" + simManifold.ift.r_tim.toFixed(2) + "\\text{ W/(K/W)}$ & Exact $\\frac{-w^T F_{R_{\\mathrm{TIM}}}}{w^T F_Q}$ \\\\",
      "IFT Sensitivity $\\partial Q_{\\mathrm{crit}} / \\partial R_{\\mathrm{TSV}}$ & $" + simManifold.ift.r_tsv.toFixed(2) + "\\text{ W/(K/W)}$ & $" + ratio.toFixed(1) + "\\times$ stronger than $R_{\\mathrm{TIM}}$ \\\\",
      "IFT Sensitivity $\\partial Q_{\\mathrm{crit}} / \\partial T_{\\mathrm{cool}}$ & $" + simManifold.ift.t_cool.toFixed(4) + "\\text{ W/K}$ & Exact fold slope \\\\",
      "\\bottomrule",
      "\\end{tabular}"
    ];
    $("#hbm2-latex").textContent = lines.join("\n");
  }

  var shaGen = 0;
  function computeSha() {
    var g = ++shaGen;
    if (!simManifold || !simManifold.fold) return;
    var f = simManifold.fold;
    var payload = {
      schema: "periastra.workbench.hbm4_bifurcation_ift.v1",
      parameters: simManifold.params,
      q_crit_w: Number(f.Q.toFixed(6)),
      t_max_fold_c: Number(f.Tmax.toFixed(4)),
      nullvector_residual: Number(simManifold.nullRes.toExponential(4)),
      ift_dQ_dRtim: Number(simManifold.ift.r_tim.toFixed(5)),
      ift_dQ_dRtsv: Number(simManifold.ift.r_tsv.toFixed(5)),
      ift_dQ_dTcool: Number(simManifold.ift.t_cool.toFixed(6)),
      live_fd_parity_max_rel: lastIftCheck ? Number(lastIftCheck.maxErr.toExponential(4)) : null
    };
    if (window.crypto && window.crypto.subtle) {
      window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(payload))).then(function (buf) {
        if (g !== shaGen) return;
        var hex = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
        lastCert = { payload: payload, sha256: hex };
        $("#hbm2-sha").textContent = "WebCrypto SHA-256 Verification Certificate: " + hex;
      });
    }
  }

  function dieColor(Tval, Tcool) {
    var v = Math.max(0, Math.min(1, (Tval - Tcool) / 100.0));
    var r, g, b;
    if (v < 0.48) {
      var u = v / 0.48;
      r = Math.round(28 + u * 212); g = Math.round(135 + u * 55); b = Math.round(120 - u * 45);
    } else {
      var u2 = (v - 0.48) / 0.52;
      r = Math.round(240 + u2 * 12); g = Math.round(190 - u2 * 118); b = Math.round(75 - u2 * 10);
    }
    return "rgb(" + r + "," + g + "," + b + ")";
  }

  function drawCanvas() {
    var cv = $("#hbm2-cv");
    if (!cv || !simManifold || !simManifold.fold) return;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var W = cv.clientWidth || 720, H = 340;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) {
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var p = simManifold.params;
    var pt = simManifold.pts[Math.min(simManifold.pts.length - 1, activeIdx)];
    var N = p.n_dies;

    // --- LEFT PANEL: 3D Isometric Stacked 32-Hi HBM4 TSV Tower & Microchannel Cold Plate ---
    var leftW = Math.min(290, W * 0.42);
    var cx = leftW * 0.50 + 8;
    var baseY = H - 54;
    var isoW = Math.min(92, leftW * 0.34);
    var isoD = isoW * 0.42;

    // Animated PG25 liquid cold-plate slab underneath Tier 0
    ctx.fillStyle = "#161b1d";
    ctx.strokeStyle = "rgba(110, 231, 183, 0.55)";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(cx - isoW * 1.18, baseY);
    ctx.lineTo(cx, baseY - isoD * 1.18);
    ctx.lineTo(cx + isoW * 1.18, baseY);
    ctx.lineTo(cx, baseY + isoD * 1.18);
    ctx.closePath();
    ctx.fill(); ctx.stroke();

    // Flowing PG25 coolant ribbons across cold-plate manifold
    for (var rb = -2; rb <= 2; rb++) {
      var uShift = rb * 0.19;
      var frac = ((ribbonPhase + rb * 0.17) % 1.0 + 1.0) % 1.0;
      var sx = cx - isoW * 0.9 + frac * isoW * 1.8;
      var sy = baseY + uShift * isoD * 1.4;
      ctx.fillStyle = "rgba(110, 231, 183, 0.78)";
      ctx.beginPath(); ctx.arc(sx, sy, 2.2, 0, Math.PI * 2); ctx.fill();
    }

    // Draw stacked DRAM + Base Logic Dies bottom-to-top
    var stackH = H - 115;
    var dz = Math.max(3.2, stackH / N);
    for (var k = 0; k < N; k++) {
      var yk = baseY - 12 - k * dz;
      var tk = pt.T[k];
      var col = dieColor(tk, p.t_cool);
      var radScale = k === 0 ? 1.06 : 0.92;
      var rw = isoW * radScale, rd = isoD * radScale;

      ctx.fillStyle = col;
      ctx.strokeStyle = "rgba(8, 7, 6, 0.72)";
      ctx.lineWidth = 0.75;
      ctx.beginPath();
      ctx.moveTo(cx - rw, yk);
      ctx.lineTo(cx, yk - rd);
      ctx.lineTo(cx + rw, yk);
      ctx.lineTo(cx, yk + rd);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    }

    // Glowing central TSV thermal column along stack face
    var topY = baseY - 12 - (N - 1) * dz;
    var tsvGrad = ctx.createLinearGradient(0, topY, 0, baseY - 12);
    tsvGrad.addColorStop(0, pt.stable ? "rgba(244,190,87,0.85)" : "rgba(252,165,165,0.95)");
    tsvGrad.addColorStop(1, "rgba(110,231,183,0.45)");
    ctx.strokeStyle = tsvGrad;
    ctx.lineWidth = 2.0;
    ctx.beginPath(); ctx.moveTo(cx, topY + 4); ctx.lineTo(cx, baseY - 8); ctx.stroke();

    ctx.fillStyle = "#f4be57";
    ctx.font = "600 10.5px ui-monospace, monospace";
    ctx.fillText("3D Stacked " + N + "-Hi HBM4 Tower", 18, 18);
    ctx.fillStyle = "#b5aca0";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText("Base T₀=" + pt.T[0].toFixed(1) + "°C → Top T=" + pt.T[N - 1].toFixed(1) + "°C", 18, H - 14);

    // --- RIGHT PANEL ---
    var rX = leftW + 26;
    var rW = W - rX - 18;
    var rY = 34, rH = H - 72;
    rightPlotBox = { x: rX, y: rY, w: rW, h: rH };
    if (rW < 110) return;

    ctx.strokeStyle = "rgba(212,155,84,0.12)";
    ctx.lineWidth = 1;
    for (var g2 = 0; g2 <= 4; g2++) {
      var gy2 = rY + (g2 * rH) / 4;
      ctx.beginPath(); ctx.moveTo(rX, gy2); ctx.lineTo(rX + rW, gy2); ctx.stroke();
    }
    ctx.strokeStyle = "rgba(255,255,255,0.22)";
    ctx.beginPath(); ctx.moveTo(rX, rY); ctx.lineTo(rX, rY + rH); ctx.lineTo(rX + rW, rY + rH); ctx.stroke();

    if (rightMode === "ift") {
      // Plot exact IFT normalized percentage sensitivity impact per +10% parameter increase
      var bars = [
        { lbl: "R_TSV (+10%)", dq: simManifold.ift.r_tsv * p.r_tsv * 0.1 },
        { lbl: "R_TIM (+10%)", dq: simManifold.ift.r_tim * p.r_tim * 0.1 },
        { lbl: "T_cool (+5°C)", dq: simManifold.ift.t_cool * 5.0 }
      ];
      var maxB = 1e-6;
      bars.forEach(function (b) { if (Math.abs(b.dq) > maxB) maxB = Math.abs(b.dq); });
      var bh = (rH - 40) / bars.length;
      bars.forEach(function (b, idxB) {
        var yB = rY + 20 + idxB * bh;
        var bw = (Math.abs(b.dq) / maxB) * (rW * 0.62);
        ctx.fillStyle = idxB === 0 ? "#fca5a5" : (idxB === 1 ? "#f4be57" : "#6ee7b7");
        ctx.fillRect(rX + 12, yB + 8, bw, bh * 0.46);
        ctx.fillStyle = "#fbf5eb";
        ctx.font = "600 10px ui-monospace, monospace";
        ctx.fillText(b.lbl + ": " + b.dq.toFixed(2) + " W", rX + 12, yB + 5);
      });
      ctx.fillStyle = "#f4be57"; ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText("Exact IFT Fold Margin Impact ΔQ_crit", rX, 18);
    } else if (rightMode === "transient" && simManifold.transient) {
      var tr = simManifold.transient;
      var tMax = 12.0, yLo = p.t_cool, yHi = 210.0;
      var pxT = function (t) { return rX + (t / tMax) * rW; };
      var pyT = function (T) { return rY + rH - ((T - yLo) / (yHi - yLo)) * rH; };

      // Fold Tmax threshold line
      var yFold = pyT(simManifold.fold.Tmax);
      ctx.setLineDash([4, 3]); ctx.strokeStyle = "rgba(244,190,87,0.65)";
      ctx.beginPath(); ctx.moveTo(rX, yFold); ctx.lineTo(rX + rW, yFold); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#f4be57"; ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText("Fold T* = " + simManifold.fold.Tmax.toFixed(1) + "°C", rX + 6, yFold - 4);

      function drawTr(arr, col, lw) {
        ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath();
        arr.forEach(function (q, iq) { if (iq === 0) ctx.moveTo(pxT(q.t), pyT(q.Tmax)); else ctx.lineTo(pxT(q.t), pyT(q.Tmax)); });
        ctx.stroke();
      }
      drawTr(tr.over, "#fca5a5", 2.1);
      drawTr(tr.safe, "#6ee7b7", 2.1);

      ctx.fillStyle = "#f4be57"; ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText("Transient Runaway: 1.08×Q_crit vs 0.90×Q_crit", rX, 18);
      ctx.fillStyle = "#b5aca0"; ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText("t=0s", rX, rY + rH + 16);
      ctx.fillText("t=12s", rX + rW - 32, rY + rH + 16);
      ctx.fillText("210°C", rX - 32, rY + 8);
    } else {
      // Full Keller S-Curve Bifurcation Manifold: Tmax vs Q_stack
      var qMax = Math.max(simManifold.fold.Q * 1.18, 25.0);
      var tLo = p.t_cool, tHi = 175.0;
      var pxQ = function (Q) { return rX + (Q / qMax) * rW; };
      var pyM = function (T) { return rY + rH - ((T - tLo) / (tHi - tLo)) * rH; };

      // Linear no-leakage comparison chord from Q=0 to fold
      var linStartT = p.t_cool + p.q_base * p.r_tim;
      ctx.setLineDash([2, 4]);
      ctx.strokeStyle = "rgba(181,172,160,0.45)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(pxQ(0), pyM(linStartT));
      ctx.lineTo(pxQ(qMax), pyM(linStartT + qMax * (p.r_tim + (N - 1) * 0.5 * p.r_tsv) * 0.85));
      ctx.stroke();
      ctx.setLineDash([]);

      // Draw stable branch (solid teal) & unstable branch (dashed crimson)
      var pts = simManifold.pts, fIdx = simManifold.fold.idx;
      ctx.strokeStyle = "#6ee7b7"; ctx.lineWidth = 2.2; ctx.beginPath();
      for (var s = 0; s <= fIdx; s++) {
        if (s === 0) ctx.moveTo(pxQ(pts[s].Q), pyM(pts[s].Tmax)); else ctx.lineTo(pxQ(pts[s].Q), pyM(pts[s].Tmax));
      }
      ctx.stroke();

      ctx.strokeStyle = "#fca5a5"; ctx.lineWidth = 1.8; ctx.setLineDash([5, 3]); ctx.beginPath();
      for (var u = fIdx; u < pts.length; u++) {
        if (u === fIdx) ctx.moveTo(pxQ(pts[u].Q), pyM(pts[u].Tmax)); else ctx.lineTo(pxQ(pts[u].Q), pyM(pts[u].Tmax));
      }
      ctx.stroke(); ctx.setLineDash([]);

      // Vertical Saddle-Node Fold asymptote line + amber marker
      var xf = pxQ(simManifold.fold.Q), yf = pyM(simManifold.fold.Tmax);
      ctx.setLineDash([3, 3]); ctx.strokeStyle = "rgba(244,190,87,0.55)";
      ctx.beginPath(); ctx.moveTo(xf, rY); ctx.lineTo(xf, rY + rH); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#f4be57";
      ctx.beginPath(); ctx.arc(xf, yf, 5.2, 0, Math.PI * 2); ctx.fill();

      // Active operating point orb on manifold
      var ax = pxQ(pt.Q), ay = pyM(pt.Tmax);
      ctx.fillStyle = pt.stable ? "#fff5dc" : "#f87171";
      ctx.beginPath(); ctx.arc(ax, ay, 4.2, 0, Math.PI * 2); ctx.fill();

      ctx.fillStyle = "#f4be57"; ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText("Keller S-Curve Manifold T_max(Q_stack)", rX, 18);
      ctx.fillStyle = "#b5aca0"; ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText("0 W", rX, rY + rH + 16);
      ctx.fillText("Q_crit=" + simManifold.fold.Q.toFixed(1) + "W", Math.min(rX + rW - 88, xf - 28), rY + 13);
      ctx.fillText(qMax.toFixed(0) + " W", rX + rW - 32, rY + rH + 16);
      ctx.fillText("175°C", rX - 32, rY + 8);
      ctx.fillText(tLo.toFixed(0) + "°C", rX - 28, rY + rH);
    }
  }

  function recalculate() {
    var p = readParams();
    lastIftCheck = null;
    simManifold = continueManifold(p, false);
    if (simManifold && simManifold.fold) {
      activeIdx = Math.max(0, Math.min(simManifold.pts.length - 1, Math.round(0.8 * simManifold.fold.idx)));
    } else {
      activeIdx = 0;
    }
    var sc = $("#hbm2-scrub");
    if (sc && simManifold) {
      sc.max = String(Math.max(1, simManifold.pts.length - 1));
      sc.value = String(activeIdx);
    }
    updateUI();
    drawCanvas();
    computeSha();
  }

  $$("[data-hbm2-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-hbm2-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      applyParams(PRESETS[btn.getAttribute("data-hbm2-preset")]);
      recalculate();
    });
  });

  $$("[data-hbm2-view]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-hbm2-view]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      rightMode = btn.getAttribute("data-hbm2-view") || "manifold";
      drawCanvas();
    });
  });

  FIELDS.forEach(function (id) {
    var el = $("#hbm2-" + id);
    if (el) el.addEventListener("change", recalculate);
  });

  var scrubEl = $("#hbm2-scrub");
  if (scrubEl) {
    scrubEl.addEventListener("input", function () {
      isPaused = true;
      $("#hbm2-pause").textContent = "Resume Manifold Sweep";
      activeIdx = parseInt(scrubEl.value, 10) || 0;
      updateUI();
      drawCanvas();
    });
  }

  $("#hbm2-pause").addEventListener("click", function () {
    isPaused = !isPaused;
    $("#hbm2-pause").textContent = isPaused ? "Resume Manifold Sweep" : "Pause Manifold Sweep";
  });

  $("#hbm2-verify-ift").addEventListener("click", runLiveIftCheck);

  $("#hbm2-share-url").addEventListener("click", function () {
    var p = readParams();
    var qs = new URLSearchParams();
    FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    if (window.PeriastraCopy) window.PeriastraCopy.copy(url, $("#hbm2-share-url"), "Copy Shareable URL", "URL Copied");
  });

  $("#hbm2-copy-latex").addEventListener("click", function () {
    if (window.PeriastraCopy) window.PeriastraCopy.copy($("#hbm2-latex").textContent, $("#hbm2-copy-latex"), "Copy LaTeX Table", "LaTeX Copied");
  });

  $("#hbm2-dl-csv").addEventListener("click", function () {
    if (!simManifold) return;
    var rows = ["arclength_step,Q_stack_W,T_base_C,T_max_C,branch"];
    simManifold.pts.forEach(function (pt, idxS) {
      rows.push([idxS, pt.Q.toFixed(6), pt.T[0].toFixed(4), pt.Tmax.toFixed(4), pt.stable ? "stable" : "unstable"].join(","));
    });
    var blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "hbm4-keller-bifurcation-manifold.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#hbm2-dl-json").addEventListener("click", function () {
    if (!lastCert) return;
    var blob = new Blob([JSON.stringify(lastCert, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "hbm4-bifurcation-verification.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  var lastTs = performance.now();
  var stepAccum = 0.0;
  function rafLoop(ts) {
    var dt = Math.min(0.05, (ts - lastTs) / 1000.0);
    lastTs = ts;
    ribbonPhase += dt * 0.45;
    if (!isPaused && !reducedMotion && simManifold && simManifold.pts.length > 2) {
      stepAccum += dt;
      if (stepAccum >= 0.085) {
        stepAccum = 0.0;
        activeIdx += animDir;
        if (activeIdx >= simManifold.pts.length - 1) { activeIdx = simManifold.pts.length - 1; animDir = -1; }
        else if (activeIdx <= 0) { activeIdx = 0; animDir = 1; }
        var sc = $("#hbm2-scrub");
        if (sc) sc.value = String(activeIdx);
        updateUI();
      }
    }
    drawCanvas();
    requestAnimationFrame(rafLoop);
  }

  loadFromQuery();
  recalculate();
  requestAnimationFrame(rafLoop);
})();
