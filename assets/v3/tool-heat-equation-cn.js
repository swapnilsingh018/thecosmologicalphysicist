/* Periastra Workbench — 1D Parabolic Heat Equation: Crank–Nicolson vs. Explicit FTCS & Backward Euler
 * Pure client-side float64 solver (zero external CDN, zero upload).
 * Solves dT/dt = alpha * d2T/dx2 on [0, L] with homogeneous Dirichlet BCs via:
 *   1. Exact Fourier Eigenseries (exact analytical / 80-mode sine series)
 *   2. Crank-Nicolson (theta = 0.5) via exact Thomas tridiagonal elimination
 *   3. Backward Euler (theta = 1.0) via Thomas tridiagonal elimination
 *   4. Explicit FTCS (theta = 0.0) illustrating Von Neumann stability limit Fo <= 0.50
 * Computes L2/L_inf norms, 2-grid spatial refinement order, Von Neumann |G(kappa*dx)| spectrum,
 * LaTeX booktabs summary, CSV export, shareable URL state, and WebCrypto SHA-256 certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-cn-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    aniso_2d: {
      ic: "gaussian", nx: 48, fo: 0.90, alpha: 1.0, aniso: 0.20, t_end: 0.04, length_m: 1.0
    },
    stable_cn: {
      ic: "sine_nyq", nx: 40, fo: 0.42, alpha: 1.0, aniso: 0.25, t_end: 0.05, length_m: 1.0
    },
    ftcs_blowup: {
      ic: "sine_nyq", nx: 40, fo: 0.65, alpha: 1.0, aniso: 0.25, t_end: 0.05, length_m: 1.0
    },
    step_ringing: {
      ic: "top_hat", nx: 60, fo: 1.80, alpha: 1.0, aniso: 0.50, t_end: 0.025, length_m: 1.0
    },
    gaussian_refine: {
      ic: "gaussian", nx: 56, fo: 0.90, alpha: 1.0, aniso: 1.0, t_end: 0.03, length_m: 1.0
    }
  };

  var FIELDS = ["ic", "nx", "fo", "alpha", "aniso", "t_end", "length_m"];
  var lastCert = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var el = $("#cn-" + id);
      var v = el ? parseFloat(el.value) : def;
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var icVal = $("#cn-ic").value;
    if (icVal !== "sine_nyq" && icVal !== "top_hat" && icVal !== "gaussian") icVal = "sine_nyq";
    return {
      ic: icVal,
      nx: Math.round(getN("nx", 40, 16, 120)),
      fo: getN("fo", 0.65, 0.10, 2.50),
      alpha: getN("alpha", 1.0, 0.05, 5.0),
      aniso: getN("aniso", 0.25, 0.10, 4.0),
      t_end: getN("t_end", 0.05, 0.002, 0.5),
      length_m: getN("length_m", 1.0, 0.2, 5.0)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#cn-" + k);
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

  function initialValue(ic, x, L, idx) {
    var s = x / L;
    if (ic === "top_hat") {
      return (s >= 0.30 && s <= 0.70) ? 1.0 : 0.0;
    }
    if (ic === "gaussian") {
      var val = Math.exp(-Math.pow((s - 0.5) / 0.11, 2));
      var edge = Math.exp(-Math.pow(0.5 / 0.11, 2));
      return Math.max(0.0, val - edge);
    }
    // Single fundamental mode + 1e-12 IEEE float64 Nyquist perturbation
    return Math.sin(Math.PI * s) + (idx % 2 === 1 ? 1e-12 : -1e-12);
  }

  function computeFourierCoeffs(ic, L, nModes) {
    var coeffs = new Array(nModes + 1);
    coeffs[0] = 0.0;
    if (ic === "sine_nyq") {
      for (var k = 1; k <= nModes; k++) coeffs[k] = (k === 1 ? 1.0 : 0.0);
      return coeffs;
    }
    if (ic === "top_hat") {
      for (var m = 1; m <= nModes; m++) {
        coeffs[m] = (2.0 / (m * Math.PI)) * (Math.cos(m * Math.PI * 0.30) - Math.cos(m * Math.PI * 0.70));
      }
      return coeffs;
    }
    // Gaussian: high-resolution composite Simpson/midpoint quadrature over 400 intervals
    var nQ = 400;
    var h = L / nQ;
    for (var j = 1; j <= nModes; j++) {
      var sum = 0.0;
      for (var q = 0; q < nQ; q++) {
        var xm = (q + 0.5) * h;
        sum += initialValue("gaussian", xm, L, 0) * Math.sin((j * Math.PI * xm) / L);
      }
      coeffs[j] = (2.0 / L) * sum * h;
    }
    return coeffs;
  }

  function evalFourier(coeffs, x, t, alpha, L) {
    var val = 0.0;
    for (var k = 1; k < coeffs.length; k++) {
      if (Math.abs(coeffs[k]) < 1e-15) continue;
      var lam = (k * Math.PI) / L;
      val += coeffs[k] * Math.exp(-alpha * lam * lam * t) * Math.sin(lam * x);
    }
    return val;
  }

  function runThetaScheme(nx, fo, nSteps, theta, ic, L) {
    var u = new Float64Array(nx + 1);
    var dx = L / nx;
    for (var i = 0; i <= nx; i++) {
      u[i] = (i === 0 || i === nx) ? 0.0 : initialValue(ic, i * dx, L, i);
    }

    var m = nx - 1;
    var a = -theta * fo;
    var b = 1.0 + 2.0 * theta * fo;
    var c = -theta * fo;
    var rhs = new Float64Array(m);
    var cp = new Float64Array(m);
    var dp = new Float64Array(m);

    for (var step = 0; step < nSteps; step++) {
      for (var j = 0; j < m; j++) {
        var idx = j + 1;
        rhs[j] = (1.0 - theta) * fo * u[idx - 1]
               + (1.0 - 2.0 * (1.0 - theta) * fo) * u[idx]
               + (1.0 - theta) * fo * u[idx + 1];
      }
      if (theta === 0.0) {
        for (var k = 0; k < m; k++) u[k + 1] = rhs[k];
        continue;
      }
      cp[0] = c / b;
      dp[0] = rhs[0] / b;
      for (var r = 1; r < m; r++) {
        var denom = b - a * cp[r - 1];
        cp[r] = (r < m - 1) ? (c / denom) : 0.0;
        dp[r] = (rhs[r] - a * dp[r - 1]) / denom;
      }
      u[nx - 1] = dp[m - 1];
      for (var s = m - 2; s >= 0; s--) {
        u[s + 1] = dp[s] - cp[s] * u[s + 2];
      }
    }
    return u;
  }

  function errorNorms(u, exact, dx) {
    var l2 = 0.0, linf = 0.0, nx = u.length - 1;
    for (var i = 1; i < nx; i++) {
      if (!isFinite(u[i]) || !isFinite(exact[i])) return { l2: Infinity, linf: Infinity };
      var e = Math.abs(u[i] - exact[i]);
      if (e > linf) linf = e;
      l2 += e * e * dx;
    }
    var outL2 = Math.sqrt(l2);
    return { l2: isFinite(outL2) ? outL2 : Infinity, linf: isFinite(linf) ? linf : Infinity };
  }

  function solveTridiagConst(a, b, c, rhs, out, m, cp, dp) {
    cp[0] = c / b;
    dp[0] = rhs[0] / b;
    for (var r = 1; r < m; r++) {
      var denom = b - a * cp[r - 1];
      cp[r] = (r < m - 1) ? (c / denom) : 0.0;
      dp[r] = (rhs[r] - a * dp[r - 1]) / denom;
    }
    out[m - 1] = dp[m - 1];
    for (var s = m - 2; s >= 0; s--) {
      out[s] = dp[s] - cp[s] * out[s + 1];
    }
  }

  function solve2DADI(p, tActual) {
    var n2 = 36;
    var h = p.length_m / n2;
    var alphaX = p.alpha;
    var alphaY = p.alpha * p.aniso;
    var dt2 = (p.fo * h * h) / Math.max(alphaX, alphaY);
    var nSteps2 = Math.max(2, Math.min(400, Math.round(tActual / dt2)));
    var dt = tActual / nSteps2;
    var rx = (0.5 * alphaX * dt) / (h * h);
    var ry = (0.5 * alphaY * dt) / (h * h);

    var stride = n2 + 1;
    var T = new Float64Array(stride * stride);
    var Thalf = new Float64Array(stride * stride);

    // Separable 2D initial condition T(x, y, 0) = f(x) * f(y) so exact 2D Fourier product is closed-form!
    var f1d = new Float64Array(stride);
    for (var i = 1; i < n2; i++) {
      var x = i * h;
      if (p.ic === "sine_nyq") f1d[i] = Math.sin((Math.PI * x) / p.length_m);
      else f1d[i] = initialValue(p.ic, x, p.length_m, 0);
    }
    for (var j = 1; j < n2; j++) {
      for (var i2 = 1; i2 < n2; i2++) {
        T[j * stride + i2] = f1d[i2] * f1d[j];
      }
    }

    var m = n2 - 1;
    var rhs = new Float64Array(m);
    var sol = new Float64Array(m);
    var cp = new Float64Array(m);
    var dp = new Float64Array(m);

    for (var step = 0; step < nSteps2; step++) {
      // Sweep 1: implicit in x, explicit in y -> Thalf
      for (var j1 = 1; j1 < n2; j1++) {
        var rowOff = j1 * stride;
        var prevRow = (j1 - 1) * stride;
        var nextRow = (j1 + 1) * stride;
        for (var ii = 1; ii < n2; ii++) {
          rhs[ii - 1] = ry * T[prevRow + ii] + (1.0 - 2.0 * ry) * T[rowOff + ii] + ry * T[nextRow + ii];
        }
        solveTridiagConst(-rx, 1.0 + 2.0 * rx, -rx, rhs, sol, m, cp, dp);
        for (var ii2 = 1; ii2 < n2; ii2++) {
          Thalf[rowOff + ii2] = sol[ii2 - 1];
        }
      }
      // Sweep 2: implicit in y, explicit in x -> T
      for (var iCol = 1; iCol < n2; iCol++) {
        for (var jj = 1; jj < n2; jj++) {
          var idx = jj * stride + iCol;
          rhs[jj - 1] = rx * Thalf[idx - 1] + (1.0 - 2.0 * rx) * Thalf[idx] + rx * Thalf[idx + 1];
        }
        solveTridiagConst(-ry, 1.0 + 2.0 * ry, -ry, rhs, sol, m, cp, dp);
        for (var jj2 = 1; jj2 < n2; jj2++) {
          T[jj2 * stride + iCol] = sol[jj2 - 1];
        }
      }
    }

    // Exact 2D separable Fourier solution: U_exact(x, y, t) = u_1D(x, t; alphaX) * u_1D(y, t; alphaY)
    var coeffs = computeFourierCoeffs(p.ic, p.length_m, 70);
    var exX = new Float64Array(stride);
    var exY = new Float64Array(stride);
    for (var k = 1; k < n2; k++) {
      exX[k] = evalFourier(coeffs, k * h, tActual, alphaX, p.length_m);
      exY[k] = evalFourier(coeffs, k * h, tActual, alphaY, p.length_m);
    }

    var l2Sq = 0.0, linf = 0.0, peak = 0.0;
    for (var jy = 1; jy < n2; jy++) {
      for (var ix = 1; ix < n2; ix++) {
        var val = T[jy * stride + ix];
        if (val > peak) peak = val;
        var ex = exX[ix] * exY[jy];
        var err = Math.abs(val - ex);
        if (err > linf) linf = err;
        l2Sq += err * err * h * h;
      }
    }

    var mid = Math.floor(n2 / 2);
    var midX = new Float64Array(stride);
    var midY = new Float64Array(stride);
    var midExactX = new Float64Array(stride);
    var midExactY = new Float64Array(stride);
    for (var k2 = 0; k2 <= n2; k2++) {
      midX[k2] = T[mid * stride + k2];
      midY[k2] = T[k2 * stride + mid];
      midExactX[k2] = exX[k2] * exY[mid];
      midExactY[k2] = exX[mid] * exY[k2];
    }

    return {
      n2: n2,
      h: h,
      dt: dt,
      nSteps: nSteps2,
      foX: 2.0 * rx,
      foY: 2.0 * ry,
      field: T,
      midX: midX,
      midY: midY,
      midExactX: midExactX,
      midExactY: midExactY,
      l2: Math.sqrt(l2Sq),
      linf: linf,
      peak: peak
    };
  }

  function solveAll(p) {
    var dx = p.length_m / p.nx;
    var dtTarget = (p.fo * dx * dx) / p.alpha;
    var nSteps = Math.max(1, Math.round(p.t_end / dtTarget));
    var tActual = nSteps * dtTarget;
    var coeffs = computeFourierCoeffs(p.ic, p.length_m, 90);

    var exact = new Float64Array(p.nx + 1);
    for (var i = 0; i <= p.nx; i++) {
      exact[i] = (i === 0 || i === p.nx) ? 0.0 : evalFourier(coeffs, i * dx, tActual, p.alpha, p.length_m);
    }

    var uCN = runThetaScheme(p.nx, p.fo, nSteps, 0.5, p.ic, p.length_m);
    var uBE = runThetaScheme(p.nx, p.fo, nSteps, 1.0, p.ic, p.length_m);
    var uFTCS = runThetaScheme(p.nx, p.fo, nSteps, 0.0, p.ic, p.length_m);

    var errCN = errorNorms(uCN, exact, dx);
    var errBE = errorNorms(uBE, exact, dx);
    var errFTCS = errorNorms(uFTCS, exact, dx);

    // 2x grid refinement observed order check for Crank-Nicolson at identical Fo
    var nFine = p.nx * 2;
    var dxFine = p.length_m / nFine;
    var uCNFine = runThetaScheme(nFine, p.fo, nSteps * 4, 0.5, p.ic, p.length_m);
    var exactFine = new Float64Array(nFine + 1);
    for (var j = 0; j <= nFine; j++) {
      exactFine[j] = (j === 0 || j === nFine) ? 0.0 : evalFourier(coeffs, j * dxFine, tActual, p.alpha, p.length_m);
    }
    var errCNFine = errorNorms(uCNFine, exactFine, dxFine);
    var orderCN = (errCN.l2 > 1e-14 && errCNFine.l2 > 1e-14) ? Math.log(errCN.l2 / errCNFine.l2) / Math.LN2 : 2.0;

    // Coupled 2D Anisotropic Peaceman-Rachford ADI solve at identical horizon tActual
    var adi2d = solve2DADI(p, tActual);

    // Von Neumann amplification spectrum across beta = kappa * dx in [0, pi]
    var spec = [];
    for (var s = 0; s <= 60; s++) {
      var beta = (s / 60) * Math.PI;
      var sn = Math.sin(0.5 * beta);
      var s2 = sn * sn;
      var gExact = Math.exp(-p.fo * beta * beta);
      var gFTCS = Math.abs(1.0 - 4.0 * p.fo * s2);
      var gBE = 1.0 / (1.0 + 4.0 * p.fo * s2);
      var gCN = (1.0 - 2.0 * p.fo * s2) / (1.0 + 2.0 * p.fo * s2);
      spec.push({
        beta: beta,
        gExact: gExact,
        gFTCS: gFTCS,
        gBE: gBE,
        gCNabs: Math.abs(gCN),
        gCNsigned: gCN
      });
    }

    var ftcsNyquistG = 1.0 - 4.0 * p.fo;
    var cnNyquistG = (1.0 - 2.0 * p.fo) / (1.0 + 2.0 * p.fo);
    var ftcsStable = p.fo <= 0.50 + 1e-12;
    var maxAbsFTCS = 0.0;
    for (var k = 0; k <= p.nx; k++) maxAbsFTCS = Math.max(maxAbsFTCS, Math.abs(uFTCS[k]));

    return {
      dx: dx,
      dt: dtTarget,
      nSteps: nSteps,
      tActual: tActual,
      exact: exact,
      uCN: uCN,
      uBE: uBE,
      uFTCS: uFTCS,
      errCN: errCN,
      errBE: errBE,
      errFTCS: errFTCS,
      orderCN: orderCN,
      adi2d: adi2d,
      spec: spec,
      ftcsNyquistG: ftcsNyquistG,
      cnNyquistG: cnNyquistG,
      ftcsStable: ftcsStable,
      ftcsBleed: !ftcsStable || !isFinite(maxAbsFTCS) || maxAbsFTCS > 2.5
    };
  }

  function drawCanvas(p, res) {
    var cv = $("#cn-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(320, (cv.parentElement.clientWidth || 680) - 12);
    var H = 290;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    cv.style.height = H + "px";
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var split = Math.round(W * 0.52);

    // Left Panel: Spatial Field T(x, t_end)
    var lL = 46, lR = split - 18, lT = 30, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var yMin = -0.15, yMax = 1.15;
    var X1 = function (i) { return lL + (i / p.nx) * lW; };
    var Y1 = function (val) {
      var cl = Math.max(yMin, Math.min(yMax, val));
      return lT + (1 - (cl - yMin) / (yMax - yMin)) * lH;
    };

    ctx.font = "11px monospace";
    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Temperature Field T(x, t_end = " + res.tActual.toFixed(3) + "s)", lL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    [0.0, 0.25, 0.50, 0.75, 1.0].forEach(function (tv) {
      var yy = Y1(tv);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(tv.toFixed(2), lL - 5, yy + 3);
    });
    for (var ix = 0; ix <= 4; ix++) {
      var xx = lL + (ix / 4) * lW;
      ctx.beginPath(); ctx.moveTo(xx, lT); ctx.lineTo(xx, lB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText((p.length_m * ix / 4).toFixed(2), xx, lB + 15);
    }

    function plotField(arr, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      for (var i = 0; i < arr.length; i++) {
        var px = X1(i), py = Y1(isFinite(arr[i]) ? arr[i] : yMax);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.restore();
    }

    plotField(res.uFTCS, "#f87171", 1.7, [4, 3]);
    plotField(res.uBE, "#a78bfa", 1.7, [2, 2]);
    plotField(res.exact, "#6ee7b7", 2.0, null);
    plotField(res.uCN, "#f4be57", 2.4, null);

    // Right Panel: Von Neumann Amplification Factor |G(kappa * dx)|
    var rL = split + 46, rR = W - 16, rT = 30, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var gMax = Math.max(1.4, Math.min(4.5, Math.abs(res.ftcsNyquistG) * 1.12));
    var X2 = function (beta) { return rL + (beta / Math.PI) * rW; };
    var Y2 = function (g) { return rT + (1 - Math.max(0, Math.min(gMax, g)) / gMax) * rH; };

    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Von Neumann Amplification |G(kappa·dx)|", rL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var ig = 0; ig <= 4; ig++) {
      var gv = (gMax * ig) / 4;
      var yy2 = Y2(gv);
      ctx.beginPath(); ctx.moveTo(rL, yy2); ctx.lineTo(rR, yy2); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(gv.toFixed(2), rL - 5, yy2 + 3);
    }
    [[0, "0"], [0.5 * Math.PI, "π/2"], [Math.PI, "π"]].forEach(function (pair) {
      var xx2 = X2(pair[0]);
      ctx.beginPath(); ctx.moveTo(xx2, rT); ctx.lineTo(xx2, rB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(pair[1], xx2, rB + 15);
    });

    // Stability threshold |G| = 1.0
    var y1 = Y2(1.0);
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.85)";
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(rL, y1); ctx.lineTo(rR, y1); ctx.stroke();
    ctx.fillStyle = "#fca5a5";
    ctx.textAlign = "right";
    ctx.fillText("Stability Bound |G|=1", rR - 3, y1 - 5);
    ctx.restore();

    function plotSpec(key, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      res.spec.forEach(function (pt, idx) {
        var px = X2(pt.beta), py = Y2(pt[key]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    plotSpec("gFTCS", "#f87171", 2.0, [4, 3]);
    plotSpec("gBE", "#a78bfa", 1.8, [2, 2]);
    plotSpec("gExact", "#6ee7b7", 1.9, null);
    plotSpec("gCNabs", "#f4be57", 2.3, null);
  }

  function heatColor(u) {
    var t = Math.max(0.0, Math.min(1.0, u));
    // Smooth thermal palette: obsidian -> cobalt -> teal -> gold -> white-hot
    var r, g, b;
    if (t < 0.35) {
      var k = t / 0.35;
      r = Math.round(10 + 18 * k);
      g = Math.round(14 + 62 * k);
      b = Math.round(28 + 115 * k);
    } else if (t < 0.72) {
      var k2 = (t - 0.35) / 0.37;
      r = Math.round(28 + 195 * k2);
      g = Math.round(76 + 98 * k2);
      b = Math.round(143 - 78 * k2);
    } else {
      var k3 = (t - 0.72) / 0.28;
      r = Math.round(223 + 32 * k3);
      g = Math.round(174 + 68 * k3);
      b = Math.round(65 + 145 * k3);
    }
    return "rgb(" + r + "," + g + "," + b + ")";
  }

  function drawADICanvas(p, res) {
    var cv = $("#cn-adi-cv");
    if (!cv || !res.adi2d) return;
    var adi = res.adi2d;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(320, (cv.parentElement.clientWidth || 680) - 12);
    var H = 250;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    cv.style.height = H + "px";
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var padT = 28, padB = 30;
    var mapSize = Math.min(H - padT - padB, Math.floor(W * 0.40));
    var mapL = 42;
    var cell = mapSize / adi.n2;
    var scaleMax = Math.max(1e-6, adi.peak);
    var stride = adi.n2 + 1;

    // Left: 2D anisotropic thermal field heatmap
    for (var jy = 0; jy < adi.n2; jy++) {
      var py = padT + (adi.n2 - 1 - jy) * cell;
      for (var ix = 0; ix < adi.n2; ix++) {
        var v = 0.25 * (
          adi.field[jy * stride + ix] + adi.field[jy * stride + ix + 1] +
          adi.field[(jy + 1) * stride + ix] + adi.field[(jy + 1) * stride + ix + 1]
        );
        ctx.fillStyle = heatColor(v / scaleMax);
        ctx.fillRect(mapL + ix * cell, py, Math.ceil(cell + 0.5), Math.ceil(cell + 0.5));
      }
    }
    ctx.strokeStyle = "rgba(255,255,255,0.25)";
    ctx.strokeRect(mapL, padT, mapSize, mapSize);
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = "rgba(244,190,87,0.55)";
    ctx.beginPath();
    ctx.moveTo(mapL, padT + mapSize * 0.5); ctx.lineTo(mapL + mapSize, padT + mapSize * 0.5);
    ctx.moveTo(mapL + mapSize * 0.5, padT); ctx.lineTo(mapL + mapSize * 0.5, padT + mapSize);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = "#d49b54";
    ctx.font = "11px monospace";
    ctx.textAlign = "left";
    ctx.fillText("2D Peaceman-Rachford ADI T(x, y) · αy/αx=" + p.aniso.toFixed(2), mapL, 16);
    ctx.fillStyle = "#9c9284";
    ctx.font = "10px monospace";
    ctx.fillText("x=0", mapL, padT + mapSize + 14);
    ctx.textAlign = "right";
    ctx.fillText("x=" + p.length_m.toFixed(1), mapL + mapSize, padT + mapSize + 14);

    // Right: Horizontal (y=L/2) vs Vertical (x=L/2) orthogonal midline slices + exact 2D reference
    var rL = mapL + mapSize + 52;
    var rR = W - 16;
    var rT = padT, rB = padT + mapSize;
    var rW = Math.max(120, rR - rL), rH = rB - rT;
    var yMax = Math.max(0.05, adi.peak * 1.12);
    var Xp = function (idx) { return rL + (idx / adi.n2) * rW; };
    var Yp = function (val) { return rT + (1.0 - Math.max(0.0, Math.min(yMax, val)) / yMax) * rH; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var g = 0; g <= 4; g++) {
      var gv = (yMax * g) / 4;
      var gy = Yp(gv);
      ctx.beginPath(); ctx.moveTo(rL, gy); ctx.lineTo(rR, gy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(gv.toFixed(2), rL - 5, gy + 3);
    }
    ctx.strokeStyle = "rgba(255,255,255,0.22)";
    ctx.beginPath(); ctx.moveTo(rL, rT); ctx.lineTo(rL, rB); ctx.lineTo(rR, rB); ctx.stroke();

    function plotSlice(arr, col, lw, dash) {
      ctx.save();
      ctx.strokeStyle = col;
      ctx.lineWidth = lw;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      for (var k = 0; k < arr.length; k++) {
        var px = Xp(k), py2 = Yp(arr[k]);
        if (k === 0) ctx.moveTo(px, py2); else ctx.lineTo(px, py2);
      }
      ctx.stroke();
      ctx.restore();
    }

    plotSlice(adi.midExactX, "rgba(110,231,183,0.75)", 2.2, null);
    plotSlice(adi.midX, "#f4be57", 2.0, [5, 3]);
    plotSlice(adi.midExactY, "rgba(167,139,250,0.65)", 1.9, null);
    plotSlice(adi.midY, "#fca5a5", 1.8, [3, 3]);

    ctx.fillStyle = "#d49b54";
    ctx.font = "11px monospace";
    ctx.textAlign = "left";
    ctx.fillText("Midlines: x-slice (gold) vs y-slice (rose) & exact", rL, 16);
    ctx.fillStyle = "#9c9284";
    ctx.font = "10px monospace";
    ctx.fillText("0", rL, rB + 14);
    ctx.textAlign = "center";
    ctx.fillText("L/2", rL + rW * 0.5, rB + 14);
    ctx.textAlign = "right";
    ctx.fillText("L=" + p.length_m.toFixed(1), rR, rB + 14);
  }

  function buildLatex(p, res) {
    var ftcsLinfStr = !isFinite(res.errFTCS.linf)
      ? "$\\mathrm{Diverged}$ ($>10^{308}$)"
      : (res.errFTCS.linf > 1e4
        ? "$\\mathrm{Diverged}$ (" + res.errFTCS.linf.toExponential(2) + ")"
        : res.errFTCS.linf.toExponential(3));
    return [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{1D Parabolic Heat Equation Solver Verification ($N_x=" + p.nx + "$, $\\mathrm{Fo}=" + p.fo.toFixed(2) + "$, $N_t=" + res.nSteps + "$)}",
      "\\begin{tabular}{llll}",
      "\\toprule",
      "Integrator & $L_2$ Error & $L_\\infty$ Error & Nyquist $|G(\\pi)|$ \\\\",
      "\\midrule",
      "Crank--Nicolson ($\\theta=0.5$) & " + res.errCN.l2.toExponential(3) + " & " + res.errCN.linf.toExponential(3) + " & " + Math.abs(res.cnNyquistG).toFixed(4) + " \\\\",
      "Backward Euler ($\\theta=1.0$) & " + res.errBE.l2.toExponential(3) + " & " + res.errBE.linf.toExponential(3) + " & " + (1.0 / (1.0 + 4.0 * p.fo)).toFixed(4) + " \\\\",
      "Explicit FTCS ($\\theta=0.0$) & " + (isFinite(res.errFTCS.l2) && res.errFTCS.l2 <= 1e4 ? res.errFTCS.l2.toExponential(3) : "$>10^4$") + " & " + ftcsLinfStr + " & " + Math.abs(res.ftcsNyquistG).toFixed(4) + " \\\\",
      "2D Anisotropic ADI ($\\alpha_y/\\alpha_x=" + p.aniso.toFixed(2) + "$) & " + res.adi2d.l2.toExponential(3) + " & " + res.adi2d.linf.toExponential(3) + " & Uncond. stable \\\\",
      "\\midrule",
      "CN 2-Grid Order ($h \\to h/2$) & \\multicolumn{3}{l}{$p_{\\mathrm{obs}} = " + res.orderCN.toFixed(3) + "$ ($\\Delta x = " + res.dx.toFixed(4) + "$~m, $\\Delta t = " + res.dt.toExponential(3) + "$~s)} \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
  }

  async function updateCert(p, res) {
    var payload = {
      schema: "periastra.workbench.heat_equation_cn.v1",
      inputs: p,
      results: {
        dx_m: Number(res.dx.toFixed(6)),
        dt_s: Number(res.dt.toExponential(4)),
        n_steps: res.nSteps,
        cn_l2_err: Number(res.errCN.l2.toExponential(4)),
        cn_linf_err: Number(res.errCN.linf.toExponential(4)),
        be_l2_err: Number(res.errBE.l2.toExponential(4)),
        ftcs_nyquist_abs_g: Number(Math.abs(res.ftcsNyquistG).toFixed(4)),
        cn_nyquist_signed_g: Number(res.cnNyquistG.toFixed(4)),
        cn_observed_order: Number(res.orderCN.toFixed(4)),
        ftcs_stable: res.ftcsStable
      }
    };
    var canon = JSON.stringify(payload);
    var sha = "unavailable-non-https";
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      sha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var el = $("#cn-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Verification Certificate: " + sha;
    lastCert = Object.assign({}, payload, { sha256: sha });
  }

  function render() {
    var p = readParams();
    var res = solveAll(p);

    var pill = $("#cn-status-pill");
    if (pill) {
      if (!res.ftcsStable) {
        pill.className = "of-pill is-warn";
        pill.textContent = "Explicit FTCS unstable (Fo = " + p.fo.toFixed(2) + " > 0.50) · CN and 2D ADI unconditionally stable";
      } else if (res.cnNyquistG < -0.45 && p.ic === "top_hat") {
        pill.className = "of-pill is-ok";
        pill.textContent = "Stable · note CN Nyquist ringing (G(π) = " + res.cnNyquistG.toFixed(2) + ") vs Backward Euler";
      } else {
        pill.className = "of-pill is-ok";
        pill.textContent = "All integrators stable (Fo = " + p.fo.toFixed(2) + ") · CN order = " + res.orderCN.toFixed(2) + " · 2D ADI L2 = " + res.adi2d.l2.toExponential(1);
      }
    }

    $("#cn-out-cn").textContent = res.errCN.l2.toExponential(2) + " / " + res.errCN.linf.toExponential(2);
    $("#cn-out-be").textContent = res.errBE.l2.toExponential(2) + " / " + res.errBE.linf.toExponential(2);
    $("#cn-out-ftcs").textContent = !isFinite(res.errFTCS.linf)
      ? "Diverged (> 1e308)"
      : (res.errFTCS.linf > 1e4
        ? "Diverged (" + res.errFTCS.linf.toExponential(1) + ")"
        : res.errFTCS.l2.toExponential(2) + " / " + res.errFTCS.linf.toExponential(2));
    $("#cn-out-ord").textContent = "p = " + res.orderCN.toFixed(3) + " (N=" + p.nx + "→" + (2 * p.nx) + ")";
    var adiEl = $("#cn-out-adi");
    if (adiEl) adiEl.textContent = res.adi2d.l2.toExponential(2) + " (N=" + res.adi2d.n2 + "²)";
    var anisoEl = $("#cn-out-aniso");
    if (anisoEl) anisoEl.textContent = "αy/αx=" + p.aniso.toFixed(2) + " · Tmax=" + res.adi2d.peak.toFixed(3);
    $("#cn-out-spec").textContent = "|G_FTCS|=" + Math.abs(res.ftcsNyquistG).toFixed(2) + " · G_CN=" + res.cnNyquistG.toFixed(2);
    $("#cn-out-grid").textContent = res.nSteps + " steps · Δt=" + res.dt.toExponential(2) + " s";

    var texEl = $("#cn-latex");
    if (texEl) texEl.textContent = buildLatex(p, res);

    drawCanvas(p, res);
    drawADICanvas(p, res);
    updateCert(p, res);
    root._last = { p: p, res: res };
  }

  $$("[data-cn-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-cn-preset");
      if (!PRESETS[k]) return;
      $$("[data-cn-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[k]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#cn-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#cn-share-url");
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

  var copyTexBtn = $("#cn-copy-latex");
  if (copyTexBtn) {
    copyTexBtn.addEventListener("click", function () {
      var txt = $("#cn-latex") ? $("#cn-latex").textContent : "";
      if (window.PeriastraCopy) window.PeriastraCopy(txt, copyTexBtn, "LaTeX Table Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  var csvBtn = $("#cn-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._last) return;
      var r = root._last.res;
      var p = root._last.p;
      var lines = ["x_m,t_exact,t_crank_nicolson,t_backward_euler,t_explicit_ftcs"];
      for (var i = 0; i <= p.nx; i++) {
        lines.push([
          (i * r.dx).toFixed(5), r.exact[i].toExponential(6), r.uCN[i].toExponential(6),
          r.uBE[i].toExponential(6), r.uFTCS[i].toExponential(6)
        ].join(","));
      }
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-heat-equation-cn-profile.csv";
      a.click();
    });
  }

  var jsonBtn = $("#cn-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-heat-equation-cn-certificate.json";
      a.click();
    });
  }

  var rafResize = 0;
  window.addEventListener("resize", function () {
    if (rafResize) return;
    rafResize = window.requestAnimationFrame(function () {
      rafResize = 0;
      if (root._last) {
        drawCanvas(root._last.p, root._last.res);
        drawADICanvas(root._last.p, root._last.res);
      }
    });
  }, { passive: true });

  loadFromQuery();
  render();
})();
