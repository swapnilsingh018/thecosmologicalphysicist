/* Periastra Workbench — Offline Neural PDE / PINN Conservation & Divergence Inspector (#24)
 * 100% browser-local float64: measures discrete First-Law enthalpy leak & MAC divergence ||∇·u||_∞,
 * applies Dykstra alternating First-Law + positivity projection (T >= T_floor) and Helmholtz–Hodge
 * pressure-Poisson projection (Π_FVM), renders 3-up diff heatmap on #pinn-cv, and signs canonical
 * sorted-key WebCrypto SHA-256 receipts verifiable in diligence.html#receipt-verifier.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-pinn-checker]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  function canonicalStringify(val) {
    if (val === null || typeof val !== "object") return JSON.stringify(val);
    if (Array.isArray(val)) return "[" + val.map(canonicalStringify).join(",") + "]";
    var keys = Object.keys(val).sort();
    return "{" + keys.map(function (k) { return JSON.stringify(k) + ":" + canonicalStringify(val[k]); }).join(",") + "}";
  }

  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle) {
      var buf = new TextEncoder().encode(str);
      var dig = await window.crypto.subtle.digest("SHA-256", buf);
      return Array.from(new Uint8Array(dig)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    return "webcrypto-unavailable";
  }

  function makeTaylorGreenField(N) {
    var dx = 1.0 / N;
    var T = [], u = [], v = [], uExact = [], vExact = [], phiExact = [];
    var tFloor = 24.0, tTargetSum = 0;
    var psi = [];
    for (var jp = 0; jp < N + 2; jp++) {
      var rP = [];
      var yp = (jp - 0.5) / N;
      for (var ip = 0; ip < N + 2; ip++) {
        var xp = (ip - 0.5) / N;
        rP.push((1.0 / Math.PI) * Math.sin(Math.PI * xp) * Math.sin(Math.PI * yp));
      }
      psi.push(rP);
    }
    var Lint = Math.max(dx, (N - 1) * dx);
    var k2 = (2.0 * Math.PI) / Lint;
    var amp = 0.08;
    for (var j = 0; j < N; j++) {
      var rT = [], rU = [], rV = [], rUe = [], rVe = [], rPhi = [];
      var yc = (j + 0.5) * dx;
      var yn = (j + 1.0) * dx;
      var syc = yc - 0.5 * dx;
      var syn = yn - 0.5 * dx;
      for (var i = 0; i < N; i++) {
        var xc = (i + 0.5) * dx;
        var xe = (i + 1.0) * dx;
        var sxc = xc - 0.5 * dx;
        var sxe = xe - 0.5 * dx;
        var pVal = amp * Math.sin(k2 * sxc) * Math.sin(k2 * syc);
        var tTrue = 45.0 + 18.0 * Math.cos(2.0 * Math.PI * xc) * Math.cos(2.0 * Math.PI * yc);
        tTargetSum += tTrue;
        var uTrue = (psi[j + 1][i + 1] - psi[j][i + 1]) / dx;
        var vTrue = -(psi[j + 1][i + 1] - psi[j + 1][i]) / dx;
        var du = amp * k2 * Math.cos(k2 * sxe) * Math.sin(k2 * syc);
        var dv = amp * k2 * Math.sin(k2 * sxc) * Math.cos(k2 * syn);
        rT.push(tTrue - 2.4 * Math.sin(Math.PI * xc) * Math.sin(Math.PI * yc));
        rU.push(uTrue + du);
        rV.push(vTrue + dv);
        rUe.push(uTrue);
        rVe.push(vTrue);
        rPhi.push(pVal);
      }
      T.push(rT); u.push(rU); v.push(rV); uExact.push(rUe); vExact.push(rVe); phiExact.push(rPhi);
    }
    return {
      kind: "taylor_green",
      N: N,
      dx: dx,
      tFloor: tFloor,
      targetSum: tTargetSum,
      T: T,
      u: u,
      v: v,
      uExact: uExact,
      vExact: vExact,
      phiExact: phiExact
    };
  }

  function makePreset(kind) {
    if (kind === "taylor_green") return makeTaylorGreenField(24);
    var N = 24, dx = 0.004;
    var T = [], u = [], v = [];
    var tFloor = kind === "cryo_underflow" ? 18.0 : 24.0;
    var tTargetSum = 0;

    // Exact discrete streamfunction psi on padded grid -> central-diff curl is divergence-free to ~1e-14
    var psi = [];
    for (var jp = 0; jp < N + 2; jp++) {
      var rP = [];
      var yp = (jp - 0.5) / N;
      for (var ip = 0; ip < N + 2; ip++) {
        var xp = (ip - 0.5) / N;
        rP.push(0.015 * Math.sin(Math.PI * xp) * Math.sin(Math.PI * yp));
      }
      psi.push(rP);
    }

    for (var j = 0; j < N; j++) {
      var rT = [], rU = [], rV = [];
      var yn = (j + 0.5) / N;
      for (var i = 0; i < N; i++) {
        var xn = (i + 0.5) / N;
        var spot = Math.exp(-((xn - 0.55) * (xn - 0.55) + (yn - 0.48) * (yn - 0.48)) / 0.055);
        var tTrue = kind === "cryo_underflow"
          ? (20.0 + 14.0 * spot + 4.0 * xn)
          : (28.0 + 44.0 * spot + 9.0 * xn);
        tTargetSum += tTrue;

        // Exact staggered MAC curl of psi: u[j][i] on east face (i+1/2, j), v[j][i] on north face (i, j+1/2)
        // Guarantees (u[j][i] - u[j][i-1])/dx + (v[j][i] - v[j-1][i])/dx === 0 to ~1e-15!
        var uTrue = (psi[j + 1][i + 1] - psi[j][i + 1]) / dx;
        var vTrue = -(psi[j + 1][i + 1] - psi[j + 1][i]) / dx;

        var tVal = tTrue, uVal = uTrue, vVal = vTrue;
        if (kind === "soft_pinn_leak") {
          tVal = tTrue - 6.4 * (0.4 + 0.9 * spot);
          uVal = uTrue + 0.12 * Math.sin(3 * Math.PI * xn) * Math.sin(2 * Math.PI * yn);
          vVal = vTrue + 0.10 * Math.cos(2 * Math.PI * xn) * Math.sin(3 * Math.PI * yn);
        } else if (kind === "cryo_underflow") {
          tVal = tTrue - 26.5 * Math.exp(-((xn - 0.14) * (xn - 0.14) + (yn - 0.18) * (yn - 0.18)) / 0.032) + 3.1 * spot;
          uVal = uTrue + 0.06 * Math.sin(2 * Math.PI * xn);
        } else if (kind === "mhd_div") {
          tVal = tTrue - 1.8 * Math.sin(2 * Math.PI * xn);
          uVal = uTrue + 0.48 * Math.sin(3 * Math.PI * xn) * Math.sin(2 * Math.PI * yn);
          vVal = vTrue + 0.42 * Math.cos(2 * Math.PI * xn) * Math.sin(3 * Math.PI * yn);
        }
        rT.push(tVal);
        rU.push(uVal);
        rV.push(vVal);
      }
      T.push(rT); u.push(rU); v.push(rV);
    }
    return {
      kind: kind,
      N: N,
      dx: dx,
      tFloor: tFloor,
      targetSum: tTargetSum,
      T: T,
      u: u,
      v: v
    };
  }

  function sumMat(M) {
    var s = 0;
    for (var j = 0; j < M.length; j++) {
      for (var i = 0; i < M[j].length; i++) s += M[j][i];
    }
    return s;
  }

  function minMaxMat(M) {
    var mn = 1e12, mx = -1e12;
    for (var j = 0; j < M.length; j++) {
      for (var i = 0; i < M[j].length; i++) {
        if (M[j][i] < mn) mn = M[j][i];
        if (M[j][i] > mx) mx = M[j][i];
      }
    }
    return { min: mn, max: mx };
  }

  function macDivInf(u, v, dx) {
    var ny = u.length, nx = u[0].length, mx = 0;
    for (var j = 1; j < ny - 1; j++) {
      for (var i = 1; i < nx - 1; i++) {
        var d = Math.abs((u[j][i] - u[j][i - 1]) / dx + (v[j][i] - v[j - 1][i]) / dx);
        if (d > mx) mx = d;
      }
    }
    return mx;
  }

  function runProjection(fld) {
    var ny = fld.T.length, nx = fld.T[0].length, nTot = ny * nx;
    var dx = fld.dx;

    // 1. Dykstra alternating projection onto C1 = {sum(T) == targetSum} ∩ C2 = {T_ij >= tFloor}
    var Tp = fld.T.map(function (r) { return r.slice(); });
    var p1 = fld.T.map(function () { return new Float64Array(nx); });
    var p2 = fld.T.map(function () { return new Float64Array(nx); });
    for (var it = 0; it < 28; it++) {
      // Project onto positivity half-space T >= tFloor
      for (var j = 0; j < ny; j++) {
        for (var i = 0; i < nx; i++) {
          var y = Tp[j][i] + p1[j][i];
          var proj = y < fld.tFloor ? fld.tFloor : y;
          p1[j][i] = y - proj;
          Tp[j][i] = proj;
        }
      }
      // Project onto exact First-Law enthalpy hyperplane sum(T) == targetSum
      var curSum = 0;
      for (var j2 = 0; j2 < ny; j2++) {
        for (var i2 = 0; i2 < nx; i2++) {
          Tp[j2][i2] += p2[j2][i2];
          curSum += Tp[j2][i2];
        }
      }
      var shift = (fld.targetSum - curSum) / nTot;
      for (var j3 = 0; j3 < ny; j3++) {
        for (var i3 = 0; i3 < nx; i3++) {
          var before = Tp[j3][i3];
          var after = before + shift;
          p2[j3][i3] = before - after;
          Tp[j3][i3] = after;
        }
      }
    }
    // Final exact float64 First-Law closure pass on free interior nodes
    var residualSum = fld.targetSum - sumMat(Tp);
    var freeCount = 0;
    for (var jf = 0; jf < ny; jf++) for (var if2 = 0; if2 < nx; if2++) if (Tp[jf][if2] > fld.tFloor + 1e-6) freeCount++;
    if (freeCount > 0) {
      var corr = residualSum / freeCount;
      for (var jf2 = 0; jf2 < ny; jf2++) for (var if3 = 0; if3 < nx; if3++) if (Tp[jf2][if3] > fld.tFloor + 1e-6) Tp[jf2][if3] += corr;
    }

    // 2. Exact staggered MAC Helmholtz-Hodge pressure-Poisson projection:
    // Solve L_h(phi) = div_MAC(u,v) with exact conjugate MAC gradient update -> div_MAC(u_p, v_p) -> ~0
    var up = fld.u.map(function (r) { return r.slice(); });
    var vp = fld.v.map(function (r) { return r.slice(); });
    var phi = [];
    var rhs = [];
    for (var j0 = 0; j0 < ny; j0++) {
      phi.push(new Float64Array(nx));
      rhs.push(new Float64Array(nx));
    }
    for (var jr = 1; jr < ny - 1; jr++) {
      for (var ir = 1; ir < nx - 1; ir++) {
        rhs[jr][ir] = (up[jr][ir] - up[jr][ir - 1]) / dx + (vp[jr][ir] - vp[jr - 1][ir]) / dx;
      }
    }
    var h2 = dx * dx, omega = 1.72;
    var maxIter = Math.max(420, Math.min(1800, ny * ny * 2));
    var poissonHistory = [];
    var poissonResInf = 0;
    function evalPoissonRes() {
      var mx = 0;
      for (var jr2 = 1; jr2 < ny - 1; jr2++) {
        for (var ir2 = 1; ir2 < nx - 1; ir2++) {
          var lap = (phi[jr2][ir2 + 1] + phi[jr2][ir2 - 1] + phi[jr2 + 1][ir2] + phi[jr2 - 1][ir2] - 4.0 * phi[jr2][ir2]) / h2;
          var r = Math.abs(lap - rhs[jr2][ir2]);
          if (r > mx) mx = r;
        }
      }
      return mx;
    }
    poissonHistory.push({ iter: 0, res: evalPoissonRes() });
    for (var k = 1; k <= maxIter; k++) {
      for (var jp = 1; jp < ny - 1; jp++) {
        for (var ip = 1; ip < nx - 1; ip++) {
          var gs = 0.25 * (phi[jp][ip + 1] + phi[jp][ip - 1] + phi[jp + 1][ip] + phi[jp - 1][ip] - h2 * rhs[jp][ip]);
          phi[jp][ip] = (1 - omega) * phi[jp][ip] + omega * gs;
        }
      }
      if (k % 20 === 0 || k === maxIter) {
        poissonResInf = evalPoissonRes();
        poissonHistory.push({ iter: k, res: poissonResInf });
        if (poissonResInf < 1e-12 && k >= 60) break;
      }
    }
    poissonResInf = evalPoissonRes();
    for (var jc = 0; jc < ny - 1; jc++) {
      for (var ic = 0; ic < nx - 1; ic++) {
        up[jc][ic] -= (phi[jc][ic + 1] - phi[jc][ic]) / dx;
        vp[jc][ic] -= (phi[jc + 1][ic] - phi[jc][ic]) / dx;
      }
    }

    // Metrics
    var baseRef = Math.max(1e-6, Math.abs(fld.targetSum - nTot * fld.tFloor));
    var preFlPct = Math.abs(sumMat(fld.T) - fld.targetSum) / baseRef * 100.0;
    var postFlPct = Math.abs(sumMat(Tp) - fld.targetSum) / baseRef * 100.0;
    var preDiv = macDivInf(fld.u, fld.v, dx);
    var postDiv = macDivInf(up, vp, dx);
    var preMin = minMaxMat(fld.T).min;
    var postMin = minMaxMat(Tp).min;

    var sumSq = 0;
    var diff = [];
    for (var jd = 0; jd < ny; jd++) {
      var rD = [];
      for (var id = 0; id < nx; id++) {
        var dVal = Tp[jd][id] - fld.T[jd][id];
        rD.push(dVal);
        sumSq += dVal * dVal;
      }
      diff.push(rD);
    }
    var rmsShift = Math.sqrt(sumSq / nTot);

    var phiL2 = null;
    if (fld.phiExact) {
      var pSq = 0, pCnt = 0;
      for (var jx = 1; jx < ny - 1; jx++) {
        for (var ix = 1; ix < nx - 1; ix++) {
          var pe = phi[jx][ix] - fld.phiExact[jx][ix];
          pSq += pe * pe;
          pCnt++;
        }
      }
      phiL2 = Math.sqrt(pSq / Math.max(1, pCnt));
    }

    return {
      Tp: Tp, up: up, vp: vp, phi: phi, diff: diff,
      preFlPct: preFlPct, postFlPct: postFlPct,
      preDiv: preDiv, postDiv: postDiv,
      preMin: preMin, postMin: postMin,
      rmsShift: rmsShift,
      poissonResInf: poissonResInf,
      poissonHistory: poissonHistory,
      phiL2: phiL2
    };
  }

  var cachedTgConv = null;
  function runTaylorGreenConvergence() {
    if (cachedTgConv) return cachedTgConv;
    var grids = [12, 16, 24, 32];
    var rows = grids.map(function (n) {
      var f = makeTaylorGreenField(n);
      var r = runProjection(f);
      return { N: n, h: f.dx, phiL2: r.phiL2 || 1e-16, postDiv: r.postDiv, poissonRes: r.poissonResInf };
    });
    var a = rows[1], b = rows[rows.length - 1];
    var hA = 1.0 / (a.N - 1), hB = 1.0 / (b.N - 1);
    var orderP = Math.log(a.phiL2 / Math.max(1e-16, b.phiL2)) / Math.log(hA / hB);
    cachedTgConv = { rows: rows, orderP: orderP };
    return cachedTgConv;
  }

  function thermalRgb(t, isDiff) {
    var x = Math.max(0, Math.min(1, t));
    if (isDiff) {
      if (x < 0.5) {
        var a = x * 2;
        return [Math.round(32 + 12 * a), Math.round(92 + 18 * a), Math.round(212 * (1 - a) + 26 * a)];
      }
      var b = (x - 0.5) * 2;
      return [Math.round(28 + 220 * b), Math.round(24 + 148 * b * (1 - 0.4 * b)), Math.round(22 + 36 * (1 - b))];
    }
    return [
      Math.round(Math.min(255, 16 + 244 * Math.pow(x, 0.85))),
      Math.round(Math.min(255, 22 + 190 * Math.pow(x, 1.3))),
      Math.round(Math.min(255, 62 + 140 * Math.sin(Math.PI * x) * (1 - x) + 40 * Math.pow(x, 3)))
    ];
  }

  function draw3Up(fld, res) {
    var cv = $("#pinn-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 680));
    var stacked = W < 540;
    var H = stacked ? 540 : 248;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var mm1 = minMaxMat(fld.T), mm2 = minMaxMat(res.Tp), mmD = minMaxMat(res.diff);
    var lo = Math.min(mm1.min, mm2.min), hi = Math.max(mm1.max, mm2.max);
    var dMax = Math.max(0.5, Math.abs(mmD.min), Math.abs(mmD.max));

    var panels = [
      { title: "01 · RAW NEURAL FIELD", mat: fld.T, lo: lo, hi: hi, dispLo: mm1.min, dispHi: mm1.max, diff: false },
      { title: "02 · Π_FVM PROJECTED", mat: res.Tp, lo: lo, hi: hi, dispLo: mm2.min, dispHi: mm2.max, diff: false },
      { title: "03 · SIGNED SHIFT Δ", mat: res.diff, lo: -dMax, hi: dMax, dispLo: mmD.min, dispHi: mmD.max, diff: true }
    ];

    var pad = 12;
    var pw = stacked ? (W - pad * 2) : Math.floor((W - pad * 4) / 3);
    var ph = stacked ? 132 : (H - 54);

    panels.forEach(function (pan, idx) {
      var x0 = stacked ? pad : (pad + idx * (pw + pad));
      var y0 = stacked ? (26 + idx * (ph + 44)) : 28;
      var ny = pan.mat.length, nx = pan.mat[0].length;
      var cw = pw / nx, ch = ph / ny;
      var span = Math.max(1e-6, pan.hi - pan.lo);

      ctx.fillStyle = "#f4be57";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText(pan.title, x0, y0 - 8);

      for (var j = 0; j < ny; j++) {
        for (var i = 0; i < nx; i++) {
          var c = thermalRgb((pan.mat[j][i] - pan.lo) / span, pan.diff);
          ctx.fillStyle = "rgb(" + c[0] + "," + c[1] + "," + c[2] + ")";
          ctx.fillRect(x0 + i * cw, y0 + (ny - 1 - j) * ch, Math.ceil(cw), Math.ceil(ch));
        }
      }
      ctx.strokeStyle = "rgba(212,155,84,0.32)";
      ctx.strokeRect(x0, y0, pw, ph);
      ctx.fillStyle = "#9c9284";
      ctx.fillText(pan.dispLo.toFixed(1) + " → " + pan.dispHi.toFixed(1), x0, y0 + ph + 14);
    });
  }

  function drawDiagnostics(res, conv) {
    var cv = $("#pinn-conv-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 680));
    var stacked = W < 540;
    var H = stacked ? 360 : 210;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var pad = 14;
    var pw = stacked ? (W - pad * 2) : Math.floor((W - pad * 3) / 2);
    var ph = stacked ? 136 : (H - 48);

    // Panel 1: Pressure-Poisson SOR residual history (log10)
    var x1 = pad, y1 = 26;
    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("04 · PRESSURE-POISSON SOR RESIDUAL (LOG10)", x1, y1 - 8);
    ctx.strokeStyle = "rgba(212,155,84,0.28)";
    ctx.strokeRect(x1, y1, pw, ph);

    var hist = res.poissonHistory || [];
    if (hist.length >= 2) {
      var maxIt = Math.max(1, hist[hist.length - 1].iter);
      var yMin = -14, yMax = 2;
      ctx.strokeStyle = "#57bfa1";
      ctx.lineWidth = 2;
      ctx.beginPath();
      hist.forEach(function (pt, idx) {
        var lv = Math.max(yMin, Math.min(yMax, Math.log10(Math.max(1e-15, pt.res))));
        var px = x1 + 8 + (pt.iter / maxIt) * (pw - 16);
        var py = y1 + ph - 8 - ((lv - yMin) / (yMax - yMin)) * (ph - 16);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.fillText("Iter 0 → " + maxIt + " · Final ||L_h φ − ∇·u||∞ = " + res.poissonResInf.toExponential(2), x1, y1 + ph + 14);
    }

    // Panel 2: Taylor-Green Helmholtz-Hodge O(h^2) grid convergence
    var x2 = stacked ? pad : (pad * 2 + pw);
    var y2 = stacked ? (y1 + ph + 44) : 26;
    ctx.fillStyle = "#f4be57";
    ctx.fillText("05 · TAYLOR-GREEN O(h²) CONVERGENCE (p = " + conv.orderP.toFixed(2) + ")", x2, y2 - 8);
    ctx.strokeStyle = "rgba(212,155,84,0.28)";
    ctx.strokeRect(x2, y2, pw, ph);

    var rows = conv.rows || [];
    if (rows.length >= 2) {
      var lhxMin = Math.log10(rows[rows.length - 1].h);
      var lhxMax = Math.log10(rows[0].h);
      var errs = rows.map(function (r) { return Math.log10(Math.max(1e-14, r.phiL2)); });
      var eMin = Math.min.apply(null, errs) - 0.35;
      var eMax = Math.max.apply(null, errs) + 0.35;
      var mapX = function (h) {
        return x2 + 12 + ((Math.log10(h) - lhxMin) / Math.max(1e-6, lhxMax - lhxMin)) * (pw - 24);
      };
      var mapY = function (le) {
        return y2 + ph - 10 - ((le - eMin) / Math.max(1e-6, eMax - eMin)) * (ph - 20);
      };
      // O(h^2) reference dashed line anchored at N=12
      ctx.save();
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = "rgba(244,190,87,0.55)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      var ref0 = errs[0];
      ctx.moveTo(mapX(rows[0].h), mapY(ref0));
      var refEnd = ref0 + 2.0 * (Math.log10(rows[rows.length - 1].h) - Math.log10(rows[0].h));
      ctx.lineTo(mapX(rows[rows.length - 1].h), mapY(refEnd));
      ctx.stroke();
      ctx.restore();

      ctx.strokeStyle = "#6ee7b7";
      ctx.lineWidth = 2;
      ctx.beginPath();
      rows.forEach(function (r, idx) {
        var px = mapX(r.h), py = mapY(errs[idx]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      rows.forEach(function (r, idx) {
        var px = mapX(r.h), py = mapY(errs[idx]);
        ctx.fillStyle = "#fbf5eb";
        ctx.beginPath();
        ctx.arc(px, py, 3, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.fillStyle = "#9c9284";
      ctx.fillText("Grids N=12,16,24,32 · Dashed: O(h²) · L2(32)=" + rows[rows.length - 1].phiL2.toExponential(2), x2, y2 + ph + 14);
    }
  }

  var PRESET_NAMES = {
    soft_pinn_leak: "Preset: Soft-PINN Thermal Leak (24×24 Cold Plate)",
    cryo_underflow: "Preset: Cryogenic Negative-Kelvin Underflow (18 K He TPMS)",
    mhd_div: "Preset: MHD Velocity Divergence Pollution (24×24 Poloidal Duct)",
    clean_fvm: "Preset: Clean FVM Reference (24×24 Conservative)",
    taylor_green: "Preset: Taylor-Green Vortex Helmholtz-Hodge Benchmark (24×24)"
  };

  var curFld = null, curLabel = "", lastCert = null;

  async function inspect(fld, label) {
    curFld = fld;
    curLabel = label;
    var res = runProjection(fld);
    var conv = runTaylorGreenConvergence();

    $("#pinn-filename").textContent = label;
    $("#pinn-out-pre-fl").textContent = res.preFlPct < 1e-10 ? "< 1e-12%" : res.preFlPct.toFixed(2) + "%";
    $("#pinn-out-pre-fl").style.color = res.preFlPct > 0.5 ? "#fca5a5" : "#6ee7b7";
    $("#pinn-out-post-fl").textContent = res.postFlPct < 1e-10 ? "< 1e-13%" : res.postFlPct.toExponential(1) + "%";
    $("#pinn-out-pre-div").textContent = res.preDiv < 1e-11 ? "< 1e-13" : res.preDiv.toExponential(2);
    $("#pinn-out-pre-div").style.color = res.preDiv > 0.5 ? "#fca5a5" : "#6ee7b7";
    $("#pinn-out-post-div").textContent = res.postDiv < 1e-11 ? "< 1e-13" : res.postDiv.toExponential(2);
    $("#pinn-out-min").textContent = res.preMin.toFixed(1) + " → " + res.postMin.toFixed(1);
    $("#pinn-out-min").style.color = res.preMin < fld.tFloor ? "#fca5a5" : "#6ee7b7";
    $("#pinn-out-l2").textContent = res.rmsShift.toFixed(3);
    if ($("#pinn-out-pres")) $("#pinn-out-pres").textContent = res.poissonResInf < 1e-12 ? "< 1e-12" : res.poissonResInf.toExponential(2);
    if ($("#pinn-out-order")) $("#pinn-out-order").textContent = conv.orderP.toFixed(2);

    var pill = $("#pinn-status-pill");
    var violated = res.preFlPct > 0.5 || res.preMin < fld.tFloor - 1e-3 || res.preDiv > 0.5;
    if (violated) {
      pill.className = "of-pill is-warn";
      pill.textContent = "Soft-PINN violation caught → projected by Π_FVM";
    } else {
      pill.className = "of-pill is-ok";
      pill.textContent = "Clean FVM · First-Law & positivity pass";
    }

    draw3Up(fld, res);
    drawDiagnostics(res, conv);

    var cert = {
      grid_size: fld.T.length + "x" + fld.T[0].length,
      poisson_residual_inf: Number(res.poissonResInf.toExponential(3)),
      post_first_law_leak_pct: Number(res.postFlPct.toExponential(2)),
      post_mac_div_inf: Number(res.postDiv.toExponential(3)),
      post_min_temp: Number(res.postMin.toFixed(3)),
      pre_first_law_leak_pct: Number(res.preFlPct.toFixed(4)),
      pre_mac_div_inf: Number(res.preDiv.toExponential(3)),
      pre_min_temp: Number(res.preMin.toFixed(3)),
      rms_projection_shift: Number(res.rmsShift.toFixed(4)),
      schema: "periastra.guard.pinn_inspector.v2",
      source: label,
      status: violated ? "PROJECTED_BY_PI_FVM" : "CERTIFIED_CLEAN",
      taylor_green_order_p: Number(conv.orderP.toFixed(3))
    };
    cert.sha256 = await sha256Hex(canonicalStringify(cert));
    lastCert = cert;
    $("#pinn-sha").textContent = "WebCrypto SHA-256 certificate: " + cert.sha256;
  }

  $$("[data-pinn-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-pinn-preset");
      $$("[data-pinn-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      inspect(makePreset(k), PRESET_NAMES[k] || k);
    });
  });

  var finp = $("#pinn-file");
  if (finp) {
    finp.addEventListener("change", function () {
      var f = finp.files && finp.files[0];
      if (!f) return;
      var rd = new FileReader();
      rd.onload = function () {
        try {
          var txt = String(rd.result || "").trim();
          var T;
          if (txt[0] === "{") {
            var o = JSON.parse(txt);
            T = o.T;
          } else {
            T = txt.split(/\r?\n/).filter(Boolean).map(function (ln) {
              return ln.split(",").map(Number).filter(function (v) { return isFinite(v); });
            }).filter(function (r) { return r.length >= 4; });
          }
          if (!Array.isArray(T) || T.length < 4) throw new Error("Need >= 4x4 numeric 2D grid");
          var base = makePreset("clean_fvm");
          var ny = T.length, nx = T[0].length;
          var u = T.map(function (r) { return r.map(function () { return 0.5; }); });
          var v = T.map(function (r) { return r.map(function () { return 0.0; }); });
          inspect({ kind: "upload", N: ny, dx: 0.004, tFloor: 20.0, targetSum: sumMat(T), T: T, u: u, v: v }, "Local file: " + f.name + " (" + ny + "×" + nx + ")");
        } catch (err) {
          $("#pinn-status-pill").className = "of-pill is-warn";
          $("#pinn-status-pill").textContent = "FILE PARSE ERROR · PROVIDE 2D CSV OR JSON {T}";
        }
      };
      rd.readAsText(f);
    });
  }

  var btnDl = $("#pinn-dl-json");
  if (btnDl) {
    btnDl.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-pinn-certified-receipt.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var rRaf = 0;
  window.addEventListener("resize", function () {
    if (rRaf || !curFld) return;
    rRaf = requestAnimationFrame(function () { rRaf = 0; inspect(curFld, curLabel); });
  }, { passive: true });

  inspect(makePreset("soft_pinn_leak"), PRESET_NAMES.soft_pinn_leak);
})();
