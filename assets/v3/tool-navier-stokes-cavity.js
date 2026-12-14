/* Periastra Workbench — 2D Lid-Driven Cavity Incompressible Navier-Stokes Solver
 * Pure client-side float64 CFD engine (zero external CDN, zero upload).
 * Physics & Numerics:
 *   - 2D unsteady incompressible Navier-Stokes equations on [0, 1]^2 with lid speed U_lid = 1
 *   - Staggered Marker-and-Cell (MAC) finite-volume grid with ghost-cell no-slip walls
 *   - Conservative donor-cell blended advection + 5-point viscous diffusion
 *   - Direct 2D Type-II Discrete Cosine Transform (DCT-II) Neumann pressure Poisson solve
 *     enforcing discrete divergence ||div u||_inf < 1e-10 at every projection step
 *   - Exact discrete corner streamfunction psi via vertical MAC face integration + Marching Squares
 *   - Centerline velocity validation against Ghia, Ghia & Shin (1982) Tables I & II (Re = 100, 400, 1000)
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-nsc-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var DIV_TOL = 1e-10;
  var MAX_SYNC_STEPS = 8000;

  // Ghia, Ghia & Shin (1982), J. Comput. Phys. 48, 387-411, Tables I & II
  var GHIA_Y = [0.0000, 0.0547, 0.0625, 0.0703, 0.1016, 0.1719, 0.2813, 0.4531, 0.5000, 0.6172, 0.7344, 0.8516, 0.9531, 0.9609, 0.9688, 0.9766, 1.0000];
  var GHIA_X = [0.0000, 0.0625, 0.0703, 0.0781, 0.0938, 0.1563, 0.2266, 0.2344, 0.5000, 0.8047, 0.8594, 0.9063, 0.9453, 0.9531, 0.9609, 0.9688, 1.0000];
  var GHIA_DATA = {
    100: {
      u: [0.00000, -0.03717, -0.04192, -0.04775, -0.06434, -0.10150, -0.15662, -0.21090, -0.20581, -0.13641, 0.00332, 0.23151, 0.68717, 0.73722, 0.78871, 0.84123, 1.00000],
      v: [0.00000, 0.09233, 0.10091, 0.10890, 0.12317, 0.16077, 0.17507, 0.17527, 0.05454, -0.24533, -0.22445, -0.16914, -0.10313, -0.08864, -0.07391, -0.05906, 0.00000],
      psiMin: 0.103423
    },
    400: {
      u: [0.00000, -0.08186, -0.09266, -0.10338, -0.14612, -0.24299, -0.32726, -0.17119, -0.11477, 0.02135, 0.16256, 0.29093, 0.55892, 0.61756, 0.68439, 0.75837, 1.00000],
      // Known Table II (1982) printing erratum at x = 0.9063 (-0.23827) set to null so RMSE and markers omit it cleanly
      v: [0.00000, 0.18360, 0.19713, 0.20920, 0.22965, 0.28124, 0.30203, 0.30174, 0.05186, -0.38598, -0.44993, null, -0.22847, -0.19254, -0.15663, -0.12146, 0.00000],
      psiMin: 0.113909
    },
    1000: {
      u: [0.00000, -0.18109, -0.20196, -0.22220, -0.29730, -0.38289, -0.27805, -0.10648, -0.06080, 0.05702, 0.18719, 0.33304, 0.46604, 0.51117, 0.57492, 0.65928, 1.00000],
      v: [0.00000, 0.27485, 0.29012, 0.30353, 0.32627, 0.37095, 0.33075, 0.32235, 0.02526, -0.31966, -0.42665, -0.51550, -0.39188, -0.33714, -0.27669, -0.21388, 0.00000],
      psiMin: 0.117929
    }
  };

  var PRESETS = {
    re100: { re: 100, n: 32, tend: 14, gamma: 0.0 },
    re400: { re: 400, n: 48, tend: 28, gamma: 0.0 },
    re1000: { re: 1000, n: 48, tend: 36, gamma: 0.22 },
    stokes: { re: 1, n: 32, tend: 0.8, gamma: 0.0 }
  };

  var FIELDS = ["re", "n", "tend", "gamma"];
  var viewField = "speed";
  var state = null;
  var animId = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#nsc-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var nRaw = parseInt($("#nsc-n").value, 10);
    var n = (nRaw === 24 || nRaw === 32 || nRaw === 48 || nRaw === 64) ? nRaw : 32;
    return {
      re: getN("re", 100, 1, 1000),
      n: n,
      tend: getN("tend", 14, 0.4, 50),
      gamma: getN("gamma", 0.05, 0.0, 0.5)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#nsc-" + k);
      if (el && p[k] !== undefined) el.value = String(p[k]);
    });
  }

  function loadFromQuery() {
    var qs = new URLSearchParams(window.location.search);
    var p = {};
    var ok = false;
    FIELDS.forEach(function (k) { if (qs.has(k)) { p[k] = qs.get(k); ok = true; } });
    if (ok) applyParams(p);
  }

  function createSolver(p) {
    var N = p.n;
    var h = 1.0 / N;
    var nu = 1.0 / p.re;
    var dt = Math.min(0.20 * h * h / nu, 0.35 * h);

    // Precompute orthonormal DCT-II basis C[k*N + j] and Neumann 5-point eigenvalues
    var C = new Float64Array(N * N);
    var s2 = Math.sqrt(2.0 / N);
    var s0 = Math.sqrt(1.0 / N);
    var lam1d = new Float64Array(N);
    for (var k = 0; k < N; k++) {
      var sc = k === 0 ? s0 : s2;
      var sVal = Math.sin((Math.PI * k) / (2.0 * N));
      lam1d[k] = -4.0 * N * N * sVal * sVal;
      for (var j = 0; j < N; j++) {
        C[k * N + j] = sc * Math.cos((Math.PI * k * (j + 0.5)) / N);
      }
    }
    var invLam = new Float64Array(N * N);
    for (var ky = 0; ky < N; ky++) {
      for (var kx = 0; kx < N; kx++) {
        invLam[ky * N + kx] = (ky === 0 && kx === 0) ? 0.0 : 1.0 / (lam1d[ky] + lam1d[kx]);
      }
    }

    return {
      params: p,
      N: N,
      h: h,
      invH: N,
      invH2: N * N,
      nu: nu,
      dt: dt,
      t: 0.0,
      steps: 0,
      lastDuDt: 0.0,
      C: C,
      invLam: invLam,
      u: new Float64Array(N * (N + 1)),
      v: new Float64Array((N + 1) * N),
      uStar: new Float64Array(N * (N + 1)),
      vStar: new Float64Array((N + 1) * N),
      p: new Float64Array(N * N),
      rhs: new Float64Array(N * N),
      tmp: new Float64Array(N * N),
      psi: new Float64Array((N + 1) * (N + 1)),
      omega: new Float64Array((N + 1) * (N + 1)),
      metrics: null
    };
  }

  function stepMAC(st) {
    var N = st.N, nu = st.nu, dt = st.dt, invH = st.invH, invH2 = st.invH2;
    var gam = st.params.gamma;
    var u = st.u, v = st.v, uS = st.uStar, vS = st.vStar;
    var p = st.p, rhs = st.rhs, tmp = st.tmp, C = st.C, invLam = st.invLam;
    var N1 = N + 1;

    // 1. Intermediate uStar on interior vertical faces (j=0..N-1, i=1..N-1)
    for (var j = 0; j < N; j++) {
      var row = j * N1;
      var rowS = (j - 1) * N1;
      var rowN = (j + 1) * N1;
      var vRowS = j * N;
      var vRowN = (j + 1) * N;
      for (var i = 1; i < N; i++) {
        var uc = u[row + i];
        var uw = u[row + i - 1];
        var ue = u[row + i + 1];
        var us = j === 0 ? -uc : u[rowS + i];
        var un = j === N - 1 ? (2.0 - uc) : u[rowN + i];

        var ueF = 0.5 * (uc + ue);
        var uwF = 0.5 * (uc + uw);
        var fe = ueF * ueF - gam * Math.abs(ueF) * 0.5 * (ue - uc);
        var fw = uwF * uwF - gam * Math.abs(uwF) * 0.5 * (uc - uw);

        var vn = 0.5 * (v[vRowN + i - 1] + v[vRowN + i]);
        var vs = 0.5 * (v[vRowS + i - 1] + v[vRowS + i]);
        var fn = vn * 0.5 * (uc + un) - gam * Math.abs(vn) * 0.5 * (un - uc);
        var fs = vs * 0.5 * (uc + us) - gam * Math.abs(vs) * 0.5 * (uc - us);

        var adv = (fe - fw + fn - fs) * invH;
        var diff = nu * (ue + uw + un + us - 4.0 * uc) * invH2;
        uS[row + i] = uc + dt * (diff - adv);
      }
    }

    // 2. Intermediate vStar on interior horizontal faces (j=1..N-1, i=0..N-1)
    for (var jv = 1; jv < N; jv++) {
      var vr = jv * N, vrS = (jv - 1) * N, vrN = (jv + 1) * N;
      var urS = (jv - 1) * N1, urN = jv * N1;
      for (var iv = 0; iv < N; iv++) {
        var vc = v[vr + iv];
        var vs2 = v[vrS + iv];
        var vn2 = v[vrN + iv];
        var vw2 = iv === 0 ? -vc : v[vr + iv - 1];
        var ve2 = iv === N - 1 ? -vc : v[vr + iv + 1];

        var ue2 = 0.5 * (u[urS + iv + 1] + u[urN + iv + 1]);
        var uw2 = 0.5 * (u[urS + iv] + u[urN + iv]);
        var fe2 = ue2 * 0.5 * (vc + ve2) - gam * Math.abs(ue2) * 0.5 * (ve2 - vc);
        var fw2 = uw2 * 0.5 * (vc + vw2) - gam * Math.abs(uw2) * 0.5 * (vc - vw2);

        var vnF = 0.5 * (vc + vn2);
        var vsF = 0.5 * (vc + vs2);
        var fn2 = vnF * vnF - gam * Math.abs(vnF) * 0.5 * (vn2 - vc);
        var fs2 = vsF * vsF - gam * Math.abs(vsF) * 0.5 * (vc - vs2);

        var advV = (fe2 - fw2 + fn2 - fs2) * invH;
        var diffV = nu * (ve2 + vw2 + vn2 + vs2 - 4.0 * vc) * invH2;
        vS[vr + iv] = vc + dt * (diffV - advV);
      }
    }

    // 3. Divergence RHS for Poisson pressure equation
    var scale = invH / dt;
    for (var jp = 0; jp < N; jp++) {
      var uRow = jp * N1, vRow = jp * N, vRowP = (jp + 1) * N, pRow = jp * N;
      for (var ip = 0; ip < N; ip++) {
        rhs[pRow + ip] = ((uS[uRow + ip + 1] - uS[uRow + ip]) + (vS[vRowP + ip] - vS[vRow + ip])) * scale;
      }
    }

    // 4. Direct 2D DCT-II Poisson solve: p = C^T ((C * rhs * C^T) / Lambda) C
    // Forward Y: tmp[k, i] = sum_j C[k, j] * rhs[j, i]
    for (var k = 0; k < N; k++) {
      var cOff = k * N, tOff = k * N;
      for (var i2 = 0; i2 < N; i2++) {
        var s = 0.0;
        for (var j2 = 0; j2 < N; j2++) s += C[cOff + j2] * rhs[j2 * N + i2];
        tmp[tOff + i2] = s;
      }
    }
    // Forward X + spectral division: rhs[k, l] = (sum_i tmp[k, i] * C[l, i]) * invLam[k, l]
    for (var k2 = 0; k2 < N; k2++) {
      var tOff2 = k2 * N, rOff2 = k2 * N;
      for (var l = 0; l < N; l++) {
        var clOff = l * N;
        var s2 = 0.0;
        for (var i3 = 0; i3 < N; i3++) s2 += tmp[tOff2 + i3] * C[clOff + i3];
        rhs[rOff2 + l] = s2 * invLam[rOff2 + l];
      }
    }
    // Inverse Y: tmp[j, l] = sum_k C[k, j] * rhs[k, l]
    for (var j3 = 0; j3 < N; j3++) {
      var tOff3 = j3 * N;
      for (var l2 = 0; l2 < N; l2++) {
        var s3 = 0.0;
        for (var k3 = 0; k3 < N; k3++) s3 += C[k3 * N + j3] * rhs[k3 * N + l2];
        tmp[tOff3 + l2] = s3;
      }
    }
    // Inverse X: p[j, i] = sum_l tmp[j, l] * C[l, i]
    for (var j4 = 0; j4 < N; j4++) {
      var tOff4 = j4 * N, pOff4 = j4 * N;
      for (var i4 = 0; i4 < N; i4++) {
        var s4 = 0.0;
        for (var l3 = 0; l3 < N; l3++) s4 += tmp[tOff4 + l3] * C[l3 * N + i4];
        p[pOff4 + i4] = s4;
      }
    }

    // 5. Velocity projection & steady-state residual tracking
    var dtH = dt * invH;
    var maxDu = 0.0;
    for (var ju = 0; ju < N; ju++) {
      var ur = ju * N1, pr = ju * N;
      for (var iu = 1; iu < N; iu++) {
        var uNew = uS[ur + iu] - dtH * (p[pr + iu] - p[pr + iu - 1]);
        var diffU = Math.abs(uNew - u[ur + iu]);
        if (diffU > maxDu) maxDu = diffU;
        u[ur + iu] = uNew;
      }
    }
    for (var jw = 1; jw < N; jw++) {
      var vr2 = jw * N, pr2 = jw * N, pr2m = (jw - 1) * N;
      for (var iw = 0; iw < N; iw++) {
        var vNew = vS[vr2 + iw] - dtH * (p[pr2 + iw] - p[pr2m + iw]);
        var diffV = Math.abs(vNew - v[vr2 + iw]);
        if (diffV > maxDu) maxDu = diffV;
        v[vr2 + iw] = vNew;
      }
    }

    st.t += dt;
    st.steps += 1;
    st.lastDuDt = maxDu / dt;
  }

  function interpLinear(xs, ys, qx) {
    if (qx <= xs[0]) return ys[0];
    if (qx >= xs[xs.length - 1]) return ys[ys.length - 1];
    for (var i = 0; i < xs.length - 1; i++) {
      if (qx >= xs[i] && qx <= xs[i + 1]) {
        var t = (qx - xs[i]) / (xs[i + 1] - xs[i]);
        return ys[i] + t * (ys[i + 1] - ys[i]);
      }
    }
    return ys[ys.length - 1];
  }

  function computeDiagnostics(st) {
    var N = st.N, N1 = N + 1, h = st.h, invH = st.invH;
    var u = st.u, v = st.v, psi = st.psi, om = st.omega;

    // 1. Discrete divergence ||div u||_inf
    var maxDiv = 0.0;
    for (var j = 0; j < N; j++) {
      for (var i = 0; i < N; i++) {
        var d = Math.abs((u[j * N1 + i + 1] - u[j * N1 + i] + v[(j + 1) * N + i] - v[j * N + i]) * invH);
        if (d > maxDiv) maxDiv = d;
      }
    }

    // 2. Corner streamfunction psi via vertical integration psi_{i,j+1} = psi_{i,j} + h*u_{i,j}
    psi.fill(0.0);
    var psiMin = 0.0, psiMax = 0.0;
    var minI = N >> 1, minJ = N >> 1;
    for (var ic = 1; ic < N; ic++) {
      var acc = 0.0;
      for (var jc = 0; jc < N; jc++) {
        acc += h * u[jc * N1 + ic];
        psi[(jc + 1) * N1 + ic] = acc;
        if (acc < psiMin) { psiMin = acc; minI = ic; minJ = jc + 1; }
        if (acc > psiMax) { psiMax = acc; }
      }
    }
    // Primary vortex core sub-grid quadratic refinement around (minI, minJ)
    var xv = minI * h, yv = minJ * h;
    if (minI > 1 && minI < N - 1 && minJ > 1 && minJ < N - 1) {
      var pc = psi[minJ * N1 + minI];
      var pl = psi[minJ * N1 + minI - 1], pr = psi[minJ * N1 + minI + 1];
      var pb = psi[(minJ - 1) * N1 + minI], pt = psi[(minJ + 1) * N1 + minI];
      var dx = 0.5 * (pl - pr) / Math.max(1e-12, pl - 2.0 * pc + pr);
      var dy = 0.5 * (pb - pt) / Math.max(1e-12, pb - 2.0 * pc + pt);
      if (Math.abs(dx) < 1.0) xv += dx * h;
      if (Math.abs(dy) < 1.0) yv += dy * h;
    }

    // 3. Corner vorticity omega = dv/dx - du/dy
    om.fill(0.0);
    var omMax = 1e-6;
    for (var jo = 1; jo < N; jo++) {
      for (var io = 1; io < N; io++) {
        var dvdx = (v[jo * N + io] - v[jo * N + io - 1]) * invH;
        var dudy = (u[jo * N1 + io] - u[(jo - 1) * N1 + io]) * invH;
        var w = dvdx - dudy;
        om[jo * N1 + io] = w;
        if (Math.abs(w) > omMax) omMax = Math.abs(w);
      }
    }

    // 4. Centerline velocity profiles u(0.5, y) and v(x, 0.5)
    var mid = N >> 1;
    var yCoords = [0.0], uMid = [0.0];
    var xCoords = [0.0], vMid = [0.0];
    for (var k = 0; k < N; k++) {
      yCoords.push((k + 0.5) * h);
      uMid.push(u[k * N1 + mid]);
      xCoords.push((k + 0.5) * h);
      vMid.push(v[mid * N + k]);
    }
    yCoords.push(1.0); uMid.push(1.0);
    xCoords.push(1.0); vMid.push(0.0);

    // 5. Ghia, Ghia & Shin (1982) comparison if Re matches 100, 400, or 1000
    var ghiaKey = null;
    [100, 400, 1000].forEach(function (rk) {
      if (Math.abs(st.params.re - rk) <= 5.0) ghiaKey = rk;
    });
    var uRmse = null, vRmse = null;
    if (ghiaKey !== null) {
      var ref = GHIA_DATA[ghiaKey];
      var su = 0.0, sv = 0.0, nuCnt = 0, nvCnt = 0;
      for (var g = 0; g < GHIA_Y.length; g++) {
        if (ref.u[g] !== null) {
          var duG = interpLinear(yCoords, uMid, GHIA_Y[g]) - ref.u[g];
          su += duG * duG;
          nuCnt++;
        }
        if (ref.v[g] !== null) {
          var dvG = interpLinear(xCoords, vMid, GHIA_X[g]) - ref.v[g];
          sv += dvG * dvG;
          nvCnt++;
        }
      }
      uRmse = Math.sqrt(su / nuCnt);
      vRmse = Math.sqrt(sv / nvCnt);
    }

    st.metrics = {
      maxDiv: maxDiv,
      psiMin: psiMin,
      psiMax: psiMax,
      xv: xv,
      yv: yv,
      omMax: omMax,
      yCoords: yCoords,
      uMid: uMid,
      xCoords: xCoords,
      vMid: vMid,
      ghiaKey: ghiaKey,
      uRmse: uRmse,
      vRmse: vRmse
    };
  }

  function solveSteadySync(p) {
    stopAnim();
    var st = createSolver(p);
    var targetSteps = Math.min(MAX_SYNC_STEPS, Math.ceil(p.tend / st.dt));
    var minCheck = Math.floor(targetSteps * 0.35);
    for (var s = 0; s < targetSteps; s++) {
      stepMAC(st);
      if (s > minCheck && (s & 31) === 0 && st.lastDuDt < 1e-5) break;
    }
    computeDiagnostics(st);
    state = st;
    updateUI();
    drawCanvas();
  }

  function stopAnim() {
    if (animId !== null) {
      cancelAnimationFrame(animId);
      animId = null;
    }
    var btn = $("#nsc-animate");
    if (btn) btn.textContent = "Animate Spin-Up";
  }

  function startAnimation() {
    if (animId !== null) {
      stopAnim();
      return;
    }
    var p = readParams();
    state = createSolver(p);
    var targetSteps = Math.min(MAX_SYNC_STEPS, Math.ceil(p.tend / state.dt));
    var stepsPerFrame = p.n >= 48 ? 24 : 40;
    var btn = $("#nsc-animate");
    if (btn) btn.textContent = "Stop Animation";

    function frame() {
      if (!state) { stopAnim(); return; }
      for (var k = 0; k < stepsPerFrame; k++) {
        stepMAC(state);
        if (state.steps >= targetSteps || (state.steps > 120 && state.lastDuDt < 1e-5)) break;
      }
      computeDiagnostics(state);
      updateUI();
      drawCanvas();
      if (state.steps < targetSteps && !(state.steps > 120 && state.lastDuDt < 1e-5)) {
        animId = requestAnimationFrame(frame);
      } else {
        stopAnim();
      }
    }
    animId = requestAnimationFrame(frame);
  }

  function drawIsoContour(ctx, grid, N1, bx, by, size, level, color, lw) {
    var N = N1 - 1;
    var cell = size / N;
    ctx.strokeStyle = color;
    ctx.lineWidth = lw;
    ctx.beginPath();
    for (var j = 0; j < N; j++) {
      for (var i = 0; i < N; i++) {
        var v0 = grid[j * N1 + i] - level;
        var v1 = grid[j * N1 + i + 1] - level;
        var v2 = grid[(j + 1) * N1 + i + 1] - level;
        var v3 = grid[(j + 1) * N1 + i] - level;
        var pts = [];
        if ((v0 < 0) !== (v1 < 0)) pts.push([i + v0 / (v0 - v1), j]);
        if ((v1 < 0) !== (v2 < 0)) pts.push([i + 1, j + v1 / (v1 - v2)]);
        if ((v2 < 0) !== (v3 < 0)) pts.push([i + 1 - v2 / (v2 - v3), j + 1]);
        if ((v3 < 0) !== (v0 < 0)) pts.push([i, j + 1 - v3 / (v3 - v0)]);
        if (pts.length >= 2) {
          ctx.moveTo(bx + pts[0][0] * cell, by + size - pts[0][1] * cell);
          ctx.lineTo(bx + pts[1][0] * cell, by + size - pts[1][1] * cell);
        }
        if (pts.length === 4) {
          ctx.moveTo(bx + pts[2][0] * cell, by + size - pts[2][1] * cell);
          ctx.lineTo(bx + pts[3][0] * cell, by + size - pts[3][1] * cell);
        }
      }
    }
    ctx.stroke();
  }

  function drawCanvas() {
    var cv = $("#nsc-cv");
    if (!cv || !state || !state.metrics) return;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var W = cv.clientWidth || 720;
    var stacked = W < 500;
    var H = stacked ? 560 : 350;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) {
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
      cv.style.height = H + "px";
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var size = stacked ? Math.min(230, W - 36) : Math.min(H - 64, Math.floor(W * 0.46));
    var bx = stacked ? Math.floor((W - size) * 0.5) : 18;
    var by = 32;

    // LEFT PANEL: Field heatmap + streamfunction contours
    var N = state.N, N1 = N + 1;
    var u = state.u, v = state.v, p = state.p, om = state.omega, m = state.metrics;
    var cell = size / N;

    var pMin = 1e9, pMax = -1e9;
    if (viewField === "pressure") {
      for (var kp = 0; kp < N * N; kp++) {
        if (p[kp] < pMin) pMin = p[kp];
        if (p[kp] > pMax) pMax = p[kp];
      }
    }
    var pSpan = Math.max(1e-9, pMax - pMin);

    for (var j = 0; j < N; j++) {
      for (var i = 0; i < N; i++) {
        var R = 10, G = 9, B = 8;
        if (viewField === "speed") {
          var uc = 0.5 * (u[j * N1 + i] + u[j * N1 + i + 1]);
          var vc = 0.5 * (v[j * N + i] + v[(j + 1) * N + i]);
          var spd = Math.min(1.0, Math.hypot(uc, vc));
          var t = Math.pow(spd, 0.72);
          if (t < 0.45) {
            var a1 = t / 0.45;
            R = Math.round(12 + a1 * 120); G = Math.round(11 + a1 * 48); B = Math.round(10 + a1 * 28);
          } else {
            var a2 = (t - 0.45) / 0.55;
            R = Math.round(132 + a2 * 114); G = Math.round(59 + a2 * 138); B = Math.round(38 + a2 * 64);
          }
        } else if (viewField === "vorticity") {
          var w = 0.25 * (om[j * N1 + i] + om[j * N1 + i + 1] + om[(j + 1) * N1 + i] + om[(j + 1) * N1 + i + 1]);
          var s = Math.max(-1.0, Math.min(1.0, w / Math.max(2.0, m.omMax * 0.22)));
          if (s >= 0) {
            R = Math.round(16 + s * 94); G = Math.round(15 + s * 206); B = Math.round(14 + s * 165);
          } else {
            var sn = -s;
            R = Math.round(16 + sn * 214); G = Math.round(15 + sn * 112); B = Math.round(14 + sn * 48);
          }
        } else {
          var pn = (p[j * N + i] - pMin) / pSpan;
          R = Math.round(14 + pn * 224); G = Math.round(18 + pn * 155); B = Math.round(24 + (1.0 - pn) * 95);
        }
        ctx.fillStyle = "rgb(" + R + "," + G + "," + B + ")";
        ctx.fillRect(bx + i * cell, by + size - (j + 1) * cell, Math.ceil(cell), Math.ceil(cell));
      }
    }

    if (viewField !== "pressure") {
      // Primary vortex contours (psi < 0, ivory/gold)
      var nLevels = 10;
      for (var lv = 1; lv <= nLevels; lv++) {
        var frac = (lv / (nLevels + 0.6));
        drawIsoContour(ctx, state.psi, N1, bx, by, size, m.psiMin * frac, "rgba(255, 245, 220, 0.72)", 1.0);
      }
      // Corner counter-rotating Moffatt eddies (psi > 0, teal)
      if (m.psiMax > 1e-6) {
        [0.12, 0.35, 0.65].forEach(function (fr) {
          drawIsoContour(ctx, state.psi, N1, bx, by, size, m.psiMax * fr, "rgba(110, 231, 183, 0.85)", 1.0);
        });
      }
    }

    // Vortex center crosshair
    var vxPx = bx + m.xv * size;
    var vyPx = by + size - m.yv * size;
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.moveTo(vxPx - 5, vyPx); ctx.lineTo(vxPx + 5, vyPx);
    ctx.moveTo(vxPx, vyPx - 5); ctx.lineTo(vxPx, vyPx + 5);
    ctx.stroke();

    // Moving lid bar (top edge y=1)
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(bx + size, by); ctx.stroke();

    ctx.strokeStyle = "rgba(212,155,84,0.45)";
    ctx.lineWidth = 1;
    ctx.strokeRect(bx, by, size, size);

    ctx.fillStyle = "#f4be57";
    ctx.font = "600 10.5px ui-monospace, monospace";
    ctx.fillText("Cavity " + (viewField === "speed" ? "|u| + ψ" : (viewField === "vorticity" ? "ω + ψ" : "pressure p")) + " (U_lid →)", bx, 18);
    ctx.fillStyle = "#b5aca0";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText("Re=" + state.params.re.toFixed(0) + " · " + N + "×" + N + " MAC · vortex (" + m.xv.toFixed(2) + "," + m.yv.toFixed(2) + ")", bx, by + size + 16);

    // RIGHT PANEL: Centerline profiles u(0.5, y) & v(x, 0.5) vs Ghia, Ghia & Shin (1982)
    var rX = stacked ? 42 : bx + size + 44;
    var rW = stacked ? (W - 60) : (W - rX - 18);
    var rY = stacked ? (by + size + 54) : by;
    var rH = stacked ? (H - rY - 26) : size;
    var titleY = stacked ? (rY - 12) : 18;

    if (rW > 110 && rH > 80) {
      var vLo = -0.60, vHi = 1.05;
      var pxS = function (s) { return rX + s * rW; };
      var pyU = function (val) { return rY + ((vHi - val) / (vHi - vLo)) * rH; };

      ctx.strokeStyle = "rgba(212,155,84,0.12)";
      ctx.lineWidth = 1;
      [-0.5, 0.0, 0.5, 1.0].forEach(function (tick) {
        var gy = pyU(tick);
        ctx.beginPath(); ctx.moveTo(rX, gy); ctx.lineTo(rX + rW, gy); ctx.stroke();
      });
      // Zero velocity reference line
      ctx.strokeStyle = "rgba(255,255,255,0.28)";
      ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(rX, pyU(0.0)); ctx.lineTo(rX + rW, pyU(0.0)); ctx.stroke();
      ctx.setLineDash([]);

      ctx.strokeStyle = "rgba(255,255,255,0.22)";
      ctx.beginPath(); ctx.moveTo(rX, rY); ctx.lineTo(rX, rY + rH); ctx.lineTo(rX + rW, rY + rH); ctx.stroke();

      // MAC u(0.5, y) solid amber
      ctx.strokeStyle = "#f4be57";
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      for (var iu = 0; iu < m.yCoords.length; iu++) {
        var ux = pxS(m.yCoords[iu]), uy = pyU(m.uMid[iu]);
        if (iu === 0) ctx.moveTo(ux, uy); else ctx.lineTo(ux, uy);
      }
      ctx.stroke();

      // MAC v(x, 0.5) dashed rose
      ctx.strokeStyle = "#fca5a5";
      ctx.lineWidth = 1.8;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      for (var iv = 0; iv < m.xCoords.length; iv++) {
        var vx = pxS(m.xCoords[iv]), vy = pyU(m.vMid[iv]);
        if (iv === 0) ctx.moveTo(vx, vy); else ctx.lineTo(vx, vy);
      }
      ctx.stroke();
      ctx.setLineDash([]);

      // Ghia, Ghia & Shin (1982) markers
      if (m.ghiaKey !== null) {
        var ref = GHIA_DATA[m.ghiaKey];
        ctx.strokeStyle = "#6ee7b7";
        ctx.lineWidth = 1.3;
        for (var g = 0; g < GHIA_Y.length; g++) {
          ctx.beginPath();
          ctx.arc(pxS(GHIA_Y[g]), pyU(ref.u[g]), 3.0, 0, Math.PI * 2);
          ctx.stroke();
        }
        ctx.strokeStyle = "#fff5dc";
        ctx.lineWidth = 1.2;
        for (var g2 = 0; g2 < GHIA_X.length; g2++) {
          if (ref.v[g2] === null) continue;
          var dx = pxS(GHIA_X[g2]), dy = pyU(ref.v[g2]);
          ctx.beginPath();
          ctx.moveTo(dx, dy - 3.2); ctx.lineTo(dx + 3.2, dy);
          ctx.lineTo(dx, dy + 3.2); ctx.lineTo(dx - 3.2, dy);
          ctx.closePath();
          ctx.stroke();
        }
      }

      ctx.fillStyle = "#f4be57";
      ctx.font = (stacked ? "600 9.5px" : "600 10.5px") + " ui-monospace, monospace";
      ctx.fillText(stacked ? "u(0.5,y), v(x,0.5) vs Ghia 1982" : "Centerline u(0.5,y) amber, v(x,0.5) rose vs Ghia 1982", rX, titleY);
      ctx.fillStyle = "#b5aca0";
      ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText("+1.0", rX - 30, pyU(1.0) + 4);
      ctx.fillText(" 0.0", rX - 30, pyU(0.0) + 4);
      ctx.fillText("-0.5", rX - 30, pyU(-0.5) + 4);
      ctx.fillText("0.0", rX, rY + rH + 16);
      ctx.fillText("coord x, y", rX + rW * 0.5 - 28, rY + rH + 16);
      ctx.fillText("1.0", rX + rW - 18, rY + rH + 16);
    }
  }

  function updateUI() {
    if (!state || !state.metrics) return;
    var m = state.metrics;
    var divOk = isFinite(m.maxDiv) && m.maxDiv < DIV_TOL;
    var pill = $("#nsc-badge");
    if (m.ghiaKey !== null) {
      var ghiaTol = m.ghiaKey <= 100 ? 0.015 : (m.ghiaKey <= 400 ? 0.035 : 0.06);
      var ghiaOk = m.uRmse < ghiaTol && m.vRmse < ghiaTol;
      var okAll = divOk && ghiaOk;
      pill.textContent = (okAll ? "PASS" : "WARN") + " · ||div u||_∞ = " + m.maxDiv.toExponential(2) + " (< 1e-10) · Ghia Re=" + m.ghiaKey + " u/v RMSE = " + m.uRmse.toFixed(4) + " / " + m.vRmse.toFixed(4);
      pill.className = "of-pill " + (okAll ? "is-ok" : "is-warn");
    } else {
      pill.textContent = (divOk ? "PASS" : "FAIL") + " · ||div u||_∞ = " + m.maxDiv.toExponential(2) + " (< 1e-10) · Re = " + state.params.re.toFixed(0);
      pill.className = "of-pill " + (divOk ? "is-ok" : "is-warn");
    }

    $("#nsc-out-div").textContent = m.maxDiv.toExponential(2);
    $("#nsc-out-urmse").textContent = m.uRmse !== null ? m.uRmse.toFixed(4) : "n/a (Re=" + state.params.re.toFixed(0) + ")";
    $("#nsc-out-vrmse").textContent = m.vRmse !== null ? m.vRmse.toFixed(4) : "n/a (Re=" + state.params.re.toFixed(0) + ")";
    $("#nsc-out-vortex").textContent = "(" + m.xv.toFixed(3) + ", " + m.yv.toFixed(3) + ")";
    $("#nsc-out-psi").textContent = Math.abs(m.psiMin).toFixed(4);
    $("#nsc-out-time").textContent = "t=" + state.t.toFixed(2) + " · " + state.lastDuDt.toExponential(1);
    $("#nsc-note").textContent =
      "MAC grid " + state.N + "×" + state.N + " · steps=" + state.steps + " · dt=" + state.dt.toExponential(2) +
      " · primary |ψ|_max=" + Math.abs(m.psiMin).toFixed(5) +
      (m.ghiaKey ? " (Ghia 1982: " + GHIA_DATA[m.ghiaKey].psiMin.toFixed(5) + ")" : "") +
      " · corner eddy max ψ=" + m.psiMax.toExponential(2);
  }

  $$("[data-nsc-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-nsc-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      var key = btn.getAttribute("data-nsc-preset");
      if (PRESETS[key]) {
        applyParams(PRESETS[key]);
        solveSteadySync(readParams());
      }
    });
  });

  $$("[data-nsc-view]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-nsc-view]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      viewField = btn.getAttribute("data-nsc-view") || "speed";
      drawCanvas();
    });
  });

  $("#nsc-solve").addEventListener("click", function () { solveSteadySync(readParams()); });
  $("#nsc-animate").addEventListener("click", startAnimation);

  FIELDS.forEach(function (k) {
    var el = $("#nsc-" + k);
    if (el) el.addEventListener("change", function () { solveSteadySync(readParams()); });
  });

  $("#nsc-share-url").addEventListener("click", function () {
    var p = readParams();
    var qs = new URLSearchParams();
    FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    var btn = $("#nsc-share-url");
    if (window.PeriastraCopy) window.PeriastraCopy.copyWithButtonFeedback(btn, url, "URL Copied", "Copy Shareable URL");
  });

  $("#nsc-dl-csv").addEventListener("click", function () {
    if (!state || !state.metrics) return;
    var m = state.metrics;
    var rows = ["coord,u_centerline_x05,v_centerline_y05"];
    for (var i = 0; i < m.yCoords.length; i++) {
      rows.push([m.yCoords[i].toFixed(5), m.uMid[i].toFixed(6), m.vMid[i].toFixed(6)].join(","));
    }
    var blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "lid-driven-cavity-re" + Math.round(state.params.re) + ".csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#nsc-dl-json").addEventListener("click", function () {
    if (!state || !state.metrics) return;
    var m = state.metrics;
    var out = {
      schema: "periastra.workbench.navier_stokes_cavity.v1",
      parameters: state.params,
      steps: state.steps,
      sim_time: Number(state.t.toFixed(6)),
      max_divergence_inf: Number(m.maxDiv.toExponential(4)),
      divergence_tol: DIV_TOL,
      divergence_pass: m.maxDiv < DIV_TOL,
      primary_vortex: { x: Number(m.xv.toFixed(5)), y: Number(m.yv.toFixed(5)), psi_abs_max: Number(Math.abs(m.psiMin).toFixed(6)) },
      ghia_benchmark_re: m.ghiaKey,
      ghia_u_rmse: m.uRmse !== null ? Number(m.uRmse.toFixed(6)) : null,
      ghia_v_rmse: m.vRmse !== null ? Number(m.vRmse.toFixed(6)) : null
    };
    var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "lid-driven-cavity-summary.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  window.addEventListener("resize", drawCanvas);
  loadFromQuery();
  solveSteadySync(readParams());
})();
