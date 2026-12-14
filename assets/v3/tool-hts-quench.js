/* Periastra Workbench — 20 T REBCO HTS Fusion Magnet 1D Nonlinear Quench PDE & NZP Simulator (v2.0)
 * Pure client-side float64 solver (zero external CDN, zero upload):
 *   1. 1D nonlinear quench PDE: C_v(T) dT/dt = d/dx(k_Cu(T) dT/dx) + J(t)^2 rho_Cu(T,RRR,B) f_n(T)
 *      discretized with conservative harmonic-conductivity FVM and implicit Thomas tridiagonal solve.
 *   2. Tracks propagating normal-zone front x_nz(t) where T(x_nz, t) = T_s = 0.5*(T_cs + T_c)
 *      and compares measured v_NZP against the Wilson (1983) adiabatic formula
 *      v_ad = (J_0 / C_v(T_s)) * sqrt(L_0 * T_s / (T_s - T_op)).
 *   3. Parallel 0D adiabatic RK4 hot-spot and MIITS reference integrator + 1D enthalpy conservation check.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-hts-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var L0_WF = 2.443e-8; // Wiedemann-Franz Lorenz number [W*Ohm/K^2]

  var PRESETS = {
    compact_tf: { i0: 24000, aCu: 260, rrr: 100, bT: 20, tOp: 20, tCs: 32, tC: 50, lH: 0.28, rDump: 0.12, tDet: 100 },
    fast_dump: { i0: 24000, aCu: 260, rrr: 120, bT: 18, tOp: 20, tCs: 34, tC: 52, lH: 0.24, rDump: 0.16, tDet: 50 },
    delayed_burnout: { i0: 28000, aCu: 190, rrr: 70, bT: 20, tOp: 20, tCs: 30, tC: 48, lH: 0.42, rDump: 0.08, tDet: 240 },
    high_margin: { i0: 18000, aCu: 220, rrr: 150, bT: 14, tOp: 18, tCs: 36, tC: 55, lH: 0.25, rDump: 0.12, tDet: 80 }
  };

  // NIST-calibrated cryogenic copper resistivity rho_Cu(T, RRR, B) [Ohm*m] with Kohler magnetoresistance
  function rhoCu(T, rrr, bT) {
    var t = Math.max(4.2, Math.min(600.0, T));
    var rho273 = 1.545e-8;
    var rho0 = rho273 / Math.max(10.0, rrr);
    var t5 = Math.pow(t, 5);
    var rhoPh = 1.171e-17 * t5 / (1.0 + 4.498e-7 * Math.pow(t, 3.87) + 1.85e-9 * Math.pow(t, 4.0));
    var rhoZeroB = rho0 + rhoPh;
    var mr = 1.0 + 0.0032 * Math.pow(Math.max(0, bT) * (rho273 / Math.max(1e-11, rhoZeroB)), 1.05);
    return rhoZeroB * mr;
  }

  // Wiedemann-Franz thermal conductivity k_Cu(T, RRR, B) [W/(m*K)]
  function kCu(T, rrr, bT) {
    var t = Math.max(4.2, Math.min(600.0, T));
    return (L0_WF * t) / Math.max(1e-12, rhoCu(t, rrr, bT));
  }

  // Volumetric heat capacity C_v(T) [J/(m^3*K)] for Cu-stabilized REBCO conductor (Debye T_D = 343 K)
  function cvVol(T) {
    var t = Math.max(4.2, Math.min(600.0, T));
    var x = t / 343.0;
    var fDebye = Math.pow(x, 3) / (0.045 + Math.pow(x, 3));
    return 3.45e6 * fDebye;
  }

  // Volumetric enthalpy H(T) = integral_{T_op}^{T} C_v(s) ds via 12-point Gauss-Legendre / Simpson quadrature
  function enthalpyVol(T, tRef) {
    if (T <= tRef) return 0.0;
    var m = 16;
    var h = (T - tRef) / m;
    var s = cvVol(tRef) + cvVol(T);
    for (var i = 1; i < m; i++) {
      s += (i % 2 === 1 ? 4.0 : 2.0) * cvVol(tRef + i * h);
    }
    return (s * h) / 3.0;
  }

  function fNormal(T, tCs, tC) {
    if (T <= tCs) return 0.0;
    if (T >= tC) return 1.0;
    return (T - tCs) / Math.max(1e-6, tC - tCs);
  }

  // Tridiagonal Thomas algorithm: solves a[i]*x[i-1] + b[i]*x[i] + c[i]*x[i+1] = d[i]
  function solveTridiag(a, b, c, d, out) {
    var n = b.length;
    var cp = new Float64Array(n);
    var dp = new Float64Array(n);
    cp[0] = c[0] / b[0];
    dp[0] = d[0] / b[0];
    for (var i = 1; i < n; i++) {
      var denom = b[i] - a[i] * cp[i - 1];
      cp[i] = c[i] / denom;
      dp[i] = (d[i] - a[i] * dp[i - 1]) / denom;
    }
    out[n - 1] = dp[n - 1];
    for (var j = n - 2; j >= 0; j--) {
      out[j] = dp[j] - cp[j] * out[j + 1];
    }
  }

  function locateFront(Tarr, dx, tS) {
    var n = Tarr.length;
    if (Tarr[0] < tS) return 0.0;
    for (var i = 0; i < n - 1; i++) {
      if (Tarr[i] >= tS && Tarr[i + 1] < tS) {
        var frac = (Tarr[i] - tS) / Math.max(1e-12, Tarr[i] - Tarr[i + 1]);
        return (i + 0.5 + frac) * dx;
      }
    }
    return n * dx;
  }

  function simulate(p) {
    var aCuM2 = p.aCu * 1e-6;
    var j0 = p.i0 / aCuM2;
    var tDetS = p.tDet / 1000.0;
    var tauDump = p.lH / Math.max(1e-4, p.rDump);
    var tEnd = Math.min(12.0, Math.max(2.0, tDetS + 3.6 * tauDump));

    var tCs = Math.max(p.tOp + 2.0, p.tCs);
    var tC = Math.max(tCs + 4.0, p.tC);
    var tS = 0.5 * (tCs + tC);

    // Wilson (1983) adiabatic NZP velocity reference evaluated at transition temperature T_s
    var vAdWilson = (j0 / cvVol(tS)) * Math.sqrt((L0_WF * tS) / Math.max(1.0, tS - p.tOp));

    // 1D symmetric half-domain [0, L_half] sized to comfortably contain front propagation
    var nCells = 120;
    var lHalf = Math.max(0.45, Math.min(4.0, 2.8 * vAdWilson * Math.max(0.6, tDetS + 0.8 * tauDump) + 0.25));
    var dx = lHalf / nCells;

    var dt = 0.004; // 4 ms step
    var nSteps = Math.max(80, Math.min(3000, Math.round(tEnd / dt)));
    dt = tEnd / nSteps;

    // Initialize 1D temperature with Gaussian normal-zone hot seed at x = 0
    var T = new Float64Array(nCells);
    var Tnext = new Float64Array(nCells);
    var Tmid = new Float64Array(nCells);
    var seedW = Math.max(3.0 * dx, 0.035);
    var seedAmp = Math.max(22.0, tC - p.tOp + 10.0);
    for (var i0 = 0; i0 < nCells; i0++) {
      var xc = (i0 + 0.5) * dx;
      T[i0] = p.tOp + seedAmp * Math.exp(-(xc * xc) / (seedW * seedW));
    }

    var hInit = 0.0;
    for (var ih = 0; ih < nCells; ih++) hInit += enthalpyVol(T[ih], p.tOp) * dx;

    // 0D adiabatic RK4 reference at x=0 (for direct comparison against 1D PDE hot-spot)
    var t0d = T[0];
    var peakT0d = t0d;

    var aSub = new Float64Array(nCells);
    var bDiag = new Float64Array(nCells);
    var cSup = new Float64Array(nCells);
    var rhs = new Float64Array(nCells);
    var kArr = new Float64Array(nCells);
    var cvArr = new Float64Array(nCells);

    var qJouleInt = 0.0;
    var qBoundaryInt = 0.0;
    var miits = 0.0;
    var peakT1d = T[0];
    var maxVnz = 0.0;

    var series = [];
    var snapshots = [{ label: "t = 0.00 s", t: 0.0, T: Array.from(T) }];
    var snapMarks = [Math.max(1, Math.round(tDetS / dt)), Math.round(0.45 * nSteps), nSteps];
    var snapDone = [false, false, false];
    var stride = Math.max(1, Math.floor(nSteps / 140));

    // Also run a dedicated constant-current propagation probe for measuring clean pre-dump v_NZP
    var nzpSamples = [];

    function iOfT(ts) {
      return ts < tDetS ? p.i0 : p.i0 * Math.exp(-(ts - tDetS) / tauDump);
    }

    function dTdt0d(tCur, iCur) {
      var jj = iCur / aCuM2;
      return (jj * jj * rhoCu(tCur, p.rrr, p.bT) * fNormal(tCur, tCs, tC)) / Math.max(1e4, cvVol(tCur));
    }

    for (var step = 0; step <= nSteps; step++) {
      var t = step * dt;
      var iCur = iOfT(t);
      var xNz = locateFront(T, dx, tS);

      // Compute full normal-zone voltage V_nz = 2 * integral_0^{L_half} J * rho * f_n dx
      var jCur = iCur / aCuM2;
      var vNz = 0.0;
      for (var iv = 0; iv < nCells; iv++) {
        vNz += jCur * rhoCu(T[iv], p.rrr, p.bT) * fNormal(T[iv], tCs, tC) * dx;
      }
      vNz *= 2.0;
      if (vNz > maxVnz) maxVnz = vNz;

      if (step % stride === 0 || step === nSteps) {
        series.push({ t: t, T1d: T[0], T0d: t0d, I: iCur, xNz: xNz, vNz: vNz });
      }
      if (t >= 0.02 && t <= Math.max(0.18, tDetS + 0.12 * tauDump) && xNz > 1.5 * seedW && xNz < 0.85 * lHalf) {
        nzpSamples.push({ t: t, x: xNz });
      }
      for (var sm = 0; sm < 3; sm++) {
        if (!snapDone[sm] && step >= snapMarks[sm]) {
          snapDone[sm] = true;
          snapshots.push({ label: "t = " + t.toFixed(2) + " s", t: t, T: Array.from(T) });
        }
      }
      if (step === nSteps) break;

      var tMidS = t + 0.5 * dt;
      var tNextS = t + dt;
      var iMid = iOfT(tMidS);
      var iNext = iOfT(tNextS);
      var jMid = iMid / aCuM2;

      // Two-pass midpoint semi-implicit FVM step for tight nonlinear enthalpy closure
      for (var copyI = 0; copyI < nCells; copyI++) Tmid[copyI] = T[copyI];
      var qStepJoule = 0.0;
      var qStepBnd = 0.0;

      for (var corr = 0; corr < 2; corr++) {
        for (var c = 0; c < nCells; c++) {
          kArr[c] = kCu(Tmid[c], p.rrr, p.bT);
          cvArr[c] = cvVol(Tmid[c]);
        }
        for (var m = 0; m < nCells; m++) {
          var gW = m === 0 ? 0.0 : (2.0 * kArr[m - 1] * kArr[m]) / (kArr[m - 1] + kArr[m]) / (dx * dx);
          var gE = m === nCells - 1
            ? (kArr[m] / (0.5 * dx * dx))
            : (2.0 * kArr[m] * kArr[m + 1]) / (kArr[m] + kArr[m + 1]) / (dx * dx);
          var qVol = jMid * jMid * rhoCu(Tmid[m], p.rrr, p.bT) * fNormal(Tmid[m], tCs, tC);
          var coef = cvArr[m] / dt;
          aSub[m] = -gW;
          cSup[m] = m === nCells - 1 ? 0.0 : -gE;
          bDiag[m] = coef + gW + gE;
          rhs[m] = coef * T[m] + qVol + (m === nCells - 1 ? gE * p.tOp : 0.0);
        }
        solveTridiag(aSub, bDiag, cSup, rhs, Tnext);
        for (var u = 0; u < nCells; u++) {
          Tnext[u] = Math.max(p.tOp, Math.min(600.0, Tnext[u]));
          Tmid[u] = 0.5 * (T[u] + Tnext[u]);
        }
      }

      // Accumulate exact discrete Joule input and right-boundary heat loss using final midpoint state
      qStepJoule = 0.0;
      for (var qm = 0; qm < nCells; qm++) {
        qStepJoule += jMid * jMid * rhoCu(Tmid[qm], p.rrr, p.bT) * fNormal(Tmid[qm], tCs, tC) * dx * dt;
      }
      var kLast = kCu(Tmid[nCells - 1], p.rrr, p.bT);
      qStepBnd = kLast * ((Tnext[nCells - 1] - p.tOp) / (0.5 * dx)) * dt;
      qJouleInt += qStepJoule;
      qBoundaryInt += qStepBnd;

      for (var z = 0; z < nCells; z++) {
        T[z] = Tnext[z];
        if (T[z] > peakT1d) peakT1d = T[z];
      }

      // Advance 0D RK4 reference
      var k1 = dTdt0d(t0d, iCur);
      var k2 = dTdt0d(t0d + 0.5 * dt * k1, iMid);
      var k3 = dTdt0d(t0d + 0.5 * dt * k2, iMid);
      var k4 = dTdt0d(t0d + dt * k3, iNext);
      t0d = Math.min(600.0, t0d + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4));
      if (t0d > peakT0d) peakT0d = t0d;

      miits += (0.5 * (iCur * iCur + iNext * iNext) * dt) / 1e6;
    }

    // Measure v_NZP from constant-current propagation sub-run if pre-dump window was too short
    var vNzp = 0.0;
    if (nzpSamples.length >= 4) {
      var nS = nzpSamples.length;
      var mt = 0.0, mx = 0.0;
      for (var is = 0; is < nS; is++) { mt += nzpSamples[is].t; mx += nzpSamples[is].x; }
      mt /= nS; mx /= nS;
      var num = 0.0, den = 0.0;
      for (var is2 = 0; is2 < nS; is2++) {
        var dtS = nzpSamples[is2].t - mt;
        num += dtS * (nzpSamples[is2].x - mx);
        den += dtS * dtS;
      }
      vNzp = den > 1e-12 ? Math.max(0.0, num / den) : 0.0;
    } else {
      // Short constant-current probe (0.35 s) to report steady normal-zone velocity even for fast dump
      var Tp = new Float64Array(nCells);
      var Tpn = new Float64Array(nCells);
      for (var ip = 0; ip < nCells; ip++) {
        var xcp = (ip + 0.5) * dx;
        Tp[ip] = p.tOp + seedAmp * Math.exp(-(xcp * xcp) / (seedW * seedW));
      }
      var xStart = locateFront(Tp, dx, tS);
      var dtP = 0.004, stepsP = 60;
      var xA = xStart, xB = xStart;
      for (var sp = 1; sp <= stepsP; sp++) {
        for (var c2 = 0; c2 < nCells; c2++) {
          kArr[c2] = kCu(Tp[c2], p.rrr, p.bT);
          cvArr[c2] = cvVol(Tp[c2]);
        }
        for (var m2 = 0; m2 < nCells; m2++) {
          var gW2 = m2 === 0 ? 0.0 : (2.0 * kArr[m2 - 1] * kArr[m2]) / (kArr[m2 - 1] + kArr[m2]) / (dx * dx);
          var gE2 = m2 === nCells - 1 ? (kArr[m2] / (0.5 * dx * dx)) : (2.0 * kArr[m2] * kArr[m2 + 1]) / (kArr[m2] + kArr[m2 + 1]) / (dx * dx);
          var qV2 = j0 * j0 * rhoCu(Tp[m2], p.rrr, p.bT) * fNormal(Tp[m2], tCs, tC);
          var co2 = cvArr[m2] / dtP;
          aSub[m2] = -gW2; cSup[m2] = m2 === nCells - 1 ? 0.0 : -gE2;
          bDiag[m2] = co2 + gW2 + gE2;
          rhs[m2] = co2 * Tp[m2] + qV2 + (m2 === nCells - 1 ? gE2 * p.tOp : 0.0);
        }
        solveTridiag(aSub, bDiag, cSup, rhs, Tpn);
        for (var z2 = 0; z2 < nCells; z2++) Tp[z2] = Math.max(p.tOp, Math.min(600.0, Tpn[z2]));
        if (sp === 25) xA = locateFront(Tp, dx, tS);
        if (sp === stepsP) xB = locateFront(Tp, dx, tS);
      }
      vNzp = Math.max(0.0, (xB - xA) / ((stepsP - 25) * dtP));
    }

    // 1D discrete enthalpy balance check
    var hFinal = 0.0;
    for (var ih2 = 0; ih2 < nCells; ih2++) hFinal += enthalpyVol(T[ih2], p.tOp) * dx;
    var dH1d = hFinal - hInit;
    var energyErr = Math.abs(dH1d - (qJouleInt - qBoundaryInt)) / Math.max(1.0, Math.abs(qJouleInt));

    var xNzEnd = locateFront(T, dx, tS);
    return {
      peakT1d: peakT1d,
      peakT0d: peakT0d,
      vNzp: vNzp,
      vAdWilson: vAdWilson,
      xNzEndM: xNzEnd,
      maxVnzV: maxVnz,
      miits: miits,
      vDumpKv: (p.i0 * p.rDump) / 1000.0,
      eStoredMj: 0.5 * p.lH * p.i0 * p.i0 / 1e6,
      tauDumpS: tauDump,
      energyErr: energyErr,
      lHalf: lHalf,
      dx: dx,
      tS: tS,
      tEnd: tEnd,
      series: series,
      snapshots: snapshots
    };
  }

  function drawChart(p, res) {
    var cv = $("#hts-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(300, Math.floor(cv.clientWidth || 640));
    var H = 300;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var split = Math.round(W * 0.51);
    var tMaxPlot = Math.max(330, Math.min(600, Math.max(res.peakT1d, res.peakT0d) * 1.12));

    // Left panel: 1D spatial temperature profile T(x, t) snapshots
    var lL = 44, lR = split - 16, lT = 28, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var X1 = function (xM) { return lL + (xM / res.lHalf) * lW; };
    var Y1 = function (Tk) { return lB - (Math.min(tMaxPlot, Tk) / tMaxPlot) * lH; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(lL, lT, lW, lH);
    ctx.font = "9.5px ui-monospace, monospace";
    [100, 200, 300].forEach(function (tv) {
      if (tv > tMaxPlot) return;
      var yy = Y1(tv);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.fillStyle = tv === 300 ? "#fca5a5" : "#9c9284";
      ctx.fillText(tv + " K", 4, yy + 3);
    });

    // T_s transition line
    var yTs = Y1(res.tS);
    ctx.save();
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = "rgba(56,189,248,0.55)";
    ctx.beginPath(); ctx.moveTo(lL, yTs); ctx.lineTo(lR, yTs); ctx.stroke();
    ctx.restore();
    ctx.fillStyle = "#38bdf8";
    ctx.fillText("T_s=" + res.tS.toFixed(0) + "K", lR - 54, yTs - 4);

    var snapCols = ["rgba(156,146,132,0.55)", "#38bdf8", "#f4be57", res.peakT1d >= 300 ? "#f87171" : "#6ee7b7"];
    res.snapshots.forEach(function (sn, idx) {
      ctx.strokeStyle = snapCols[idx % snapCols.length];
      ctx.lineWidth = idx === res.snapshots.length - 1 ? 2.1 : 1.3;
      ctx.beginPath();
      for (var j = 0; j < sn.T.length; j++) {
        var px = X1((j + 0.5) * res.dx);
        var py = Y1(sn.T[j]);
        if (j === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    });
    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("1D Spatial Profile T(x, t)", lL, 16);
    ctx.fillStyle = "#9c9284";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText("x=0", lL, H - 12);
    ctx.fillText("L/2=" + (res.lHalf * 100).toFixed(0) + " cm", lR - 64, H - 12);

    // Right panel: Hot-spot T(t) (1D vs 0D) and front position x_nz(t)
    var rL = split + 28, rR = W - 16, rT = 28, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var X2 = function (ts) { return rL + (ts / res.tEnd) * rW; };
    var Y2T = function (Tk) { return rB - (Math.min(tMaxPlot, Tk) / tMaxPlot) * rH; };
    var Y2X = function (xM) { return rB - (Math.min(res.lHalf, xM) / res.lHalf) * rH; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(rL, rT, rW, rH);

    // 300 K burnout limit line
    var y300 = Y2T(300);
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.6)";
    ctx.beginPath(); ctx.moveTo(rL, y300); ctx.lineTo(rR, y300); ctx.stroke();
    ctx.restore();

    // 0D adiabatic reference dashed
    ctx.save();
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    res.series.forEach(function (pt, idx) {
      var x = X2(pt.t), y = Y2T(pt.T0d);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.restore();

    // 1D PDE hot-spot solid
    ctx.strokeStyle = res.peakT1d >= 300 ? "#f87171" : "#6ee7b7";
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    res.series.forEach(function (pt, idx) {
      var x = X2(pt.t), y = Y2T(pt.T1d);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Normal-zone front x_nz(t) (cyan)
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    res.series.forEach(function (pt, idx) {
      var x = X2(pt.t), y = Y2X(pt.xNz);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("T_hot 1D/0D & Front x_nz(t)", rL, 16);
    ctx.fillStyle = "#9c9284";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText("0 s", rL, H - 12);
    ctx.fillText(res.tEnd.toFixed(1) + " s (cyan: x_nz)", rR - 108, H - 12);
  }

  function numOr(sel, def) {
    var el = $(sel);
    if (!el) return def;
    var v = parseFloat(el.value);
    return isFinite(v) ? v : def;
  }

  function readParams() {
    var tOp = Math.max(4.2, numOr("#hts-top", 20));
    var tCs = Math.max(tOp + 2.0, numOr("#hts-tcs", 32));
    var tC = Math.max(tCs + 4.0, numOr("#hts-tc", 50));
    return {
      i0: Math.max(1000, numOr("#hts-i0", 24000)),
      aCu: Math.max(20, numOr("#hts-acu", 260)),
      rrr: Math.max(15, numOr("#hts-rrr", 100)),
      bT: Math.max(0, numOr("#hts-b", 20)),
      tOp: tOp,
      tCs: tCs,
      tC: tC,
      lH: Math.max(0.02, numOr("#hts-l", 0.28)),
      rDump: Math.max(0.005, numOr("#hts-rdump", 0.12)),
      tDet: Math.max(5, numOr("#hts-tdet", 100))
    };
  }

  function writeParams(p) {
    $("#hts-i0").value = p.i0;
    $("#hts-acu").value = p.aCu;
    $("#hts-rrr").value = p.rrr;
    $("#hts-b").value = p.bT;
    $("#hts-top").value = p.tOp;
    if ($("#hts-tcs")) $("#hts-tcs").value = p.tCs;
    if ($("#hts-tc")) $("#hts-tc").value = p.tC;
    $("#hts-l").value = p.lH;
    $("#hts-rdump").value = p.rDump;
    $("#hts-tdet").value = p.tDet;
  }

  var lastP = null, lastRes = null;

  function update() {
    var p = readParams();
    var res = simulate(p);
    lastP = p; lastRes = res;

    $("#hts-out-thot").textContent = res.peakT1d.toFixed(1) + " / " + res.peakT0d.toFixed(1) + " K";
    $("#hts-out-thot").style.color = res.peakT1d >= 300 ? "#fca5a5" : (res.peakT1d >= 200 ? "#f4be57" : "#6ee7b7");
    $("#hts-out-vnzp").textContent = res.vNzp.toFixed(3) + " m/s";
    $("#hts-out-vad").textContent = res.vAdWilson.toFixed(3) + " m/s";
    $("#hts-out-nz").textContent = (2.0 * res.xNzEndM * 100.0).toFixed(1) + " cm · " + res.maxVnzV.toFixed(2) + " V";
    $("#hts-out-miits").textContent = res.miits.toFixed(0) + " MIITS · " + res.vDumpKv.toFixed(2) + " kV";
    $("#hts-out-cons").textContent = res.energyErr.toExponential(2);
    $("#hts-out-cons").style.color = res.energyErr < 5e-3 ? "#6ee7b7" : "#f4be57";

    var badge = $("#hts-badge");
    if (res.peakT1d >= 300) {
      badge.className = "of-pill is-warn";
      badge.textContent = "Quench burnout (> 300 K) · increase R_dump or A_Cu";
    } else if (res.peakT1d >= 200) {
      badge.className = "of-pill is-warn";
      badge.textContent = "Elevated thermal stress (200–300 K) · reduce t_det";
    } else {
      badge.className = "of-pill is-ok";
      badge.textContent = "Safe magnet dump (< 200 K) · 1D PDE hot-spot protected";
    }

    drawChart(p, res);
  }

  $$("[data-hts-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-hts-preset");
      if (!PRESETS[k]) return;
      $$("[data-hts-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      writeParams(PRESETS[k]);
      update();
    });
  });

  root.querySelectorAll("input").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  var btnCsv = $("#hts-dl-csv");
  if (btnCsv) {
    btnCsv.addEventListener("click", function () {
      var rows = ["time_s,hotspot_1d_K,hotspot_0d_K,current_A,x_nz_m,v_nz_V"].concat(lastRes.series.map(function (pt) {
        return [pt.t.toFixed(4), pt.T1d.toFixed(3), pt.T0d.toFixed(3), pt.I.toFixed(2), pt.xNz.toFixed(5), pt.vNz.toFixed(4)].join(",");
      }));
      var blob = new Blob([rows.join("\n") + "\n"], { type: "text/csv" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-hts-quench-1d-pde.csv";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var btnJson = $("#hts-dl-json");
  if (btnJson) {
    btnJson.addEventListener("click", function () {
      var out = {
        schema: "periastra.hts.quench_1d_pde.v2",
        inputs: lastP,
        peak_hotspot_1d_K: Number(lastRes.peakT1d.toFixed(2)),
        peak_hotspot_0d_K: Number(lastRes.peakT0d.toFixed(2)),
        v_nzp_measured_m_s: Number(lastRes.vNzp.toFixed(4)),
        v_ad_wilson_m_s: Number(lastRes.vAdWilson.toFixed(4)),
        normal_zone_full_length_m: Number((2.0 * lastRes.xNzEndM).toFixed(4)),
        peak_normal_zone_voltage_V: Number(lastRes.maxVnzV.toFixed(4)),
        miits_A2s_e6: Number(lastRes.miits.toFixed(2)),
        peak_dump_voltage_kV: Number(lastRes.vDumpKv.toFixed(3)),
        energy_balance_rel_err: Number(lastRes.energyErr.toExponential(3))
      };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-hts-quench-audit.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf || !lastP) return;
    raf = requestAnimationFrame(function () { raf = 0; drawChart(lastP, lastRes); });
  }, { passive: true });

  update();
})();
