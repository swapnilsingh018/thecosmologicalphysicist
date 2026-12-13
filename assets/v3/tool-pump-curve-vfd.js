/* Periastra Workbench — Centrifugal CDU Pump Curve, Affinity-Law VFD & Cavitation NPSH Solver
 * Pure client-side float64 Hydraulic Institute affinity-law solver (zero external CDN, zero upload).
 * Computes exact parallel-pump vs. parabolic system intersection (Q_op, H_op), VFD vs. throttling-valve
 * wire-to-water power across speed ratio n, Magnus–Tetens vapor pressure, Thoma NPSH_r scaling,
 * dual-panel H-Q + Power/NPSH canvas, LaTeX booktabs summary, CSV sweep, URL state & SHA-256 certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-pump-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var FLUIDS = {
    pg25: {
      name: "PG25 (25% Propylene Glycol)",
      rho: function (T) { return 1025.0 - 0.45 * (T - 20.0); },
      pvFactor: 0.91
    },
    water: {
      name: "Treated DI Water",
      rho: function (T) { return 1000.0 - 0.32 * (T - 20.0); },
      pvFactor: 1.00
    },
    pg35: {
      name: "PG35 (35% Propylene Glycol)",
      rho: function (T) { return 1034.0 - 0.52 * (T - 20.0); },
      pvFactor: 0.85
    }
  };

  var PRESETS = {
    cdu_1350_vfd: {
      fluid: "pg25", n_pumps: 2, h0: 46.0, q_bep: 950, h_bep: 32.0,
      eta_bep: 78, speed_pct: 82, q_des: 1800, h_des: 31.5, h_stat: 0.0,
      t_suc: 38.0, p_tank: 150.0, npshr_bep: 2.8, hf_suc: 0.9
    },
    cdu_partload_65: {
      fluid: "pg25", n_pumps: 2, h0: 46.0, q_bep: 950, h_bep: 32.0,
      eta_bep: 78, speed_pct: 65, q_des: 1800, h_des: 31.5, h_stat: 0.0,
      t_suc: 34.0, p_tank: 150.0, npshr_bep: 2.8, hf_suc: 0.9
    },
    n1_failover_single: {
      fluid: "pg25", n_pumps: 1, h0: 46.0, q_bep: 950, h_bep: 32.0,
      eta_bep: 78, speed_pct: 100, q_des: 1800, h_des: 31.5, h_stat: 0.0,
      t_suc: 41.0, p_tank: 145.0, npshr_bep: 2.8, hf_suc: 0.9
    },
    cavitation_warning: {
      fluid: "water", n_pumps: 2, h0: 52.0, q_bep: 1050, h_bep: 35.0,
      eta_bep: 79, speed_pct: 105, q_des: 1950, h_des: 27.0, h_stat: 2.0,
      t_suc: 54.0, p_tank: 103.0, npshr_bep: 5.2, hf_suc: 3.4
    }
  };

  var FIELDS = [
    "fluid", "n_pumps", "h0", "q_bep", "h_bep", "eta_bep",
    "speed_pct", "q_des", "h_des", "h_stat", "t_suc", "p_tank", "npshr_bep", "hf_suc"
  ];
  var G = 9.80665;
  var lastCert = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#pmp-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var h0 = getN("h0", 46.0, 10.0, 120.0);
    var hBep = getN("h_bep", 32.0, 5.0, Math.max(6.0, h0 - 2.0));
    var hDes = getN("h_des", 31.5, 4.0, 120.0);
    var hStat = getN("h_stat", 0.0, 0.0, Math.max(0.0, hDes - 1.0));
    return {
      fluid: $("#pmp-fluid").value in FLUIDS ? $("#pmp-fluid").value : "pg25",
      n_pumps: Math.round(getN("n_pumps", 2, 1, 4)),
      h0: h0,
      q_bep: getN("q_bep", 950, 100, 5000),
      h_bep: hBep,
      eta_bep: getN("eta_bep", 78, 40, 92),
      speed_pct: getN("speed_pct", 82, 35, 110),
      q_des: getN("q_des", 1800, 150, 15000),
      h_des: hDes,
      h_stat: hStat,
      t_suc: getN("t_suc", 38.0, 10.0, 75.0),
      p_tank: getN("p_tank", 150.0, 80.0, 500.0),
      npshr_bep: getN("npshr_bep", 2.8, 0.5, 12.0),
      hf_suc: getN("hf_suc", 0.9, 0.0, 10.0)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#pmp-" + k);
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

  function pumpCoeffs(p) {
    var dh = p.h0 - p.h_bep;
    var b = 0.08 * dh / p.q_bep;
    var c = 0.92 * dh / (p.q_bep * p.q_bep);
    var kSys = (p.h_des - p.h_stat) / (p.q_des * p.q_des);
    return { b: b, c: c, kSys: kSys };
  }

  function pumpHeadSingle(p, co, qSingle, n) {
    return p.h0 * n * n - co.b * n * qSingle - co.c * qSingle * qSingle;
  }

  function pumpEffSingle(p, qSingle, n) {
    var qOpt = Math.max(1e-6, n * p.q_bep);
    var ratio = (qSingle - qOpt) / qOpt;
    var eta = (p.eta_bep / 100.0) * (1.0 - 0.85 * ratio * ratio);
    return Math.max(0.18, Math.min(0.95, eta));
  }

  function solveAtSpeed(p, co, speedPct) {
    var fl = FLUIDS[p.fluid];
    var rho = fl.rho(p.t_suc);
    var m = p.n_pumps;
    var n = speedPct / 100.0;

    var A = co.kSys + co.c / (m * m);
    var B = (co.b * n) / m;
    var rhs = p.h0 * n * n - p.h_stat;

    var qOp = 0.0;
    var hOp = p.h_stat;
    if (rhs > 0.0) {
      var disc = B * B + 4.0 * A * rhs;
      qOp = (-B + Math.sqrt(disc)) / (2.0 * A);
      hOp = p.h_stat + co.kSys * qOp * qOp;
    }

    var qSingle = qOp / m;
    var etaP = pumpEffSingle(p, qSingle, n);
    var etaMotor = 0.95;
    var etaVfd = speedPct >= 99.5 ? 0.985 : 0.965;
    var pHydKw = rho * G * (qOp / 60000.0) * hOp / 1000.0;
    var pVfdKw = qOp > 0.0 ? pHydKw / (etaP * etaMotor * etaVfd) : 0.0;

    // Constant-speed (n=1.0) throttling-valve power for the identical flow Q_op
    var hRatedAtQ = qOp > 0.0 ? Math.max(hOp, pumpHeadSingle(p, co, qSingle, 1.0)) : p.h0;
    var dHValve = Math.max(0.0, hRatedAtQ - hOp);
    var etaPRated = pumpEffSingle(p, qSingle, 1.0);
    var pValveKw = qOp > 0.0 ? (rho * G * (qOp / 60000.0) * hRatedAtQ / 1000.0) / (etaPRated * etaMotor) : 0.0;

    // Cavitation physics (Magnus–Tetens vapor pressure & Thoma NPSH_r scaling)
    var pVapWater = 0.61094 * Math.exp((17.625 * p.t_suc) / (p.t_suc + 243.04));
    var pVap = fl.pvFactor * pVapWater;
    var sucScale = (qSingle / p.q_bep);
    var hfSuc = p.hf_suc * sucScale * sucScale;
    var npshA = (p.p_tank - pVap) * 1000.0 / (rho * G) - hfSuc;
    var npshR = p.npshr_bep * (0.35 * n * n + 0.65 * sucScale * sucScale);
    var npshMargin = npshA - npshR;

    var hpCheck = qOp > 0.0 ? pumpHeadSingle(p, co, qSingle, n) : p.h0 * n * n;
    var closureErr = Math.abs(hpCheck - hOp);

    return {
      speedPct: speedPct,
      n: n,
      rho: rho,
      qOp: qOp,
      qSingle: qSingle,
      hOp: hOp,
      dpKpa: rho * G * hOp / 1000.0,
      hRatedAtQ: hRatedAtQ,
      dHValve: dHValve,
      etaPct: etaP * 100.0,
      bepRatioPct: (qSingle / Math.max(1e-6, n * p.q_bep)) * 100.0,
      pHydKw: pHydKw,
      pVfdKw: pVfdKw,
      pValveKw: pValveKw,
      pSavedKw: Math.max(0.0, pValveKw - pVfdKw),
      annualSavKwh: Math.max(0.0, pValveKw - pVfdKw) * 8760.0,
      pVapKpa: pVap,
      npshA: npshA,
      npshR: npshR,
      npshMargin: npshMargin,
      closureErr: closureErr
    };
  }

  function drawCanvas(p, co, op, op100, sweep) {
    var cv = $("#pmp-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(320, (cv.parentElement.clientWidth || 680) - 12);
    var H = 285;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    cv.style.height = H + "px";
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var split = Math.round(W * 0.52);

    // Left Panel: H-Q Pump & System Curves
    var lL = 46, lR = split - 18, lT = 30, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var qRunout = p.n_pumps * ((-co.b + Math.sqrt(co.b * co.b + 4 * co.c * p.h0)) / (2 * co.c));
    var qMaxPlot = Math.max(qRunout * 1.08, p.q_des * 1.35, op100.qOp * 1.15);
    var hMaxPlot = Math.max(p.h0 * 1.18, op.hRatedAtQ * 1.12);
    var X1 = function (Q) { return lL + (Q / qMaxPlot) * lW; };
    var Y1 = function (Hval) { return lT + (1 - Math.max(0, Math.min(hMaxPlot, Hval)) / hMaxPlot) * lH; };

    ctx.font = "11px monospace";
    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Head-Flow H(Q) Operating Point", lL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var ih = 0; ih <= 4; ih++) {
      var hv = hMaxPlot * ih / 4;
      var yy = Y1(hv);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(hv.toFixed(0) + "m", lL - 5, yy + 3);
    }
    for (var iq = 0; iq <= 4; iq++) {
      var qv = qMaxPlot * iq / 4;
      var xx = X1(qv);
      ctx.beginPath(); ctx.moveTo(xx, lT); ctx.lineTo(xx, lB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(Math.round(qv), xx, lB + 15);
    }

    function plotCurve(fn, maxQ, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      var started = false;
      for (var s = 0; s <= 60; s++) {
        var Q = maxQ * s / 60;
        var val = fn(Q);
        if (val < 0 || val > hMaxPlot * 1.05) continue;
        var px = X1(Q), py = Y1(val);
        if (!started) { ctx.moveTo(px, py); started = true; }
        else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.restore();
    }

    // 100% speed reference curve (dashed)
    plotCurve(function (Q) { return pumpHeadSingle(p, co, Q / p.n_pumps, 1.0); }, qMaxPlot, "rgba(244,190,87,0.42)", 1.5, [4, 3]);
    // System curve
    plotCurve(function (Q) { return p.h_stat + co.kSys * Q * Q; }, qMaxPlot, "#6ee7b7", 2.2, null);
    // Active VFD speed curve
    plotCurve(function (Q) { return pumpHeadSingle(p, co, Q / p.n_pumps, op.n); }, qMaxPlot, "#f4be57", 2.5, null);

    // Valve throttling loss bracket
    if (op.qOp > 0 && op.dHValve > 0.5) {
      var xv = X1(op.qOp);
      ctx.save();
      ctx.setLineDash([3, 3]);
      ctx.strokeStyle = "#f87171";
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(xv, Y1(op.hRatedAtQ)); ctx.lineTo(xv, Y1(op.hOp)); ctx.stroke();
      ctx.restore();
    }

    // Operating point dot
    if (op.qOp > 0) {
      ctx.fillStyle = op.npshMargin >= 0.6 ? "#6ee7b7" : "#f87171";
      ctx.beginPath(); ctx.arc(X1(op.qOp), Y1(op.hOp), 5.5, 0, Math.PI * 2); ctx.fill();
    }

    // Right Panel: Wire Power P_vfd vs P_valve & NPSH Margin across speed ratio
    var rL = split + 46, rR = W - 40, rT = 30, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var sMin = 40, sMax = 110;
    var pMax = Math.max(1.0, Math.ceil(Math.max(op100.pValveKw, sweep[sweep.length - 1].pValveKw) * 1.15));
    var X2 = function (sp) { return rL + ((sp - sMin) / (sMax - sMin)) * rW; };
    var YP = function (pw) { return rT + (1 - Math.min(pMax, pw) / pMax) * rH; };

    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Wire Power (kW) & NPSH Margin vs Speed %", rL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var ip = 0; ip <= 4; ip++) {
      var pv = pMax * ip / 4;
      var yyp = YP(pv);
      ctx.beginPath(); ctx.moveTo(rL, yyp); ctx.lineTo(rR, yyp); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(pv.toFixed(1), rL - 5, yyp + 3);
    }
    [40, 60, 80, 100].forEach(function (spv) {
      var xx2 = X2(spv);
      ctx.beginPath(); ctx.moveTo(xx2, rT); ctx.lineTo(xx2, rB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(spv + "%", xx2, rB + 15);
    });

    function plotSweep(key, color, width, dash, yMap) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      sweep.forEach(function (pt, idx) {
        var px = X2(pt.speedPct), py = yMap(pt[key]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    plotSweep("pValveKw", "#f87171", 1.9, [5, 3], YP);
    plotSweep("pVfdKw", "#f4be57", 2.4, null, YP);

    var nMax = Math.max(8, Math.ceil(Math.max(op.npshA, sweep[0].npshMargin + 4) * 1.2));
    var YN = function (mVal) { return rT + (1 - Math.max(0, Math.min(nMax, mVal)) / nMax) * rH; };
    plotSweep("npshMargin", "#6ee7b7", 1.8, null, YN);

    // Active speed vertical cursor
    var xs = X2(Math.max(sMin, Math.min(sMax, p.speed_pct)));
    ctx.save();
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = "rgba(255,255,255,0.5)";
    ctx.beginPath(); ctx.moveTo(xs, rT); ctx.lineTo(xs, rB); ctx.stroke();
    ctx.restore();

    ctx.fillStyle = "#6ee7b7";
    ctx.textAlign = "left";
    ctx.fillText("NPSH", rR + 4, rT + 10);
  }

  function buildLatex(p, op) {
    return [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{Centrifugal CDU Pump Operating Point, Affinity VFD Power \\& NPSH Summary}",
      "\\begin{tabular}{lll}",
      "\\toprule",
      "Parameter & Value & Engineering Basis \\\\",
      "\\midrule",
      "Operating Flow $Q_{\\mathrm{op}}$ / Head $H_{\\mathrm{op}}$ & " + op.qOp.toFixed(1) + "~LPM / " + op.hOp.toFixed(2) + "~m & " + p.n_pumps + " parallel pump(s), " + p.speed_pct.toFixed(0) + "\\% speed \\\\",
      "Manifold Differential $\\Delta P_{\\mathrm{op}}$ & " + op.dpKpa.toFixed(1) + "~kPa & $\\rho = " + op.rho.toFixed(1) + "$~kg\\,m$^{-3}$ \\\\",
      "VFD Wire Power / Valve Power & " + op.pVfdKw.toFixed(2) + "~kW / " + op.pValveKw.toFixed(2) + "~kW & Savings: " + op.pSavedKw.toFixed(2) + "~kW (" + Math.round(op.annualSavKwh / 1000).toLocaleString() + "~MWh/yr) \\\\",
      "Pump Efficiency $\\eta_p$ (BEP Ratio) & " + op.etaPct.toFixed(1) + "\\% (" + op.bepRatioPct.toFixed(1) + "\\%) & Parabolic BEP affinity scaling \\\\",
      "Cavitation $\\mathrm{NPSH}_a$ / $\\mathrm{NPSH}_r$ & " + op.npshA.toFixed(2) + "~m / " + op.npshR.toFixed(2) + "~m & Margin $\\Delta\\mathrm{NPSH} = " + op.npshMargin.toFixed(2) + "$~m ($p_v=" + op.pVapKpa.toFixed(2) + "$~kPa) \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
  }

  async function updateCert(p, op) {
    var payload = {
      schema: "periastra.workbench.pump_curve_vfd.v1",
      inputs: p,
      results: {
        q_op_lpm: Number(op.qOp.toFixed(2)),
        h_op_m: Number(op.hOp.toFixed(3)),
        dp_op_kpa: Number(op.dpKpa.toFixed(2)),
        p_vfd_kw: Number(op.pVfdKw.toFixed(3)),
        p_valve_kw: Number(op.pValveKw.toFixed(3)),
        p_saved_kw: Number(op.pSavedKw.toFixed(3)),
        eta_pump_pct: Number(op.etaPct.toFixed(2)),
        npsh_a_m: Number(op.npshA.toFixed(3)),
        npsh_r_m: Number(op.npshR.toFixed(3)),
        npsh_margin_m: Number(op.npshMargin.toFixed(3)),
        intersection_closure_m: Number(op.closureErr.toExponential(3))
      }
    };
    var canon = JSON.stringify(payload);
    var sha = "unavailable-non-https";
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      sha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var el = $("#pmp-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Verification Certificate: " + sha;
    lastCert = Object.assign({}, payload, { sha256: sha });
  }

  function render() {
    var p = readParams();
    var co = pumpCoeffs(p);
    var op = solveAtSpeed(p, co, p.speed_pct);
    var op100 = solveAtSpeed(p, co, 100.0);
    var sweep = [];
    for (var sp = 40; sp <= 110; sp += 2) {
      sweep.push(solveAtSpeed(p, co, sp));
    }

    var pill = $("#pmp-status-pill");
    if (pill) {
      if (op.qOp <= 0) {
        pill.className = "of-pill is-warn";
        pill.textContent = "DEAD-HEAD SHUTOFF · H0·n² ≤ H_static (INCREASE SPEED)";
      } else if (op.npshMargin < 0.6) {
        pill.className = "of-pill is-warn";
        pill.textContent = "CAVITATION RISK · NPSH_a − NPSH_r = " + op.npshMargin.toFixed(2) + " m < 0.60 m (HI 9.6.1)";
      } else {
        pill.className = "of-pill is-ok";
        pill.textContent = "HYDRAULIC & NPSH MARGIN CERTIFIED · ΔNPSH = +" + op.npshMargin.toFixed(2) + " m";
      }
    }

    $("#pmp-out-op").textContent = op.qOp.toFixed(0) + " LPM @ " + op.hOp.toFixed(1) + " m (" + op.dpKpa.toFixed(0) + " kPa)";
    $("#pmp-out-pwr").textContent = op.pVfdKw.toFixed(2) + " kW VFD vs " + op.pValveKw.toFixed(2) + " kW Valve";
    $("#pmp-out-sav").textContent = op.pSavedKw.toFixed(2) + " kW · " + (op.annualSavKwh / 1000).toFixed(1) + " MWh/yr";
    $("#pmp-out-eta").textContent = op.etaPct.toFixed(1) + "% · " + op.bepRatioPct.toFixed(0) + "% BEP";
    $("#pmp-out-npsh").textContent = op.npshA.toFixed(2) + " / " + op.npshR.toFixed(2) + " m (Δ " + op.npshMargin.toFixed(2) + " m)";
    $("#pmp-out-err").textContent = op.closureErr.toExponential(2) + " m · p_v = " + op.pVapKpa.toFixed(2) + " kPa";

    var texEl = $("#pmp-latex");
    if (texEl) texEl.textContent = buildLatex(p, op);

    drawCanvas(p, co, op, op100, sweep);
    updateCert(p, op);
    root._last = { p: p, co: co, op: op, op100: op100, sweep: sweep };
  }

  $$("[data-pump-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-pump-preset");
      if (!PRESETS[k]) return;
      $$("[data-pump-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[k]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#pmp-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#pmp-share-url");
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

  var copyTexBtn = $("#pmp-copy-latex");
  if (copyTexBtn) {
    copyTexBtn.addEventListener("click", function () {
      var txt = $("#pmp-latex") ? $("#pmp-latex").textContent : "";
      if (window.PeriastraCopy) window.PeriastraCopy(txt, copyTexBtn, "LaTeX Table Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  var csvBtn = $("#pmp-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._last) return;
      var lines = ["speed_pct,flow_lpm,head_m,dp_kpa,p_vfd_kw,p_valve_kw,eta_pump_pct,npsha_m,npshr_m,npsh_margin_m"];
      root._last.sweep.forEach(function (r) {
        lines.push([
          r.speedPct.toFixed(1), r.qOp.toFixed(2), r.hOp.toFixed(3), r.dpKpa.toFixed(2),
          r.pVfdKw.toFixed(3), r.pValveKw.toFixed(3), r.etaPct.toFixed(2),
          r.npshA.toFixed(3), r.npshR.toFixed(3), r.npshMargin.toFixed(3)
        ].join(","));
      });
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-pump-vfd-affinity-sweep.csv";
      a.click();
    });
  }

  var jsonBtn = $("#pmp-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-pump-vfd-certificate.json";
      a.click();
    });
  }

  var rafResize = 0;
  window.addEventListener("resize", function () {
    if (rafResize) return;
    rafResize = window.requestAnimationFrame(function () {
      rafResize = 0;
      if (root._last) drawCanvas(root._last.p, root._last.co, root._last.op, root._last.op100, root._last.sweep);
    });
  }, { passive: true });

  loadFromQuery();
  render();
})();
