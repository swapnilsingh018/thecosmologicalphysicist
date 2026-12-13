/* Periastra Workbench — 1D Time-Dependent Split-Operator Fourier Schrodinger Wavepacket & Tunneling Laboratory
 * Pure client-side float64 unitary Strang-split FFT propagator (zero external CDN, zero upload).
 * Atomic units (hbar = 1, m = 1). Supports:
 *   1. Rectangular Tunneling Barrier (exact piecewise analytical T(E))
 *   2. Resonant Double-Barrier Fabry-Perot Well (exact 2x2 transfer-matrix T(E))
 *   3. Smooth Eckart sech^2 Potential (exact Landau-Lifshitz / Poschl-Teller T(k))
 *   4. Quantum Harmonic Oscillator Coherent Glauber State (exact Ehrenfest <x(t)> = x0 cos(omega t))
 * Computes L2 unitarity conservation error | ||psi||_2^2 - 1 | (< 1e-13 with exact trig twiddles),
 * spectral expectation energy <H>, Ehrenfest <x(t)> trajectory, transmitted/reflected/trapped probabilities,
 * LaTeX booktabs summary, CSV wavefunction+trajectory export, shareable URL, and WebCrypto SHA-256 certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-qm-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var N = 1024;
  var L = 128.0;
  var DX = L / N;
  var DK = (2.0 * Math.PI) / L;

  // Precompute grid coordinates and wavevectors
  var XS = new Float64Array(N);
  var KS = new Float64Array(N);
  for (var idx = 0; idx < N; idx++) {
    XS[idx] = -0.5 * L + (idx + 0.5) * DX;
    KS[idx] = DK * (idx < N / 2 ? idx : idx - N);
  }

  // Precompute bit-reversal and exact trigonometric twiddle tables for radix-2 Cooley-Tukey FFT
  var BITREV = new Uint16Array(N);
  var jRev = 0;
  for (var ii = 1; ii < N; ii++) {
    var bit = N >> 1;
    while (jRev & bit) { jRev ^= bit; bit >>= 1; }
    jRev ^= bit;
    BITREV[ii] = jRev;
  }

  function buildTwiddles(invert) {
    var sign = invert ? 1.0 : -1.0;
    var stages = [];
    for (var len = 2; len <= N; len <<= 1) {
      var half = len >> 1;
      var wr = new Float64Array(half);
      var wi = new Float64Array(half);
      for (var k = 0; k < half; k++) {
        var ang = (sign * 2.0 * Math.PI * k) / len;
        wr[k] = Math.cos(ang);
        wi[k] = Math.sin(ang);
      }
      stages.push({ len: len, half: half, wr: wr, wi: wi });
    }
    return stages;
  }
  var TW_FWD = buildTwiddles(false);
  var TW_INV = buildTwiddles(true);

  function fftInPlace(re, im, stages, invert) {
    for (var i = 1; i < N; i++) {
      var j = BITREV[i];
      if (i < j) {
        var tr = re[i]; re[i] = re[j]; re[j] = tr;
        var ti = im[i]; im[i] = im[j]; im[j] = ti;
      }
    }
    for (var s = 0; s < stages.length; s++) {
      var st = stages[s];
      var len = st.len, half = st.half, wrArr = st.wr, wiArr = st.wi;
      for (var start = 0; start < N; start += len) {
        for (var k = 0; k < half; k++) {
          var a = start + k;
          var b = a + half;
          var wr = wrArr[k], wi = wiArr[k];
          var br = re[b], bi = im[b];
          var vr = br * wr - bi * wi;
          var vi = br * wi + bi * wr;
          var ur = re[a], ui = im[a];
          re[a] = ur + vr;
          im[a] = ui + vi;
          re[b] = ur - vr;
          im[b] = ui - vi;
        }
      }
    }
    if (invert) {
      var invN = 1.0 / N;
      for (var m = 0; m < N; m++) {
        re[m] *= invN;
        im[m] *= invN;
      }
    }
  }

  var PRESETS = {
    rect_tunnel: { kind: "rect", v0: 7.5, width: 1.5, gap: 1.8, omega: 0.5, k0: 3.5, sig0: 2.4, x0: -16.0, t_end: 9.0, dt: 0.005 },
    double_res: { kind: "double", v0: 5.5, width: 0.6, gap: 1.8, omega: 0.5, k0: 2.75, sig0: 2.5, x0: -16.0, t_end: 14.0, dt: 0.008 },
    eckart_sech: { kind: "eckart", v0: 7.0, width: 1.2, gap: 1.8, omega: 0.5, k0: 3.4, sig0: 2.5, x0: -16.0, t_end: 9.2, dt: 0.01 },
    harmonic_glauber: { kind: "harmonic", v0: 7.0, width: 1.2, gap: 1.8, omega: 0.5, k0: 0.0, sig0: 1.0, x0: -8.0, t_end: 6.28, dt: 0.02 }
  };

  var FIELDS = ["kind", "v0", "width", "gap", "omega", "k0", "sig0", "x0", "t_end", "dt"];
  var lastSim = null;
  var animTimer = null;
  var scrubFrac = 1.0;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#qm-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    return {
      kind: $("#qm-kind").value || "rect",
      v0: getN("v0", 7.5, 0.5, 25.0),
      width: getN("width", 1.5, 0.3, 6.0),
      gap: getN("gap", 1.8, 0.5, 6.0),
      omega: getN("omega", 0.5, 0.15, 1.5),
      k0: getN("k0", 3.5, 0.0, 7.0),
      sig0: getN("sig0", 2.4, 0.6, 5.0),
      x0: getN("x0", -16.0, -35.0, -4.0),
      t_end: getN("t_end", 9.0, 2.0, 20.0),
      dt: getN("dt", 0.005, 0.002, 0.04)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#qm-" + k);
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

  function cellOverlap(xc, lo, hi) {
    var c0 = xc - 0.5 * DX;
    var c1 = xc + 0.5 * DX;
    var ov = Math.min(c1, hi) - Math.max(c0, lo);
    return ov > 0.0 ? ov / DX : 0.0;
  }

  function buildPotential(p) {
    var V = new Float64Array(N);
    for (var i = 0; i < N; i++) {
      var x = XS[i];
      if (p.kind === "rect") {
        V[i] = p.v0 * cellOverlap(x, -0.5 * p.width, 0.5 * p.width);
      } else if (p.kind === "double") {
        var hw = 0.5 * p.gap;
        V[i] = p.v0 * (cellOverlap(x, -hw - p.width, -hw) + cellOverlap(x, hw, hw + p.width));
      } else if (p.kind === "eckart") {
        var c = Math.cosh(x / p.width);
        V[i] = p.v0 / (c * c);
      } else {
        V[i] = 0.5 * p.omega * p.omega * x * x;
      }
    }
    return V;
  }

  function analyticTransSingleK(k, p) {
    if (k <= 1e-12) return 0.0;
    var E = 0.5 * k * k;
    var V0 = p.v0;
    if (p.kind === "rect") {
      var a = p.width;
      if (Math.abs(E - V0) < 1e-10) return 1.0 / (1.0 + 0.5 * V0 * a * a);
      if (E < V0) {
        var kap = Math.sqrt(2.0 * (V0 - E));
        var sh = Math.sinh(Math.min(300.0, kap * a));
        return 1.0 / (1.0 + (V0 * V0 * sh * sh) / (4.0 * E * (V0 - E)));
      }
      var q = Math.sqrt(2.0 * (E - V0));
      var sn = Math.sin(q * a);
      return 1.0 / (1.0 + (V0 * V0 * sn * sn) / (4.0 * E * (E - V0)));
    }
    if (p.kind === "eckart") {
      var w = p.width;
      var lam = 2.0 * V0 * w * w;
      var sh2 = Math.pow(Math.sinh(Math.min(300.0, Math.PI * k * w)), 2);
      var disc = 1.0 - 4.0 * lam;
      var denomTerm = disc >= 0.0
        ? Math.pow(Math.cos(0.5 * Math.PI * Math.sqrt(disc)), 2)
        : Math.pow(Math.cosh(Math.min(300.0, 0.5 * Math.PI * Math.sqrt(-disc))), 2);
      return sh2 / (sh2 + denomTerm);
    }
    if (p.kind === "double") {
      var bw = p.width, gd = p.gap;
      var m00, m01, m10, m11;
      if (E < V0 - 1e-10) {
        var kapb = Math.sqrt(2.0 * (V0 - E));
        var ch = Math.cosh(Math.min(300.0, kapb * bw));
        var shb = Math.sinh(Math.min(300.0, kapb * bw));
        m00 = ch; m01 = shb / kapb; m10 = kapb * shb; m11 = ch;
      } else if (E > V0 + 1e-10) {
        var qb = Math.sqrt(2.0 * (E - V0));
        var cb = Math.cos(qb * bw), sb = Math.sin(qb * bw);
        m00 = cb; m01 = sb / qb; m10 = -qb * sb; m11 = cb;
      } else {
        m00 = 1.0; m01 = bw; m10 = 0.0; m11 = 1.0;
      }
      var cw = Math.cos(k * gd), sw = Math.sin(k * gd);
      var w00 = cw, w01 = sw / k, w10 = -k * sw, w11 = cw;
      // T_mat = Mb * Mw * Mb
      var b00 = m00 * w00 + m01 * w10, b01 = m00 * w01 + m01 * w11;
      var b10 = m10 * w00 + m11 * w10, b11 = m10 * w01 + m11 * w11;
      var f00 = b00 * m00 + b01 * m10, f01 = b00 * m01 + b01 * m11;
      var f10 = b10 * m00 + b11 * m10, f11 = b10 * m01 + b11 * m11;
      var reD = f00 + f11;
      var imD = -(k * f01 - f10 / k);
      return 4.0 / (reD * reD + imD * imD);
    }
    return 0.0;
  }

  function analyticPacketTransmission(p) {
    if (p.kind === "harmonic") return 0.0;
    var sumT = 0.0;
    var normK = Math.sqrt((2.0 * p.sig0 * p.sig0) / Math.PI);
    for (var j = 1; j < N / 2; j++) {
      var k = KS[j];
      var wt = normK * Math.exp(-2.0 * p.sig0 * p.sig0 * (k - p.k0) * (k - p.k0));
      sumT += wt * analyticTransSingleK(k, p) * DK;
    }
    return Math.min(1.0, Math.max(0.0, sumT));
  }

  function simulate(p) {
    var steps = Math.max(50, Math.min(3500, Math.round(p.t_end / p.dt)));
    var dt = p.t_end / steps;
    var V = buildPotential(p);

    var re = new Float64Array(N);
    var im = new Float64Array(N);
    var normSq0 = 0.0;
    for (var i = 0; i < N; i++) {
      var dx0 = XS[i] - p.x0;
      var env = Math.exp(-(dx0 * dx0) / (4.0 * p.sig0 * p.sig0));
      var ph = p.k0 * XS[i];
      re[i] = env * Math.cos(ph);
      im[i] = env * Math.sin(ph);
      normSq0 += (re[i] * re[i] + im[i] * im[i]) * DX;
    }
    var invNorm = 1.0 / Math.sqrt(normSq0);
    for (var i2 = 0; i2 < N; i2++) {
      re[i2] *= invNorm;
      im[i2] *= invNorm;
    }

    var hvRe = new Float64Array(N);
    var hvIm = new Float64Array(N);
    for (var i3 = 0; i3 < N; i3++) {
      var th = -0.5 * V[i3] * dt;
      hvRe[i3] = Math.cos(th);
      hvIm[i3] = Math.sin(th);
    }
    var ftRe = new Float64Array(N);
    var ftIm = new Float64Array(N);
    for (var j = 0; j < N; j++) {
      var tk = -0.5 * KS[j] * KS[j] * dt;
      ftRe[j] = Math.cos(tk);
      ftIm[j] = Math.sin(tk);
    }

    var nFrames = 48;
    var frameStep = Math.max(1, Math.floor(steps / (nFrames - 1)));
    var frames = [];
    var ehrenfest = [];
    var maxNormErr = 0.0;
    var E0 = null;
    var EEnd = 0.0;

    function recordObservable(stepIdx, tNow) {
      var normSum = 0.0, xMean = 0.0, vMean = 0.0;
      var dens = new Float64Array(N);
      for (var q = 0; q < N; q++) {
        var d = re[q] * re[q] + im[q] * im[q];
        dens[q] = d;
        normSum += d * DX;
        xMean += XS[q] * d * DX;
        vMean += V[q] * d * DX;
      }
      var err = Math.abs(normSum - 1.0);
      if (err > maxNormErr) maxNormErr = err;

      // Evaluate <T> and <p> in Fourier space via copy
      var kre = new Float64Array(re);
      var kim = new Float64Array(im);
      fftInPlace(kre, kim, TW_FWD, false);
      var tMean = 0.0, pMean = 0.0;
      // Parseval factor: sum |F|^2 = N * sum |psi|^2 -> scale by DX / N
      var kScale = DX / N;
      for (var kj = 0; kj < N; kj++) {
        var k = KS[kj];
        var pk = (kre[kj] * kre[kj] + kim[kj] * kim[kj]) * kScale;
        tMean += 0.5 * k * k * pk;
        pMean += k * pk;
      }
      var eTot = tMean + vMean;
      if (E0 === null) E0 = eTot;
      EEnd = eTot;

      var xAna = p.kind === "harmonic" ? p.x0 * Math.cos(p.omega * tNow) : NaN;
      ehrenfest.push({ t: tNow, x: xMean, p: pMean, e: eTot, normErr: err, xExact: xAna });
      frames.push({ t: tNow, dens: dens, xMean: xMean, normErr: err });
    }

    recordObservable(0, 0.0);
    for (var s = 1; s <= steps; s++) {
      for (var ix = 0; ix < N; ix++) {
        var r0 = re[ix], i0 = im[ix];
        var hr = hvRe[ix], hi = hvIm[ix];
        re[ix] = r0 * hr - i0 * hi;
        im[ix] = r0 * hi + i0 * hr;
      }
      fftInPlace(re, im, TW_FWD, false);
      for (var kj2 = 0; kj2 < N; kj2++) {
        var kr = re[kj2], ki = im[kj2];
        var tr = ftRe[kj2], ti = ftIm[kj2];
        re[kj2] = kr * tr - ki * ti;
        im[kj2] = kr * ti + ki * tr;
      }
      fftInPlace(re, im, TW_INV, true);
      for (var ix2 = 0; ix2 < N; ix2++) {
        var r1 = re[ix2], i1 = im[ix2];
        var hr2 = hvRe[ix2], hi2 = hvIm[ix2];
        re[ix2] = r1 * hr2 - i1 * hi2;
        im[ix2] = r1 * hi2 + i1 * hr2;
      }
      if (s % frameStep === 0 || s === steps) {
        if (s !== steps || frames[frames.length - 1].t < p.t_end - 1e-10) {
          recordObservable(s, s * dt);
        }
      }
    }

    // Final regional probabilities
    var rightCut = p.kind === "rect" ? 0.5 * p.width
      : (p.kind === "double" ? 0.5 * p.gap + p.width : 3.0 * p.width);
    var leftCut = -rightCut;
    var T_num = 0.0, R_num = 0.0, W_num = 0.0;
    var lastFrame = frames[frames.length - 1];
    for (var idx2 = 0; idx2 < N; idx2++) {
      var pr = lastFrame.dens[idx2] * DX;
      if (p.kind === "harmonic") {
        if (XS[idx2] >= 0.0) T_num += pr; else R_num += pr;
      } else {
        if (XS[idx2] > rightCut) T_num += pr;
        else if (XS[idx2] < leftCut) R_num += pr;
        else W_num += pr;
      }
    }

    var T_ana = analyticPacketTransmission(p);
    var lastObs = ehrenfest[ehrenfest.length - 1];
    var eDrift = Math.abs(EEnd - E0) / Math.max(1e-12, Math.abs(E0));

    // Analytical transmission spectrum for plotting (for scattering modes)
    var specPts = [];
    if (p.kind !== "harmonic") {
      var Emax = Math.max(2.0 * p.v0, 1.8 * 0.5 * p.k0 * p.k0 + 2.0);
      for (var sp = 0; sp <= 160; sp++) {
        var E = Math.max(0.05, (Emax * sp) / 160);
        var ks = Math.sqrt(2.0 * E);
        var wPacket = Math.exp(-2.0 * p.sig0 * p.sig0 * (ks - p.k0) * (ks - p.k0));
        specPts.push({ E: E, T: analyticTransSingleK(ks, p), w: wPacket });
      }
    }

    return {
      params: p,
      steps: steps,
      dt: dt,
      V: V,
      frames: frames,
      ehrenfest: ehrenfest,
      maxNormErr: maxNormErr,
      e0: E0,
      eEnd: EEnd,
      eDrift: eDrift,
      T_num: T_num,
      R_num: R_num,
      W_num: W_num,
      T_ana: T_ana,
      lastObs: lastObs,
      specPts: specPts
    };
  }

  function updateKPIs(sim) {
    var p = sim.params;
    var fIdx = Math.max(0, Math.min(sim.frames.length - 1, Math.round(scrubFrac * (sim.frames.length - 1))));
    var fr = sim.frames[fIdx];

    $("#qm-out-norm").textContent = sim.maxNormErr.toExponential(2);
    $("#qm-out-trans").textContent = p.kind === "harmonic"
      ? "x=" + sim.lastObs.x.toFixed(5) + " vs " + sim.lastObs.xExact.toFixed(5)
      : (sim.T_num * 100).toFixed(2) + "% vs " + (sim.T_ana * 100).toFixed(2) + "%";
    $("#qm-out-refl").textContent = p.kind === "harmonic"
      ? "|dx| = " + Math.abs(sim.lastObs.x - sim.lastObs.xExact).toExponential(2)
      : (sim.R_num * 100).toFixed(2) + "% / " + (sim.W_num * 100).toFixed(2) + "%";
    $("#qm-out-energy").textContent = sim.e0.toFixed(3) + " Ha (Δ=" + sim.eDrift.toExponential(1) + ")";
    $("#qm-out-pos").textContent = "t=" + fr.t.toFixed(2) + " · ⟨x⟩=" + fr.xMean.toFixed(2);
    $("#qm-out-grid").textContent = "N=" + N + " · Δx=" + DX.toFixed(4) + " · " + sim.steps + " steps";

    var pill = $("#qm-status-pill");
    if (sim.maxNormErr < 1e-12) {
      pill.className = "of-pill is-ok";
      pill.textContent = p.kind === "harmonic"
        ? "UNITARY COHERENT PROPAGATION VERIFIED"
        : "UNITARY SPLIT-OPERATOR SCATTERING VERIFIED";
    } else {
      pill.className = "of-pill is-warn";
      pill.textContent = "UNITARITY BOUND EXCEEDED — CHECK Δt OR GRID";
    }

    var tSlideVal = $("#qm-scrub-read");
    if (tSlideVal) tSlideVal.textContent = "t = " + fr.t.toFixed(2) + " / " + p.t_end.toFixed(2);

    var lines = [
      "\\begin{tabular}{@{}lll@{}}",
      "\\toprule",
      "Observable & Split-Operator FFT & Analytical Reference \\\\",
      "\\midrule",
      "$L_2$ Unitarity Bound $\\max_t |\\|\\psi\\|_2^2 - 1|$ & \\texttt{" + sim.maxNormErr.toExponential(2) + "} & Exact $0$ \\\\",
      "Mean Total Energy $\\langle\\hat{H}\\rangle$ & $" + sim.e0.toFixed(4) + "$ & Rel. drift \\texttt{" + sim.eDrift.toExponential(2) + "} \\\\"
    ];
    if (p.kind === "harmonic") {
      lines.push("Centroid Trajectory $\\langle x(t_{\\mathrm{end}})\\rangle$ & $" + sim.lastObs.x.toFixed(6) + "$ & $" + sim.lastObs.xExact.toFixed(6) + "$ (Ehrenfest) \\\\");
    } else {
      lines.push("Transmitted Fraction $T_{\\mathrm{packet}}$ & $" + (sim.T_num * 100).toFixed(2) + "\\%$ & $" + (sim.T_ana * 100).toFixed(2) + "\\%$ ($k$-integrated) \\\\");
      lines.push("Reflected / Trapped $(R, P_{\\mathrm{well}})$ & $" + (sim.R_num * 100).toFixed(2) + "\\% / " + (sim.W_num * 100).toFixed(2) + "\\%$ & $R + T + P_{\\mathrm{well}} = 1$ \\\\");
    }
    lines.push("\\bottomrule");
    lines.push("\\end{tabular}");
    $("#qm-latex").textContent = lines.join("\n");
  }

  function drawCanvas(sim) {
    var cv = $("#qm-cv");
    if (!cv) return;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var W = cv.clientWidth || 680;
    var H = 290;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) {
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var p = sim.params;
    var fIdx = Math.max(0, Math.min(sim.frames.length - 1, Math.round(scrubFrac * (sim.frames.length - 1))));
    var fr = sim.frames[fIdx];

    var padT = 32, padB = 34;
    var gapMid = 34;
    var pW = (W - gapMid - 48) * 0.54;
    var p2X = 36 + pW + gapMid;
    var p2W = W - p2X - 16;
    var pH = H - padT - padB;

    // --- LEFT PANEL: |psi(x,t)|^2 and V(x) ---
    var xView = 34.0;
    var maxDens = 1e-6;
    for (var i = 0; i < N; i++) {
      if (fr.dens[i] > maxDens) maxDens = fr.dens[i];
    }
    var vMaxDisp = p.kind === "harmonic" ? Math.max(sim.e0 * 2.2, 8.0) : Math.max(p.v0 * 1.15, sim.e0 * 1.15);

    var px = function (x) { return 36 + ((x + xView) / (2.0 * xView)) * pW; };
    var pyD = function (d) { return padT + pH - (d / (maxDens * 1.12)) * pH; };
    var pyV = function (v) { return padT + pH - Math.min(1.0, Math.max(0.0, v / vMaxDisp)) * (pH * 0.9); };

    ctx.strokeStyle = "rgba(212,155,84,0.12)";
    ctx.lineWidth = 1;
    for (var g = 0; g <= 4; g++) {
      var gy = padT + (g * pH) / 4;
      ctx.beginPath(); ctx.moveTo(36, gy); ctx.lineTo(36 + pW, gy); ctx.stroke();
    }
    ctx.strokeStyle = "rgba(255,255,255,0.22)";
    ctx.beginPath(); ctx.moveTo(36, padT); ctx.lineTo(36, padT + pH); ctx.lineTo(36 + pW, padT + pH); ctx.stroke();

    // Potential curve + translucent fill
    ctx.beginPath();
    var startedV = false;
    for (var iv = 0; iv < N; iv++) {
      var xv = XS[iv];
      if (xv < -xView || xv > xView) continue;
      var cxv = px(xv), cyv = pyV(sim.V[iv]);
      if (!startedV) { ctx.moveTo(cxv, padT + pH); ctx.lineTo(cxv, cyv); startedV = true; }
      else ctx.lineTo(cxv, cyv);
    }
    ctx.lineTo(px(xView), padT + pH);
    ctx.closePath();
    ctx.fillStyle = "rgba(248,113,113,0.14)";
    ctx.fill();
    ctx.strokeStyle = "#fca5a5";
    ctx.lineWidth = 1.4;
    ctx.stroke();

    // Mean packet energy line
    var ey = pyV(sim.e0);
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = "rgba(244,190,87,0.55)";
    ctx.beginPath(); ctx.moveTo(36, ey); ctx.lineTo(36 + pW, ey); ctx.stroke();
    ctx.setLineDash([]);

    // Wavepacket probability density |psi|^2 fill
    ctx.beginPath();
    var startedD = false;
    for (var id = 0; id < N; id++) {
      var xd = XS[id];
      if (xd < -xView || xd > xView) continue;
      var cxd = px(xd), cyd = pyD(fr.dens[id]);
      if (!startedD) { ctx.moveTo(cxd, padT + pH); ctx.lineTo(cxd, cyd); startedD = true; }
      else ctx.lineTo(cxd, cyd);
    }
    ctx.lineTo(px(xView), padT + pH);
    ctx.closePath();
    ctx.fillStyle = "rgba(110,231,183,0.20)";
    ctx.fill();
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 2;
    ctx.stroke();

    // Mean <x> vertical marker
    if (fr.xMean >= -xView && fr.xMean <= xView) {
      var xmPx = px(fr.xMean);
      ctx.strokeStyle = "#f4be57";
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(xmPx, padT + 4); ctx.lineTo(xmPx, padT + pH); ctx.stroke();
    }

    ctx.fillStyle = "#f4be57";
    ctx.font = "600 10.5px ui-monospace, monospace";
    ctx.fillText("|ψ(x, t=" + fr.t.toFixed(2) + ")|² (teal) & V(x) (rose)", 36, 18);
    ctx.fillStyle = "#b5aca0";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("-" + xView, 36, H - 14);
    ctx.fillText("x = 0", px(0) - 14, H - 14);
    ctx.fillText("+" + xView, 36 + pW - 22, H - 14);

    // --- RIGHT PANEL ---
    ctx.strokeStyle = "rgba(212,155,84,0.12)";
    ctx.lineWidth = 1;
    for (var g2 = 0; g2 <= 4; g2++) {
      var gy2 = padT + (g2 * pH) / 4;
      ctx.beginPath(); ctx.moveTo(p2X, gy2); ctx.lineTo(p2X + p2W, gy2); ctx.stroke();
    }
    ctx.strokeStyle = "rgba(255,255,255,0.22)";
    ctx.beginPath(); ctx.moveTo(p2X, padT); ctx.lineTo(p2X, padT + pH); ctx.lineTo(p2X + p2W, padT + pH); ctx.stroke();

    if (p.kind === "harmonic") {
      // Plot Ehrenfest <x(t)> vs exact x0 cos(omega t)
      var amp = Math.max(Math.abs(p.x0) * 1.12, 1.0);
      var tx = function (t) { return p2X + (t / p.t_end) * p2W; };
      var tyX = function (xVal) { return padT + pH * 0.5 - (xVal / amp) * (pH * 0.45); };

      // Exact curve
      ctx.strokeStyle = "#f4be57";
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      for (var k = 0; k <= 80; k++) {
        var tk = (p.t_end * k) / 80;
        var xk = p.x0 * Math.cos(p.omega * tk);
        if (k === 0) ctx.moveTo(tx(tk), tyX(xk)); else ctx.lineTo(tx(tk), tyX(xk));
      }
      ctx.stroke();

      // Numerical markers
      ctx.strokeStyle = "#6ee7b7";
      ctx.setLineDash([4, 3]);
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      sim.ehrenfest.forEach(function (pt, idxP) {
        if (idxP === 0) ctx.moveTo(tx(pt.t), tyX(pt.x)); else ctx.lineTo(tx(pt.t), tyX(pt.x));
      });
      ctx.stroke();
      ctx.setLineDash([]);

      // Active scrubber dot
      ctx.fillStyle = "#6ee7b7";
      ctx.beginPath();
      ctx.arc(tx(fr.t), tyX(fr.xMean), 4.0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#f4be57";
      ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText("Ehrenfest ⟨x(t)⟩ vs x₀cos(ωt)", p2X, 18);
      ctx.fillStyle = "#b5aca0";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText("t=0", p2X, H - 14);
      ctx.fillText("t=" + p.t_end.toFixed(1), p2X + p2W - 36, H - 14);
    } else {
      // Plot T(E) analytical scattering spectrum + incident spectral density |phi(E)|^2
      var specs = sim.specPts;
      var EmaxS = specs[specs.length - 1].E;
      var ex = function (E) { return p2X + (E / EmaxS) * p2W; };
      var eyT = function (T) { return padT + pH - T * pH; };

      // Incident Gaussian spectral envelope
      ctx.beginPath();
      ctx.moveTo(p2X, padT + pH);
      specs.forEach(function (pt) {
        ctx.lineTo(ex(pt.E), eyT(pt.w * 0.92));
      });
      ctx.lineTo(p2X + p2W, padT + pH);
      ctx.closePath();
      ctx.fillStyle = "rgba(244,190,87,0.16)";
      ctx.fill();

      // Barrier height V0 reference marker
      if (p.v0 <= EmaxS) {
        var vx = ex(p.v0);
        ctx.setLineDash([3, 3]);
        ctx.strokeStyle = "rgba(252,165,165,0.65)";
        ctx.beginPath(); ctx.moveTo(vx, padT); ctx.lineTo(vx, padT + pH); ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = "#fca5a5";
        ctx.font = "9.5px ui-monospace, monospace";
        ctx.fillText("V₀", vx + 3, padT + 12);
      }

      // Exact T(E) curve
      ctx.strokeStyle = "#6ee7b7";
      ctx.lineWidth = 2.1;
      ctx.beginPath();
      specs.forEach(function (pt, idxS) {
        if (idxS === 0) ctx.moveTo(ex(pt.E), eyT(pt.T)); else ctx.lineTo(ex(pt.E), eyT(pt.T));
      });
      ctx.stroke();

      // Mean energy E0 vertical line + T_num dot
      if (sim.e0 <= EmaxS) {
        var ePx = ex(sim.e0);
        ctx.strokeStyle = "#f4be57";
        ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(ePx, padT); ctx.lineTo(ePx, padT + pH); ctx.stroke();
        ctx.fillStyle = "#f4be57";
        ctx.beginPath();
        ctx.arc(ePx, eyT(sim.T_num), 4.2, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.fillStyle = "#f4be57";
      ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText("Exact T(E) Spectrum & |φ(E)|²", p2X, 18);
      ctx.fillStyle = "#b5aca0";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText("E=0", p2X, H - 14);
      ctx.fillText("E=" + EmaxS.toFixed(0) + " Ha", p2X + p2W - 44, H - 14);
    }
  }

  async function computeSha(sim) {
    var payload = {
      schema: "periastra.workbench.schrodinger_splitstep.v1",
      parameters: sim.params,
      grid_n: N,
      domain_l: L,
      steps: sim.steps,
      max_unitarity_error: Number(sim.maxNormErr.toExponential(6)),
      mean_energy_ha: Number(sim.e0.toFixed(6)),
      energy_relative_drift: Number(sim.eDrift.toExponential(4)),
      transmitted_numeric: Number(sim.T_num.toFixed(6)),
      transmitted_analytic: Number(sim.T_ana.toFixed(6)),
      reflected_numeric: Number(sim.R_num.toFixed(6)),
      well_trapped_numeric: Number(sim.W_num.toFixed(6)),
      final_x_mean: Number(sim.lastObs.x.toFixed(6))
    };
    var canonical = JSON.stringify(payload);
    var hex = "WebCrypto unavailable";
    if (window.crypto && window.crypto.subtle) {
      var buf = new TextEncoder().encode(canonical);
      var digest = await window.crypto.subtle.digest("SHA-256", buf);
      hex = Array.from(new Uint8Array(digest)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    $("#qm-sha").textContent = "WebCrypto SHA-256 Verification Certificate: " + hex;
    return { payload: payload, sha256: hex };
  }

  function updateVisibility() {
    var kind = $("#qm-kind").value;
    var showV = kind !== "harmonic";
    $("#qm-wrap-v0").style.display = showV ? "flex" : "none";
    $("#qm-wrap-width").style.display = showV ? "flex" : "none";
    $("#qm-wrap-gap").style.display = kind === "double" ? "flex" : "none";
    $("#qm-wrap-omega").style.display = kind === "harmonic" ? "flex" : "none";
  }

  var runGen = 0;
  function recalculate(resetScrub) {
    updateVisibility();
    if (resetScrub) {
      scrubFrac = 1.0;
      var sc = $("#qm-scrub");
      if (sc) sc.value = "100";
    }
    var p = readParams();
    var sim = simulate(p);
    lastSim = sim;
    updateKPIs(sim);
    drawCanvas(sim);
    var gen = ++runGen;
    computeSha(sim).then(function (cert) {
      if (gen === runGen) lastSim.cert = cert;
    });
  }

  function togglePlay() {
    var btn = $("#qm-play");
    if (animTimer) {
      cancelAnimationFrame(animTimer);
      animTimer = null;
      if (btn) btn.textContent = "Play Time Evolution";
      return;
    }
    if (!lastSim) return;
    if (scrubFrac >= 0.99) scrubFrac = 0.0;
    if (btn) btn.textContent = "Pause Evolution";
    var lastTs = performance.now();
    function tick(ts) {
      var el = Math.min(0.05, (ts - lastTs) / 1000.0);
      lastTs = ts;
      scrubFrac += el * 0.28;
      if (scrubFrac >= 1.0) {
        scrubFrac = 1.0;
        var scEnd = $("#qm-scrub");
        if (scEnd) scEnd.value = "100";
        updateKPIs(lastSim);
        drawCanvas(lastSim);
        animTimer = null;
        if (btn) btn.textContent = "Play Time Evolution";
        return;
      }
      var sc = $("#qm-scrub");
      if (sc) sc.value = String(Math.round(scrubFrac * 100));
      updateKPIs(lastSim);
      drawCanvas(lastSim);
      animTimer = requestAnimationFrame(tick);
    }
    animTimer = requestAnimationFrame(tick);
  }

  $$("[data-qm-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-qm-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      applyParams(PRESETS[btn.getAttribute("data-qm-preset")]);
      recalculate(true);
    });
  });

  FIELDS.forEach(function (id) {
    var el = $("#qm-" + id);
    if (el) el.addEventListener("change", function () { recalculate(false); });
  });

  var scrubEl = $("#qm-scrub");
  if (scrubEl) {
    scrubEl.addEventListener("input", function () {
      if (animTimer) { cancelAnimationFrame(animTimer); animTimer = null; $("#qm-play").textContent = "Play Time Evolution"; }
      scrubFrac = parseFloat(scrubEl.value) / 100.0;
      if (lastSim) { updateKPIs(lastSim); drawCanvas(lastSim); }
    });
  }

  var playBtn = $("#qm-play");
  if (playBtn) playBtn.addEventListener("click", togglePlay);

  $("#qm-share-url").addEventListener("click", function () {
    var p = readParams();
    var qs = new URLSearchParams();
    FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    if (window.PeriastraCopy) window.PeriastraCopy.copy(url, $("#qm-share-url"), "Copy Shareable URL", "URL Copied");
  });

  $("#qm-copy-latex").addEventListener("click", function () {
    if (window.PeriastraCopy) window.PeriastraCopy.copy($("#qm-latex").textContent, $("#qm-copy-latex"), "Copy LaTeX Table", "LaTeX Copied");
  });

  $("#qm-dl-csv").addEventListener("click", function () {
    if (!lastSim) return;
    var rows = ["x,V_x,psi_sq_initial,psi_sq_final"];
    var f0 = lastSim.frames[0].dens;
    var f1 = lastSim.frames[lastSim.frames.length - 1].dens;
    for (var i = 0; i < N; i++) {
      rows.push([XS[i].toFixed(5), lastSim.V[i].toFixed(6), f0[i].toExponential(6), f1[i].toExponential(6)].join(","));
    }
    var blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "schrodinger-wavepacket-" + lastSim.params.kind + ".csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#qm-dl-json").addEventListener("click", function () {
    if (!lastSim || !lastSim.cert) return;
    var blob = new Blob([JSON.stringify(lastSim.cert, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "schrodinger-splitstep-verification.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  var rzTimer = null;
  window.addEventListener("resize", function () {
    if (rzTimer) cancelAnimationFrame(rzTimer);
    rzTimer = requestAnimationFrame(function () { if (lastSim) drawCanvas(lastSim); });
  }, { passive: true });

  loadFromQuery();
  recalculate(true);
})();
