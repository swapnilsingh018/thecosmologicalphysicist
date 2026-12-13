/* Periastra Workbench — 1D Neumann–Stefan Solid–Liquid Phase-Change Moving-Boundary PCM Solver
 * Pure client-side float64 solver (zero external CDN, zero upload).
 * Solves BOTH:
 *   1. Exact 2-Phase Neumann–Stefan analytical moving-boundary error-function solution (Carslaw & Jaeger)
 *   2. Fixed-Grid 1D Enthalpy-Method Finite-Volume (FVM) conservation solver with harmonic conductivity
 * Computes dimensionless Stefan numbers Ste_l / Ste_s, root eigenvalue lambda, melt-front trajectory s(t),
 * latent vs. sensible energy partitioning, First-Law closure |Q_in - dH|/Q_in, dual T(x) & s(t) plot,
 * LaTeX booktabs summary, CSV profile export, shareable URL state, and WebCrypto SHA-256 certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-stf-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    paraffin_rt42: {
      rho: 780, lf_kj: 165.0, kl: 0.20, ks: 0.22, cl: 2100, cs: 1950,
      tm: 42.0, tw: 68.0, ti: 30.0, t_end: 120.0, slab_mm: 24.0
    },
    gallium_shunt: {
      rho: 5910, lf_kj: 80.1, kl: 32.0, ks: 40.6, cl: 370, cs: 370,
      tm: 29.8, tw: 70.0, ti: 22.0, t_end: 15.0, slab_mm: 80.0
    },
    erythritol_pcm: {
      rho: 1300, lf_kj: 339.0, kl: 0.33, ks: 0.73, cl: 2760, cs: 1380,
      tm: 118.0, tw: 155.0, ti: 95.0, t_end: 160.0, slab_mm: 28.0
    },
    water_ice: {
      rho: 917, lf_kj: 334.0, kl: 0.56, ks: 2.22, cl: 4186, cs: 2050,
      tm: 0.0, tw: 25.0, ti: -12.0, t_end: 180.0, slab_mm: 30.0
    }
  };

  var FIELDS = ["rho", "lf_kj", "kl", "ks", "cl", "cs", "tm", "tw", "ti", "t_end", "slab_mm"];
  var lastCert = null;

  // High-accuracy Abramowitz & Stegun 7.1.26 erf(x) (~1.5e-7) + series near 0
  function erfApprox(x) {
    var sign = x < 0 ? -1 : 1;
    var ax = Math.abs(x);
    if (ax < 1e-4) {
      return sign * (2.0 / Math.sqrt(Math.PI)) * (ax - (ax * ax * ax) / 3.0);
    }
    var p = 0.3275911;
    var a1 = 0.254829592, a2 = -0.284496736, a3 = 1.421413741;
    var a4 = -1.453152027, a5 = 1.061405429;
    var t = 1.0 / (1.0 + p * ax);
    var y = 1.0 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * Math.exp(-ax * ax);
    return sign * y;
  }

  // Scaled complementary error function exp(x^2) * erfc(x) avoiding overflow for large x
  function erfcxApprox(x) {
    if (x < 4.5) return Math.exp(x * x) * (1.0 - erfApprox(x));
    var inv2 = 1.0 / (2.0 * x * x);
    var asym = (1.0 / (Math.sqrt(Math.PI) * x)) * (1.0 - inv2 + 3.0 * inv2 * inv2 - 15.0 * inv2 * inv2 * inv2);
    return asym;
  }

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#stf-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var tm = getN("tm", 42.0, -30.0, 250.0);
    var tw = getN("tw", 68.0, tm + 1.0, 400.0);
    var ti = getN("ti", 30.0, -80.0, tm);
    return {
      rho: getN("rho", 780, 200, 12000),
      lf_kj: getN("lf_kj", 165.0, 10.0, 600.0),
      kl: getN("kl", 0.20, 0.05, 80.0),
      ks: getN("ks", 0.22, 0.05, 120.0),
      cl: getN("cl", 2100, 150, 5000),
      cs: getN("cs", 1950, 150, 5000),
      tm: tm,
      tw: tw,
      ti: ti,
      t_end: getN("t_end", 120.0, 1.0, 1200.0),
      slab_mm: getN("slab_mm", 24.0, 4.0, 200.0)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#stf-" + k);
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

  function solveNeumannLambda(SteL, SteS, nu) {
    function f(lam) {
      var erfL = erfApprox(lam);
      var t1 = SteL / (Math.exp(lam * lam) * Math.max(1e-14, erfL));
      var t2 = SteS > 0.0 ? SteS / (nu * Math.max(1e-14, erfcxApprox(nu * lam))) : 0.0;
      return t1 - t2 - lam * Math.sqrt(Math.PI);
    }
    var lo = 1e-6, hi = 4.5;
    for (var i = 0; i < 80; i++) {
      var mid = 0.5 * (lo + hi);
      if (f(mid) > 0.0) lo = mid; else hi = mid;
    }
    return 0.5 * (lo + hi);
  }

  function solveAll(p) {
    var Lf = p.lf_kj * 1000.0;
    var al = p.kl / (p.rho * p.cl);
    var as = p.ks / (p.rho * p.cs);
    var nu = Math.sqrt(al / as);
    var steL = (p.cl * (p.tw - p.tm)) / Lf;
    var steS = (p.cs * (p.tm - p.ti)) / Lf;
    var lam = solveNeumannLambda(steL, steS, nu);

    // 1D Enthalpy-Method FVM Solver on [0, slab_mm]
    var N = 96;
    var Lslab = p.slab_mm * 1e-3;
    var dx = Lslab / N;
    var aMax = Math.max(al, as);
    var dt = 0.25 * dx * dx / aMax;
    var nSteps = Math.max(1, Math.min(25000, Math.ceil(p.t_end / dt)));
    dt = p.t_end / nSteps;

    var hsRef = p.rho * p.cs * p.tm;
    var hlRef = hsRef + p.rho * Lf;
    var H0 = p.rho * p.cs * p.ti;
    var H = new Float64Array(N);
    var Hnew = new Float64Array(N);
    var T = new Float64Array(N);
    var K = new Float64Array(N);
    for (var i = 0; i < N; i++) H[i] = H0;

    var qInTotal = 0.0;
    var sampleEvery = Math.max(1, Math.floor(nSteps / 32));
    var traj = [{ t: 0.0, sExactMm: 0.0, sFvmMm: 0.0 }];

    for (var step = 1; step <= nSteps; step++) {
      for (var c = 0; c < N; c++) {
        var hv = H[c];
        if (hv <= hsRef) {
          T[c] = hv / (p.rho * p.cs);
          K[c] = p.ks;
        } else if (hv >= hlRef) {
          T[c] = p.tm + (hv - hlRef) / (p.rho * p.cl);
          K[c] = p.kl;
        } else {
          T[c] = p.tm;
          var fl = (hv - hsRef) / (p.rho * Lf);
          K[c] = p.ks * (1.0 - fl) + p.kl * fl;
        }
      }
      for (var m = 0; m < N; m++) {
        var qw = (m === 0)
          ? p.kl * (p.tw - T[0]) / (0.5 * dx)
          : ((2.0 * K[m - 1] * K[m]) / (K[m - 1] + K[m])) * ((T[m - 1] - T[m]) / dx);
        var qe = (m === N - 1)
          ? 0.0
          : ((2.0 * K[m] * K[m + 1]) / (K[m] + K[m + 1])) * ((T[m] - T[m + 1]) / dx);
        if (m === 0) qInTotal += qw * dt;
        Hnew[m] = H[m] + (dt / dx) * (qw - qe);
      }
      for (var z = 0; z < N; z++) H[z] = Hnew[z];

      if (step % sampleEvery === 0 || step === nSteps) {
        var tNow = step * dt;
        var sumFl = 0.0;
        for (var q = 0; q < N; q++) {
          sumFl += Math.max(0.0, Math.min(1.0, (H[q] - hsRef) / (p.rho * Lf)));
        }
        traj.push({
          t: tNow,
          sExactMm: 2.0 * lam * Math.sqrt(al * tNow) * 1e3,
          sFvmMm: sumFl * dx * 1e3
        });
      }
    }

    // Final spatial profiles & energy split
    var dHSensible = 0.0, dHLatent = 0.0, dHTot = 0.0;
    var fvmX = [], fvmT = [], exactT = [];
    var sExactM = 2.0 * lam * Math.sqrt(al * p.t_end);
    var erfLam = Math.max(1e-12, erfApprox(lam));
    var erfcNuLam = Math.max(1e-12, 1.0 - erfApprox(nu * lam));

    for (var u = 0; u < N; u++) {
      var xc = (u + 0.5) * dx;
      var hu = H[u];
      var tu;
      if (hu <= hsRef) {
        tu = hu / (p.rho * p.cs);
        dHSensible += (hu - H0) * dx;
      } else if (hu >= hlRef) {
        tu = p.tm + (hu - hlRef) / (p.rho * p.cl);
        dHLatent += (p.rho * Lf) * dx;
        dHSensible += ((hu - H0) - p.rho * Lf) * dx;
      } else {
        tu = p.tm;
        var flv = (hu - hsRef);
        dHLatent += flv * dx;
        dHSensible += (hsRef - H0) * dx;
      }
      dHTot += (hu - H0) * dx;

      var tex;
      if (xc <= sExactM) {
        tex = p.tw - (p.tw - p.tm) * (erfApprox(xc / (2.0 * Math.sqrt(al * p.t_end))) / erfLam);
      } else {
        tex = p.ti + (p.tm - p.ti) * ((1.0 - erfApprox(xc / (2.0 * Math.sqrt(as * p.t_end)))) / erfcNuLam);
      }
      fvmX.push(xc * 1e3);
      fvmT.push(tu);
      exactT.push(tex);
    }

    var lastPt = traj[traj.length - 1];
    var sFvmMm = lastPt.sFvmMm;
    var sExactMm = sExactM * 1e3;
    var frontRelErr = Math.abs(sFvmMm - sExactMm) / Math.max(1e-6, sExactMm) * 100.0;
    var energyErr = Math.abs(qInTotal - dHTot) / Math.max(1.0, qInTotal);

    return {
      al: al, as: as, nu: nu, steL: steL, steS: steS, lam: lam,
      dx: dx, dt: dt, nSteps: nSteps,
      sExactMm: sExactMm, sFvmMm: sFvmMm, frontRelErr: frontRelErr,
      meltPct: (sFvmMm / p.slab_mm) * 100.0,
      qInKjM2: qInTotal / 1000.0,
      latentSharePct: (dHLatent / Math.max(1e-9, dHTot)) * 100.0,
      energyErr: energyErr,
      traj: traj, fvmX: fvmX, fvmT: fvmT, exactT: exactT,
      backWallWarm: fvmT[N - 1] > p.ti + 0.5
    };
  }

  function drawCanvas(p, res) {
    var cv = $("#stf-cv");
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

    var split = Math.round(W * 0.50);

    // Left Panel: Temperature Profile T(x, t_end)
    var lL = 46, lR = split - 18, lT = 30, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var tMin = Math.floor(p.ti - 3);
    var tMax = Math.ceil(p.tw + 3);
    var X1 = function (xmm) { return lL + (xmm / p.slab_mm) * lW; };
    var Y1 = function (tv) { return lT + (1 - Math.max(0, Math.min(1, (tv - tMin) / Math.max(1, tMax - tMin)))) * lH; };

    ctx.font = "11px monospace";
    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Slab Profile T(x, t_end=" + p.t_end.toFixed(0) + "s)", lL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var k = 0; k <= 4; k++) {
      var tv = tMin + (tMax - tMin) * k / 4;
      var yy = Y1(tv);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(tv.toFixed(0) + "°", lL - 5, yy + 3);
    }
    for (var ix = 0; ix <= 4; ix++) {
      var xv = (p.slab_mm * ix) / 4;
      var xx = X1(xv);
      ctx.beginPath(); ctx.moveTo(xx, lT); ctx.lineTo(xx, lB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(xv.toFixed(1), xx, lB + 15);
    }

    // Melting line T = T_m
    var yTm = Y1(p.tm);
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.75)";
    ctx.beginPath(); ctx.moveTo(lL, yTm); ctx.lineTo(lR, yTm); ctx.stroke();
    ctx.fillStyle = "#fca5a5";
    ctx.textAlign = "right";
    ctx.fillText("T_m=" + p.tm.toFixed(1) + "°C", lR - 3, yTm - 4);
    ctx.restore();

    function plotProf(arr, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      res.fvmX.forEach(function (xm, idx) {
        var px = X1(xm), py = Y1(arr[idx]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    plotProf(res.exactT, "#6ee7b7", 2.0, null);
    plotProf(res.fvmT, "#f4be57", 2.4, [4, 2]);

    // Right Panel: Melt-Front Trajectory s(t) [mm]
    var rL = split + 46, rR = W - 16, rT = 30, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var sMaxPlot = Math.max(p.slab_mm, Math.ceil(Math.max(res.sExactMm, res.sFvmMm) * 1.15));
    var X2 = function (t) { return rL + (t / p.t_end) * rW; };
    var Y2 = function (smm) { return rT + (1 - Math.min(sMaxPlot, smm) / sMaxPlot) * rH; };

    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Melt Front s(t) = 2λ√(α_l t) vs FVM", rL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var j = 0; j <= 4; j++) {
      var sv = (sMaxPlot * j) / 4;
      var yy2 = Y2(sv);
      ctx.beginPath(); ctx.moveTo(rL, yy2); ctx.lineTo(rR, yy2); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(sv.toFixed(1) + "mm", rL - 5, yy2 + 3);
    }
    for (var it = 0; it <= 4; it++) {
      var tv2 = (p.t_end * it) / 4;
      var xx2 = X2(tv2);
      ctx.beginPath(); ctx.moveTo(xx2, rT); ctx.lineTo(xx2, rB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(Math.round(tv2) + "s", xx2, rB + 15);
    }

    // Slab thickness bound
    var ySlab = Y2(p.slab_mm);
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "rgba(167,139,250,0.8)";
    ctx.beginPath(); ctx.moveTo(rL, ySlab); ctx.lineTo(rR, ySlab); ctx.stroke();
    ctx.fillStyle = "#c4b5fd";
    ctx.textAlign = "right";
    ctx.fillText("Slab Wall L=" + p.slab_mm.toFixed(0) + "mm", rR - 3, ySlab + 12);
    ctx.restore();

    function plotTraj(key, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      res.traj.forEach(function (pt, idx) {
        var px = X2(pt.t), py = Y2(pt[key]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    plotTraj("sExactMm", "#6ee7b7", 2.2, null);
    plotTraj("sFvmMm", "#f4be57", 2.2, [4, 2]);
  }

  function buildLatex(p, res) {
    return [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{Two-Phase Neumann--Stefan PCM Melting Verification ($t=" + p.t_end.toFixed(1) + "$~s, $L_{\\mathrm{slab}}=" + p.slab_mm.toFixed(1) + "$~mm)}",
      "\\begin{tabular}{lll}",
      "\\toprule",
      "Quantity & Value & Verification Basis \\\\",
      "\\midrule",
      "Stefan Numbers ($\\mathrm{Ste}_l$ / $\\mathrm{Ste}_s$) & " + res.steL.toFixed(4) + " / " + res.steS.toFixed(4) + " & $\\lambda = " + res.lam.toFixed(5) + "$ ($\\nu = " + res.nu.toFixed(3) + "$) \\\\",
      "Analytical Melt Front $s_{\\mathrm{exact}}$ & " + res.sExactMm.toFixed(3) + "~mm & $2\\lambda\\sqrt{\\alpha_l t}$ \\\\",
      "Enthalpy FVM Front $s_{\\mathrm{FVM}}$ & " + res.sFvmMm.toFixed(3) + "~mm & Diff $" + res.frontRelErr.toFixed(2) + "\\%$ ($N_t=" + res.nSteps + "$) \\\\",
      "Energy Stored &amp; Latent Fraction & " + res.qInKjM2.toFixed(2) + "~kJ\\,m$^{-2}$ & " + res.latentSharePct.toFixed(1) + "\\% latent ($L_f=" + p.lf_kj.toFixed(0) + "$~kJ\\,kg$^{-1}$) \\\\",
      "First-Law Discrete Closure Error & " + res.energyErr.toExponential(2) + " & $|\\int q'' dt - \\Delta H|/\\int q'' dt$ \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n").replace("&amp;", "\\&");
  }

  async function updateCert(p, res) {
    var payload = {
      schema: "periastra.workbench.stefan_phase_change.v1",
      inputs: p,
      results: {
        ste_liquid: Number(res.steL.toFixed(5)),
        ste_solid: Number(res.steS.toFixed(5)),
        neumann_lambda: Number(res.lam.toFixed(6)),
        s_exact_mm: Number(res.sExactMm.toFixed(4)),
        s_fvm_mm: Number(res.sFvmMm.toFixed(4)),
        front_diff_pct: Number(res.frontRelErr.toFixed(3)),
        energy_stored_kj_m2: Number(res.qInKjM2.toFixed(3)),
        latent_share_pct: Number(res.latentSharePct.toFixed(2)),
        first_law_rel_err: Number(res.energyErr.toExponential(3))
      }
    };
    var canon = JSON.stringify(payload);
    var sha = "unavailable-non-https";
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      sha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var el = $("#stf-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Verification Certificate: " + sha;
    lastCert = Object.assign({}, payload, { sha256: sha });
  }

  function render() {
    var p = readParams();
    var res = solveAll(p);

    var pill = $("#stf-status-pill");
    if (pill) {
      if (res.backWallWarm || res.sFvmMm >= 0.85 * p.slab_mm) {
        pill.className = "of-pill is-warn";
        pill.textContent = "FINITE-SLAB ADIABATIC BACKWALL ACTIVE (" + res.meltPct.toFixed(1) + "% MELTED) · DIVERGES FROM SEMI-INFINITE NEUMANN";
      } else {
        pill.className = "of-pill is-ok";
        pill.textContent = "SEMI-INFINITE STEFAN REGIME · FRONT AGREEMENT " + res.frontRelErr.toFixed(2) + "% · 1ST LAW " + res.energyErr.toExponential(1);
      }
    }

    $("#stf-out-lam").textContent = "λ = " + res.lam.toFixed(5) + " (Ste_l = " + res.steL.toFixed(3) + ")";
    $("#stf-out-front").textContent = res.sExactMm.toFixed(2) + " mm vs " + res.sFvmMm.toFixed(2) + " mm";
    $("#stf-out-diff").textContent = res.frontRelErr.toFixed(2) + "% (" + res.meltPct.toFixed(1) + "% slab)";
    $("#stf-out-eng").textContent = res.qInKjM2.toFixed(1) + " kJ/m² (" + res.latentSharePct.toFixed(1) + "% latent)";
    $("#stf-out-law").textContent = res.energyErr.toExponential(2) + " (" + res.nSteps + " steps)";
    $("#stf-out-alpha").textContent = "α_l=" + (res.al * 1e6).toFixed(2) + " / α_s=" + (res.as * 1e6).toFixed(2) + " mm²/s";

    var texEl = $("#stf-latex");
    if (texEl) texEl.textContent = buildLatex(p, res);

    drawCanvas(p, res);
    updateCert(p, res);
    root._last = { p: p, res: res };
  }

  $$("[data-stf-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-stf-preset");
      if (!PRESETS[k]) return;
      $$("[data-stf-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[k]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#stf-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#stf-share-url");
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

  var copyTexBtn = $("#stf-copy-latex");
  if (copyTexBtn) {
    copyTexBtn.addEventListener("click", function () {
      var txt = $("#stf-latex") ? $("#stf-latex").textContent : "";
      if (window.PeriastraCopy) window.PeriastraCopy(txt, copyTexBtn, "LaTeX Table Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  var csvBtn = $("#stf-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._last) return;
      var r = root._last.res;
      var lines = ["time_s,s_exact_mm,s_fvm_mm"];
      r.traj.forEach(function (pt) {
        lines.push([pt.t.toFixed(3), pt.sExactMm.toFixed(4), pt.sFvmMm.toFixed(4)].join(","));
      });
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-stefan-pcm-trajectory.csv";
      a.click();
    });
  }

  var jsonBtn = $("#stf-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-stefan-pcm-certificate.json";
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
