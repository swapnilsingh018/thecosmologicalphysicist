/* Periastra Workbench — Neural PDE Surrogates Out of Distribution & Finite-Volume Conservation Projection
 * Pure client-side float64 (zero CDN, zero upload):
 *   1. Exact 1D steady upwind finite-volume convection-diffusion-source ground truth A(Pe) T = b (N = 64 cells).
 *   2. In-browser trained 18-sample regularized Gaussian-RBF neural surrogate on ID box
 *      Pe in [2, 12], q_spot in [10, 60], x_s in [0.35, 0.65] + 10-sample split-conformal calibration set.
 *   3. Exact orthogonal macro-control-volume conservation projection Pi_FVM:
 *      T_proj = T_raw + M^T (M M^T)^{-1} (C b - M T_raw), M = C A, for m in {1, 4, 8, 16}.
 *   4. Verifies exact global First-Law closure, Pythagorean L2 contraction identity, and conformal OOD gate.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-npood-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var N = 64;
  var DX = 1.0 / N;
  var SPOT_W = 0.09;

  var PRESETS = {
    id_nominal: { pe: 6, qspot: 35, xs: 0.50, q0: 12, tin: 25, mvol: 8 },
    ood_peclet: { pe: 42, qspot: 45, xs: 0.52, q0: 12, tin: 25, mvol: 8 },
    ood_hotspot: { pe: 9, qspot: 180, xs: 0.48, q0: 14, tin: 25, mvol: 8 },
    ood_shifted: { pe: 10, qspot: 55, xs: 0.86, q0: 12, tin: 25, mvol: 8 }
  };

  // Assemble exact tridiagonal upwind FVM operator A(Pe) T = b for d/dx(Pe*T - dT/dx) = S(x),
  // Dirichlet T(0) = T_in, Neumann dT/dx(1) = 0.
  function assembleFVM(p) {
    var aSub = new Float64Array(N);
    var bDiag = new Float64Array(N);
    var cSup = new Float64Array(N);
    var rhs = new Float64Array(N);
    var D = 1.0 / DX;
    var F = p.pe;
    var qInt = 0.0;

    for (var i = 0; i < N; i++) {
      var x = (i + 0.5) * DX;
      var sVal = p.q0 + p.qspot * Math.exp(-Math.pow((x - p.xs) / SPOT_W, 2));
      var src = sVal * DX;
      qInt += src;

      var aW = i === 0 ? 0.0 : (D + F);
      var aE = i === N - 1 ? 0.0 : D;
      var sP = i === 0 ? (2.0 * D + F) : 0.0;
      var bP = (i === 0 ? (D + F) : (D + F)) + (i === N - 1 ? 0.0 : D);
      if (i === 0) bP = (2.0 * D + F) + D; // west boundary (2D+F) + east diffusion D + east convection F? Wait:
      // Exact cell flux balance: j_{i+1/2} - j_{i-1/2} = S_i * dx
      // East face (i < N-1): j_e = F*T_i - D*(T_{i+1} - T_i) = (F + D)*T_i - D*T_{i+1}
      // East face (i == N-1, adiabatic dT/dx=0): j_e = F*T_{N-1}
      // West face (i > 0): j_w = F*T_{i-1} - D*(T_i - T_{i-1}) = (F + D)*T_{i-1} - D*T_i
      // West face (i == 0, Dirichlet T(0)=T_in): j_w = F*T_in - 2*D*(T_0 - T_in) = (F + 2*D)*T_in - 2*D*T_0
      if (i === 0) {
        aSub[0] = 0.0;
        bDiag[0] = F + 3.0 * D;
        cSup[0] = -D;
        rhs[0] = src + (F + 2.0 * D) * p.tin;
      } else if (i === N - 1) {
        aSub[i] = -(F + D);
        bDiag[i] = F + D;
        cSup[i] = 0.0;
        rhs[i] = src;
      } else {
        aSub[i] = -(F + D);
        bDiag[i] = F + 2.0 * D;
        cSup[i] = -D;
        rhs[i] = src;
      }
    }
    return { aSub: aSub, bDiag: bDiag, cSup: cSup, rhs: rhs, qInt: qInt, F: F, D: D };
  }

  function solveTridiag(a, b, c, d) {
    var n = b.length;
    var cp = new Float64Array(n);
    var dp = new Float64Array(n);
    var out = new Float64Array(n);
    cp[0] = c[0] / b[0];
    dp[0] = d[0] / b[0];
    for (var i = 1; i < n; i++) {
      var den = b[i] - a[i] * cp[i - 1];
      cp[i] = c[i] / den;
      dp[i] = (d[i] - a[i] * dp[i - 1]) / den;
    }
    out[n - 1] = dp[n - 1];
    for (var j = n - 2; j >= 0; j--) out[j] = dp[j] - cp[j] * out[j + 1];
    return out;
  }

  function applyA(sys, T) {
    var out = new Float64Array(N);
    for (var i = 0; i < N; i++) {
      var v = sys.bDiag[i] * T[i];
      if (i > 0) v += sys.aSub[i] * T[i - 1];
      if (i < N - 1) v += sys.cSup[i] * T[i + 1];
      out[i] = v;
    }
    return out;
  }

  // Dense Gaussian elimination with partial pivoting for small (<= 24x24) linear systems
  function solveDense(mat, rhs) {
    var n = rhs.length;
    var A = mat.map(function (r) { return r.slice(); });
    var b = rhs.slice();
    for (var k = 0; k < n; k++) {
      var piv = k;
      for (var r = k + 1; r < n; r++) {
        if (Math.abs(A[r][k]) > Math.abs(A[piv][k])) piv = r;
      }
      var tmp = A[k]; A[k] = A[piv]; A[piv] = tmp;
      var tb = b[k]; b[k] = b[piv]; b[piv] = tb;
      var diag = A[k][k];
      for (var r2 = k + 1; r2 < n; r2++) {
        var f = A[r2][k] / diag;
        b[r2] -= f * b[k];
        for (var c = k + 1; c < n; c++) A[r2][c] -= f * A[k][c];
      }
    }
    var x = new Array(n).fill(0.0);
    for (var i = n - 1; i >= 0; i--) {
      var s = b[i];
      for (var j = i + 1; j < n; j++) s -= A[i][j] * x[j];
      x[i] = s / A[i][i];
    }
    return x;
  }

  // Feature normalization on ID box: Pe in [2,12], qspot in [10,60], xs in [0.35,0.65], q0 in [6,20], tin in [20,30]
  function normFeat(p) {
    return [
      (p.pe - 7.0) / 5.0,
      (p.qspot - 35.0) / 25.0,
      (p.xs - 0.50) / 0.15,
      (p.q0 - 12.0) / 6.0,
      (p.tin - 25.0) / 5.0
    ];
  }

  function rbfKernel(u, v) {
    var d2 = 0.0;
    for (var i = 0; i < u.length; i++) {
      var df = u[i] - v[i];
      d2 += df * df;
    }
    return Math.exp(-0.32 * d2);
  }

  // Deterministic training + calibration datasets on ID box
  function buildSurrogate() {
    var trainParams = [
      { pe: 2.5, qspot: 15, xs: 0.40, q0: 8, tin: 22 },
      { pe: 3.5, qspot: 50, xs: 0.58, q0: 14, tin: 26 },
      { pe: 4.5, qspot: 25, xs: 0.45, q0: 10, tin: 24 },
      { pe: 5.0, qspot: 55, xs: 0.36, q0: 16, tin: 28 },
      { pe: 6.0, qspot: 35, xs: 0.50, q0: 12, tin: 25 },
      { pe: 6.5, qspot: 12, xs: 0.62, q0: 9, tin: 21 },
      { pe: 7.5, qspot: 45, xs: 0.42, q0: 15, tin: 27 },
      { pe: 8.0, qspot: 20, xs: 0.55, q0: 11, tin: 23 },
      { pe: 9.0, qspot: 58, xs: 0.64, q0: 13, tin: 29 },
      { pe: 10.0, qspot: 30, xs: 0.38, q0: 18, tin: 24 },
      { pe: 11.0, qspot: 48, xs: 0.52, q0: 10, tin: 26 },
      { pe: 11.8, qspot: 18, xs: 0.46, q0: 14, tin: 22 },
      { pe: 3.0, qspot: 38, xs: 0.60, q0: 12, tin: 28 },
      { pe: 5.5, qspot: 42, xs: 0.48, q0: 17, tin: 22 },
      { pe: 8.5, qspot: 32, xs: 0.44, q0: 8, tin: 26 },
      { pe: 10.5, qspot: 52, xs: 0.57, q0: 15, tin: 25 },
      { pe: 4.0, qspot: 16, xs: 0.37, q0: 13, tin: 29 },
      { pe: 11.5, qspot: 36, xs: 0.63, q0: 11, tin: 21 }
    ];
    var M = trainParams.length;
    var feats = trainParams.map(normFeat);
    var Y = trainParams.map(function (tp) {
      var sys = assembleFVM(tp);
      return solveTridiag(sys.aSub, sys.bDiag, sys.cSup, sys.rhs);
    });

    // Solve (K + lambda I) W = Y for each spatial cell j=0..N-1
    var K = [];
    for (var i = 0; i < M; i++) {
      var row = [];
      for (var j = 0; j < M; j++) row.push(rbfKernel(feats[i], feats[j]) + (i === j ? 1e-4 : 0.0));
      K.push(row);
    }
    var W = [];
    for (var c = 0; c < N; c++) {
      var yc = [];
      for (var r = 0; r < M; r++) yc.push(Y[r][c]);
      W.push(solveDense(K, yc));
    }

    function predict(p) {
      var f = normFeat(p);
      var ks = feats.map(function (tf) { return rbfKernel(f, tf); });
      var out = new Float64Array(N);
      for (var c2 = 0; c2 < N; c2++) {
        var s = 0.0;
        for (var r2 = 0; r2 < M; r2++) s += W[c2][r2] * ks[r2];
        out[c2] = s;
      }
      return out;
    }

    // 10 held-out ID calibration queries for split-conformal residual quantile q_95
    var calParams = [
      { pe: 3.2, qspot: 22, xs: 0.43, q0: 10, tin: 24 },
      { pe: 4.8, qspot: 44, xs: 0.53, q0: 13, tin: 26 },
      { pe: 6.2, qspot: 28, xs: 0.47, q0: 11, tin: 25 },
      { pe: 7.4, qspot: 50, xs: 0.56, q0: 14, tin: 23 },
      { pe: 8.8, qspot: 19, xs: 0.41, q0: 12, tin: 27 },
      { pe: 9.6, qspot: 38, xs: 0.59, q0: 15, tin: 24 },
      { pe: 10.8, qspot: 26, xs: 0.49, q0: 9, tin: 26 },
      { pe: 5.2, qspot: 33, xs: 0.39, q0: 13, tin: 25 },
      { pe: 7.8, qspot: 41, xs: 0.61, q0: 11, tin: 22 },
      { pe: 9.2, qspot: 46, xs: 0.46, q0: 16, tin: 27 }
    ];
    var calScores = calParams.map(function (cp) {
      var sys = assembleFVM(cp);
      var tp = predict(cp);
      var res = applyA(sys, tp);
      var s2 = 0.0;
      for (var k = 0; k < N; k++) {
        var df = res[k] - sys.rhs[k];
        s2 += df * df;
      }
      return Math.sqrt(s2 / N);
    });
    calScores.sort(function (a, b) { return a - b; });
    // Vovk/Lei finite-sample conformal index ceil((n+1)*(1-alpha)) - 1 (alpha = 0.10 -> index 9)
    var qConf = calScores[Math.min(calScores.length - 1, Math.ceil((calScores.length + 1) * 0.90) - 1)];
    return { predict: predict, qConf: qConf };
  }

  var SURR = buildSurrogate();

  // Exact orthogonal Euclidean projection onto m macro control-volume balances: C A T = C b
  function projectMacroFVM(sys, Traw, mVol) {
    var m = Math.max(1, Math.min(16, mVol));
    var blk = N / m;
    // Build M = C A (m x N) and d = C b (m)
    var Mmat = [];
    var dVec = new Array(m).fill(0.0);
    for (var g = 0; g < m; g++) {
      var row = new Float64Array(N);
      var i0 = g * blk;
      var i1 = (g + 1) * blk;
      for (var i = i0; i < i1; i++) {
        dVec[g] += sys.rhs[i];
        row[i] += sys.bDiag[i];
        if (i > 0) row[i - 1] += sys.aSub[i];
        if (i < N - 1) row[i + 1] += sys.cSup[i];
      }
      Mmat.push(row);
    }
    // Residual r = d - M Traw
    var rVec = new Array(m).fill(0.0);
    for (var g2 = 0; g2 < m; g2++) {
      var s = 0.0;
      for (var j = 0; j < N; j++) s += Mmat[g2][j] * Traw[j];
      rVec[g2] = dVec[g2] - s;
    }
    // Gram matrix G = M M^T (m x m)
    var G = [];
    for (var a = 0; a < m; a++) {
      var grow = [];
      for (var b = 0; b < m; b++) {
        var dot = 0.0;
        for (var j2 = 0; j2 < N; j2++) dot += Mmat[a][j2] * Mmat[b][j2];
        grow.push(dot);
      }
      G.push(grow);
    }
    var lam = solveDense(G, rVec);
    var Tproj = new Float64Array(N);
    for (var j3 = 0; j3 < N; j3++) {
      var corr = 0.0;
      for (var g3 = 0; g3 < m; g3++) corr += Mmat[g3][j3] * lam[g3];
      Tproj[j3] = Traw[j3] + corr;
    }
    return Tproj;
  }

  function evalQuery(p) {
    var sys = assembleFVM(p);
    var Tfvm = solveTridiag(sys.aSub, sys.bDiag, sys.cSup, sys.rhs);
    var Traw = SURR.predict(p);
    var Tproj = projectMacroFVM(sys, Traw, p.mvol);

    function metrics(T) {
      var diff2 = 0.0, ref2 = 0.0, res2 = 0.0;
      var AT = applyA(sys, T);
      var sumRes = 0.0;
      for (var i = 0; i < N; i++) {
        var d = T[i] - Tfvm[i];
        diff2 += d * d;
        ref2 += Tfvm[i] * Tfvm[i];
        var ri = AT[i] - sys.rhs[i];
        res2 += ri * ri;
        sumRes += ri;
      }
      return {
        l2Abs2: diff2,
        l2Rel: Math.sqrt(diff2 / Math.max(1e-12, ref2)),
        pdeRes: Math.sqrt(res2 / N),
        flLeakPct: (Math.abs(sumRes) / Math.max(1e-9, sys.qInt)) * 100.0
      };
    }

    var mRaw = metrics(Traw);
    var mProj = metrics(Tproj);
    var shift2 = 0.0;
    for (var i = 0; i < N; i++) {
      var sd = Traw[i] - Tproj[i];
      shift2 += sd * sd;
    }
    // Exact Hilbert-space Pythagorean identity: ||Traw - Tfvm||^2 == ||Tproj - Tfvm||^2 + ||Traw - Tproj||^2
    var pythErr = Math.abs(mRaw.l2Abs2 - (mProj.l2Abs2 + shift2)) / Math.max(1e-12, mRaw.l2Abs2);

    var isOod = p.pe < 2.0 || p.pe > 12.0 || p.qspot < 10.0 || p.qspot > 60.0 || p.xs < 0.35 || p.xs > 0.65;
    var escalate = mRaw.pdeRes > SURR.qConf;

    return {
      Tfvm: Tfvm, Traw: Traw, Tproj: Tproj,
      mRaw: mRaw, mProj: mProj,
      qConf: SURR.qConf,
      pythErr: pythErr,
      isOod: isOod,
      escalate: escalate
    };
  }

  function drawCanvas(p, res) {
    var cv = $("#np-cv");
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

    var split = Math.round(W * 0.56);

    // Left panel: T(x) profiles — FVM truth, raw neural surrogate, projected Pi_FVM
    var lL = 44, lR = split - 14, lT = 28, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var tMin = Infinity, tMax = -Infinity;
    for (var i = 0; i < N; i++) {
      tMin = Math.min(tMin, res.Tfvm[i], res.Traw[i], res.Tproj[i]);
      tMax = Math.max(tMax, res.Tfvm[i], res.Traw[i], res.Tproj[i]);
    }
    var pad = Math.max(1.0, 0.1 * (tMax - tMin));
    tMin -= pad; tMax += pad;
    var X1 = function (idx) { return lL + ((idx + 0.5) / N) * lW; };
    var Y1 = function (tv) { return lB - ((tv - tMin) / Math.max(1e-6, tMax - tMin)) * lH; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(lL, lT, lW, lH);
    ctx.font = "9.5px ui-monospace, monospace";
    for (var g = 0; g <= 4; g++) {
      var val = tMin + (tMax - tMin) * (g / 4);
      var yy = Y1(val);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.fillText(val.toFixed(0) + "°", 4, yy + 3);
    }

    function line(arr, col, width, dash) {
      ctx.save();
      ctx.strokeStyle = col;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      for (var k = 0; k < N; k++) {
        var x = X1(k), y = Y1(arr[k]);
        if (k === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.restore();
    }
    line(res.Tfvm, "#fbf5eb", 2.1, null);
    line(res.Traw, "#f87171", 1.7, [5, 3]);
    line(res.Tproj, "#6ee7b7", 2.0, null);

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("T(x): FVM (white) · Raw (red) · Π_FVM (green)", lL, 16, lW + 20);
    ctx.fillStyle = "#9c9284";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText("x=0 (inlet)", lL, H - 12);
    ctx.fillText("x=1 (outlet)", lR - 64, H - 12);

    // Right panel: Pointwise error |T - T_FVM| before vs after projection
    var rL = split + 26, rR = W - 14, rT = 28, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var eMax = 1e-4;
    for (var j = 0; j < N; j++) {
      eMax = Math.max(eMax, Math.abs(res.Traw[j] - res.Tfvm[j]), Math.abs(res.Tproj[j] - res.Tfvm[j]));
    }
    eMax *= 1.12;
    var X2 = function (idx) { return rL + ((idx + 0.5) / N) * rW; };
    var Y2 = function (ev) { return rB - (ev / eMax) * rH; };
    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(rL, rT, rW, rH);

    function errCurve(arr, col) {
      ctx.strokeStyle = col;
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      for (var k = 0; k < N; k++) {
        var x = X2(k), y = Y2(Math.abs(arr[k] - res.Tfvm[k]));
        if (k === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    errCurve(res.Traw, "#f87171");
    errCurve(res.Tproj, "#6ee7b7");

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("Pointwise |T − T_FVM| (°C)", rL, 16);
    ctx.fillStyle = "#9c9284";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText("max=" + eMax.toFixed(2) + "°C", rL, H - 12);
    ctx.fillText("m=" + p.mvol + " vols", rR - 54, H - 12);
  }

  function readParams() {
    var num = function (sel, def, lo, hi) {
      var v = parseFloat($(sel).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    return {
      pe: num("#np-pe", 6, 0.5, 80),
      qspot: num("#np-qspot", 35, 0, 260),
      xs: num("#np-xs", 0.50, 0.10, 0.92),
      q0: num("#np-q0", 12, 0, 60),
      tin: num("#np-tin", 25, 15, 50),
      mvol: parseInt($("#np-mvol").value, 10) || 8
    };
  }

  function writeParams(p) {
    $("#np-pe").value = p.pe;
    $("#np-qspot").value = p.qspot;
    $("#np-xs").value = p.xs;
    $("#np-q0").value = p.q0;
    $("#np-tin").value = p.tin;
    $("#np-mvol").value = String(p.mvol);
  }

  var lastP = null, lastRes = null;

  function update() {
    var p = readParams();
    var res = evalQuery(p);
    lastP = p; lastRes = res;

    $("#np-out-l2raw").textContent = (res.mRaw.l2Rel * 100.0).toFixed(2) + "%";
    $("#np-out-l2raw").style.color = res.mRaw.l2Rel > 0.05 ? "#fca5a5" : "#f4be57";
    $("#np-out-l2proj").textContent = (res.mProj.l2Rel * 100.0).toFixed(2) + "%";
    $("#np-out-l2proj").style.color = "#6ee7b7";
    $("#np-out-flraw").textContent = res.mRaw.flLeakPct.toFixed(2) + "%";
    $("#np-out-flproj").textContent = res.mProj.flLeakPct.toExponential(1) + "%";
    $("#np-out-flproj").style.color = "#6ee7b7";
    $("#np-out-conf").textContent = res.mRaw.pdeRes.toFixed(2) + " / " + res.qConf.toFixed(2);
    $("#np-out-conf").style.color = res.escalate ? "#fca5a5" : "#6ee7b7";
    $("#np-out-pyth").textContent = res.pythErr.toExponential(2);

    var badge = $("#np-badge");
    if (res.escalate) {
      badge.className = "of-pill is-warn";
      badge.textContent = (res.isOod ? "OOD query detected" : "Elevated residual") + " · conformal gate escalates to FVM";
    } else {
      badge.className = "of-pill is-ok";
      badge.textContent = "In-distribution · conformal residual gate passed";
    }
    drawCanvas(p, res);
  }

  $$("[data-np-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-np-preset");
      if (!PRESETS[k]) return;
      $$("[data-np-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      writeParams(PRESETS[k]);
      update();
    });
  });

  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  $("#np-dl-csv").addEventListener("click", function () {
    var rows = ["x,T_fvm_C,T_raw_C,T_proj_C"];
    for (var i = 0; i < N; i++) {
      rows.push([((i + 0.5) * DX).toFixed(5), lastRes.Tfvm[i].toFixed(5), lastRes.Traw[i].toFixed(5), lastRes.Tproj[i].toFixed(5)].join(","));
    }
    var blob = new Blob([rows.join("\n") + "\n"], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-neural-pde-ood-profiles.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#np-dl-json").addEventListener("click", function () {
    var out = {
      schema: "periastra.neural_pde_ood.v1",
      inputs: lastP,
      is_ood_query: lastRes.isOod,
      conformal_escalate: lastRes.escalate,
      conformal_q90: Number(lastRes.qConf.toFixed(5)),
      raw_rel_l2_pct: Number((lastRes.mRaw.l2Rel * 100.0).toFixed(4)),
      proj_rel_l2_pct: Number((lastRes.mProj.l2Rel * 100.0).toFixed(4)),
      raw_first_law_leak_pct: Number(lastRes.mRaw.flLeakPct.toFixed(4)),
      proj_first_law_leak_pct: Number(lastRes.mProj.flLeakPct.toExponential(3)),
      pythagorean_identity_rel_err: Number(lastRes.pythErr.toExponential(3))
    };
    var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-neural-pde-ood-audit.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf || !lastP) return;
    raf = requestAnimationFrame(function () { raf = 0; drawCanvas(lastP, lastRes); });
  }, { passive: true });

  update();
})();
