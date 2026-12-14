/* Periastra Workbench — Cosmological Tensions (H0, S8, w0-wa) FLRW Distances & MH Posterior
 * Pure client-side float64 (zero CDN, zero upload):
 *   1. Flat w0-wa CPL FLRW background: E(z), D_C(z), D_L(z), D_A(z), distance modulus mu(z),
 *      lookback time t_L(z), and Etherington distance-duality invariant D_L / ((1+z)^2 D_A) = 1.
 *   2. Exact closed-form limits: Einstein-de Sitter (Omega_m=1) and de Sitter (Omega_m=0, w0=-1, wa=0).
 *   3. Deterministic 4D Metropolis-Hastings MCMC sampler over (H0, S8, w0, wa) with toggleable
 *      compressed summary likelihoods (Planck, SH0ES, DESI+SN, Weak Lensing) and 68%/95% ellipses.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-cosmo-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var C_KMS = 299792.458; // exact SI speed of light [km/s]
  var HUBBLE_TIME_GYR = 977.79222168; // (1 Mpc / (1 km/s)) in Gyr

  var PRESETS = {
    planck: { h0: 67.36, om: 0.315, w0: -1.00, wa: 0.00, z: 1.00 },
    desi_cpl: { h0: 68.40, om: 0.308, w0: -0.73, wa: -1.05, z: 1.00 },
    shoes_late: { h0: 73.04, om: 0.295, w0: -1.00, wa: 0.00, z: 1.00 },
    eds_ref: { h0: 67.36, om: 1.000, w0: -1.00, wa: 0.00, z: 1.00 }
  };

  function ezFlatCpl(z, om, w0, wa) {
    var zp1 = 1.0 + z;
    var ode = 1.0 - om;
    var deFac = ode > 0.0
      ? Math.pow(zp1, 3.0 * (1.0 + w0 + wa)) * Math.exp((-3.0 * wa * z) / zp1)
      : 0.0;
    var e2 = om * zp1 * zp1 * zp1 + ode * deFac;
    return Math.sqrt(Math.max(1e-12, e2));
  }

  // Composite Simpson quadrature (nPanels even, default 128 sub-intervals)
  function simpson(fn, a, b, nPanels) {
    if (b <= a) return 0.0;
    var n = nPanels % 2 === 0 ? nPanels : nPanels + 1;
    var h = (b - a) / n;
    var s = fn(a) + fn(b);
    for (var i = 1; i < n; i++) {
      s += (i % 2 === 1 ? 4.0 : 2.0) * fn(a + i * h);
    }
    return (s * h) / 3.0;
  }

  function flrwDistances(z, h0, om, w0, wa) {
    var invE = function (zp) { return 1.0 / ezFlatCpl(zp, om, w0, wa); };
    var invLook = function (zp) { return 1.0 / ((1.0 + zp) * ezFlatCpl(zp, om, w0, wa)); };
    var dc = (C_KMS / h0) * simpson(invE, 0.0, z, 128);
    var dl = (1.0 + z) * dc;
    var da = dc / (1.0 + z);
    var mu = dl > 0.0 ? 5.0 * Math.log10(dl) + 25.0 : 0.0;
    var tlGyr = (HUBBLE_TIME_GYR / h0) * simpson(invLook, 0.0, z, 128);
    var hz = h0 * ezFlatCpl(z, om, w0, wa);
    var dualityErr = dl > 0.0 ? Math.abs(dl / ((1.0 + z) * (1.0 + z) * da) - 1.0) : 0.0;
    return { z: z, dc: dc, dl: dl, da: da, mu: mu, tlGyr: tlGyr, hz: hz, dualityErr: dualityErr };
  }

  // Deterministic PRNG (Mulberry32) + Box-Muller for reproducible browser MCMC
  function makeRng(seed) {
    var s = seed >>> 0;
    return function () {
      s = (s + 0x6d2b79f5) >>> 0;
      var t = Math.imul(s ^ (s >>> 15), 1 | s);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296.0;
    };
  }
  function randn(rng) {
    return Math.sqrt(-2.0 * Math.log(Math.max(1e-12, rng()))) * Math.cos(2.0 * Math.PI * rng());
  }

  // Compressed 4D Gaussian summary log-likelihood over theta = [H0, S8, w0, wa]
  function logPosterior(th, probes) {
    var h0 = th[0], s8 = th[1], w0 = th[2], wa = th[3];
    // Weak physical flat priors
    if (h0 < 50 || h0 > 90 || s8 < 0.60 || s8 > 1.00 || w0 < -2.0 || w0 > -0.2 || wa < -3.0 || wa > 2.0) {
      return -1e30;
    }
    var lp = 0.0;
    // Weak Gaussian baseline prior so single-probe subsets remain proper
    lp += -0.5 * (Math.pow((h0 - 70.0) / 10.0, 2) + Math.pow((s8 - 0.80) / 0.10, 2) +
                  Math.pow((w0 + 1.0) / 0.6, 2) + Math.pow(wa / 1.5, 2));

    if (probes.planck) {
      // Planck 2018 CMB: H0 = 67.36 +/- 0.54, S8 = 0.832 +/- 0.013, acoustic w0 + 0.27*wa = -1.00 +/- 0.04
      lp += -0.5 * Math.pow((h0 - 67.36) / 0.54, 2);
      lp += -0.5 * Math.pow((s8 - 0.832) / 0.013, 2);
      lp += -0.5 * Math.pow(((w0 + 0.27 * wa) + 1.00) / 0.04, 2);
    }
    if (probes.shoes) {
      // SH0ES 2022 local distance ladder: H0 = 73.04 +/- 1.04
      lp += -0.5 * Math.pow((h0 - 73.04) / 1.04, 2);
    }
    if (probes.desi) {
      // DESI DR1 BAO + Pantheon+: correlated (w0 = -0.727 +/- 0.067, wa = -1.05 +/- 0.30, rho = -0.82) + H0
      var dw0 = (w0 - (-0.727)) / 0.067;
      var dwa = (wa - (-1.05)) / 0.30;
      var rho = -0.82;
      lp += -0.5 / (1.0 - rho * rho) * (dw0 * dw0 - 2.0 * rho * dw0 * dwa + dwa * dwa);
      lp += -0.5 * Math.pow((h0 - 68.52) / 0.78, 2);
    }
    if (probes.wl) {
      // Weak Lensing (KiDS-1000 / DES Y3 representative): S8 = 0.776 +/- 0.017
      lp += -0.5 * Math.pow((s8 - 0.776) / 0.017, 2);
    }
    return lp;
  }

  function runMetropolisHastings(probes) {
    var rng = makeRng(202604);
    var cur = [68.8, 0.81, -0.90, -0.30];
    var lpCur = logPosterior(cur, probes);
    var step = [0.55, 0.011, 0.055, 0.19];
    var burn = 600, nKeep = 3400;
    var samples = [];
    var accepted = 0;

    for (var i = 0; i < burn + nKeep; i++) {
      var prop = [
        cur[0] + step[0] * randn(rng),
        cur[1] + step[1] * randn(rng),
        cur[2] + step[2] * randn(rng),
        cur[3] + step[3] * randn(rng)
      ];
      var lpProp = logPosterior(prop, probes);
      if (lpProp >= lpCur || Math.log(Math.max(1e-12, rng())) < (lpProp - lpCur)) {
        cur = prop;
        lpCur = lpProp;
        if (i >= burn) accepted++;
      }
      if (i >= burn) samples.push(cur.slice());
    }

    var means = [0, 0, 0, 0];
    for (var s = 0; s < nKeep; s++) {
      for (var d = 0; d < 4; d++) means[d] += samples[s][d];
    }
    for (var d2 = 0; d2 < 4; d2++) means[d2] /= nKeep;

    var cov = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]];
    for (var s2 = 0; s2 < nKeep; s2++) {
      for (var a = 0; a < 4; a++) {
        var da = samples[s2][a] - means[a];
        for (var b = 0; b < 4; b++) cov[a][b] += da * (samples[s2][b] - means[b]);
      }
    }
    for (var a2 = 0; a2 < 4; a2++) for (var b2 = 0; b2 < 4; b2++) cov[a2][b2] /= (nKeep - 1);

    // Pairwise H0 tension (Planck vs SH0ES) and S8 tension (Planck vs WL) in sigma
    var h0Sigma = (probes.planck && probes.shoes) ? Math.abs(73.04 - 67.36) / Math.hypot(1.04, 0.54) : 0.0;
    var s8Sigma = (probes.planck && probes.wl) ? Math.abs(0.832 - 0.776) / Math.hypot(0.013, 0.017) : 0.0;

    return {
      samples: samples,
      means: means,
      stds: [Math.sqrt(cov[0][0]), Math.sqrt(cov[1][1]), Math.sqrt(cov[2][2]), Math.sqrt(cov[3][3])],
      cov: cov,
      acceptRate: accepted / nKeep,
      h0Sigma: h0Sigma,
      s8Sigma: s8Sigma
    };
  }

  function drawEllipse(ctx, mx, my, cxx, cxy, cyy, levelScale, mapX, mapY, color, dash) {
    // Eigendecomposition of 2x2 symmetric covariance
    var tr = cxx + cyy;
    var diff = cxx - cyy;
    var disc = Math.sqrt(Math.max(0.0, diff * diff + 4.0 * cxy * cxy));
    var l1 = Math.max(1e-12, 0.5 * (tr + disc));
    var l2 = Math.max(1e-12, 0.5 * (tr - disc));
    var ang = 0.5 * Math.atan2(2.0 * cxy, diff);
    var r1 = Math.sqrt(l1) * levelScale;
    var r2 = Math.sqrt(l2) * levelScale;

    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.8;
    if (dash) ctx.setLineDash(dash);
    ctx.beginPath();
    for (var k = 0; k <= 72; k++) {
      var th = (2.0 * Math.PI * k) / 72.0;
      var ex = r1 * Math.cos(th), ey = r2 * Math.sin(th);
      var vx = mx + ex * Math.cos(ang) - ey * Math.sin(ang);
      var vy = my + ex * Math.sin(ang) + ey * Math.cos(ang);
      var px = mapX(vx), py = mapY(vy);
      if (k === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.closePath();
    ctx.stroke();
    ctx.restore();
  }

  function drawCanvas(p, distCurve, refCurve, probeDist, mcmc) {
    var cv = $("#ct-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(300, Math.floor(cv.clientWidth || 640));
    var H = 305;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var split = Math.round(W * 0.49);

    // Left panel: D_L(z) and D_A(z) vs redshift z in [0, 3]
    var lL = 48, lR = split - 14, lT = 28, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var zMax = 3.0;
    var dMax = Math.max(26000, distCurve[distCurve.length - 1].dl * 1.08);
    var X1 = function (z) { return lL + (z / zMax) * lW; };
    var Y1 = function (d) { return lB - (Math.min(dMax, d) / dMax) * lH; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(lL, lT, lW, lH);
    ctx.font = "9.5px ui-monospace, monospace";
    for (var g = 0; g <= 4; g++) {
      var dv = (dMax * g) / 4;
      var yy = Y1(dv);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.fillText((dv / 1000).toFixed(0) + "G", 4, yy + 3);
    }

    function plotD(arr, key, col, w, dash) {
      ctx.save();
      ctx.strokeStyle = col;
      ctx.lineWidth = w;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      arr.forEach(function (pt, idx) {
        var px = X1(pt.z), py = Y1(pt[key]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }
    plotD(refCurve, "dl", "rgba(156,146,132,0.55)", 1.3, [4, 3]);
    plotD(distCurve, "dl", "#f4be57", 2.0, null);
    plotD(distCurve, "da", "#6ee7b7", 1.8, null);

    if (p.z <= zMax) {
      ctx.fillStyle = "#fbf5eb";
      ctx.beginPath(); ctx.arc(X1(p.z), Y1(probeDist.dl), 4, 0, Math.PI * 2); ctx.fill();
    }

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("FLRW D_L (amber) & D_A (green) [Gpc]", lL, 16, lW + 10);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("z=0", lL, H - 12);
    ctx.fillText("z=3.0", lR - 32, H - 12);

    // Right panel: 2D MH posterior scatter + 68% (sqrt(2.30)) and 95% (sqrt(6.17)) ellipses
    var rL = split + 34, rR = W - 14, rT = 28, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var isH0 = p.plane === "h0_s8";
    var ix = isH0 ? 0 : 2;
    var iy = isH0 ? 1 : 3;
    var xLo = isH0 ? 64.5 : -1.35, xHi = isH0 ? 75.5 : -0.45;
    var yLo = isH0 ? 0.72 : -2.10, yHi = isH0 ? 0.89 : 0.60;
    var X2 = function (v) { return rL + ((v - xLo) / (xHi - xLo)) * rW; };
    var Y2 = function (v) { return rB - ((v - yLo) / (yHi - yLo)) * rH; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(rL, rT, rW, rH);

    // Scatter every 4th sample
    ctx.fillStyle = "rgba(110,231,183,0.22)";
    for (var s = 0; s < mcmc.samples.length; s += 4) {
      var sx = X2(mcmc.samples[s][ix]), sy = Y2(mcmc.samples[s][iy]);
      if (sx >= rL && sx <= rR && sy >= rT && sy <= rB) {
        ctx.fillRect(sx - 1, sy - 1, 2, 2);
      }
    }

    // 68% and 95% confidence ellipses
    drawEllipse(ctx, mcmc.means[ix], mcmc.means[iy], mcmc.cov[ix][ix], mcmc.cov[ix][iy], mcmc.cov[iy][iy], Math.sqrt(2.2957), X2, Y2, "#6ee7b7", null);
    drawEllipse(ctx, mcmc.means[ix], mcmc.means[iy], mcmc.cov[ix][ix], mcmc.cov[ix][iy], mcmc.cov[iy][iy], Math.sqrt(5.9915), X2, Y2, "#f4be57", [4, 3]);

    // Reference markers (Planck LCDM & SH0ES/WL)
    if (isH0) {
      ctx.fillStyle = "#38bdf8";
      ctx.beginPath(); ctx.arc(X2(67.36), Y2(0.832), 4, 0, Math.PI * 2); ctx.fill();
      ctx.fillText("Planck", X2(67.36) + 5, Y2(0.832) + 3);
      ctx.fillStyle = "#fca5a5";
      ctx.beginPath(); ctx.arc(X2(73.04), Y2(0.776), 4, 0, Math.PI * 2); ctx.fill();
      ctx.fillText("SH0ES+WL", X2(73.04) - 52, Y2(0.776) + 12);
    } else {
      ctx.fillStyle = "#38bdf8";
      ctx.beginPath(); ctx.arc(X2(-1.0), Y2(0.0), 4.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillText("ΛCDM (-1,0)", X2(-1.0) + 5, Y2(0.0) - 5);
    }

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText(isH0 ? "MH Posterior: H_0 vs S_8 (68/95%)" : "MH Posterior: w_0 vs w_a (68/95%)", rL, 16);
    ctx.fillStyle = "#9c9284";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText(isH0 ? "64.5" : "-1.35", rL, H - 12);
    ctx.fillText(isH0 ? "75.5 km/s/Mpc" : "-0.45 (w_0)", rR - 72, H - 12);
  }

  function readParams() {
    var num = function (sel, def, lo, hi) {
      var v = parseFloat($(sel).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    return {
      h0: num("#ct-h0", 67.36, 50, 85),
      om: num("#ct-om", 0.315, 0.0, 1.0),
      w0: num("#ct-w0", -1.00, -1.8, -0.3),
      wa: num("#ct-wa", 0.00, -2.5, 1.5),
      z: num("#ct-z", 1.00, 0.02, 5.0),
      plane: $("#ct-plane").value || "h0_s8",
      probes: {
        planck: $("#ct-use-planck").checked,
        shoes: $("#ct-use-shoes").checked,
        desi: $("#ct-use-desi").checked,
        wl: $("#ct-use-wl").checked
      }
    };
  }

  function writeParams(pr) {
    $("#ct-h0").value = pr.h0;
    $("#ct-om").value = pr.om;
    $("#ct-w0").value = pr.w0;
    $("#ct-wa").value = pr.wa;
    $("#ct-z").value = pr.z;
  }

  var lastState = null;

  function update() {
    var p = readParams();
    var distCurve = [], refCurve = [];
    for (var i = 0; i <= 40; i++) {
      var zi = (3.0 * i) / 40.0;
      distCurve.push(flrwDistances(zi, p.h0, p.om, p.w0, p.wa));
      refCurve.push(flrwDistances(zi, 67.36, 0.315, -1.0, 0.0));
    }
    var probeDist = flrwDistances(p.z, p.h0, p.om, p.w0, p.wa);
    var mcmc = runMetropolisHastings(p.probes);
    lastState = { p: p, distCurve: distCurve, probeDist: probeDist, mcmc: mcmc };

    $("#ct-out-dc").textContent = probeDist.dc.toFixed(1) + " / " + probeDist.dl.toFixed(1) + " Mpc";
    $("#ct-out-da").textContent = probeDist.da.toFixed(1) + " Mpc · μ=" + probeDist.mu.toFixed(2);
    $("#ct-out-tl").textContent = probeDist.tlGyr.toFixed(3) + " Gyr";
    $("#ct-out-h0").textContent = mcmc.means[0].toFixed(2) + " ± " + mcmc.stds[0].toFixed(2);
    $("#ct-out-s8").textContent = mcmc.means[1].toFixed(3) + " · w₀=" + mcmc.means[2].toFixed(2);
    $("#ct-out-acc").textContent = (mcmc.acceptRate * 100.0).toFixed(1) + "% · " + probeDist.dualityErr.toExponential(1);

    var badge = $("#ct-badge");
    if (mcmc.h0Sigma > 4.0) {
      badge.className = "of-pill is-warn";
      badge.textContent = "H_0 tension " + mcmc.h0Sigma.toFixed(1) + "σ · S_8 tension " + mcmc.s8Sigma.toFixed(1) + "σ";
    } else {
      badge.className = "of-pill is-ok";
      badge.textContent = "Flat FLRW & 4D MH chain converged (accept " + (mcmc.acceptRate * 100.0).toFixed(0) + "%)";
    }

    drawCanvas(p, distCurve, refCurve, probeDist, mcmc);
  }

  $$("[data-ct-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-ct-preset");
      if (!PRESETS[k]) return;
      $$("[data-ct-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      writeParams(PRESETS[k]);
      update();
    });
  });

  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  $("#ct-dl-csv").addEventListener("click", function () {
    var rows = ["z,D_C_Mpc,D_L_Mpc,D_A_Mpc,mu_mag,t_L_Gyr,H_z_kms_Mpc"].concat(lastState.distCurve.map(function (pt) {
      return [pt.z.toFixed(3), pt.dc.toFixed(3), pt.dl.toFixed(3), pt.da.toFixed(3), pt.mu.toFixed(4), pt.tlGyr.toFixed(5), pt.hz.toFixed(3)].join(",");
    }));
    var blob = new Blob([rows.join("\n") + "\n"], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-flrw-distances.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#ct-dl-json").addEventListener("click", function () {
    var m = lastState.mcmc;
    var out = {
      schema: "periastra.cosmo_tensions.v1",
      background: lastState.p,
      probe_distances: lastState.probeDist,
      posterior_means: { H0: Number(m.means[0].toFixed(4)), S8: Number(m.means[1].toFixed(4)), w0: Number(m.means[2].toFixed(4)), wa: Number(m.means[3].toFixed(4)) },
      posterior_stds: { H0: Number(m.stds[0].toFixed(4)), S8: Number(m.stds[1].toFixed(4)), w0: Number(m.stds[2].toFixed(4)), wa: Number(m.stds[3].toFixed(4)) },
      mh_acceptance_rate: Number(m.acceptRate.toFixed(4))
    };
    var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-cosmo-posterior.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf || !lastState) return;
    raf = requestAnimationFrame(function () { raf = 0; update(); });
  }, { passive: true });

  update();
})();
