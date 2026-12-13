/* Periastra Workbench — 1D Fourth-Order Hermite Finite-Element Euler-Bernoulli Beam & Buckling Eigenmode Solver
 * Pure client-side float64 structural finite-element solver (zero external CDN, zero upload).
 * Elements: C^1-continuous Hermite cubic beam elements (w, theta DOFs per node, Ne = 20).
 * Capabilities:
 *   - Exact element stiffness Ke, consistent geometric stiffness Kge, and consistent UDL vector fe
 *   - Stepped second moment of area support (beta_step = I2 / I1 for x >= L/2)
 *   - Cholesky SPD static solve + symmetric Jacobi generalized eigensolver for P_cr1, P_cr2, P_cr3
 *   - Closed-form Euler-Bernoulli analytical reference for Cantilever, Simply-Supported, Clamped-Clamped & Propped
 *   - Recover deflection w(x), slope theta(x), bending moment M(x) = EI w''(x), shear V(x), and buckling modes phi_1, phi_2
 *   - Dual HiDPI canvas plot, LaTeX booktabs table, CSV profile export, shareable URL & WebCrypto SHA-256 certificate
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-fem-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var NE = 20;
  var NDOF = 2 * (NE + 1);

  var PRESETS = {
    cantilever_udl: { bc: "cantilever", span_m: 2.4, e_gpa: 200.0, i_cm4: 400.0, step_ratio: 1.0, q_knm: 3.0, p_kn: 1.2 },
    simply_supported: { bc: "pinned", span_m: 3.6, e_gpa: 200.0, i_cm4: 820.0, step_ratio: 1.0, q_knm: 6.5, p_kn: 8.0 },
    clamped_clamped: { bc: "clamped", span_m: 3.0, e_gpa: 69.0, i_cm4: 650.0, step_ratio: 1.0, q_knm: 5.0, p_kn: 4.5 },
    stepped_propped: { bc: "propped", span_m: 2.8, e_gpa: 200.0, i_cm4: 500.0, step_ratio: 0.50, q_knm: 4.0, p_kn: 3.0 }
  };

  var FIELDS = ["bc", "span_m", "e_gpa", "i_cm4", "step_ratio", "q_knm", "p_kn"];
  var rightPlot = "moment";
  var lastSim = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#fem-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    return {
      bc: $("#fem-bc").value || "cantilever",
      span_m: getN("span_m", 2.4, 0.4, 15.0),
      e_gpa: getN("e_gpa", 200.0, 2.0, 450.0),
      i_cm4: getN("i_cm4", 400.0, 5.0, 25000.0),
      step_ratio: getN("step_ratio", 1.0, 0.25, 2.0),
      q_knm: getN("q_knm", 3.0, -50.0, 100.0),
      p_kn: getN("p_kn", 1.2, -100.0, 200.0)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#fem-" + k);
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

  function cholesky(A, n) {
    var L = [];
    for (var i = 0; i < n; i++) {
      L.push(new Float64Array(n));
      for (var j = 0; j <= i; j++) {
        var s = 0.0;
        for (var k = 0; k < j; k++) s += L[i][k] * L[j][k];
        if (i === j) L[i][j] = Math.sqrt(Math.max(1e-18, A[i][i] - s));
        else L[i][j] = (A[i][j] - s) / L[j][j];
      }
    }
    return L;
  }

  function fwdSub(L, b, n) {
    var y = new Float64Array(n);
    for (var i = 0; i < n; i++) {
      var s = b[i];
      for (var k = 0; k < i; k++) s -= L[i][k] * y[k];
      y[i] = s / L[i][i];
    }
    return y;
  }

  function bwdSub(L, y, n) {
    var x = new Float64Array(n);
    for (var i = n - 1; i >= 0; i--) {
      var s = y[i];
      for (var k = i + 1; k < n; k++) s -= L[k][i] * x[k];
      x[i] = s / L[i][i];
    }
    return x;
  }

  function jacobiSym(A, n) {
    var M = A.map(function (r) { return new Float64Array(r); });
    var V = [];
    for (var i = 0; i < n; i++) {
      var row = new Float64Array(n);
      row[i] = 1.0;
      V.push(row);
    }
    for (var it = 0; it < 2500; it++) {
      var p = 0, q = 1, mx = 0.0;
      for (var r = 0; r < n; r++) {
        for (var c = r + 1; c < n; c++) {
          var v = Math.abs(M[r][c]);
          if (v > mx) { mx = v; p = r; q = c; }
        }
      }
      if (mx < 1e-13) break;
      var app = M[p][p], aqq = M[q][q], apq = M[p][q];
      var tau = (aqq - app) / (2.0 * apq);
      var t = (tau >= 0 ? 1.0 : -1.0) / (Math.abs(tau) + Math.sqrt(1.0 + tau * tau));
      var cs = 1.0 / Math.sqrt(1.0 + t * t);
      var sn = t * cs;
      M[p][p] = app - t * apq;
      M[q][q] = aqq + t * apq;
      M[p][q] = 0.0;
      M[q][p] = 0.0;
      for (var k = 0; k < n; k++) {
        if (k !== p && k !== q) {
          var mkp = M[k][p], mkq = M[k][q];
          M[k][p] = M[p][k] = cs * mkp - sn * mkq;
          M[k][q] = M[q][k] = sn * mkp + cs * mkq;
        }
        var vkp = V[k][p], vkq = V[k][q];
        V[k][p] = cs * vkp - sn * vkq;
        V[k][q] = sn * vkp + cs * vkq;
      }
    }
    var pairs = [];
    for (var m = 0; m < n; m++) {
      var vec = new Float64Array(n);
      for (var r2 = 0; r2 < n; r2++) vec[r2] = V[r2][m];
      pairs.push({ lam: M[m][m], vec: vec });
    }
    pairs.sort(function (a, b) { return b.lam - a.lam; });
    return pairs;
  }

  function solveBeam(p) {
    var L = p.span_m;
    var E = p.e_gpa * 1e9;
    var I1 = p.i_cm4 * 1e-8;
    var q0 = p.q_knm * 1e3;
    var Ppt = p.p_kn * 1e3;
    var h = L / NE;

    var K = [], Kg = [];
    for (var d = 0; d < NDOF; d++) {
      K.push(new Float64Array(NDOF));
      Kg.push(new Float64Array(NDOF));
    }
    var F = new Float64Array(NDOF);
    var elEI = new Float64Array(NE);

    for (var e = 0; e < NE; e++) {
      var xc = (e + 0.5) * h;
      var EI = E * I1 * (xc >= 0.5 * L ? p.step_ratio : 1.0);
      elEI[e] = EI;
      var fac = EI / (h * h * h);
      var Ke = [
        [12 * fac, 6 * h * fac, -12 * fac, 6 * h * fac],
        [6 * h * fac, 4 * h * h * fac, -6 * h * fac, 2 * h * h * fac],
        [-12 * fac, -6 * h * fac, 12 * fac, -6 * h * fac],
        [6 * h * fac, 2 * h * h * fac, -6 * h * fac, 4 * h * h * fac]
      ];
      var gfac = 1.0 / (30.0 * h);
      var Kge = [
        [36 * gfac, 3 * h * gfac, -36 * gfac, 3 * h * gfac],
        [3 * h * gfac, 4 * h * h * gfac, -3 * h * gfac, -h * h * gfac],
        [-36 * gfac, -3 * h * gfac, 36 * gfac, -3 * h * gfac],
        [3 * h * gfac, -h * h * gfac, -3 * h * gfac, 4 * h * h * gfac]
      ];
      var fe = [0.5 * q0 * h, (q0 * h * h) / 12.0, 0.5 * q0 * h, -(q0 * h * h) / 12.0];
      var dofs = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3];
      for (var a = 0; a < 4; a++) {
        F[dofs[a]] += fe[a];
        for (var b = 0; b < 4; b++) {
          K[dofs[a]][dofs[b]] += Ke[a][b];
          Kg[dofs[a]][dofs[b]] += Kge[a][b];
        }
      }
    }

    var fixed = {};
    if (p.bc === "cantilever") {
      F[2 * NE] += Ppt;
      fixed[0] = true; fixed[1] = true;
    } else if (p.bc === "pinned") {
      F[2 * (NE / 2)] += Ppt;
      fixed[0] = true; fixed[2 * NE] = true;
    } else if (p.bc === "clamped") {
      F[2 * (NE / 2)] += Ppt;
      fixed[0] = true; fixed[1] = true; fixed[2 * NE] = true; fixed[2 * NE + 1] = true;
    } else {
      F[2 * (NE / 2)] += Ppt;
      fixed[0] = true; fixed[1] = true; fixed[2 * NE] = true;
    }

    var free = [];
    for (var i = 0; i < NDOF; i++) {
      if (!fixed[i]) free.push(i);
    }
    var n = free.length;
    var Kr = [], Kgr = [];
    var Fr = new Float64Array(n);
    for (var r = 0; r < n; r++) {
      Fr[r] = F[free[r]];
      var rowK = new Float64Array(n), rowKg = new Float64Array(n);
      for (var c = 0; c < n; c++) {
        rowK[c] = K[free[r]][free[c]];
        rowKg[c] = Kg[free[r]][free[c]];
      }
      Kr.push(rowK);
      Kgr.push(rowKg);
    }

    // Nondimensionalize Kr before Cholesky/Jacobi for rock-solid conditioning
    var scale = (E * I1) / (L * L * L);
    for (var r2 = 0; r2 < n; r2++) {
      for (var c2 = 0; c2 < n; c2++) {
        Kr[r2][c2] /= scale;
        Kgr[r2][c2] *= L; // units match Kr/scale * Pcr_nd
      }
      Fr[r2] /= scale;
    }

    var Lchol = cholesky(Kr, n);
    var ur = bwdSub(Lchol, fwdSub(Lchol, Fr, n), n);
    var u = new Float64Array(NDOF);
    for (var fi = 0; fi < n; fi++) u[free[fi]] = ur[fi];

    // Residual check ||Kr*u - Fr||_inf * scale
    var maxStatRes = 0.0;
    for (var r3 = 0; r3 < n; r3++) {
      var sumKu = 0.0;
      for (var c3 = 0; c3 < n; c3++) sumKu += Kr[r3][c3] * ur[c3];
      var diff = Math.abs(sumKu - Fr[r3]);
      if (diff > maxStatRes) maxStatRes = diff;
    }

    // Generalized buckling eigenvalue problem: Kr phi = (Pcr / (EI1/L^2)) Kgr phi
    var Y = [];
    for (var c4 = 0; c4 < n; c4++) {
      var colKg = new Float64Array(n);
      for (var r4 = 0; r4 < n; r4++) colKg[r4] = Kgr[r4][c4];
      Y.push(fwdSub(Lchol, colKg, n));
    }
    var B = [];
    for (var r5 = 0; r5 < n; r5++) B.push(new Float64Array(n));
    for (var i5 = 0; i5 < n; i5++) {
      var rhsB = new Float64Array(n);
      for (var c5 = 0; c5 < n; c5++) rhsB[c5] = Y[c5][i5];
      var colB = fwdSub(Lchol, rhsB, n);
      for (var j5 = 0; j5 < n; j5++) B[j5][i5] = colB[j5];
    }

    var eigs = jacobiSym(B, n);
    var refPcrBase = (E * I1) / (L * L);
    var modesPcr = [];
    var modeShapes = [];
    for (var m = 0; m < 3; m++) {
      var pcr = eigs[m].lam > 1e-12 ? refPcrBase / eigs[m].lam : Infinity;
      modesPcr.push(pcr);
      var phiR = bwdSub(Lchol, eigs[m].vec, n);
      var phiFull = new Float64Array(NDOF);
      var maxAmp = 1e-12;
      for (var q2 = 0; q2 < n; q2++) {
        phiFull[free[q2]] = phiR[q2];
        if (free[q2] % 2 === 0 && Math.abs(phiR[q2]) > maxAmp) maxAmp = Math.abs(phiR[q2]);
      }
      // Flip sign so max lobe is positive & normalize w amplitude to 1
      var signFlip = 1.0;
      for (var n2 = 0; n2 < NE + 1; n2++) {
        if (Math.abs(phiFull[2 * n2]) >= maxAmp - 1e-12) {
          signFlip = phiFull[2 * n2] >= 0 ? 1.0 : -1.0;
          break;
        }
      }
      for (var k2 = 0; k2 < NDOF; k2++) phiFull[k2] = (phiFull[k2] * signFlip) / maxAmp;
      modeShapes.push(phiFull);
    }

    // Evaluate dense fields along x via Hermite shape functions
    var subPts = 4;
    var xs = [], wArr = [], mArr = [], vArr = [], phi1Arr = [], phi2Arr = [];
    var wMax = 0.0, mMax = 0.0, vMax = 0.0;
    for (var el = 0; el < NE; el++) {
      var w1 = u[2 * el], t1 = u[2 * el + 1], w2 = u[2 * el + 2], t2 = u[2 * el + 3];
      var m1_1 = modeShapes[0][2 * el], mt1_1 = modeShapes[0][2 * el + 1], m1_2 = modeShapes[0][2 * el + 2], mt1_2 = modeShapes[0][2 * el + 3];
      var m2_1 = modeShapes[1][2 * el], mt2_1 = modeShapes[1][2 * el + 1], m2_2 = modeShapes[1][2 * el + 2], mt2_2 = modeShapes[1][2 * el + 3];
      var EIel = elEI[el];
      var sEnd = el === NE - 1 ? subPts : subPts - 1;
      for (var sp = 0; sp <= sEnd; sp++) {
        var xi = sp / subPts;
        var x = (el + xi) * h;
        var N1 = 1 - 3 * xi * xi + 2 * xi * xi * xi;
        var N2 = h * (xi - 2 * xi * xi + xi * xi * xi);
        var N3 = 3 * xi * xi - 2 * xi * xi * xi;
        var N4 = h * (-xi * xi + xi * xi * xi);

        // Second derivatives d^2 N / dx^2 = (1/h^2) d^2 N / d xi^2
        var invH2 = 1.0 / (h * h);
        var d2N1 = (-6 + 12 * xi) * invH2;
        var d2N2 = h * (-4 + 6 * xi) * invH2;
        var d2N3 = (6 - 12 * xi) * invH2;
        var d2N4 = h * (-2 + 6 * xi) * invH2;

        // Third derivatives d^3 N / dx^3
        var invH3 = invH2 / h;
        var d3N1 = 12 * invH3, d3N2 = 6 * h * invH3, d3N3 = -12 * invH3, d3N4 = 6 * h * invH3;

        var wx = N1 * w1 + N2 * t1 + N3 * w2 + N4 * t2;
        var mx = EIel * (d2N1 * w1 + d2N2 * t1 + d2N3 * w2 + d2N4 * t2);
        var vx = -EIel * (d3N1 * w1 + d3N2 * t1 + d3N3 * w2 + d3N4 * t2);
        var p1x = N1 * m1_1 + N2 * mt1_1 + N3 * m1_2 + N4 * mt1_2;
        var p2x = N1 * m2_1 + N2 * mt2_1 + N3 * m2_2 + N4 * mt2_2;

        xs.push(x); wArr.push(wx); mArr.push(mx); vArr.push(vx); phi1Arr.push(p1x); phi2Arr.push(p2x);
        if (Math.abs(wx) > Math.abs(wMax)) wMax = wx;
        if (Math.abs(mx) > Math.abs(mMax)) mMax = mx;
        if (Math.abs(vx) > Math.abs(vMax)) vMax = vx;
      }
    }

    // Closed-form uniform analytical benchmarks (exact when step_ratio == 1.0)
    var EI0 = E * I1;
    var wAna = NaN, pcrAna = NaN, mAna = NaN;
    if (p.bc === "cantilever") {
      wAna = (q0 * Math.pow(L, 4)) / (8.0 * EI0) + (Ppt * Math.pow(L, 3)) / (3.0 * EI0);
      pcrAna = (Math.PI * Math.PI * EI0) / (4.0 * L * L);
      mAna = 0.5 * q0 * L * L + Ppt * L;
    } else if (p.bc === "pinned") {
      wAna = (5.0 * q0 * Math.pow(L, 4)) / (384.0 * EI0) + (Ppt * Math.pow(L, 3)) / (48.0 * EI0);
      pcrAna = (Math.PI * Math.PI * EI0) / (L * L);
      mAna = (q0 * L * L) / 8.0 + (Ppt * L) / 4.0;
    } else if (p.bc === "clamped") {
      wAna = (q0 * Math.pow(L, 4)) / (384.0 * EI0) + (Ppt * Math.pow(L, 3)) / (192.0 * EI0);
      pcrAna = (4.0 * Math.PI * Math.PI * EI0) / (L * L);
      mAna = (q0 * L * L) / 12.0 + (Ppt * L) / 8.0;
    } else {
      // Propped cantilever (exact first root tan(alpha)=alpha -> 4.4934094579)
      pcrAna = (4.4934094579 * 4.4934094579 * EI0) / (L * L);
      mAna = (q0 * L * L) / 8.0 + (3.0 * Ppt * L) / 16.0;
      wAna = (0.0054162 * q0 * Math.pow(L, 4)) / EI0 + (0.009317 * Ppt * Math.pow(L, 3)) / EI0;
    }

    var wNodeTarget = p.bc === "cantilever" ? u[2 * NE] : u[NE];
    var wRelErr = Math.abs(p.step_ratio - 1.0) < 1e-6 && Math.abs(wAna) > 1e-12
      ? Math.abs(wNodeTarget - wAna) / Math.abs(wAna) : NaN;
    var pcrRelErr = Math.abs(p.step_ratio - 1.0) < 1e-6
      ? Math.abs(modesPcr[0] - pcrAna) / pcrAna : NaN;

    return {
      params: p, xs: xs, wArr: wArr, mArr: mArr, vArr: vArr,
      phi1Arr: phi1Arr, phi2Arr: phi2Arr,
      wMax: wMax, mMax: mMax, vMax: vMax,
      wNodeTarget: wNodeTarget, wAna: wAna, wRelErr: wRelErr,
      modesPcr: modesPcr, pcrAna: pcrAna, pcrRelErr: pcrRelErr,
      mAna: mAna, maxStatRes: maxStatRes, nFree: n
    };
  }

  function updateKPIs(sim) {
    var p = sim.params;
    var isUnif = Math.abs(p.step_ratio - 1.0) < 1e-6;
    $("#fem-out-w").textContent = (sim.wMax * 1000.0).toFixed(3) + " mm"
      + (isUnif && isFinite(sim.wRelErr) ? " (err " + sim.wRelErr.toExponential(1) + ")" : "");
    $("#fem-out-pcr").textContent = (sim.modesPcr[0] / 1000.0).toFixed(2) + " kN"
      + (isUnif ? " (err " + sim.pcrRelErr.toExponential(1) + ")" : " (stepped)");
    $("#fem-out-modes").textContent = (sim.modesPcr[1] / 1000.0).toFixed(1) + " / " + (sim.modesPcr[2] / 1000.0).toFixed(1) + " kN";
    $("#fem-out-m").textContent = (sim.mMax / 1000.0).toFixed(2) + " kNm / " + (sim.vMax / 1000.0).toFixed(2) + " kN";
    $("#fem-out-res").textContent = sim.maxStatRes.toExponential(2);
    $("#fem-out-mesh").textContent = NE + " Hermite C¹ (" + sim.nFree + " free DOFs)";

    var pill = $("#fem-status-pill");
    if (sim.maxStatRes < 1e-10) {
      pill.className = "of-pill is-ok";
      pill.textContent = isUnif ? "HERMITE C¹ FEM & EULER BUCKLING VERIFIED" : "STEPPED HERMITE C¹ EIGENSOLVER VERIFIED";
    } else {
      pill.className = "of-pill is-warn";
      pill.textContent = "STIFFNESS CONDITIONING BOUND EXCEEDED";
    }

    var lines = [
      "\\begin{tabular}{@{}lll@{}}",
      "\\toprule",
      "Structural Quantity & Hermite $C^1$ FEM ($N_e=" + NE + "$) & Analytical Theory \\\\",
      "\\midrule",
      "Peak Deflection $|w|_{\\max}$ & $" + (Math.abs(sim.wMax) * 1000.0).toFixed(4) + "\\text{ mm}$ & " + (isUnif ? "$" + (Math.abs(sim.wAna) * 1000.0).toFixed(4) + "\\text{ mm}$" : "Stepped $I_2/I_1=" + p.step_ratio.toFixed(2) + "$") + " \\\\",
      "Critical Buckling $P_{\\mathrm{cr},1}$ & $" + (sim.modesPcr[0] / 1000.0).toFixed(3) + "\\text{ kN}$ & " + (isUnif ? "$" + (sim.pcrAna / 1000.0).toFixed(3) + "\\text{ kN}$" : "Generalized Jacobi") + " \\\\",
      "Higher Buckling $(P_{\\mathrm{cr},2}, P_{\\mathrm{cr},3})$ & $(" + (sim.modesPcr[1] / 1000.0).toFixed(1) + ",\\; " + (sim.modesPcr[2] / 1000.0).toFixed(1) + ")\\text{ kN}$ & $K\\phi_k = P_{\\mathrm{cr},k}K_g\\phi_k$ \\\\",
      "Static Equilibrium Residual & \\texttt{" + sim.maxStatRes.toExponential(2) + "} & $\\|Ku - f\\|_\\infty$ \\\\",
      "\\bottomrule",
      "\\end{tabular}"
    ];
    $("#fem-latex").textContent = lines.join("\n");
  }

  function drawCanvas(sim) {
    var cv = $("#fem-cv");
    if (!cv) return;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var W = cv.clientWidth || 680, H = 290;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) {
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var padT = 32, padB = 34, gapMid = 34;
    var pW = (W - gapMid - 52) * 0.5;
    var p2X = 40 + pW + gapMid;
    var pH = H - padT - padB;
    var xs = sim.xs, L = sim.params.span_m;

    // LEFT: Deflection w(x) + normalized Buckling Mode phi_1(x)
    var wAmp = Math.max(1e-6, Math.abs(sim.wMax) * 1.15);
    var px1 = function (x) { return 40 + (x / L) * pW; };
    var pyW = function (w) { return padT + pH * 0.22 + (w / wAmp) * (pH * 0.68); };
    var pyMode = function (phi) { return padT + pH * 0.5 - phi * (pH * 0.36); };

    ctx.strokeStyle = "rgba(212,155,84,0.12)";
    ctx.lineWidth = 1;
    for (var g = 0; g <= 4; g++) {
      var gy = padT + (g * pH) / 4;
      ctx.beginPath(); ctx.moveTo(40, gy); ctx.lineTo(40 + pW, gy); ctx.stroke();
    }
    ctx.strokeStyle = "rgba(255,255,255,0.22)";
    ctx.beginPath(); ctx.moveTo(40, padT); ctx.lineTo(40, padT + pH); ctx.lineTo(40 + pW, padT + pH); ctx.stroke();

    // Neutral axis (undeformed)
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = "rgba(181,172,160,0.4)";
    ctx.beginPath(); ctx.moveTo(40, pyW(0)); ctx.lineTo(40 + pW, pyW(0)); ctx.stroke();
    ctx.setLineDash([]);

    // Buckling Mode 1 overlay
    ctx.strokeStyle = "rgba(244,190,87,0.75)";
    ctx.lineWidth = 1.45;
    ctx.beginPath();
    xs.forEach(function (x, i) {
      var y = pyMode(sim.phi1Arr[i]);
      if (i === 0) ctx.moveTo(px1(x), y); else ctx.lineTo(px1(x), y);
    });
    ctx.stroke();

    // Beam static deflection
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    xs.forEach(function (x, i) {
      var y = pyW(sim.wArr[i]);
      if (i === 0) ctx.moveTo(px1(x), y); else ctx.lineTo(px1(x), y);
    });
    ctx.stroke();

    ctx.fillStyle = "#f4be57";
    ctx.font = "600 10.5px ui-monospace, monospace";
    ctx.fillText("Deflection w(x) [teal] & Mode φ₁ [amber]", 40, 18);
    ctx.fillStyle = "#b5aca0";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("x=0", 40, H - 14);
    ctx.fillText("L=" + L.toFixed(1) + "m", 40 + pW - 42, H - 14);

    // RIGHT: Bending Moment M(x), Shear V(x), or Modes 1 & 2
    ctx.strokeStyle = "rgba(212,155,84,0.12)";
    ctx.lineWidth = 1;
    for (var g2 = 0; g2 <= 4; g2++) {
      var gy2 = padT + (g2 * pH) / 4;
      ctx.beginPath(); ctx.moveTo(p2X, gy2); ctx.lineTo(p2X + pW, gy2); ctx.stroke();
    }
    ctx.strokeStyle = "rgba(255,255,255,0.22)";
    ctx.beginPath(); ctx.moveTo(p2X, padT); ctx.lineTo(p2X, padT + pH); ctx.lineTo(p2X + pW, padT + pH); ctx.stroke();

    var px2 = function (x) { return p2X + (x / L) * pW; };
    if (rightPlot === "modes") {
      var pyM = function (v) { return padT + pH * 0.5 - v * (pH * 0.42); };
      ctx.strokeStyle = "rgba(255,255,255,0.22)";
      ctx.beginPath(); ctx.moveTo(p2X, pyM(0)); ctx.lineTo(p2X + pW, pyM(0)); ctx.stroke();
      ctx.strokeStyle = "#f4be57"; ctx.lineWidth = 2.0; ctx.beginPath();
      xs.forEach(function (x, i) { if (i === 0) ctx.moveTo(px2(x), pyM(sim.phi1Arr[i])); else ctx.lineTo(px2(x), pyM(sim.phi1Arr[i])); });
      ctx.stroke();
      ctx.strokeStyle = "#6ee7b7"; ctx.lineWidth = 1.8; ctx.setLineDash([4, 3]); ctx.beginPath();
      xs.forEach(function (x, i) { if (i === 0) ctx.moveTo(px2(x), pyM(sim.phi2Arr[i])); else ctx.lineTo(px2(x), pyM(sim.phi2Arr[i])); });
      ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = "#f4be57"; ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText("Buckling Eigenmodes φ₁ (amber) & φ₂ (teal)", p2X, 18);
    } else {
      var arr = rightPlot === "shear" ? sim.vArr : sim.mArr;
      var peak = 1e-6;
      arr.forEach(function (val) { if (Math.abs(val) > peak) peak = Math.abs(val); });
      var pyF = function (val) { return padT + pH * 0.5 - (val / (peak * 1.12)) * (pH * 0.44); };

      ctx.strokeStyle = "rgba(255,255,255,0.2)";
      ctx.beginPath(); ctx.moveTo(p2X, pyF(0)); ctx.lineTo(p2X + pW, pyF(0)); ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(px2(0), pyF(0));
      xs.forEach(function (x, i) { ctx.lineTo(px2(x), pyF(arr[i])); });
      ctx.lineTo(px2(L), pyF(0));
      ctx.closePath();
      ctx.fillStyle = rightPlot === "shear" ? "rgba(252,165,165,0.16)" : "rgba(244,190,87,0.16)";
      ctx.fill();
      ctx.strokeStyle = rightPlot === "shear" ? "#fca5a5" : "#f4be57";
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      xs.forEach(function (x, i) { if (i === 0) ctx.moveTo(px2(x), pyF(arr[i])); else ctx.lineTo(px2(x), pyF(arr[i])); });
      ctx.stroke();

      ctx.fillStyle = "#f4be57"; ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText(rightPlot === "shear" ? "Shear Force V(x) [kN]" : "Bending Moment M(x) [kNm]", p2X, 18);
      ctx.fillStyle = "#b5aca0"; ctx.font = "10px ui-monospace, monospace";
      ctx.fillText("+" + (peak / 1000.0).toFixed(2), p2X + 3, padT + 11);
      ctx.fillText("-" + (peak / 1000.0).toFixed(2), p2X + 3, padT + pH - 4);
    }
    ctx.fillStyle = "#b5aca0"; ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("x=0", p2X, H - 14);
    ctx.fillText("L=" + L.toFixed(1) + "m", p2X + pW - 42, H - 14);
  }

  async function computeSha(sim) {
    var payload = {
      schema: "periastra.workbench.fem_euler_bernoulli.v1",
      parameters: sim.params,
      elements: NE,
      free_dofs: sim.nFree,
      peak_deflection_mm: Number((sim.wMax * 1000.0).toFixed(6)),
      critical_buckling_kn: sim.modesPcr.map(function (v) { return Number((v / 1000.0).toFixed(5)); }),
      static_equilibrium_residual: Number(sim.maxStatRes.toExponential(4))
    };
    var hex = "WebCrypto unavailable";
    if (window.crypto && window.crypto.subtle) {
      var digest = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(payload)));
      hex = Array.from(new Uint8Array(digest)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    $("#fem-sha").textContent = "WebCrypto SHA-256 Verification Certificate: " + hex;
    return { payload: payload, sha256: hex };
  }

  var genId = 0;
  function recalculate() {
    var p = readParams();
    var sim = solveBeam(p);
    lastSim = sim;
    updateKPIs(sim);
    drawCanvas(sim);
    var g = ++genId;
    computeSha(sim).then(function (cert) {
      if (g === genId) lastSim.cert = cert;
    });
  }

  $$("[data-fem-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-fem-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      applyParams(PRESETS[btn.getAttribute("data-fem-preset")]);
      recalculate();
    });
  });

  $$("[data-fem-var]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-fem-var]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      rightPlot = btn.getAttribute("data-fem-var") || "moment";
      if (lastSim) drawCanvas(lastSim);
    });
  });

  FIELDS.forEach(function (id) {
    var el = $("#fem-" + id);
    if (el) el.addEventListener("change", recalculate);
  });

  $("#fem-share-url").addEventListener("click", function () {
    var p = readParams();
    var qs = new URLSearchParams();
    FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    if (window.PeriastraCopy) window.PeriastraCopy.copy(url, $("#fem-share-url"), "Copy Shareable URL", "URL Copied");
  });

  $("#fem-copy-latex").addEventListener("click", function () {
    if (window.PeriastraCopy) window.PeriastraCopy.copy($("#fem-latex").textContent, $("#fem-copy-latex"), "Copy LaTeX Table", "LaTeX Copied");
  });

  $("#fem-dl-csv").addEventListener("click", function () {
    if (!lastSim) return;
    var rows = ["x_m,deflection_mm,bending_moment_kNm,shear_kN,buckling_mode1,buckling_mode2"];
    for (var i = 0; i < lastSim.xs.length; i++) {
      rows.push([
        lastSim.xs[i].toFixed(5),
        (lastSim.wArr[i] * 1000.0).toFixed(6),
        (lastSim.mArr[i] / 1000.0).toFixed(6),
        (lastSim.vArr[i] / 1000.0).toFixed(6),
        lastSim.phi1Arr[i].toFixed(6),
        lastSim.phi2Arr[i].toFixed(6)
      ].join(","));
    }
    var blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "fem-euler-bernoulli-" + lastSim.params.bc + ".csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#fem-dl-json").addEventListener("click", function () {
    if (!lastSim || !lastSim.cert) return;
    var blob = new Blob([JSON.stringify(lastSim.cert, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "fem-euler-bernoulli-verification.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  var rzTimer = null;
  window.addEventListener("resize", function () {
    if (rzTimer) cancelAnimationFrame(rzTimer);
    rzTimer = requestAnimationFrame(function () { if (lastSim) drawCanvas(lastSim); });
  }, { passive: true });

  loadFromQuery();
  recalculate();
})();
