/* Periastra Workbench — Differentiable Adjoint Cold-Plate Topology Optimiser
 * Pure client-side float64 coupled PDE + reverse-mode discrete adjoint solver (zero external CDN, zero upload).
 * Governing Chain (22x22 conservative finite-volume mesh, zero-offset temperature rise theta = T - T_in):
 *   0. Design -> Physical: (I - R_filt^2 laplacian) rho_tilde = rho  ->  gamma = H_{beta, eta}(rho_tilde)
 *   1. Darcy-Brinkman fluid pressure conservation:  Ap(gamma) p = bp
 *   2. Upwind advection-diffusion conjugate CHT:    At(gamma, p) theta = q
 *   3. Reverse-mode adjoint thermal:                At^T lamT = dJ/dtheta
 *   4. Reverse-mode adjoint fluid:                  Ap^T lamP = -(dR_T/dp)^T lamT
 *   5. Chain-rule total sensitivity:                dJ/dgamma -> dJ/drho_tilde = (dJ/dgamma) * H'(rho_tilde)
 *                                                   -> (I - R_filt^2 laplacian)^T (dJ/drho) = dJ/drho_tilde
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-adj-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var NX = 22, NY = 22, N = NX * NY;
  var BW = NX, BANDW = 2 * BW + 1;
  var LX = 0.06, LY = 0.06, HCH = 0.0018;
  var RHO_CP = 3.92e6;
  var K_S = 390.0, K_F = 0.48;
  var K_MAX = 2.0e-6, K_MIN = 1.0e-9;
  var QK = 4.0, QK_TH = 3.0;
  var ETA_PROJ = 0.5;

  var PRESETS = {
    blackwell_dual: { q_tot: 1400, dp_kpa: 20.0, tin_c: 30.0, vf: 0.50, rfilt: 1.2, beta: 4.0, p_norm: 8, map: "blackwell_dual" },
    single_hotspot: { q_tot: 1000, dp_kpa: 18.0, tin_c: 28.0, vf: 0.50, rfilt: 1.2, beta: 4.0, p_norm: 8, map: "single_hotspot" },
    hbm_perimeter: { q_tot: 1600, dp_kpa: 24.0, tin_c: 30.0, vf: 0.52, rfilt: 1.2, beta: 4.0, p_norm: 8, map: "hbm_perimeter" },
    edge_asymmetric: { q_tot: 1200, dp_kpa: 18.0, tin_c: 32.0, vf: 0.48, rfilt: 1.2, beta: 4.0, p_norm: 8, map: "edge_asymmetric" }
  };

  var FIELDS = ["q_tot", "dp_kpa", "tin_c", "vf", "rfilt", "beta", "p_norm"];
  var activePreset = "blackwell_dual";
  var viewMode = "coupled"; // coupled | topology | adjoint
  var paintMode = false;
  var isPaused = false;
  var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var curtainFrac = 0.72;
  var draggingCurtain = false;
  var paintingNow = false;
  var hoverCell = null;

  var bandBuf = new Float64Array(N * BANDW);
  var rhsBuf = new Float64Array(N);
  var qCell = new Float64Array(N);
  var rhoDesign = new Float64Array(N);
  var gParallel = new Float64Array(N);
  for (var jj = 0; jj < NY; jj++) {
    for (var ii = 0; ii < NX; ii++) gParallel[jj * NX + ii] = (jj % 2 === 0) ? 1.0 : 0.0;
  }

  var stateOpt = null;
  var statePar = null;
  var iterCount = 0;
  var maxIters = 55;
  var history = [];
  var lastCert = null;
  var lastFdCheck = null;
  var particles = [];

  function idx(i, j) { return j * NX + i; }
  function Kof(g) { return K_MIN + ((K_MAX - K_MIN) * g) / (1.0 + QK * (1.0 - g)); }
  function dKof(g) { var d = 1.0 + QK * (1.0 - g); return ((K_MAX - K_MIN) * (1.0 + QK)) / (d * d); }
  function kof(g) { return K_F + ((K_S - K_F) * (1.0 - g)) / (1.0 + QK_TH * g); }
  function dkof(g) { var d = 1.0 + QK_TH * g; return -((K_S - K_F) * (1.0 + QK_TH)) / (d * d); }

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#adj-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    return {
      q_tot: getN("q_tot", 1400, 300, 3000),
      dp_kpa: getN("dp_kpa", 20.0, 5.0, 60.0),
      tin_c: getN("tin_c", 30.0, 15.0, 50.0),
      vf: getN("vf", 0.50, 0.30, 0.75),
      rfilt: getN("rfilt", 1.2, 0.0, 3.0),
      beta: getN("beta", 4.0, 0.0, 16.0),
      p_norm: Math.round(getN("p_norm", 8, 2, 12)),
      map: activePreset
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#adj-" + k);
      if (el && p[k] !== undefined) el.value = String(p[k]);
    });
    if (p.map) activePreset = p.map;
  }

  function loadFromQuery() {
    var qs = new URLSearchParams(window.location.search);
    var p = {};
    var ok = false;
    FIELDS.forEach(function (k) { if (qs.has(k)) { p[k] = qs.get(k); ok = true; } });
    if (qs.has("map") && PRESETS[qs.get("map")]) { p.map = qs.get("map"); ok = true; }
    if (ok) applyParams(p);
  }

  function buildHeatMap(kind, qTot) {
    var s = 0.0;
    for (var j = 0; j < NY; j++) {
      var yc = (j + 0.5) / NY;
      for (var i = 0; i < NX; i++) {
        var xc = (i + 0.5) / NX;
        var val = 0.04;
        if (kind === "blackwell_dual") {
          var d1 = Math.exp(-((xc - 0.42) * (xc - 0.42) / 0.012 + (yc - 0.30) * (yc - 0.30) / 0.010));
          var d2 = Math.exp(-((xc - 0.66) * (xc - 0.66) / 0.012 + (yc - 0.72) * (yc - 0.72) / 0.010));
          val += d1 + 1.2 * d2;
        } else if (kind === "single_hotspot") {
          val += 1.6 * Math.exp(-((xc - 0.54) * (xc - 0.54) / 0.014 + (yc - 0.50) * (yc - 0.50) / 0.014));
        } else if (kind === "hbm_perimeter") {
          var core = 1.25 * Math.exp(-((xc - 0.50) * (xc - 0.50) / 0.025 + (yc - 0.50) * (yc - 0.50) / 0.020));
          var topH = 0.85 * Math.exp(-((xc - 0.52) * (xc - 0.52) / 0.08 + (yc - 0.16) * (yc - 0.16) / 0.006));
          var botH = 0.85 * Math.exp(-((xc - 0.52) * (xc - 0.52) / 0.08 + (yc - 0.84) * (yc - 0.84) / 0.006));
          val += core + topH + botH;
        } else {
          val += 1.5 * Math.exp(-((xc - 0.72) * (xc - 0.72) / 0.015 + (yc - 0.25) * (yc - 0.25) / 0.012));
          val += 0.7 * Math.exp(-((xc - 0.30) * (xc - 0.30) / 0.012 + (yc - 0.78) * (yc - 0.78) / 0.012));
        }
        qCell[idx(i, j)] = val;
        s += val;
      }
    }
    var scale = qTot / s;
    for (var k = 0; k < N; k++) qCell[k] *= scale;
  }

  function normalizeHeatTotal(qTot) {
    var s = 0.0;
    for (var k = 0; k < N; k++) s += qCell[k];
    if (s <= 1e-12) return;
    var sc = qTot / s;
    for (var k2 = 0; k2 < N; k2++) qCell[k2] *= sc;
  }

  function clearBand() { bandBuf.fill(0.0); }
  function addBand(r, c, v) { bandBuf[r * BANDW + (c - r + BW)] += v; }

  function solveBandInPlace(rhs) {
    for (var k = 0; k < N; k++) {
      var piv = bandBuf[k * BANDW + BW];
      var i1 = Math.min(N - 1, k + BW);
      var j1 = Math.min(N - 1, k + BW);
      for (var i = k + 1; i <= i1; i++) {
        var lik = bandBuf[i * BANDW + (k - i + BW)];
        if (lik === 0.0) continue;
        var fac = lik / piv;
        var rowI = i * BANDW - i + BW;
        var rowK = k * BANDW - k + BW;
        for (var j = k + 1; j <= j1; j++) {
          bandBuf[rowI + j] -= fac * bandBuf[rowK + j];
        }
        rhs[i] -= fac * rhs[k];
      }
    }
    for (var r = N - 1; r >= 0; r--) {
      var s = rhs[r];
      var jEnd = Math.min(N - 1, r + BW);
      var rowR = r * BANDW - r + BW;
      for (var c = r + 1; c <= jEnd; c++) {
        s -= bandBuf[rowR + c] * rhs[c];
      }
      rhs[r] = s / bandBuf[r * BANDW + BW];
    }
    return rhs;
  }

  // Self-adjoint Neumann Helmholtz filter: (I - R^2 * laplacian) out = vec
  function helmholtzFilter(vec, rFilt) {
    if (!(rFilt > 1e-9)) return new Float64Array(vec);
    var r2 = rFilt * rFilt;
    clearBand();
    for (var j = 0; j < NY; j++) {
      for (var i = 0; i < NX; i++) {
        var c = idx(i, j);
        var deg = 0;
        if (i > 0) { addBand(c, idx(i - 1, j), -r2); deg++; }
        if (i + 1 < NX) { addBand(c, idx(i + 1, j), -r2); deg++; }
        if (j > 0) { addBand(c, idx(i, j - 1), -r2); deg++; }
        if (j + 1 < NY) { addBand(c, idx(i, j + 1), -r2); deg++; }
        addBand(c, c, 1.0 + deg * r2);
      }
    }
    var out = new Float64Array(vec);
    solveBandInPlace(out);
    return out;
  }

  function heavisideProject(rtVec, beta, eta) {
    var gam = new Float64Array(N);
    var dgam = new Float64Array(N);
    if (!(beta > 1e-9)) {
      for (var k = 0; k < N; k++) {
        var v = rtVec[k];
        gam[k] = v < 0.0 ? 0.0 : (v > 1.0 ? 1.0 : v);
        dgam[k] = (v >= 0.0 && v <= 1.0) ? 1.0 : 0.0;
      }
      return { gam: gam, dgam: dgam };
    }
    var tEta = Math.tanh(beta * eta);
    var denom = tEta + Math.tanh(beta * (1.0 - eta));
    for (var k2 = 0; k2 < N; k2++) {
      var arg = beta * (rtVec[k2] - eta);
      var th = Math.tanh(arg);
      var val = (tEta + th) / denom;
      gam[k2] = val < 0.0 ? 0.0 : (val > 1.0 ? 1.0 : val);
      var ch = Math.cosh(arg);
      dgam[k2] = (beta / (ch * ch)) / denom;
    }
    return { gam: gam, dgam: dgam };
  }

  function inverseHeavisideScalar(targetVf, beta, eta) {
    if (!(beta > 1e-9)) return targetVf;
    var lo = 0.0, hi = 1.0;
    var tEta = Math.tanh(beta * eta);
    var denom = tEta + Math.tanh(beta * (1.0 - eta));
    for (var it = 0; it < 40; it++) {
      var mid = 0.5 * (lo + hi);
      var val = (tEta + Math.tanh(beta * (mid - eta))) / denom;
      if (val < targetVf) lo = mid; else hi = mid;
    }
    return 0.5 * (lo + hi);
  }

  function evaluatePhysics(gVec, params, needAdjoint) {
    var dP = params.dp_kpa * 1000.0;
    var Tin = params.tin_c;
    var pNorm = params.p_norm;

    var K = new Float64Array(N), dK = new Float64Array(N);
    var ke = new Float64Array(N), dke = new Float64Array(N);
    for (var k = 0; k < N; k++) {
      var gv = gVec[k];
      K[k] = Kof(gv); dK[k] = dKof(gv);
      ke[k] = kof(gv); dke[k] = dkof(gv);
    }

    clearBand();
    rhsBuf.fill(0.0);
    for (var j = 0; j < NY; j++) {
      for (var i = 0; i < NX; i++) {
        var c = idx(i, j);
        if (i === 0) { var cIn = 2.0 * K[c] * HCH; addBand(c, c, cIn); rhsBuf[c] += cIn * dP; }
        if (i === NX - 1) { addBand(c, c, 2.0 * K[c] * HCH); }
        if (i + 1 < NX) {
          var nbR = idx(i + 1, j), cR = 0.5 * (K[c] + K[nbR]) * HCH;
          addBand(c, c, cR); addBand(c, nbR, -cR);
          addBand(nbR, nbR, cR); addBand(nbR, c, -cR);
        }
        if (j + 1 < NY) {
          var nbT = idx(i, j + 1), cT = 0.5 * (K[c] + K[nbT]) * HCH;
          addBand(c, c, cT); addBand(c, nbT, -cT);
          addBand(nbT, nbT, cT); addBand(nbT, c, -cT);
        }
      }
    }
    var p = new Float64Array(rhsBuf);
    solveBandInPlace(p);

    var ux = new Float64Array(N), uy = new Float64Array(N);
    var maxMassRes = 0.0, qFlowIn = 0.0;
    var hCell = LX / NX;
    for (var j2 = 0; j2 < NY; j2++) {
      for (var i2 = 0; i2 < NX; i2++) {
        var c2 = idx(i2, j2);
        var fW = i2 === 0 ? 2.0 * K[c2] * HCH * (dP - p[c2]) : 0.5 * (K[idx(i2 - 1, j2)] + K[c2]) * HCH * (p[idx(i2 - 1, j2)] - p[c2]);
        var fE = i2 === NX - 1 ? 2.0 * K[c2] * HCH * p[c2] : 0.5 * (K[c2] + K[idx(i2 + 1, j2)]) * HCH * (p[c2] - p[idx(i2 + 1, j2)]);
        var fS = j2 === 0 ? 0.0 : 0.5 * (K[idx(i2, j2 - 1)] + K[c2]) * HCH * (p[idx(i2, j2 - 1)] - p[c2]);
        var fN = j2 === NY - 1 ? 0.0 : 0.5 * (K[c2] + K[idx(i2, j2 + 1)]) * HCH * (p[c2] - p[idx(i2, j2 + 1)]);
        if (i2 === 0) qFlowIn += fW;
        var resM = Math.abs(fE - fW + fN - fS);
        if (resM > maxMassRes) maxMassRes = resM;
        ux[c2] = 0.5 * (fW + fE) / (HCH * hCell);
        uy[c2] = 0.5 * (fS + fN) / (HCH * hCell);
      }
    }

    clearBand();
    for (var k3 = 0; k3 < N; k3++) rhsBuf[k3] = qCell[k3];
    for (var j3 = 0; j3 < NY; j3++) {
      for (var i3 = 0; i3 < NX; i3++) {
        var c3 = idx(i3, j3);
        if (i3 === 0) {
          var Fin = 2.0 * K[c3] * HCH * (dP - p[c3]);
          if (Fin < 0.0) addBand(c3, c3, -RHO_CP * Fin);
        }
        if (i3 === NX - 1) {
          var Fout = 2.0 * K[c3] * HCH * p[c3];
          if (Fout >= 0.0) addBand(c3, c3, RHO_CP * Fout);
        }
        if (i3 + 1 < NX) {
          var nbR3 = idx(i3 + 1, j3);
          var FR = 0.5 * (K[c3] + K[nbR3]) * HCH * (p[c3] - p[nbR3]);
          var kcR = 0.5 * (ke[c3] + ke[nbR3]) * HCH;
          addBand(c3, c3, kcR); addBand(c3, nbR3, -kcR);
          addBand(nbR3, nbR3, kcR); addBand(nbR3, c3, -kcR);
          if (FR >= 0.0) { addBand(c3, c3, RHO_CP * FR); addBand(nbR3, c3, -RHO_CP * FR); }
          else { addBand(c3, nbR3, RHO_CP * FR); addBand(nbR3, nbR3, -RHO_CP * FR); }
        }
        if (j3 + 1 < NY) {
          var nbT3 = idx(i3, j3 + 1);
          var FT = 0.5 * (K[c3] + K[nbT3]) * HCH * (p[c3] - p[nbT3]);
          var kcT = 0.5 * (ke[c3] + ke[nbT3]) * HCH;
          addBand(c3, c3, kcT); addBand(c3, nbT3, -kcT);
          addBand(nbT3, nbT3, kcT); addBand(nbT3, c3, -kcT);
          if (FT >= 0.0) { addBand(c3, c3, RHO_CP * FT); addBand(nbT3, c3, -RHO_CP * FT); }
          else { addBand(c3, nbT3, RHO_CP * FT); addBand(nbT3, nbT3, -RHO_CP * FT); }
        }
      }
    }
    var theta = new Float64Array(rhsBuf);
    solveBandInPlace(theta);

    var sP = 0.0, thMax = 0.0, hOut = 0.0, qSumCheck = 0.0;
    for (var k4 = 0; k4 < N; k4++) {
      var tv = Math.max(1e-9, theta[k4]);
      if (tv > thMax) thMax = tv;
      sP += Math.pow(tv, pNorm);
      qSumCheck += qCell[k4];
    }
    sP /= N;
    var J = Math.pow(sP, 1.0 / pNorm);

    for (var j4 = 0; j4 < NY; j4++) {
      var ci4 = idx(0, j4), co4 = idx(NX - 1, j4);
      var fin4 = 2.0 * K[ci4] * HCH * (dP - p[ci4]);
      if (fin4 < 0.0) hOut -= RHO_CP * fin4 * theta[ci4];
      var fout4 = 2.0 * K[co4] * HCH * p[co4];
      if (fout4 >= 0.0) hOut += RHO_CP * fout4 * theta[co4];
    }
    var firstLawErr = Math.abs(hOut - qSumCheck) / Math.max(1.0, qSumCheck);

    var grad = null;
    if (needAdjoint) {
      clearBand();
      var dJdT = new Float64Array(N);
      var cPref = (1.0 / N) * Math.pow(sP, 1.0 / pNorm - 1.0);
      for (var k5 = 0; k5 < N; k5++) {
        dJdT[k5] = cPref * Math.pow(Math.max(1e-9, theta[k5]), pNorm - 1.0);
      }
      for (var j5 = 0; j5 < NY; j5++) {
        for (var i5 = 0; i5 < NX; i5++) {
          var c5 = idx(i5, j5);
          if (i5 === 0) {
            var fin5 = 2.0 * K[c5] * HCH * (dP - p[c5]);
            if (fin5 < 0.0) addBand(c5, c5, -RHO_CP * fin5);
          }
          if (i5 === NX - 1) {
            var fout5 = 2.0 * K[c5] * HCH * p[c5];
            if (fout5 >= 0.0) addBand(c5, c5, RHO_CP * fout5);
          }
          if (i5 + 1 < NX) {
            var nbR5 = idx(i5 + 1, j5);
            var FR5 = 0.5 * (K[c5] + K[nbR5]) * HCH * (p[c5] - p[nbR5]);
            var kcR5 = 0.5 * (ke[c5] + ke[nbR5]) * HCH;
            addBand(c5, c5, kcR5); addBand(nbR5, c5, -kcR5);
            addBand(nbR5, nbR5, kcR5); addBand(c5, nbR5, -kcR5);
            if (FR5 >= 0.0) { addBand(c5, c5, RHO_CP * FR5); addBand(c5, nbR5, -RHO_CP * FR5); }
            else { addBand(nbR5, c5, RHO_CP * FR5); addBand(nbR5, nbR5, -RHO_CP * FR5); }
          }
          if (j5 + 1 < NY) {
            var nbT5 = idx(i5, j5 + 1);
            var FT5 = 0.5 * (K[c5] + K[nbT5]) * HCH * (p[c5] - p[nbT5]);
            var kcT5 = 0.5 * (ke[c5] + ke[nbT5]) * HCH;
            addBand(c5, c5, kcT5); addBand(nbT5, c5, -kcT5);
            addBand(nbT5, nbT5, kcT5); addBand(c5, nbT5, -kcT5);
            if (FT5 >= 0.0) { addBand(c5, c5, RHO_CP * FT5); addBand(c5, nbT5, -RHO_CP * FT5); }
            else { addBand(nbT5, c5, RHO_CP * FT5); addBand(nbT5, nbT5, -RHO_CP * FT5); }
          }
        }
      }
      var lamT = new Float64Array(dJdT);
      solveBandInPlace(lamT);

      var rhsP = new Float64Array(N);
      grad = new Float64Array(N);
      for (var j6 = 0; j6 < NY; j6++) {
        for (var i6 = 0; i6 < NX; i6++) {
          var c6 = idx(i6, j6);
          if (i6 === 0) {
            var fin6 = 2.0 * K[c6] * HCH * (dP - p[c6]);
            var tupIn = fin6 >= 0.0 ? 0.0 : theta[c6];
            rhsP[c6] -= lamT[c6] * (-RHO_CP * tupIn) * (-2.0 * K[c6] * HCH);
            grad[c6] -= lamT[c6] * (-RHO_CP * tupIn) * (2.0 * HCH * (dP - p[c6])) * dK[c6];
          }
          if (i6 === NX - 1) {
            var fout6 = 2.0 * K[c6] * HCH * p[c6];
            var tupOut = fout6 >= 0.0 ? theta[c6] : 0.0;
            rhsP[c6] -= lamT[c6] * (RHO_CP * tupOut) * (2.0 * K[c6] * HCH);
            grad[c6] -= lamT[c6] * (RHO_CP * tupOut) * (2.0 * HCH * p[c6]) * dK[c6];
          }
          if (i6 + 1 < NX) {
            var nbR6 = idx(i6 + 1, j6);
            var KfR = 0.5 * (K[c6] + K[nbR6]) * HCH;
            var FR6 = KfR * (p[c6] - p[nbR6]);
            var tupR = FR6 >= 0.0 ? theta[c6] : theta[nbR6];
            var ldR = lamT[c6] - lamT[nbR6];
            var dR_dFR = RHO_CP * tupR * ldR;
            rhsP[c6] -= dR_dFR * KfR; rhsP[nbR6] += dR_dFR * KfR;
            var dFR_dK = 0.5 * HCH * (p[c6] - p[nbR6]);
            grad[c6] -= dR_dFR * dFR_dK * dK[c6]; grad[nbR6] -= dR_dFR * dFR_dK * dK[nbR6];
            var ctR = ldR * 0.5 * HCH * (theta[c6] - theta[nbR6]);
            grad[c6] -= ctR * dke[c6]; grad[nbR6] -= ctR * dke[nbR6];
          }
          if (j6 + 1 < NY) {
            var nbT6 = idx(i6, j6 + 1);
            var KfT = 0.5 * (K[c6] + K[nbT6]) * HCH;
            var FT6 = KfT * (p[c6] - p[nbT6]);
            var tupT = FT6 >= 0.0 ? theta[c6] : theta[nbT6];
            var ldT = lamT[c6] - lamT[nbT6];
            var dR_dFT = RHO_CP * tupT * ldT;
            rhsP[c6] -= dR_dFT * KfT; rhsP[nbT6] += dR_dFT * KfT;
            var dFT_dK = 0.5 * HCH * (p[c6] - p[nbT6]);
            grad[c6] -= dR_dFT * dFT_dK * dK[c6]; grad[nbT6] -= dR_dFT * dFT_dK * dK[nbT6];
            var ctT = ldT * 0.5 * HCH * (theta[c6] - theta[nbT6]);
            grad[c6] -= ctT * dke[c6]; grad[nbT6] -= ctT * dke[nbT6];
          }
        }
      }

      clearBand();
      for (var j7 = 0; j7 < NY; j7++) {
        for (var i7 = 0; i7 < NX; i7++) {
          var c7 = idx(i7, j7);
          if (i7 === 0) addBand(c7, c7, 2.0 * K[c7] * HCH);
          if (i7 === NX - 1) addBand(c7, c7, 2.0 * K[c7] * HCH);
          if (i7 + 1 < NX) {
            var nbR7 = idx(i7 + 1, j7), cR7 = 0.5 * (K[c7] + K[nbR7]) * HCH;
            addBand(c7, c7, cR7); addBand(c7, nbR7, -cR7);
            addBand(nbR7, nbR7, cR7); addBand(nbR7, c7, -cR7);
          }
          if (j7 + 1 < NY) {
            var nbT7 = idx(i7, j7 + 1), cT7 = 0.5 * (K[c7] + K[nbT7]) * HCH;
            addBand(c7, c7, cT7); addBand(c7, nbT7, -cT7);
            addBand(nbT7, nbT7, cT7); addBand(nbT7, c7, -cT7);
          }
        }
      }
      var lamP = new Float64Array(rhsP);
      solveBandInPlace(lamP);

      for (var j8 = 0; j8 < NY; j8++) {
        for (var i8 = 0; i8 < NX; i8++) {
          var c8 = idx(i8, j8);
          if (i8 === 0) grad[c8] -= lamP[c8] * 2.0 * HCH * (p[c8] - dP) * dK[c8];
          if (i8 === NX - 1) grad[c8] -= lamP[c8] * 2.0 * HCH * p[c8] * dK[c8];
          if (i8 + 1 < NX) {
            var nbR8 = idx(i8 + 1, j8);
            var ptR = (lamP[c8] - lamP[nbR8]) * 0.5 * HCH * (p[c8] - p[nbR8]);
            grad[c8] -= ptR * dK[c8]; grad[nbR8] -= ptR * dK[nbR8];
          }
          if (j8 + 1 < NY) {
            var nbT8 = idx(i8, j8 + 1);
            var ptT = (lamP[c8] - lamP[nbT8]) * 0.5 * HCH * (p[c8] - p[nbT8]);
            grad[c8] -= ptT * dK[c8]; grad[nbT8] -= ptT * dK[nbT8];
          }
        }
      }
    }

    return {
      gamma: new Float64Array(gVec),
      p: p, ux: ux, uy: uy, theta: theta,
      J: J, tMax: Tin + thMax, flowLpm: qFlowIn * 60000.0,
      pumpW: qFlowIn * dP,
      massRes: maxMassRes, firstLawErr: firstLawErr,
      grad: grad
    };
  }

  function evaluateFilteredPhysics(rhoVec, params, needAdjoint) {
    var rhoTilde = helmholtzFilter(rhoVec, params.rfilt);
    var proj = heavisideProject(rhoTilde, params.beta, ETA_PROJ);
    var out = evaluatePhysics(proj.gam, params, needAdjoint);
    out.rho = new Float64Array(rhoVec);
    out.rhoTilde = rhoTilde;
    out.gradRho = null;
    if (needAdjoint && out.grad) {
      var dJ_drt = new Float64Array(N);
      for (var k = 0; k < N; k++) dJ_drt[k] = out.grad[k] * proj.dgam[k];
      out.gradRho = helmholtzFilter(dJ_drt, params.rfilt);
    }
    return out;
  }

  function projectVolume(cand, targetVf) {
    var lo = -2.0, hi = 2.0;
    for (var it = 0; it < 38; it++) {
      var mid = 0.5 * (lo + hi);
      var sum = 0.0;
      for (var k = 0; k < N; k++) {
        var v = cand[k] + mid;
        sum += v < 0.0 ? 0.0 : (v > 1.0 ? 1.0 : v);
      }
      if (sum / N < targetVf) lo = mid; else hi = mid;
    }
    var mu = 0.5 * (lo + hi);
    var out = new Float64Array(N);
    for (var k2 = 0; k2 < N; k2++) {
      var v2 = cand[k2] + mu;
      out[k2] = v2 < 0.0 ? 0.0 : (v2 > 1.0 ? 1.0 : v2);
    }
    return out;
  }

  function projectDesignVolume(candRho, targetVf, rFilt, beta) {
    if (!(rFilt > 1e-9) && !(beta > 1e-9)) return projectVolume(candRho, targetVf);
    var lo = -2.0, hi = 2.0;
    var trial = new Float64Array(N);
    for (var it = 0; it < 26; it++) {
      var mid = 0.5 * (lo + hi);
      for (var k = 0; k < N; k++) {
        var v = candRho[k] + mid;
        trial[k] = v < 0.0 ? 0.0 : (v > 1.0 ? 1.0 : v);
      }
      var rt = helmholtzFilter(trial, rFilt);
      var gam = heavisideProject(rt, beta, ETA_PROJ).gam;
      var s = 0.0;
      for (var k2 = 0; k2 < N; k2++) s += gam[k2];
      if (s / N < targetVf) lo = mid; else hi = mid;
    }
    var mu = 0.5 * (lo + hi);
    var out = new Float64Array(N);
    for (var k3 = 0; k3 < N; k3++) {
      var v3 = candRho[k3] + mu;
      out[k3] = v3 < 0.0 ? 0.0 : (v3 > 1.0 ? 1.0 : v3);
    }
    return out;
  }

  function buildParallelBaseline(targetVf) {
    var out = new Float64Array(N);
    var fluidRows = Math.max(2, Math.min(NY - 2, Math.round(targetVf * NY)));
    var step = NY / fluidRows;
    var rowMask = new Float64Array(NY);
    for (var r = 0; r < fluidRows; r++) rowMask[Math.min(NY - 1, Math.floor((r + 0.5) * step))] = 1.0;
    for (var j = 0; j < NY; j++) {
      for (var i = 0; i < NX; i++) out[idx(i, j)] = rowMask[j];
    }
    return projectVolume(out, targetVf);
  }

  function stepOptimization() {
    var params = readParams();
    if (!stateOpt || !stateOpt.gradRho) {
      stateOpt = evaluateFilteredPhysics(rhoDesign, params, true);
    }
    var gf = stateOpt.gradRho;
    var gmax = 1e-12;
    for (var k = 0; k < N; k++) {
      var a = Math.abs(gf[k]);
      if (a > gmax) gmax = a;
    }
    var stepSize = iterCount < 20 ? 0.18 : (iterCount < 38 ? 0.10 : 0.055);
    var cand = new Float64Array(N);
    for (var k2 = 0; k2 < N; k2++) cand[k2] = rhoDesign[k2] - stepSize * (gf[k2] / gmax);
    rhoDesign = projectDesignVolume(cand, params.vf, params.rfilt, params.beta);
    iterCount++;
    stateOpt = evaluateFilteredPhysics(rhoDesign, params, true);
    history.push({ iter: iterCount, tMax: stateOpt.tMax, J: stateOpt.J, flow: stateOpt.flowLpm });
    updateUI();
  }

  function initParticles() {
    particles = [];
    for (var k = 0; k < 180; k++) {
      particles.push({
        x: Math.random(),
        y: Math.random(),
        age: Math.random() * 1.4,
        life: 0.9 + Math.random() * 1.0
      });
    }
  }

  function resetSimulation(keepCustomHeat) {
    var params = readParams();
    if (!keepCustomHeat) buildHeatMap(params.map, params.q_tot);
    else normalizeHeatTotal(params.q_tot);
    gParallel = buildParallelBaseline(params.vf);
    statePar = evaluatePhysics(gParallel, params, false);
    var rho0 = inverseHeavisideScalar(params.vf, params.beta, ETA_PROJ);
    rhoDesign.fill(rho0);
    iterCount = 0;
    lastFdCheck = null;
    stateOpt = evaluateFilteredPhysics(rhoDesign, params, true);
    history = [{ iter: 0, tMax: stateOpt.tMax, J: stateOpt.J, flow: stateOpt.flowLpm }];
    if (reducedMotion) {
      for (var s = 0; s < 40; s++) stepOptimization();
    }
    var fdEl = $("#adj-fd-readout");
    if (fdEl) {
      fdEl.textContent = "Helmholtz (R=" + params.rfilt.toFixed(1) + ") + Heaviside (beta=" + params.beta.toFixed(1) + ") adjoint ready (click Check Chain Adjoint vs FD).";
    }
    updateUI();
    scheduleSha();
  }

  function selectInteriorFdCells(vec, eps, maxCount) {
    var margin = Math.max(1e-4, 10.0 * eps);
    var preferred = [];
    var fallback = [];
    for (var k = 0; k < vec.length; k++) {
      var gv = vec[k];
      if (gv >= 0.05 && gv <= 0.95) preferred.push(k);
      else if (gv > margin && gv < 1.0 - margin) fallback.push(k);
    }
    var pool = preferred.length > 0 ? preferred : fallback;
    if (pool.length === 0) return [];
    if (pool.length <= maxCount) return pool;
    var picked = [];
    for (var m = 0; m < maxCount; m++) {
      var pos = Math.floor(((m + 0.5) * pool.length) / maxCount);
      picked.push(pool[pos]);
    }
    return picked;
  }

  function runLiveFdCheck() {
    if (!stateOpt || !stateOpt.gradRho) return;
    var params = readParams();
    var eps = 1e-6;
    var FD_TOL = 1e-5;
    var rBase = stateOpt.rho;
    var testCells = selectInteriorFdCells(rBase, eps, 5);
    var el = $("#adj-fd-readout");
    if (testCells.length === 0) {
      lastFdCheck = { status: "no_interior_cell", maxRel: null, tested: 0, tol: FD_TOL, rows: [] };
      if (el) {
        el.textContent = "Central-FD check skipped: no interior cell away from design bounds (0 or 1); reset or check mid-evolution.";
      }
      updateUI();
      scheduleSha();
      return;
    }
    var maxRel = 0.0;
    var rows = [];
    testCells.forEach(function (ci) {
      var rp = new Float64Array(rBase); rp[ci] = rp[ci] + eps;
      var rm = new Float64Array(rBase); rm[ci] = rm[ci] - eps;
      var hSpan = rp[ci] - rm[ci];
      var jp = evaluateFilteredPhysics(rp, params, false).J;
      var jm = evaluateFilteredPhysics(rm, params, false).J;
      var fd = (jp - jm) / hSpan;
      var adj = stateOpt.gradRho[ci];
      var rel = Math.abs(adj - fd) / Math.max(1e-12, Math.abs(fd));
      if (rel > maxRel) maxRel = rel;
      rows.push({ ci: ci, adj: adj, fd: fd, rel: rel });
    });
    var passed = isFinite(maxRel) && maxRel < FD_TOL;
    var verdict = passed ? "PASS" : "FAIL";
    lastFdCheck = { status: verdict, maxRel: maxRel, tested: rows.length, tol: FD_TOL, rows: rows };
    if (el) {
      el.textContent = "Filter-chain central-FD check (dJ/drho, " + rows.length + " interior cells, eps=1e-6, tol=" + FD_TOL.toExponential(0) + "): max rel. err = " + maxRel.toExponential(2) + " — " + verdict;
    }
    updateUI();
    scheduleSha();
  }

  function updateUI() {
    if (!stateOpt || !statePar) return;
    var p = readParams();
    var dtDrop = statePar.tMax - stateOpt.tMax;
    var pctDrop = (dtDrop / Math.max(1e-6, statePar.tMax - p.tin_c)) * 100.0;
    var pumpPct = ((statePar.pumpW - stateOpt.pumpW) / Math.max(1e-6, statePar.pumpW)) * 100.0;

    $("#adj-out-topt").textContent = stateOpt.tMax.toFixed(2) + " °C (iter " + iterCount + "/" + maxIters + ")";
    $("#adj-out-tpar").textContent = statePar.tMax.toFixed(2) + " °C (baseline)";
    $("#adj-out-gain").textContent = (dtDrop >= 0 ? "−" : "+") + Math.abs(dtDrop).toFixed(2) + " °C (" + pctDrop.toFixed(1) + "% ΔT)";
    $("#adj-out-flow").textContent = stateOpt.flowLpm.toFixed(2) + " L/min (" + (pumpPct >= 0 ? "−" : "+") + Math.abs(pumpPct).toFixed(0) + "% W_pump)";
    $("#adj-out-law").textContent = stateOpt.firstLawErr.toExponential(2);
    $("#adj-out-mass").textContent = stateOpt.massRes.toExponential(2);

    var pill = $("#adj-status-pill");
    if (stateOpt.firstLawErr < 1e-12) {
      pill.className = "of-pill is-ok";
      pill.textContent = iterCount >= maxIters
        ? "Converged (iter " + iterCount + "/" + maxIters + ") · R_filt=" + p.rfilt.toFixed(1) + ", β=" + p.beta.toFixed(0) + " · 1st-Law < 1e-12"
        : "Optimizing (iter " + iterCount + "/" + maxIters + ") · R_filt=" + p.rfilt.toFixed(1) + ", β=" + p.beta.toFixed(0);
    } else {
      pill.className = "of-pill is-warn";
      pill.textContent = "Check continuity / enthalpy residual";
    }

    var lines = [
      "\\begin{tabular}{@{}llll@{}}",
      "\\toprule",
      "Cold-Plate Metric ($Q=" + p.q_tot.toFixed(0) + "\\text{ W},\\; \\Delta P=" + p.dp_kpa.toFixed(0) + "\\text{ kPa}$) & Parallel Fins & Adjoint Topology & Delta \\\\",
      "\\midrule",
      "Peak Junction $T_{j,\\max}$ ($^\\circ$C) & $" + statePar.tMax.toFixed(2) + "$ & $" + stateOpt.tMax.toFixed(2) + "$ & $" + (-dtDrop).toFixed(2) + "$ ($" + pctDrop.toFixed(1) + "\\%$) \\\\",
      "$p$-Norm Thermal Objective $J_p$ (K) & $" + statePar.J.toFixed(3) + "$ & $" + stateOpt.J.toFixed(3) + "$ & $" + (stateOpt.J - statePar.J).toFixed(3) + "$ \\\\",
      "Coolant Flow / Pumping Power & $" + statePar.flowLpm.toFixed(2) + "$ L/min & $" + stateOpt.flowLpm.toFixed(2) + "$ L/min & $" + (-pumpPct).toFixed(1) + "\\%$ $W_{\\mathrm{pump}}$ \\\\",
      "Filter / Projection Parameters & --- & $R_{\\mathrm{filt}}=" + p.rfilt.toFixed(1) + ",\\; \\beta=" + p.beta.toFixed(1) + "$ & Helmholtz + Heaviside \\\\",
      "First-Law Enthalpy Closure & \\texttt{" + statePar.firstLawErr.toExponential(2) + "} & \\texttt{" + stateOpt.firstLawErr.toExponential(2) + "} & FVM conservation \\\\",
      "Chain-Rule Adjoint vs FD & --- & " + (
        !lastFdCheck
          ? "not run"
          : (lastFdCheck.status === "no_interior_cell"
              ? "no interior cell"
              : "\\texttt{" + lastFdCheck.maxRel.toExponential(2) + "} (" + lastFdCheck.status + ")")
      ) + " & Central FD \\\\",
      "\\bottomrule",
      "\\end{tabular}"
    ];
    $("#adj-latex").textContent = lines.join("\n");
  }

  var shaGen = 0;
  function scheduleSha() {
    var g = ++shaGen;
    if (!stateOpt || !statePar) return;
    var payload = {
      schema: "periastra.workbench.adjoint_coldplate_topo.v2",
      parameters: readParams(),
      grid: [NX, NY],
      iterations: iterCount,
      t_max_parallel_c: Number(statePar.tMax.toFixed(4)),
      t_max_adjoint_c: Number(stateOpt.tMax.toFixed(4)),
      delta_t_gain_c: Number((statePar.tMax - stateOpt.tMax).toFixed(4)),
      flow_adjoint_lpm: Number(stateOpt.flowLpm.toFixed(4)),
      first_law_closure: Number(stateOpt.firstLawErr.toExponential(4)),
      mass_residual: Number(stateOpt.massRes.toExponential(4)),
      chain_fd_status: lastFdCheck ? lastFdCheck.status : "not run",
      chain_fd_max_rel_err: (lastFdCheck && lastFdCheck.maxRel !== null) ? Number(lastFdCheck.maxRel.toExponential(4)) : "not run"
    };
    if (window.crypto && window.crypto.subtle) {
      window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(payload))).then(function (buf) {
        if (g !== shaGen) return;
        var hex = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
        lastCert = { payload: payload, sha256: hex };
        $("#adj-sha").textContent = "WebCrypto SHA-256 checksum digest: " + hex;
      });
    } else {
      lastCert = { payload: payload, sha256: null };
      $("#adj-sha").textContent = "WebCrypto SHA-256 checksum digest: unavailable in insecure context";
    }
  }

  function thermalColor(tNorm) {
    var v = Math.max(0, Math.min(1, tNorm));
    var r, g, b;
    if (v < 0.35) {
      var u = v / 0.35;
      r = Math.round(14 + u * 26); g = Math.round(28 + u * 112); b = Math.round(30 + u * 88);
    } else if (v < 0.72) {
      var u2 = (v - 0.35) / 0.37;
      r = Math.round(40 + u2 * 204); g = Math.round(140 + u2 * 50); b = Math.round(118 - u2 * 48);
    } else {
      var u3 = (v - 0.72) / 0.28;
      r = Math.round(244 + u3 * 11); g = Math.round(190 - u3 * 115); b = Math.round(70 - u3 * 10);
    }
    return "rgb(" + r + "," + g + "," + b + ")";
  }

  function sampleVel(st, nx, ny) {
    var fi = Math.max(0, Math.min(NX - 1.001, nx * NX - 0.5));
    var fj = Math.max(0, Math.min(NY - 1.001, ny * NY - 0.5));
    var i0 = Math.floor(fi), j0 = Math.floor(fj);
    var tx = fi - i0, ty = fj - j0;
    var i1 = Math.min(NX - 1, i0 + 1), j1 = Math.min(NY - 1, j0 + 1);
    var c00 = idx(i0, j0), c10 = idx(i1, j0), c01 = idx(i0, j1), c11 = idx(i1, j1);
    var vx = (1 - tx) * (1 - ty) * st.ux[c00] + tx * (1 - ty) * st.ux[c10] + (1 - tx) * ty * st.ux[c01] + tx * ty * st.ux[c11];
    var vy = (1 - tx) * (1 - ty) * st.uy[c00] + tx * (1 - ty) * st.uy[c10] + (1 - tx) * ty * st.uy[c01] + tx * ty * st.uy[c11];
    return [vx, vy];
  }

  var plateBox = { x: 18, y: 32, size: 240 };

  function drawScene(dtSec) {
    var cv = $("#adj-cv");
    if (!cv || !stateOpt || !statePar) return;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var W = cv.clientWidth || 720;
    var stacked = W < 500;
    var H = stacked ? 540 : 330;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) {
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
      cv.style.height = H + "px";
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var size = stacked ? Math.min(230, W - 36) : Math.min(H - 64, Math.floor(W * 0.48));
    var bx = stacked ? Math.floor((W - size) * 0.5) : 18;
    var by = 32;
    plateBox = { x: bx, y: by, size: size };
    var cw = size / NX, ch = size / NY;

    var p = readParams();
    var thSpan = Math.max(4.0, Math.max(statePar.tMax, stateOpt.tMax) - p.tin_c);
    var gMaxAbs = 1e-12;
    if (stateOpt.gradRho) {
      for (var gIdx = 0; gIdx < N; gIdx++) {
        var ga = Math.abs(stateOpt.gradRho[gIdx]);
        if (ga > gMaxAbs) gMaxAbs = ga;
      }
    }

    var cutX = bx + curtainFrac * size;

    for (var j = 0; j < NY; j++) {
      for (var i = 0; i < NX; i++) {
        var c = idx(i, j);
        var cx = bx + i * cw, cy = by + j * ch;
        var isLeft = (cx + 0.5 * cw) <= cutX;
        var st = isLeft ? stateOpt : statePar;

        if (viewMode === "topology") {
          var gv = st.gamma[c];
          var rT = Math.round(212 * (1 - gv) + 20 * gv);
          var gT = Math.round(155 * (1 - gv) + 88 * gv);
          var bT = Math.round(84 * (1 - gv) + 78 * gv);
          ctx.fillStyle = "rgb(" + rT + "," + gT + "," + bT + ")";
          ctx.fillRect(cx, cy, cw + 0.6, ch + 0.6);
        } else if (viewMode === "adjoint" && isLeft && stateOpt.gradRho) {
          var sn = stateOpt.gradRho[c] / gMaxAbs;
          var mag = Math.pow(Math.min(1, Math.abs(sn)), 0.55);
          if (sn < 0) ctx.fillStyle = "rgba(110, 231, 183, " + (0.12 + 0.82 * mag).toFixed(2) + ")";
          else ctx.fillStyle = "rgba(248, 113, 113, " + (0.12 + 0.82 * mag).toFixed(2) + ")";
          ctx.fillRect(cx, cy, cw + 0.6, ch + 0.6);
        } else {
          ctx.fillStyle = thermalColor(st.theta[c] / thSpan);
          ctx.fillRect(cx, cy, cw + 0.6, ch + 0.6);
          var solid = 1.0 - st.gamma[c];
          if (solid > 0.35) {
            ctx.fillStyle = "rgba(12, 10, 8, " + (0.48 * solid).toFixed(2) + ")";
            ctx.fillRect(cx + 0.8, cy + 0.8, Math.max(1, cw - 1.6), Math.max(1, ch - 1.6));
          }
        }
      }
    }

    var qMax = 1e-6;
    for (var qk = 0; qk < N; qk++) if (qCell[qk] > qMax) qMax = qCell[qk];
    ctx.strokeStyle = "rgba(255, 245, 220, 0.28)";
    ctx.lineWidth = 0.8;
    for (var jh = 0; jh < NY; jh++) {
      for (var ih = 0; ih < NX; ih++) {
        if (qCell[idx(ih, jh)] > 0.55 * qMax) {
          ctx.strokeRect(bx + ih * cw + 1, by + jh * ch + 1, cw - 2, ch - 2);
        }
      }
    }

    var vMaxRef = 1e-6;
    for (var vk = 0; vk < N; vk++) {
      var vm = Math.hypot(stateOpt.ux[vk], stateOpt.uy[vk]);
      if (vm > vMaxRef) vMaxRef = vm;
    }
    var stepScale = (dtSec * 0.42) / Math.max(0.05, vMaxRef);
    for (var pi = 0; pi < particles.length; pi++) {
      var pt = particles[pi];
      var isOptSide = pt.x <= curtainFrac;
      var stP = isOptSide ? stateOpt : statePar;
      var v1 = sampleVel(stP, pt.x, pt.y);
      var k1x = v1[0] * stepScale, k1y = v1[1] * stepScale;
      var v2 = sampleVel(stP, pt.x + 0.5 * k1x, pt.y + 0.5 * k1y);
      var nxP = pt.x + v2[0] * stepScale;
      var nyP = pt.y + v2[1] * stepScale;
      var spd = Math.hypot(v1[0], v1[1]) / vMaxRef;

      if (!reducedMotion) pt.age += dtSec;
      if (nxP >= 0 && nxP <= 1 && nyP >= 0 && nyP <= 1 && spd > 0.04) {
        ctx.strokeStyle = isOptSide
          ? "rgba(255, 245, 220, " + (0.25 + 0.65 * Math.min(1, spd)).toFixed(2) + ")"
          : "rgba(252, 165, 165, " + (0.20 + 0.45 * Math.min(1, spd)).toFixed(2) + ")";
        ctx.lineWidth = isOptSide ? 1.45 : 1.1;
        ctx.beginPath();
        ctx.moveTo(bx + pt.x * size, by + pt.y * size);
        ctx.lineTo(bx + nxP * size, by + nyP * size);
        ctx.stroke();
      }
      if (!reducedMotion) {
        pt.x = nxP; pt.y = nyP;
        if (pt.x > 0.995 || pt.x < 0.005 || pt.y < 0.005 || pt.y > 0.995 || pt.age > pt.life || spd < 0.025) {
          pt.x = 0.01 + Math.random() * 0.14;
          pt.y = Math.random();
          pt.age = 0;
        }
      }
    }

    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 2.0;
    ctx.beginPath(); ctx.moveTo(cutX, by); ctx.lineTo(cutX, by + size); ctx.stroke();
    ctx.fillStyle = "#f4be57";
    ctx.beginPath(); ctx.arc(cutX, by + size * 0.5, 6.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#080706";
    ctx.font = "700 8px ui-monospace, monospace";
    ctx.fillText("↔", cutX - 3.6, by + size * 0.5 + 2.8);

    ctx.strokeStyle = "rgba(212,155,84,0.4)";
    ctx.lineWidth = 1;
    ctx.strokeRect(bx, by, size, size);

    ctx.fillStyle = "#f4be57";
    ctx.font = "600 10.5px ui-monospace, monospace";
    ctx.fillText("Filtered Adjoint (L) | Parallel (R)", bx, 18);
    ctx.fillStyle = "#b5aca0";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText("p_in=" + p.dp_kpa.toFixed(0) + " kPa -> 0 kPa (Drag curtain)", bx, by + size + 16);

    if (hoverCell) {
      ctx.strokeStyle = "#fff5dc";
      ctx.lineWidth = 1.4;
      ctx.strokeRect(bx + hoverCell.i * cw, by + hoverCell.j * ch, cw, ch);
    }

    var rX = stacked ? 38 : bx + size + 38;
    var rW = stacked ? (W - 56) : (W - rX - 18);
    var rY = stacked ? (by + size + 52) : by;
    var rH = stacked ? (H - rY - 26) : size;
    var titleY = stacked ? (rY - 12) : 18;
    if (rW > 110 && rH > 80) {
      ctx.strokeStyle = "rgba(212,155,84,0.12)";
      ctx.lineWidth = 1;
      for (var g2 = 0; g2 <= 4; g2++) {
        var gy2 = rY + (g2 * rH) / 4;
        ctx.beginPath(); ctx.moveTo(rX, gy2); ctx.lineTo(rX + rW, gy2); ctx.stroke();
      }
      ctx.strokeStyle = "rgba(255,255,255,0.22)";
      ctx.beginPath(); ctx.moveTo(rX, rY); ctx.lineTo(rX, rY + rH); ctx.lineTo(rX + rW, rY + rH); ctx.stroke();

      var yMax = Math.max(statePar.tMax, history[0].tMax) * 1.06;
      var yMin = Math.max(p.tin_c, Math.min(stateOpt.tMax, statePar.tMax) - 6.0);
      var tx = function (it) { return rX + (it / maxIters) * rW; };
      var ty = function (val) { return rY + rH - ((val - yMin) / Math.max(2.0, yMax - yMin)) * rH; };

      var yPar = ty(statePar.tMax);
      ctx.setLineDash([4, 3]);
      ctx.strokeStyle = "#fca5a5";
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(rX, yPar); ctx.lineTo(rX + rW, yPar); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#fca5a5";
      ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText("Parallel " + statePar.tMax.toFixed(1) + "°C", rX + 4, Math.max(rY + 12, yPar - 5));

      ctx.strokeStyle = "#6ee7b7";
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      history.forEach(function (ptH, idxH) {
        var pxH = tx(ptH.iter), pyH = ty(ptH.tMax);
        if (idxH === 0) ctx.moveTo(pxH, pyH); else ctx.lineTo(pxH, pyH);
      });
      ctx.stroke();

      var lastH = history[history.length - 1];
      ctx.fillStyle = "#6ee7b7";
      ctx.beginPath(); ctx.arc(tx(lastH.iter), ty(lastH.tMax), 4.0, 0, Math.PI * 2); ctx.fill();

      ctx.fillStyle = "#f4be57";
      ctx.font = (stacked ? "600 9.5px" : "600 10.5px") + " ui-monospace, monospace";
      ctx.fillText("Adjoint Convergence T_j,max(iter)", rX, titleY);
      ctx.fillStyle = "#b5aca0";
      ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText("iter 0", rX, rY + rH + 16);
      ctx.fillText("iter " + maxIters, rX + rW - 42, rY + rH + 16);
      ctx.fillText(yMax.toFixed(0) + "°C", rX - 28, rY + 8);
      ctx.fillText(yMin.toFixed(0) + "°C", rX - 28, rY + rH);
    }
  }

  function canvasToCell(ev) {
    var cv = $("#adj-cv");
    var rect = cv.getBoundingClientRect();
    var x = ev.clientX - rect.left;
    var y = ev.clientY - rect.top;
    if (x < plateBox.x || x > plateBox.x + plateBox.size || y < plateBox.y || y > plateBox.y + plateBox.size) return null;
    var fx = (x - plateBox.x) / plateBox.size;
    var fy = (y - plateBox.y) / plateBox.size;
    return {
      fx: fx, fy: fy,
      i: Math.max(0, Math.min(NX - 1, Math.floor(fx * NX))),
      j: Math.max(0, Math.min(NY - 1, Math.floor(fy * NY)))
    };
  }

  function paintHotspotAt(cell) {
    if (!cell) return;
    var p = readParams();
    for (var dj = -2; dj <= 2; dj++) {
      for (var di = -2; di <= 2; di++) {
        var ni = cell.i + di, nj = cell.j + dj;
        if (ni >= 0 && ni < NX && nj >= 0 && nj < NY) {
          var d2 = di * di + dj * dj;
          qCell[idx(ni, nj)] += 35.0 * Math.exp(-d2 / 1.8);
        }
      }
    }
    normalizeHeatTotal(p.q_tot);
    statePar = evaluatePhysics(gParallel, p, false);
    if (iterCount >= maxIters - 6) iterCount = Math.max(10, maxIters - 25);
    stateOpt = evaluateFilteredPhysics(rhoDesign, p, true);
    updateUI();
  }

  function updateProbeText(cell) {
    var el = $("#adj-probe");
    if (!el || !stateOpt || !statePar) return;
    if (!cell) {
      el.textContent = "Hover over the cold plate to probe design ρ, physical γ, T_opt vs. T_par, pressure p, velocity |u|, and chain sensitivity dJ/dρ.";
      return;
    }
    var c = idx(cell.i, cell.j);
    var p = readParams();
    var tOpt = p.tin_c + stateOpt.theta[c];
    var tPar = p.tin_c + statePar.theta[c];
    var spd = Math.hypot(stateOpt.ux[c], stateOpt.uy[c]);
    var gVal = stateOpt.gradRho ? stateOpt.gradRho[c].toExponential(2) : "0.00e+00";
    el.textContent = "Probe (" + ((cell.i + 0.5) * 60 / NX).toFixed(1) + "mm, " + ((cell.j + 0.5) * 60 / NY).toFixed(1) + "mm)"
      + " · ρ=" + stateOpt.rho[c].toFixed(3)
      + " · γ=" + stateOpt.gamma[c].toFixed(3)
      + " · T_opt=" + tOpt.toFixed(2) + "°C vs " + tPar.toFixed(2) + "°C"
      + " · |u|=" + spd.toFixed(2) + " m/s · dJ/dρ=" + gVal;
  }

  var cvEl = $("#adj-cv");
  if (cvEl) {
    cvEl.addEventListener("pointerdown", function (ev) {
      var cell = canvasToCell(ev);
      if (!cell) return;
      var cutPx = plateBox.x + curtainFrac * plateBox.size;
      var rect = cvEl.getBoundingClientRect();
      var x = ev.clientX - rect.left;
      if (Math.abs(x - cutPx) < 14) {
        draggingCurtain = true;
        cvEl.setPointerCapture(ev.pointerId);
      } else if (paintMode) {
        paintingNow = true;
        cvEl.setPointerCapture(ev.pointerId);
        paintHotspotAt(cell);
      }
    });
    cvEl.addEventListener("pointermove", function (ev) {
      var rect = cvEl.getBoundingClientRect();
      var x = ev.clientX - rect.left;
      if (draggingCurtain) {
        curtainFrac = Math.max(0.05, Math.min(0.95, (x - plateBox.x) / plateBox.size));
        return;
      }
      var cell = canvasToCell(ev);
      hoverCell = cell;
      updateProbeText(cell);
      if (paintingNow && cell) paintHotspotAt(cell);
    });
    cvEl.addEventListener("pointerup", function () { draggingCurtain = false; paintingNow = false; });
    cvEl.addEventListener("pointerleave", function () { draggingCurtain = false; paintingNow = false; hoverCell = null; updateProbeText(null); });
  }

  $$("[data-adj-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-adj-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      applyParams(PRESETS[btn.getAttribute("data-adj-preset")]);
      resetSimulation(false);
    });
  });

  $$("[data-adj-view]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-adj-view]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      viewMode = btn.getAttribute("data-adj-view") || "coupled";
    });
  });

  FIELDS.forEach(function (id) {
    var el = $("#adj-" + id);
    if (el) el.addEventListener("change", function () { resetSimulation(true); });
  });

  $("#adj-paint-toggle").addEventListener("click", function () {
    paintMode = !paintMode;
    $("#adj-paint-toggle").classList.toggle("btn-primary", paintMode);
    $("#adj-paint-toggle").textContent = paintMode ? "Hotspot Brush: on (Drag Plate)" : "Paint Custom Hotspot";
  });

  $("#adj-pause").addEventListener("click", function () {
    isPaused = !isPaused;
    $("#adj-pause").textContent = isPaused ? "Resume Evolution" : "Pause Evolution";
  });

  $("#adj-restart").addEventListener("click", function () { resetSimulation(false); });
  $("#adj-verify-fd").addEventListener("click", runLiveFdCheck);

  $("#adj-share-url").addEventListener("click", function () {
    var p = readParams();
    var qs = new URLSearchParams();
    FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
    qs.set("map", activePreset);
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    var btn = $("#adj-share-url");
    if (window.PeriastraCopy) window.PeriastraCopy.copyWithButtonFeedback(btn, url, "URL Copied", "Copy Shareable URL");
  });

  $("#adj-copy-latex").addEventListener("click", function () {
    var btn = $("#adj-copy-latex");
    if (window.PeriastraCopy) window.PeriastraCopy.copyWithButtonFeedback(btn, $("#adj-latex").textContent, "LaTeX Copied", "Copy LaTeX Table");
  });

  $("#adj-dl-svg").addEventListener("click", function () {
    if (!stateOpt) return;
    var s = 440, cw = s / NX, ch = s / NY;
    var rects = ['<rect width="440" height="440" fill="#080706"/>'];
    for (var j = 0; j < NY; j++) {
      for (var i = 0; i < NX; i++) {
        var gv = stateOpt.gamma[idx(i, j)];
        if (gv < 0.5) {
          rects.push('<rect x="' + (i * cw).toFixed(1) + '" y="' + (j * ch).toFixed(1) + '" width="' + (cw + 0.3).toFixed(1) + '" height="' + (ch + 0.3).toFixed(1) + '" fill="#d49b54" fill-opacity="' + (1 - gv).toFixed(2) + '"/>');
        }
      }
    }
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 440">' + rects.join("") + "</svg>";
    var blob = new Blob([svg], { type: "image/svg+xml" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "adjoint-coldplate-channel-mask.svg";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#adj-dl-csv").addEventListener("click", function () {
    if (!stateOpt || !statePar) return;
    var p = readParams();
    var rows = ["i,j,x_mm,y_mm,rho_design,rho_tilde,gamma_phys,T_opt_C,T_par_C,p_Pa,u_mag_ms,dJ_drho"];
    for (var j = 0; j < NY; j++) {
      for (var i = 0; i < NX; i++) {
        var c = idx(i, j);
        rows.push([
          i, j,
          (((i + 0.5) * 60.0) / NX).toFixed(3),
          (((j + 0.5) * 60.0) / NY).toFixed(3),
          stateOpt.rho[c].toFixed(6),
          stateOpt.rhoTilde[c].toFixed(6),
          stateOpt.gamma[c].toFixed(6),
          (p.tin_c + stateOpt.theta[c]).toFixed(4),
          (p.tin_c + statePar.theta[c]).toFixed(4),
          stateOpt.p[c].toFixed(2),
          Math.hypot(stateOpt.ux[c], stateOpt.uy[c]).toFixed(5),
          stateOpt.gradRho ? stateOpt.gradRho[c].toExponential(6) : "0"
        ].join(","));
      }
    }
    var blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "adjoint-coldplate-porosity-field.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#adj-dl-json").addEventListener("click", function () {
    if (!lastCert) return;
    var blob = new Blob([JSON.stringify(lastCert, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "adjoint-coldplate-summary.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  var lastFrameTs = performance.now();
  var optAccum = 0.0;
  function rafLoop(ts) {
    var dt = Math.min(0.05, (ts - lastFrameTs) / 1000.0);
    lastFrameTs = ts;
    if (!isPaused && !reducedMotion && iterCount < maxIters) {
      optAccum += dt;
      if (optAccum >= 0.065) {
        optAccum = 0.0;
        stepOptimization();
        if (iterCount === maxIters || iterCount % 15 === 0) scheduleSha();
      }
    }
    drawScene(dt);
    requestAnimationFrame(rafLoop);
  }

  initParticles();
  loadFromQuery();
  resetSimulation(false);
  requestAnimationFrame(rafLoop);
})();
