/* Periastra Workbench — Churchill–Chu, MacGregor–Emery & Elenbaas Natural Convection Solver
 * Pure client-side float64 thermal-fluid solver (zero external CDN, zero upload).
 * Solves:
 *   1. Churchill & Chu (1975) vertical isothermal plate correlation across laminar-turbulent Ra
 *   2. Bar-Cohen & Rohsenow (1984) / Elenbaas (1942) vertical isothermal/conductive fin-array optimization
 *   3. MacGregor & Emery (1969) / Berkovsky–Polevikov vertical fluid cavity enclosure correlation
 * Computes air thermophysical properties at film temperature (Sutherland viscosity + ideal gas),
 * finite-fin efficiency eta_f = tanh(m L_f) / (m L_f), optimal spacing S_opt, transition Ra_crit = 10^9,
 * LaTeX booktabs summary, spacing-sweep CSV, shareable URL state, and WebCrypto SHA-256 certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-nc-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    edge_heatsink: {
      medium: "air", p_bar: 1.01325, tw: 75.0, tinf: 25.0,
      height_mm: 200, width_mm: 120, fin_depth_mm: 50, fin_s_mm: 8.0,
      fin_t_mm: 1.2, k_fin: 205, cav_w_mm: 25.0
    },
    high_alt_avionics: {
      medium: "air", p_bar: 0.35, tw: 85.0, tinf: 20.0,
      height_mm: 180, width_mm: 140, fin_depth_mm: 45, fin_s_mm: 11.0,
      fin_t_mm: 1.5, k_fin: 205, cav_w_mm: 30.0
    },
    turbulent_cabinet: {
      medium: "air", p_bar: 1.01325, tw: 62.0, tinf: 24.0,
      height_mm: 1400, width_mm: 600, fin_depth_mm: 40, fin_s_mm: 12.0,
      fin_t_mm: 2.0, k_fin: 390, cav_w_mm: 180.0
    },
    dielectric_cavity: {
      medium: "fc77", p_bar: 1.01325, tw: 58.0, tinf: 28.0,
      height_mm: 240, width_mm: 160, fin_depth_mm: 32, fin_s_mm: 3.5,
      fin_t_mm: 1.0, k_fin: 390, cav_w_mm: 18.0
    }
  };

  var FIELDS = [
    "medium", "p_bar", "tw", "tinf", "height_mm", "width_mm",
    "fin_depth_mm", "fin_s_mm", "fin_t_mm", "k_fin", "cav_w_mm"
  ];
  var G = 9.80665;
  var lastCert = null;

  function fluidProps(medium, tfC, pBar) {
    if (medium === "fc77") {
      // Fluorinert FC-77 dielectric liquid (representative @ ~40 C)
      var rhoF = 1780.0 - 2.4 * (tfC - 25.0);
      var muF = 0.00142 * Math.exp(-0.015 * (tfC - 25.0));
      var kF = 0.063;
      var cpF = 1050.0;
      var nuF = muF / rhoF;
      var alF = kF / (rhoF * cpF);
      return {
        name: "Fluorinert FC-77 Dielectric",
        rho: rhoF, mu: muF, k: kF, cp: cpF,
        nu: nuF, alpha: alF, pr: nuF / alF, beta: 0.00138
      };
    }
    var T = tfC + 273.15;
    var P = pBar * 1e5;
    var rho = P / (287.058 * T);
    var mu = (1.458e-6 * Math.pow(T, 1.5)) / (T + 110.4);
    var k = 0.02414 * Math.pow(T / 273.15, 0.85);
    var cp = 1007.0;
    var nu = mu / rho;
    var alpha = k / (rho * cp);
    return {
      name: "Dry Air (" + pBar.toFixed(2) + " bar)",
      rho: rho, mu: mu, k: k, cp: cp,
      nu: nu, alpha: alpha, pr: nu / alpha, beta: 1.0 / T
    };
  }

  function churchillChuNu(Ra, Pr) {
    var denom = Math.pow(1.0 + Math.pow(0.492 / Math.max(0.01, Pr), 9.0 / 16.0), 8.0 / 27.0);
    var term = 0.825 + (0.387 * Math.pow(Math.max(1e-3, Ra), 1.0 / 6.0)) / denom;
    return term * term;
  }

  function elenbaasNuS(RaS) {
    var r = Math.max(1e-6, RaS);
    return Math.pow(576.0 / (r * r) + 2.873 / Math.sqrt(r), -0.5);
  }

  function macGregorEmeryNuW(RaW, Pr, HwRatio) {
    // Valid for 1 <= H/W <= 40; clamp aspect smoothly for display
    var hw = Math.max(1.0, Math.min(40.0, HwRatio));
    if (RaW < 1e3) return 1.0 + 0.08 * Math.pow(RaW / 1e3, 1.2);
    return Math.max(1.0, 0.42 * Math.pow(RaW, 0.25) * Math.pow(Pr, 0.012) * Math.pow(hw, -0.30));
  }

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#nc-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var tinf = getN("tinf", 25.0, -40.0, 80.0);
    var tw = getN("tw", 75.0, tinf + 2.0, 350.0);
    return {
      medium: $("#nc-medium").value === "fc77" ? "fc77" : "air",
      p_bar: getN("p_bar", 1.01325, 0.15, 10.0),
      tw: tw,
      tinf: tinf,
      height_mm: getN("height_mm", 200, 20, 3000),
      width_mm: getN("width_mm", 120, 20, 2000),
      fin_depth_mm: getN("fin_depth_mm", 50, 5, 250),
      fin_s_mm: getN("fin_s_mm", 8.0, 1.0, 50.0),
      fin_t_mm: getN("fin_t_mm", 1.2, 0.2, 10.0),
      k_fin: getN("k_fin", 205, 15, 420),
      cav_w_mm: getN("cav_w_mm", 25.0, 3.0, 500.0)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#nc-" + k);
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

  function evalFinSpacing(p, props, sMm) {
    var H = p.height_mm * 1e-3;
    var W = p.width_mm * 1e-3;
    var Lf = p.fin_depth_mm * 1e-3;
    var S = sMm * 1e-3;
    var tf = p.fin_t_mm * 1e-3;
    var dT = p.tw - p.tinf;

    var RaS = (G * props.beta * dT * Math.pow(S, 4)) / (props.nu * props.alpha * H);
    var NuS = elenbaasNuS(RaS);
    var hS = (NuS * props.k) / S;

    // 1D fin efficiency with insulated/corrected tip length Lc = Lf + tf/2
    var m = Math.sqrt((2.0 * hS) / (p.k_fin * tf));
    var mL = m * (Lf + 0.5 * tf);
    var etaF = mL > 1e-5 ? Math.tanh(mL) / mL : 1.0;

    var nChannels = W / (S + tf);
    var aFin = nChannels * 2.0 * (Lf + 0.5 * tf) * H;
    var aBase = nChannels * S * H;
    var qTot = hS * (etaF * aFin + aBase) * dT;
    return { sMm: sMm, RaS: RaS, NuS: NuS, hS: hS, etaF: etaF, nFins: nChannels, qTot: qTot };
  }

  function solveAll(p) {
    var tfC = 0.5 * (p.tw + p.tinf);
    var dT = p.tw - p.tinf;
    var props = fluidProps(p.medium, tfC, p.p_bar);
    var H = p.height_mm * 1e-3;
    var Wcav = p.cav_w_mm * 1e-3;

    // 1. Vertical Plate (Churchill–Chu)
    var GrH = (G * props.beta * dT * Math.pow(H, 3)) / (props.nu * props.nu);
    var RaH = GrH * props.pr;
    var NuCC = churchillChuNu(RaH, props.pr);
    var hCC = (NuCC * props.k) / H;

    // 2. Bar-Cohen & Rohsenow thin-fin optimum & active spacing
    var sBcrMm = 2.714 * Math.pow((props.nu * props.alpha * H) / (G * props.beta * dT), 0.25) * 1e3;
    var activeFin = evalFinSpacing(p, props, p.fin_s_mm);

    var finSweep = [];
    var sMaxPlot = Math.max(24.0, Math.ceil(Math.max(p.fin_s_mm, sBcrMm) * 2.2));
    var optFin = null;
    for (var i = 0; i <= 50; i++) {
      var smm = 1.5 + (sMaxPlot - 1.5) * (i / 50.0);
      var item = evalFinSpacing(p, props, smm);
      finSweep.push(item);
      if (!optFin || item.qTot > optFin.qTot) optFin = item;
    }

    // 3. Enclosed Cavity (MacGregor–Emery)
    var RaW = (G * props.beta * dT * Math.pow(Wcav, 3)) / (props.nu * props.alpha);
    var hwRatio = H / Wcav;
    var NuCav = macGregorEmeryNuW(RaW, props.pr, hwRatio);
    var hCav = (NuCav * props.k) / Wcav;

    // 4. Regime Curve Ra in [10^2 .. 10^{12}]
    var nuCurve = [];
    for (var k = 0; k <= 40; k++) {
      var logRa = 2.0 + 10.0 * (k / 40.0);
      var raVal = Math.pow(10.0, logRa);
      nuCurve.push({
        logRa: logRa,
        logNuCC: Math.log10(churchillChuNu(raVal, props.pr)),
        logNuCav: Math.log10(macGregorEmeryNuW(raVal, props.pr, hwRatio))
      });
    }

    return {
      tfC: tfC, dT: dT, props: props,
      GrH: GrH, RaH: RaH, NuCC: NuCC, hCC: hCC, turbulent: RaH >= 1e9,
      sBcrMm: sBcrMm, activeFin: activeFin, optFin: optFin,
      finSweep: finSweep, sMaxPlot: sMaxPlot,
      RaW: RaW, hwRatio: hwRatio, NuCav: NuCav, hCav: hCav,
      nuCurve: nuCurve,
      rSinkKw: dT / Math.max(1e-6, activeFin.qTot)
    };
  }

  function drawCanvas(p, res) {
    var cv = $("#nc-cv");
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

    // Left Panel: Log-Log Nu(Ra) Curve
    var lL = 46, lR = split - 18, lT = 30, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var X1 = function (logR) { return lL + ((logR - 2.0) / 10.0) * lW; };
    var Y1 = function (logN) { return lT + (1.0 - Math.max(0, Math.min(3.4, logN)) / 3.4) * lH; };

    ctx.font = "11px monospace";
    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Log₁₀ Nu vs Log₁₀ Ra Regime Map", lL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    [0, 1, 2, 3].forEach(function (ln) {
      var yy = Y1(ln);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText("10^" + ln, lL - 5, yy + 3);
    });
    [2, 4, 6, 8, 10, 12].forEach(function (lr) {
      var xx = X1(lr);
      ctx.beginPath(); ctx.moveTo(xx, lT); ctx.lineTo(xx, lB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText("1e" + lr, xx, lB + 15);
    });

    // Critical Rayleigh transition Ra_crit = 10^9
    var xCrit = X1(9.0);
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.8)";
    ctx.beginPath(); ctx.moveTo(xCrit, lT); ctx.lineTo(xCrit, lB); ctx.stroke();
    ctx.fillStyle = "#fca5a5";
    ctx.textAlign = "right";
    ctx.fillText("Ra_c=10⁹", xCrit - 3, lT + 13);
    ctx.restore();

    function plotLog(key, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      res.nuCurve.forEach(function (pt, idx) {
        var px = X1(pt.logRa), py = Y1(pt[key]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    plotLog("logNuCav", "#a78bfa", 1.8, [4, 3]);
    plotLog("logNuCC", "#f4be57", 2.4, null);

    // Plot operating plate point
    var opLogRa = Math.max(2.0, Math.min(12.0, Math.log10(res.RaH)));
    var opLogNu = Math.log10(res.NuCC);
    ctx.fillStyle = "#6ee7b7";
    ctx.beginPath(); ctx.arc(X1(opLogRa), Y1(opLogNu), 5, 0, Math.PI * 2); ctx.fill();

    // Right Panel: Fin-Array Total Heat Dissipation Q(S) [W] vs Spacing S [mm]
    var rL = split + 46, rR = W - 16, rT = 30, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var qMax = Math.max(10.0, Math.ceil(res.optFin.qTot * 1.18));
    var X2 = function (smm) { return rL + ((smm - 1.5) / (res.sMaxPlot - 1.5)) * rW; };
    var Y2 = function (qv) { return rT + (1.0 - Math.min(qMax, qv) / qMax) * rH; };

    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Fin-Array Q(S) vs Elenbaas Spacing (mm)", rL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var iq = 0; iq <= 4; iq++) {
      var qv = (qMax * iq) / 4;
      var yy2 = Y2(qv);
      ctx.beginPath(); ctx.moveTo(rL, yy2); ctx.lineTo(rR, yy2); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(qv.toFixed(0) + "W", rL - 5, yy2 + 3);
    }
    for (var is = 0; is <= 4; is++) {
      var sv = 1.5 + (res.sMaxPlot - 1.5) * (is / 4);
      var xx2 = X2(sv);
      ctx.beginPath(); ctx.moveTo(xx2, rT); ctx.lineTo(xx2, rB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(sv.toFixed(1), xx2, rB + 15);
    }

    // Ideal thin-fin BCR vertical optimum line
    if (res.sBcrMm >= 1.5 && res.sBcrMm <= res.sMaxPlot) {
      var xBcr = X2(res.sBcrMm);
      ctx.save();
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = "rgba(110,231,183,0.8)";
      ctx.beginPath(); ctx.moveTo(xBcr, rT); ctx.lineTo(xBcr, rB); ctx.stroke();
      ctx.fillStyle = "#6ee7b7";
      ctx.textAlign = res.sBcrMm > 0.65 * res.sMaxPlot ? "right" : "left";
      ctx.fillText("S_BCR=" + res.sBcrMm.toFixed(1) + "mm", xBcr + (res.sBcrMm > 0.65 * res.sMaxPlot ? -3 : 3), rT + 13);
      ctx.restore();
    }

    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    res.finSweep.forEach(function (pt, idx) {
      var px = X2(pt.sMm), py = Y2(pt.qTot);
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();

    // Active fin spacing marker
    ctx.fillStyle = "#f87171";
    ctx.beginPath(); ctx.arc(X2(Math.min(res.sMaxPlot, p.fin_s_mm)), Y2(res.activeFin.qTot), 5, 0, Math.PI * 2); ctx.fill();
    // True finite-thickness optimum marker
    ctx.fillStyle = "#6ee7b7";
    ctx.beginPath(); ctx.arc(X2(res.optFin.sMm), Y2(res.optFin.qTot), 5, 0, Math.PI * 2); ctx.fill();
  }

  function buildLatex(p, res) {
    return [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{Natural Convection \\& Elenbaas Fin-Array Summary ($T_w=" + p.tw.toFixed(0) + "^\\circ$C, $T_\\infty=" + p.tinf.toFixed(0) + "^\\circ$C, " + res.props.name + ")}",
      "\\begin{tabular}{lll}",
      "\\toprule",
      "Correlation / Metric & Value & Regime / Parameter \\\\",
      "\\midrule",
      "Vertical Plate (Churchill--Chu) & $\\overline{\\mathrm{Nu}}_H = " + res.NuCC.toFixed(2) + "$ ($h=" + res.hCC.toFixed(2) + "$~W\\,m$^{-2}$K$^{-1}$) & $\\mathrm{Ra}_H=" + res.RaH.toExponential(2) + "$ (" + (res.turbulent ? "Turbulent" : "Laminar") + ") \\\\",
      "Fin Array (Elenbaas, $S=" + p.fin_s_mm.toFixed(1) + "$~mm) & $Q = " + res.activeFin.qTot.toFixed(1) + "$~W ($R_{\\mathrm{th}}=" + res.rSinkKw.toFixed(3) + "$~K/W) & $\\eta_f=" + (res.activeFin.etaF * 100).toFixed(1) + "\\%$ ($N_{\\mathrm{ch}}=" + res.activeFin.nFins.toFixed(1) + "$) \\\\",
      "Optimal Spacing ($S_{\\mathrm{opt}}$ vs $S_{\\mathrm{BCR}}$) & " + res.optFin.sMm.toFixed(2) + "~mm vs " + res.sBcrMm.toFixed(2) + "~mm & $Q_{\\max}=" + res.optFin.qTot.toFixed(1) + "$~W \\\\",
      "Fluid Cavity (MacGregor--Emery) & $\\overline{\\mathrm{Nu}}_W = " + res.NuCav.toFixed(2) + "$ ($h=" + res.hCav.toFixed(2) + "$~W\\,m$^{-2}$K$^{-1}$) & $\\mathrm{Ra}_W=" + res.RaW.toExponential(2) + "$, $H/W=" + res.hwRatio.toFixed(1) + "$ \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
  }

  async function updateCert(p, res) {
    var payload = {
      schema: "periastra.workbench.natural_convection_ra.v1",
      inputs: p,
      results: {
        fluid: res.props.name,
        t_film_c: Number(res.tfC.toFixed(2)),
        prandtl: Number(res.props.pr.toFixed(4)),
        ra_plate: Number(res.RaH.toExponential(4)),
        nu_churchill_chu: Number(res.NuCC.toFixed(3)),
        h_churchill_chu_w_m2k: Number(res.hCC.toFixed(3)),
        q_fin_array_w: Number(res.activeFin.qTot.toFixed(2)),
        eta_fin_pct: Number((res.activeFin.etaF * 100).toFixed(2)),
        s_opt_finite_mm: Number(res.optFin.sMm.toFixed(2)),
        s_opt_bcr_thin_mm: Number(res.sBcrMm.toFixed(2)),
        q_max_w: Number(res.optFin.qTot.toFixed(2)),
        nu_cavity: Number(res.NuCav.toFixed(3))
      }
    };
    var canon = JSON.stringify(payload);
    var sha = "unavailable-non-https";
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      sha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var el = $("#nc-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Verification Certificate: " + sha;
    lastCert = Object.assign({}, payload, { sha256: sha });
  }

  function render() {
    var p = readParams();
    var res = solveAll(p);

    var pill = $("#nc-status-pill");
    if (pill) {
      if (res.turbulent) {
        pill.className = "of-pill is-warn";
        pill.textContent = "TURBULENT NATURAL CONVECTION (Ra_H = " + res.RaH.toExponential(2) + " ≥ 10⁹) · FIN S_opt = " + res.optFin.sMm.toFixed(1) + " mm";
      } else {
        pill.className = "of-pill is-ok";
        pill.textContent = "LAMINAR BOUNDARY LAYER (Ra_H = " + res.RaH.toExponential(2) + " < 10⁹) · FIN S_opt = " + res.optFin.sMm.toFixed(1) + " mm";
      }
    }

    $("#nc-out-cc").textContent = "Nu=" + res.NuCC.toFixed(1) + " (" + res.hCC.toFixed(2) + " W/m²K)";
    $("#nc-out-qfin").textContent = res.activeFin.qTot.toFixed(1) + " W (" + res.rSinkKw.toFixed(3) + " K/W)";
    $("#nc-out-sopt").textContent = res.optFin.sMm.toFixed(2) + " mm (BCR " + res.sBcrMm.toFixed(2) + " mm)";
    $("#nc-out-eta").textContent = (res.activeFin.etaF * 100).toFixed(1) + "% · " + res.activeFin.nFins.toFixed(1) + " channels";
    $("#nc-out-cav").textContent = "Nu_W=" + res.NuCav.toFixed(2) + " (" + res.hCav.toFixed(2) + " W/m²K)";
    $("#nc-out-fluid").textContent = "Pr=" + res.props.pr.toFixed(3) + " · ρ=" + res.props.rho.toFixed(2) + " kg/m³";

    var texEl = $("#nc-latex");
    if (texEl) texEl.textContent = buildLatex(p, res);

    drawCanvas(p, res);
    updateCert(p, res);
    root._last = { p: p, res: res };
  }

  $$("[data-nc-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-nc-preset");
      if (!PRESETS[k]) return;
      $$("[data-nc-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[k]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#nc-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#nc-share-url");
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

  var copyTexBtn = $("#nc-copy-latex");
  if (copyTexBtn) {
    copyTexBtn.addEventListener("click", function () {
      var txt = $("#nc-latex") ? $("#nc-latex").textContent : "";
      if (window.PeriastraCopy) window.PeriastraCopy(txt, copyTexBtn, "LaTeX Table Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  var csvBtn = $("#nc-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._last) return;
      var lines = ["fin_spacing_mm,ra_s,nu_s,h_w_m2k,eta_fin,n_channels,q_total_w"];
      root._last.res.finSweep.forEach(function (pt) {
        lines.push([
          pt.sMm.toFixed(3), pt.RaS.toExponential(4), pt.NuS.toFixed(4),
          pt.hS.toFixed(3), pt.etaF.toFixed(4), pt.nFins.toFixed(2), pt.qTot.toFixed(3)
        ].join(","));
      });
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-elenbaas-fin-sweep.csv";
      a.click();
    });
  }

  var jsonBtn = $("#nc-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-natural-convection-certificate.json";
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
