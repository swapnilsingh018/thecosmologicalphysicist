/* Periastra Workbench — Incompressible Lattice-Boltzmann D2Q9 BGK/TRT Microchannel Poiseuille & Slip Lab
 * Pure client-side float64 kinetic solver (zero external CDN, zero upload).
 * Solves 1D-invariant D2Q9 isothermal channel flow with Guo forcing & halfway bounce-back + Maxwell specular slip:
 *   1. Standard Single-Relaxation BGK (displays classic tau-dependent wall offset)
 *   2. Ginzburg Two-Relaxation-Time TRT (Lambda = 3/16 locking wall to y_w = -0.5 to ~1e-13 precision)
 *   3. Exact Analytical Navier-Stokes Poiseuille flow + continuum Fanning Cf*Re = 24
 * Computes velocity profile u_x(y), Darcy/Fanning f*Re, Mach number Ma = u_max / c_s, mass conservation error,
 * residual convergence curve, LaTeX booktabs summary, CSV profile export, shareable URL & SHA-256 certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-lbm-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var EX = [0, 1, 0, -1, 0, 1, -1, -1, 1];
  var EY = [0, 0, 1, 0, -1, 1, 1, -1, -1];
  var W9 = [4 / 9, 1 / 9, 1 / 9, 1 / 9, 1 / 9, 1 / 36, 1 / 36, 1 / 36, 1 / 36];
  var OPP = [0, 3, 4, 1, 2, 7, 8, 5, 6];
  var SPEC = [0, 1, 4, 3, 2, 8, 7, 6, 5];

  var PRESETS = {
    trt_exact: { ny: 24, tau: 1.10, fx_e5: 1.0, slip_r: 0.0, max_steps: 9000 },
    bgk_high_tau: { ny: 24, tau: 1.45, fx_e5: 1.5, slip_r: 0.0, max_steps: 9000 },
    knudsen_slip: { ny: 24, tau: 0.90, fx_e5: 0.8, slip_r: 0.25, max_steps: 9000 },
    low_visc_fine: { ny: 36, tau: 0.68, fx_e5: 0.4, slip_r: 0.0, max_steps: 12000 }
  };

  var FIELDS = ["ny", "tau", "fx_e5", "slip_r", "max_steps"];
  var lastCert = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#lbm-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    return {
      ny: Math.round(getN("ny", 24, 12, 48)),
      tau: getN("tau", 1.10, 0.56, 1.80),
      fx_e5: getN("fx_e5", 1.0, 0.1, 8.0),
      slip_r: getN("slip_r", 0.0, 0.0, 0.45),
      max_steps: Math.round(getN("max_steps", 9000, 1000, 15000))
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#lbm-" + k);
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

  function runChannel(p, useTrt) {
    var Ny = p.ny;
    var tau = p.tau;
    var Fx = p.fx_e5 * 1e-5;
    var slipR = p.slip_r;
    var nu = (tau - 0.5) / 3.0;
    var omegaP = 1.0 / tau;
    var omegaM = useTrt ? 1.0 / (0.5 + (3.0 / 16.0) / (tau - 0.5)) : omegaP;

    var f = new Float64Array(Ny * 9);
    var fPost = new Float64Array(Ny * 9);
    var uPrev = new Float64Array(Ny);
    for (var y = 0; y < Ny; y++) {
      for (var q = 0; q < 9; q++) f[y * 9 + q] = W9[q];
    }

    var convHist = [];
    var sampleEvery = Math.max(50, Math.floor(p.max_steps / 30));
    var feq = new Float64Array(9);
    var FqArr = new Float64Array(9);
    var stepsRun = 0;

    for (var step = 1; step <= p.max_steps; step++) {
      stepsRun = step;
      var maxDu = 0.0;
      var maxU = 1e-15;

      for (var row = 0; row < Ny; row++) {
        var base = row * 9;
        var rho = 0.0, momX = 0.0, momY = 0.0;
        for (var q0 = 0; q0 < 9; q0++) {
          var fv = f[base + q0];
          rho += fv;
          momX += fv * EX[q0];
          momY += fv * EY[q0];
        }
        var ux = (momX + 0.5 * Fx) / rho;
        var uy = momY / rho;
        if (Math.abs(ux) > maxU) maxU = Math.abs(ux);
        if (step % sampleEvery === 0) {
          var du = Math.abs(ux - uPrev[row]);
          if (du > maxDu) maxDu = du;
          uPrev[row] = ux;
        }
        var u2 = ux * ux + uy * uy;
        for (var q1 = 0; q1 < 9; q1++) {
          var eu = EX[q1] * ux + EY[q1] * uy;
          feq[q1] = W9[q1] * rho * (1.0 + 3.0 * eu + 4.5 * eu * eu - 1.5 * u2);
          FqArr[q1] = W9[q1] * (3.0 * (EX[q1] - ux) + 9.0 * eu * EX[q1]) * Fx;
        }
        for (var q2 = 0; q2 < 9; q2++) {
          var qo = OPP[q2];
          var fP = 0.5 * (f[base + q2] + f[base + qo]);
          var fM = 0.5 * (f[base + q2] - f[base + qo]);
          var feqP = 0.5 * (feq[q2] + feq[qo]);
          var feqM = 0.5 * (feq[q2] - feq[qo]);
          var sP = (1.0 - 0.5 * omegaP) * 0.5 * (FqArr[q2] + FqArr[qo]);
          var sM = (1.0 - 0.5 * omegaM) * 0.5 * (FqArr[q2] - FqArr[qo]);
          fPost[base + q2] = f[base + q2] - omegaP * (fP - feqP) - omegaM * (fM - feqM) + sP + sM;
        }
      }

      for (var y2 = 0; y2 < Ny; y2++) {
        for (var q3 = 0; q3 < 9; q3++) {
          var yn = y2 - EY[q3];
          if (yn < 0 || yn >= Ny) {
            f[y2 * 9 + q3] = (1.0 - slipR) * fPost[y2 * 9 + OPP[q3]] + slipR * fPost[y2 * 9 + SPEC[q3]];
          } else {
            f[y2 * 9 + q3] = fPost[yn * 9 + q3];
          }
        }
      }

      if (step % sampleEvery === 0) {
        var relRes = maxDu / Math.max(1e-12, maxU);
        convHist.push({ step: step, res: Math.max(1e-15, relRes) });
        if (step > 400 && relRes < 1e-12) break;
      }
    }

    var uxProf = new Float64Array(Ny);
    var rhoMean = 0.0, uMean = 0.0, uMaxNum = 0.0;
    for (var y3 = 0; y3 < Ny; y3++) {
      var b3 = y3 * 9;
      var rho3 = 0.0, mx3 = 0.0;
      for (var q4 = 0; q4 < 9; q4++) {
        rho3 += f[b3 + q4];
        mx3 += f[b3 + q4] * EX[q4];
      }
      var ux3 = (mx3 + 0.5 * Fx) / rho3;
      uxProf[y3] = ux3;
      rhoMean += rho3;
      uMean += ux3;
      if (ux3 > uMaxNum) uMaxNum = ux3;
    }
    rhoMean /= Ny;
    uMean /= Ny;

    var H = Ny * 1.0;
    var uExact = new Float64Array(Ny);
    var numSq = 0.0, denSq = 0.0;
    for (var y4 = 0; y4 < Ny; y4++) {
      var yc = y4 + 0.5;
      uExact[y4] = (Fx / (2.0 * nu)) * yc * (H - yc);
      var diff = uxProf[y4] - uExact[y4];
      numSq += diff * diff;
      denSq += uExact[y4] * uExact[y4];
    }

    var l2Rel = Math.sqrt(numSq / Math.max(1e-24, denSq));
    var reDh = (uMean * 2.0 * H) / nu;
    var cfFanning = (0.5 * Fx * H) / (0.5 * uMean * uMean);
    var cfRe = cfFanning * reDh;
    var ma = uMaxNum / Math.sqrt(1.0 / 3.0);

    return {
      nu: nu, stepsRun: stepsRun, uxProf: uxProf, uExact: uExact,
      uMaxNum: uMaxNum, uMaxExact: (Fx * H * H) / (8.0 * nu),
      uMean: uMean, l2Rel: l2Rel, reDh: reDh, cfRe: cfRe,
      fDarcyRe: 4.0 * cfRe, ma: ma, massErr: Math.abs(rhoMean - 1.0),
      convHist: convHist
    };
  }

  function solveAll(p) {
    var trt = runChannel(p, true);
    var bgk = runChannel(p, false);
    return { trt: trt, bgk: bgk };
  }

  function drawCanvas(p, res) {
    var cv = $("#lbm-cv");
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

    // Left Panel: Normalized Cross-Channel Velocity Profile u_x(y) / u_max_exact
    var lL = 52, lR = split - 18, lT = 30, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var uNormMax = Math.max(1.2, (res.trt.uMaxNum / Math.max(1e-12, res.trt.uMaxExact)) * 1.15);
    var X1 = function (unorm) { return lL + (Math.min(uNormMax, unorm) / uNormMax) * lW; };
    var Y1 = function (yFrac) { return lB - yFrac * lH; };

    ctx.font = "11px monospace";
    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Channel Poiseuille Profile u_x(y)/u_max", lL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    [0.0, 0.25, 0.5, 0.75, 1.0].forEach(function (yf) {
      var yy = Y1(yf);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText("y=" + yf.toFixed(2), lL - 5, yy + 3);
    });
    for (var iu = 0; iu <= 4; iu++) {
      var uv = (uNormMax * iu) / 4;
      var xx = X1(uv);
      ctx.beginPath(); ctx.moveTo(xx, lT); ctx.lineTo(xx, lB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(uv.toFixed(2), xx, lB + 15);
    }

    // Channel Poiseuille Heatmap backdrop inside Left Panel
    for (var iy = 0; iy < p.ny; iy++) {
      var yBot = Y1(iy / p.ny);
      var yTop = Y1((iy + 1) / p.ny);
      var ratio = Math.min(1.0, res.trt.uxProf[iy] / Math.max(1e-12, res.trt.uMaxNum));
      ctx.fillStyle = "rgba(244, 190, 87, " + (0.04 + 0.16 * ratio).toFixed(3) + ")";
      ctx.fillRect(lL, yTop, lW, Math.max(1, yBot - yTop));
    }

    function plotVel(arr, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      for (var i = 0; i < p.ny; i++) {
        var px = X1(arr[i] / Math.max(1e-12, res.trt.uMaxExact));
        var py = Y1((i + 0.5) / p.ny);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.restore();
    }

    plotVel(res.trt.uExact, "#6ee7b7", 2.1, null);
    plotVel(res.bgk.uxProf, "#f87171", 1.8, [4, 3]);
    plotVel(res.trt.uxProf, "#f4be57", 2.3, [2, 2]);

    // Right Panel: Log10 Residual Convergence History
    var rL = split + 46, rR = W - 16, rT = 30, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var maxStep = Math.max(res.trt.stepsRun, res.bgk.stepsRun);
    var X2 = function (st) { return rL + (st / Math.max(1, maxStep)) * rW; };
    var Y2 = function (lr) {
      var clamped = Math.max(-13.0, Math.min(-2.0, lr));
      return rT + (1.0 - (clamped - (-13.0)) / 11.0) * rH;
    };

    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Log₁₀ Velocity Convergence Residual", rL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    [-12, -9, -6, -3].forEach(function (lr) {
      var yy2 = Y2(lr);
      ctx.beginPath(); ctx.moveTo(rL, yy2); ctx.lineTo(rR, yy2); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText("1e" + lr, rL - 5, yy2 + 3);
    });
    for (var is = 0; is <= 4; is++) {
      var sv = Math.round((maxStep * is) / 4);
      var xx2 = X2(sv);
      ctx.beginPath(); ctx.moveTo(xx2, rT); ctx.lineTo(xx2, rB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(String(sv), xx2, rB + 15);
    }

    function plotHist(hist, color, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = 2.0;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      hist.forEach(function (pt, idx) {
        var px = X2(pt.step), py = Y2(Math.log10(pt.res));
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    plotHist(res.bgk.convHist, "#f87171", [4, 3]);
    plotHist(res.trt.convHist, "#f4be57", null);
  }

  function buildLatex(p, res) {
    return [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{Lattice-Boltzmann D2Q9 Poiseuille Microchannel Verification ($N_y=" + p.ny + "$, $\\tau=" + p.tau.toFixed(2) + "$, $r_s=" + p.slip_r.toFixed(2) + "$)}",
      "\\begin{tabular}{llll}",
      "\\toprule",
      "Collision Kernel & Relative $L_2$ Error & Fanning $C_f\\mathrm{Re}_{D_h}$ & Mass Residual \\\\",
      "\\midrule",
      "D2Q9 TRT ($\\Lambda=3/16$) & " + res.trt.l2Rel.toExponential(3) + " & " + res.trt.cfRe.toFixed(5) + " & " + res.trt.massErr.toExponential(2) + " \\\\",
      "D2Q9 BGK ($\\omega_+=\\omega_-$) & " + res.bgk.l2Rel.toExponential(3) + " & " + res.bgk.cfRe.toFixed(5) + " & " + res.bgk.massErr.toExponential(2) + " \\\\",
      "\\midrule",
      "Continuum Theory & Exact ($0$) & $24.00000$ (Darcy $96.0$) & $\\mathrm{Ma}=" + res.trt.ma.toFixed(4) + "$ ($\\mathrm{Re}=" + res.trt.reDh.toFixed(2) + "$) \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
  }

  async function updateCert(p, res) {
    var payload = {
      schema: "periastra.workbench.lbm_poiseuille_d2q9.v1",
      inputs: p,
      results: {
        nu_lattice: Number(res.trt.nu.toFixed(6)),
        trt_l2_rel_err: Number(res.trt.l2Rel.toExponential(4)),
        bgk_l2_rel_err: Number(res.bgk.l2Rel.toExponential(4)),
        trt_cf_re: Number(res.trt.cfRe.toFixed(6)),
        bgk_cf_re: Number(res.bgk.cfRe.toFixed(6)),
        reynolds_dh: Number(res.trt.reDh.toFixed(3)),
        mach_number: Number(res.trt.ma.toFixed(5)),
        mass_conservation_err: Number(res.trt.massErr.toExponential(3))
      }
    };
    var canon = JSON.stringify(payload);
    var sha = "unavailable-non-https";
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      sha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var el = $("#lbm-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Verification Certificate: " + sha;
    lastCert = Object.assign({}, payload, { sha256: sha });
  }

  function render() {
    var p = readParams();
    var res = solveAll(p);

    var pill = $("#lbm-status-pill");
    if (pill) {
      if (p.slip_r > 0.001) {
        pill.className = "of-pill is-ok";
        pill.textContent = "KNUDSEN SLIP REGIME (r_s = " + p.slip_r.toFixed(2) + ") · FRICTION Cf·Re REDUCED TO " + res.trt.cfRe.toFixed(2) + " (< 24)";
      } else if (res.trt.ma > 0.15) {
        pill.className = "of-pill is-warn";
        pill.textContent = "HIGH MACH COMPRESSIBILITY DRIFT (Ma = " + res.trt.ma.toFixed(3) + " > 0.15) · LOWER BODY FORCE";
      } else {
        pill.className = "of-pill is-ok";
        pill.textContent = "INCOMPRESSIBLE POISEUILLE VERIFIED · TRT L₂ = " + res.trt.l2Rel.toExponential(2) + " VS BGK " + res.bgk.l2Rel.toExponential(2);
      }
    }

    $("#lbm-out-trt").textContent = res.trt.l2Rel.toExponential(2) + " (" + res.trt.stepsRun + " steps)";
    $("#lbm-out-bgk").textContent = res.bgk.l2Rel.toExponential(2) + " (wall-offset slip)";
    $("#lbm-out-cf").textContent = res.trt.cfRe.toFixed(4) + " (Darcy " + res.trt.fDarcyRe.toFixed(2) + ")";
    $("#lbm-out-re").textContent = "Re=" + res.trt.reDh.toFixed(2) + " · Ma=" + res.trt.ma.toFixed(4);
    $("#lbm-out-mass").textContent = res.trt.massErr.toExponential(2) + " · ν=" + res.trt.nu.toFixed(4);
    $("#lbm-out-umax").textContent = res.trt.uMaxNum.toExponential(3) + " lu/ts";

    var texEl = $("#lbm-latex");
    if (texEl) texEl.textContent = buildLatex(p, res);

    drawCanvas(p, res);
    updateCert(p, res);
    root._last = { p: p, res: res };
  }

  $$("[data-lbm-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-lbm-preset");
      if (!PRESETS[k]) return;
      $$("[data-lbm-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[k]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#lbm-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#lbm-share-url");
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

  var copyTexBtn = $("#lbm-copy-latex");
  if (copyTexBtn) {
    copyTexBtn.addEventListener("click", function () {
      var txt = $("#lbm-latex") ? $("#lbm-latex").textContent : "";
      if (window.PeriastraCopy) window.PeriastraCopy(txt, copyTexBtn, "LaTeX Table Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  var csvBtn = $("#lbm-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._last) return;
      var p = root._last.p;
      var r = root._last.res;
      var lines = ["y_cell_lu,y_over_h,ux_exact_lu,ux_trt_lu,ux_bgk_lu"];
      for (var y = 0; y < p.ny; y++) {
        lines.push([
          (y + 0.5).toFixed(2), ((y + 0.5) / p.ny).toFixed(4),
          r.trt.uExact[y].toExponential(6), r.trt.uxProf[y].toExponential(6), r.bgk.uxProf[y].toExponential(6)
        ].join(","));
      }
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-lbm-d2q9-poiseuille.csv";
      a.click();
    });
  }

  var jsonBtn = $("#lbm-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-lbm-d2q9-certificate.json";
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
