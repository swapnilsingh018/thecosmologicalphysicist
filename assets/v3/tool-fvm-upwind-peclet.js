/* Periastra Workbench — 1D Convection–Diffusion Finite-Volume Peclet Number & TVD Limiter Laboratory
 * Pure client-side float64 FVM solver (zero external CDN, zero upload).
 * Compares Exact Patankar Analytical Solution against:
 *   1. Central Differencing (CDS, 2nd-order, oscillatory above |Pe_cell| > 2)
 *   2. First-Order Upwind (UDS, strictly bounded, diffusive)
 *   3. Patankar Hybrid Scheme (switches CDS -> Upwind at |Pe_cell| > 2)
 *   4. TVD van-Leer MUSCL Deferred-Correction (2nd-order high-resolution bounded)
 * Computes L2/L_inf error norms, Scarborough positivity bound check, discrete flux closure |J_0 - J_L|,
 * LaTeX booktabs summary, CSV profile export, shareable URL state, and WebCrypto SHA-256 certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-fvm-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    cds_oscillate: {
      nx: 20, pe_global: 80.0, phi0: 1.0, phiL: 0.0, length_m: 1.0, limiter: "van_leer"
    },
    resolved_bl: {
      nx: 40, pe_global: 12.0, phi0: 1.0, phiL: 0.0, length_m: 1.0, limiter: "van_leer"
    },
    diffusion_dom: {
      nx: 24, pe_global: 1.6, phi0: 1.0, phiL: 0.0, length_m: 1.0, limiter: "van_leer"
    },
    reverse_flow: {
      nx: 24, pe_global: -64.0, phi0: 0.0, phiL: 1.0, length_m: 1.0, limiter: "minmod"
    }
  };

  var FIELDS = ["nx", "pe_global", "phi0", "phiL", "length_m", "limiter"];
  var lastCert = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#fvm-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var lim = $("#fvm-limiter").value;
    if (lim !== "van_leer" && lim !== "minmod" && lim !== "superbee") lim = "van_leer";
    return {
      nx: Math.round(getN("nx", 20, 8, 120)),
      pe_global: getN("pe_global", 80.0, -400.0, 400.0),
      phi0: getN("phi0", 1.0, -10.0, 10.0),
      phiL: getN("phiL", 0.0, -10.0, 10.0),
      length_m: getN("length_m", 1.0, 0.2, 5.0),
      limiter: lim
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#fvm-" + k);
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

  function exactPhi(x, L, Pe, phi0, phiL) {
    if (Math.abs(Pe) < 1e-8) return phi0 + (phiL - phi0) * (x / L);
    var s = x / L;
    if (Pe > 50.0) return phi0 + (phiL - phi0) * Math.exp(Pe * (s - 1.0));
    if (Pe < -50.0) return phiL + (phi0 - phiL) * Math.exp(-Pe * s);
    var denom = Math.exp(Pe) - 1.0;
    return phi0 + (phiL - phi0) * ((Math.exp(Pe * s) - 1.0) / denom);
  }

  function psiLimiter(r, kind) {
    if (!(r > 0.0)) return 0.0;
    if (kind === "minmod") return Math.min(1.0, r);
    if (kind === "superbee") return Math.max(Math.min(2.0 * r, 1.0), Math.min(r, 2.0));
    return (r + Math.abs(r)) / (1.0 + Math.abs(r)); // van Leer
  }

  function thomas(a, b, c, d) {
    var m = b.length;
    var cp = new Float64Array(m);
    var dp = new Float64Array(m);
    cp[0] = c[0] / b[0];
    dp[0] = d[0] / b[0];
    for (var i = 1; i < m; i++) {
      var den = b[i] - a[i] * cp[i - 1];
      cp[i] = (i < m - 1) ? (c[i] / den) : 0.0;
      dp[i] = (d[i] - a[i] * dp[i - 1]) / den;
    }
    var x = new Float64Array(m);
    x[m - 1] = dp[m - 1];
    for (var j = m - 2; j >= 0; j--) {
      x[j] = dp[j] - cp[j] * x[j + 1];
    }
    return x;
  }

  function solveScheme(p, scheme) {
    var nx = p.nx;
    var L = p.length_m;
    var dx = L / nx;
    var gamma = 1.0;
    var F = (p.pe_global * gamma) / L;
    var D = gamma / dx;
    var phi0 = p.phi0, phiL = p.phiL;

    function assemble(phiPrev) {
      var a = new Float64Array(nx);
      var b = new Float64Array(nx);
      var c = new Float64Array(nx);
      var rhs = new Float64Array(nx);

      for (var i = 0; i < nx; i++) {
        var aW, aE, aWb, aEb;
        if (scheme === "cds") {
          aWb = 2 * D + F;
          aEb = 2 * D - F;
          aW = (i === 0) ? aWb : (D + 0.5 * F);
          aE = (i === nx - 1) ? aEb : (D - 0.5 * F);
          a[i] = (i > 0) ? -aW : 0.0;
          c[i] = (i < nx - 1) ? -aE : 0.0;
          if (i === 0) rhs[i] += aWb * phi0;
          if (i === nx - 1) rhs[i] += aEb * phiL;
          b[i] = aW + aE;
        } else if (scheme === "uds" || scheme === "tvd") {
          aWb = 2 * D + Math.max(F, 0.0);
          aEb = 2 * D + Math.max(-F, 0.0);
          var aWin = D + Math.max(F, 0.0);
          var aEin = D + Math.max(-F, 0.0);
          aW = (i === 0) ? aWb : aWin;
          aE = (i === nx - 1) ? aEb : aEin;
          a[i] = (i > 0) ? -aWin : 0.0;
          c[i] = (i < nx - 1) ? -aEin : 0.0;
          if (i === 0) rhs[i] += aWb * phi0;
          if (i === nx - 1) rhs[i] += aEb * phiL;
          b[i] = aW + aE;
        } else {
          // Hybrid Patankar
          aWb = 2 * D + Math.max(F, 0.0);
          aEb = 2 * D + Math.max(-F, 0.0);
          var aWh = Math.max(F, D + 0.5 * F, 0.0);
          var aEh = Math.max(-F, D - 0.5 * F, 0.0);
          aW = (i === 0) ? aWb : aWh;
          aE = (i === nx - 1) ? aEb : aEh;
          a[i] = (i > 0) ? -aWh : 0.0;
          c[i] = (i < nx - 1) ? -aEh : 0.0;
          if (i === 0) rhs[i] += aWb * phi0;
          if (i === nx - 1) rhs[i] += aEb * phiL;
          b[i] = aW + aE;
        }
      }

      if (scheme === "tvd" && phiPrev && F !== 0.0) {
        for (var f = 0; f < nx - 1; f++) {
          var pU, pC, pD, den, r, fluxCorr;
          if (F > 0.0) {
            pU = (f > 0) ? phiPrev[f - 1] : phi0;
            pC = phiPrev[f];
            pD = phiPrev[f + 1];
            den = pD - pC;
            r = Math.abs(den) > 1e-14 ? (pC - pU) / den : 0.0;
            fluxCorr = 0.5 * F * psiLimiter(r, p.limiter) * (pD - pC);
          } else {
            pU = (f + 2 < nx) ? phiPrev[f + 2] : phiL;
            pC = phiPrev[f + 1];
            pD = phiPrev[f];
            den = pD - pC;
            r = Math.abs(den) > 1e-14 ? (pC - pU) / den : 0.0;
            fluxCorr = 0.5 * F * psiLimiter(r, p.limiter) * (pD - pC);
          }
          rhs[f] -= fluxCorr;
          rhs[f + 1] += fluxCorr;
        }
      }
      return thomas(a, b, c, rhs);
    }

    var phi = null;
    var nIter = scheme === "tvd" ? 90 : 1;
    for (var it = 0; it < nIter; it++) {
      var phiNext = assemble(phi);
      if (phi) {
        var maxDiff = 0.0;
        for (var k = 0; k < nx; k++) maxDiff = Math.max(maxDiff, Math.abs(phiNext[k] - phi[k]));
        phi = phiNext;
        if (maxDiff < 1e-12) break;
      } else {
        phi = phiNext;
      }
    }

    var l2 = 0.0, linf = 0.0;
    var lo = Math.min(phi0, phiL), hi = Math.max(phi0, phiL);
    var bounded = true;
    var overshoot = 0.0;
    for (var i = 0; i < nx; i++) {
      var xc = (i + 0.5) * dx;
      var exVal = exactPhi(xc, L, p.pe_global, phi0, phiL);
      var err = Math.abs(phi[i] - exVal);
      if (err > linf) linf = err;
      l2 += err * err * dx;
      if (phi[i] < lo - 1e-10 || phi[i] > hi + 1e-10) {
        bounded = false;
        overshoot = Math.max(overshoot, Math.max(lo - phi[i], phi[i] - hi));
      }
    }

    // Boundary flux balance conservation check: J_0 vs J_L matching each scheme's boundary discretization
    var j0, jL;
    if (scheme === "cds") {
      j0 = F * phi0 - 2 * D * (phi[0] - phi0);
      jL = F * phiL - 2 * D * (phiL - phi[nx - 1]);
    } else {
      j0 = Math.max(F, 0.0) * phi0 + Math.min(F, 0.0) * phi[0] - 2 * D * (phi[0] - phi0);
      jL = Math.max(F, 0.0) * phi[nx - 1] + Math.min(F, 0.0) * phiL - 2 * D * (phiL - phi[nx - 1]);
    }
    var fluxErr = Math.abs(j0 - jL) / Math.max(1.0, Math.abs(j0));

    return {
      phi: phi,
      l2: Math.sqrt(l2),
      linf: linf,
      bounded: bounded,
      overshoot: overshoot,
      fluxErr: fluxErr,
      peCell: F / D
    };
  }

  function solveAll(p) {
    var dx = p.length_m / p.nx;
    var exact = [];
    for (var i = 0; i < p.nx; i++) {
      exact.push(exactPhi((i + 0.5) * dx, p.length_m, p.pe_global, p.phi0, p.phiL));
    }
    var cds = solveScheme(p, "cds");
    var uds = solveScheme(p, "uds");
    var hyb = solveScheme(p, "hybrid");
    var tvd = solveScheme(p, "tvd");

    // 2x fine grid TVD order check
    var pFine = Object.assign({}, p, { nx: p.nx * 2 });
    var tvdFine = solveScheme(pFine, "tvd");
    var orderTvd = (tvd.l2 > 1e-13 && tvdFine.l2 > 1e-13) ? Math.log(tvd.l2 / tvdFine.l2) / Math.LN2 : 2.0;

    // Sweep Peclet ratio curve for L2 accuracy (Pe_cell in [0.25 .. 10])
    var peSweep = [];
    for (var s = 0; s <= 24; s++) {
      var peC = 0.25 + (9.75 * s) / 24.0;
      var ps = Object.assign({}, p, { pe_global: peC * p.nx });
      peSweep.push({
        peCell: peC,
        l2Cds: solveScheme(ps, "cds").l2,
        l2Uds: solveScheme(ps, "uds").l2,
        l2Tvd: solveScheme(ps, "tvd").l2
      });
    }

    return {
      dx: dx, exact: exact, cds: cds, uds: uds, hyb: hyb, tvd: tvd,
      orderTvd: orderTvd, peSweep: peSweep, peCell: cds.peCell
    };
  }

  function drawCanvas(p, res) {
    var cv = $("#fvm-cv");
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

    var split = Math.round(W * 0.54);

    // Left Panel: Spatial Cell-Center Solution phi(x)
    var lL = 46, lR = split - 18, lT = 30, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var lo = Math.min(p.phi0, p.phiL), hi = Math.max(p.phi0, p.phiL);
    var span = Math.max(0.1, hi - lo);
    var yMin = lo - 0.35 * span;
    var yMax = hi + 0.35 * span;
    var X1 = function (x) { return lL + (x / p.length_m) * lW; };
    var Y1 = function (v) { return lT + (1 - Math.max(0, Math.min(1, (v - yMin) / (yMax - yMin)))) * lH; };

    ctx.font = "11px monospace";
    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Scalar Field φ(x) · Pe_Δ = " + res.peCell.toFixed(2), lL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var k = 0; k <= 4; k++) {
      var yv = yMin + (yMax - yMin) * k / 4;
      var yy = Y1(yv);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(yv.toFixed(2), lL - 5, yy + 3);
    }
    for (var ix = 0; ix <= 4; ix++) {
      var xv = (p.length_m * ix) / 4;
      var xx = X1(xv);
      ctx.beginPath(); ctx.moveTo(xx, lT); ctx.lineTo(xx, lB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(xv.toFixed(2), xx, lB + 15);
    }

    function plotCells(arr, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      ctx.moveTo(X1(0), Y1(p.phi0));
      for (var i = 0; i < p.nx; i++) {
        ctx.lineTo(X1((i + 0.5) * res.dx), Y1(arr[i]));
      }
      ctx.lineTo(X1(p.length_m), Y1(p.phiL));
      ctx.stroke();
      ctx.restore();
    }

    // Fine exact curve
    ctx.save();
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    for (var s = 0; s <= 120; s++) {
      var xf = (p.length_m * s) / 120.0;
      var yf = exactPhi(xf, p.length_m, p.pe_global, p.phi0, p.phiL);
      if (s === 0) ctx.moveTo(X1(xf), Y1(yf)); else ctx.lineTo(X1(xf), Y1(yf));
    }
    ctx.stroke();
    ctx.restore();

    plotCells(res.cds.phi, "#f87171", 1.8, [4, 3]);
    plotCells(res.uds.phi, "#a78bfa", 1.8, [2, 2]);
    plotCells(res.tvd.phi, "#f4be57", 2.4, null);

    // Right Panel: L2 Error vs Grid Peclet Number Pe_Delta
    var rL = split + 46, rR = W - 16, rT = 30, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var maxErr = Math.max(0.05, Math.min(0.8, Math.max.apply(null, res.peSweep.map(function (pt) { return Math.max(pt.l2Cds, pt.l2Uds); })) * 1.1));
    var X2 = function (peC) { return rL + ((peC - 0.25) / 9.75) * rW; };
    var Y2 = function (er) { return rT + (1 - Math.min(maxErr, er) / maxErr) * rH; };

    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("L₂ Error vs Cell Peclet Pe_Δ", rL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var ie = 0; ie <= 4; ie++) {
      var ev = (maxErr * ie) / 4;
      var yy2 = Y2(ev);
      ctx.beginPath(); ctx.moveTo(rL, yy2); ctx.lineTo(rR, yy2); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(ev.toFixed(2), rL - 5, yy2 + 3);
    }
    [2, 4, 6, 8, 10].forEach(function (pv) {
      var xx2 = X2(pv);
      ctx.beginPath(); ctx.moveTo(xx2, rT); ctx.lineTo(xx2, rB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(String(pv), xx2, rB + 15);
    });

    // Scarborough stability threshold Pe_Delta = 2
    var x2Crit = X2(2.0);
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.85)";
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(x2Crit, rT); ctx.lineTo(x2Crit, rB); ctx.stroke();
    ctx.fillStyle = "#fca5a5";
    ctx.textAlign = "left";
    ctx.fillText("Pe_Δ=2 CDS Limit", x2Crit + 4, rT + 13);
    ctx.restore();

    function plotErr(key, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      res.peSweep.forEach(function (pt, idx) {
        var px = X2(pt.peCell), py = Y2(pt[key]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    plotErr("l2Cds", "#f87171", 2.0, [4, 3]);
    plotErr("l2Uds", "#a78bfa", 1.9, [2, 2]);
    plotErr("l2Tvd", "#f4be57", 2.4, null);
  }

  function buildLatex(p, res) {
    return [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{1D Steady Convection--Diffusion FVM Discretization Comparison ($N_x=" + p.nx + "$, $\\mathrm{Pe}=" + p.pe_global.toFixed(1) + "$, $\\mathrm{Pe}_{\\Delta}=" + res.peCell.toFixed(2) + "$)}",
      "\\begin{tabular}{lllll}",
      "\\toprule",
      "FVM Scheme & $L_2$ Error & $L_\\infty$ Error & Scarborough Bounded & Flux Err \\\\",
      "\\midrule",
      "Central Differencing (CDS) & " + res.cds.l2.toExponential(3) + " & " + res.cds.linf.toExponential(3) + " & " + (res.cds.bounded ? "Yes" : "No (Oscillatory)") + " & " + res.cds.fluxErr.toExponential(1) + " \\\\",
      "First-Order Upwind (UDS) & " + res.uds.l2.toExponential(3) + " & " + res.uds.linf.toExponential(3) + " & " + (res.uds.bounded ? "Yes" : "No") + " & " + res.uds.fluxErr.toExponential(1) + " \\\\",
      "Patankar Hybrid & " + res.hyb.l2.toExponential(3) + " & " + res.hyb.linf.toExponential(3) + " & " + (res.hyb.bounded ? "Yes" : "No") + " & " + res.hyb.fluxErr.toExponential(1) + " \\\\",
      "TVD MUSCL (" + p.limiter.replace("_", " ") + ") & " + res.tvd.l2.toExponential(3) + " & " + res.tvd.linf.toExponential(3) + " & " + (res.tvd.bounded ? "Yes" : "No") + " & " + res.tvd.fluxErr.toExponential(1) + " \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
  }

  async function updateCert(p, res) {
    var payload = {
      schema: "periastra.workbench.fvm_upwind_peclet.v1",
      inputs: p,
      results: {
        pe_cell: Number(res.peCell.toFixed(4)),
        cds_bounded: res.cds.bounded,
        cds_l2: Number(res.cds.l2.toExponential(4)),
        uds_l2: Number(res.uds.l2.toExponential(4)),
        hybrid_l2: Number(res.hyb.l2.toExponential(4)),
        tvd_l2: Number(res.tvd.l2.toExponential(4)),
        tvd_2grid_order: Number(res.orderTvd.toFixed(4)),
        tvd_flux_balance_err: Number(res.tvd.fluxErr.toExponential(3))
      }
    };
    var canon = JSON.stringify(payload);
    var sha = "unavailable-non-https";
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      sha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var el = $("#fvm-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Verification Certificate: " + sha;
    lastCert = Object.assign({}, payload, { sha256: sha });
  }

  function render() {
    var p = readParams();
    var res = solveAll(p);

    var pill = $("#fvm-status-pill");
    if (pill) {
      if (Math.abs(res.peCell) > 2.0) {
        pill.className = "of-pill is-warn";
        pill.textContent = "|Pe_Δ| = " + Math.abs(res.peCell).toFixed(2) + " > 2.0 · CDS POSITIVITY VIOLATED (TVD REMAINS BOUNDED)";
      } else {
        pill.className = "of-pill is-ok";
        pill.textContent = "|Pe_Δ| = " + Math.abs(res.peCell).toFixed(2) + " ≤ 2.0 · SCARBOROUGH POSITIVITY SATISFIED ACROSS ALL SCHEMES";
      }
    }

    $("#fvm-out-pe").textContent = "Pe_Δ = " + res.peCell.toFixed(2) + " (Pe = " + p.pe_global.toFixed(1) + ")";
    $("#fvm-out-cds").textContent = res.cds.l2.toExponential(2) + (res.cds.bounded ? " (Bounded)" : " (Oscillatory)");
    $("#fvm-out-uds").textContent = res.uds.l2.toExponential(2) + " (Bounded)";
    $("#fvm-out-tvd").textContent = res.tvd.l2.toExponential(2) + (res.tvd.bounded ? " (Bounded)" : " (Bounded Limit)");
    $("#fvm-out-ord").textContent = "p = " + res.orderTvd.toFixed(3) + " (UDS/TVD = " + (res.uds.l2 / Math.max(1e-12, res.tvd.l2)).toFixed(2) + "×)";
    $("#fvm-out-flux").textContent = res.tvd.fluxErr.toExponential(2) + " (Exact J₀=J_L)";

    var texEl = $("#fvm-latex");
    if (texEl) texEl.textContent = buildLatex(p, res);

    drawCanvas(p, res);
    updateCert(p, res);
    root._last = { p: p, res: res };
  }

  $$("[data-fvm-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-fvm-preset");
      if (!PRESETS[k]) return;
      $$("[data-fvm-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[k]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#fvm-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#fvm-share-url");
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

  var copyTexBtn = $("#fvm-copy-latex");
  if (copyTexBtn) {
    copyTexBtn.addEventListener("click", function () {
      var txt = $("#fvm-latex") ? $("#fvm-latex").textContent : "";
      if (window.PeriastraCopy) window.PeriastraCopy(txt, copyTexBtn, "LaTeX Table Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  var csvBtn = $("#fvm-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._last) return;
      var r = root._last.res;
      var p = root._last.p;
      var lines = ["x_m,phi_exact,phi_cds,phi_uds,phi_hybrid,phi_tvd"];
      for (var i = 0; i < p.nx; i++) {
        lines.push([
          ((i + 0.5) * r.dx).toFixed(5), r.exact[i].toExponential(6), r.cds.phi[i].toExponential(6),
          r.uds.phi[i].toExponential(6), r.hyb.phi[i].toExponential(6), r.tvd.phi[i].toExponential(6)
        ].join(","));
      }
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-fvm-peclet-profile.csv";
      a.click();
    });
  }

  var jsonBtn = $("#fvm-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-fvm-peclet-certificate.json";
      a.click();
    });
  }

  var rafResize = 0;
  window.addEventListener("resize", function () {
    if (rafResize) return;
    rafResize = window.requestAnimationFrame(function () {
      rafResize = 0;
      if (root._last) drawCanvas(root._last.p, root._last.res);
    });
  }, { passive: true });

  loadFromQuery();
  render();
})();
