/* Periastra Workbench — Brazed-Plate CDU Heat Exchanger ε–NTU & Fouling Margin Solver
 * Pure client-side float64 counter-flow heat transfer solver (Kays & London / Incropera).
 * Computes exact ε(NTU, Cr), LMTD identity closure, clean vs. fouled U(R_f), axial temperature
 * distributions T_h(ξ) & T_c(ξ), fouling sensitivity curve, publication LaTeX booktabs table,
 * CSV profile export, shareable URL state, and WebCrypto SHA-256 verification certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-hx-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var FLUIDS = {
    pg25: {
      name: "PG25 (25% Propylene Glycol)",
      rho: function (T) { return 1025.0 - 0.45 * (T - 20.0); },
      cp: function (T) { return 3920.0 + 2.4 * (T - 20.0); }
    },
    water: {
      name: "Treated DI Water",
      rho: function (T) { return 1000.0 - 0.32 * (T - 20.0); },
      cp: function (T) { return 4182.0 + 0.5 * (T - 20.0); }
    },
    pg35: {
      name: "PG35 (35% Propylene Glycol)",
      rho: function (T) { return 1034.0 - 0.52 * (T - 20.0); },
      cp: function (T) { return 3760.0 + 2.9 * (T - 20.0); }
    }
  };

  var PRESETS = {
    cdu_1350: {
      fluid_h: "pg25", fluid_c: "water", th_in: 42.0, tc_in: 25.0,
      vh_lpm: 1800, vc_lpm: 2100, area: 48.0, hh: 10500, hc: 13500,
      tp_mm: 0.40, rf_e4: 0.50, t_limit: 32.0
    },
    cdu_2000_clean: {
      fluid_h: "pg25", fluid_c: "water", th_in: 45.0, tc_in: 26.0,
      vh_lpm: 2550, vc_lpm: 3000, area: 72.0, hh: 11200, hc: 14200,
      tp_mm: 0.40, rf_e4: 0.20, t_limit: 33.0
    },
    cdu_biofouled: {
      fluid_h: "pg25", fluid_c: "water", th_in: 43.0, tc_in: 27.0,
      vh_lpm: 1750, vc_lpm: 2000, area: 46.0, hh: 10000, hc: 12800,
      tp_mm: 0.45, rf_e4: 1.85, t_limit: 32.0
    },
    cdu_water_tight: {
      fluid_h: "water", fluid_c: "water", th_in: 40.0, tc_in: 28.0,
      vh_lpm: 1600, vc_lpm: 1850, area: 64.0, hh: 14000, hc: 14500,
      tp_mm: 0.35, rf_e4: 0.35, t_limit: 31.5
    }
  };

  var FIELDS = ["fluid_h", "fluid_c", "th_in", "tc_in", "vh_lpm", "vc_lpm", "area", "hh", "hc", "tp_mm", "rf_e4", "t_limit"];
  var lastCert = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#hx-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var th = getN("th_in", 42.0, 20.0, 75.0);
    var tc = getN("tc_in", 25.0, 5.0, Math.min(60.0, th - 1.5));
    return {
      fluid_h: $("#hx-fluid_h").value in FLUIDS ? $("#hx-fluid_h").value : "pg25",
      fluid_c: $("#hx-fluid_c").value in FLUIDS ? $("#hx-fluid_c").value : "water",
      th_in: th,
      tc_in: tc,
      vh_lpm: getN("vh_lpm", 1800, 100, 12000),
      vc_lpm: getN("vc_lpm", 2100, 100, 15000),
      area: getN("area", 48.0, 2.0, 500.0),
      hh: getN("hh", 10500, 1000, 35000),
      hc: getN("hc", 13500, 1000, 35000),
      tp_mm: getN("tp_mm", 0.40, 0.20, 2.0),
      rf_e4: getN("rf_e4", 0.50, 0.0, 4.0),
      t_limit: getN("t_limit", 32.0, 18.0, 50.0)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#hx-" + k);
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

  function solvePoint(p, rfOverride) {
    var flH = FLUIDS[p.fluid_h];
    var flC = FLUIDS[p.fluid_c];
    var tMeanH = p.th_in - 0.25 * (p.th_in - p.tc_in);
    var tMeanC = p.tc_in + 0.25 * (p.th_in - p.tc_in);
    var rhoH = flH.rho(tMeanH), cpH = flH.cp(tMeanH);
    var rhoC = flC.rho(tMeanC), cpC = flC.cp(tMeanC);

    var Ch = rhoH * (p.vh_lpm / 60000.0) * cpH;
    var Cc = rhoC * (p.vc_lpm / 60000.0) * cpC;
    var Cmin = Math.min(Ch, Cc);
    var Cmax = Math.max(Ch, Cc);
    var Cr = Cmin / Cmax;

    var kWall = 16.2; // AISI 316L stainless steel thermal conductivity [W/(m K)]
    var rClean = 1.0 / p.hh + (p.tp_mm * 1e-3) / kWall + 1.0 / p.hc;
    var Uclean = 1.0 / rClean;
    var rf = rfOverride !== undefined ? rfOverride : (p.rf_e4 * 1e-4);
    var Ufoul = 1.0 / (rClean + rf);

    var ntu = (Ufoul * p.area) / Cmin;
    var eps;
    if (Math.abs(1.0 - Cr) < 1e-7) {
      eps = ntu / (1.0 + ntu);
    } else {
      var ex = Math.exp(-ntu * (1.0 - Cr));
      eps = (1.0 - ex) / (1.0 - Cr * ex);
    }

    var Qw = eps * Cmin * (p.th_in - p.tc_in);
    var thOut = p.th_in - Qw / Ch;
    var tcOut = p.tc_in + Qw / Cc;
    var dT1 = p.th_in - tcOut;
    var dT2 = thOut - p.tc_in;
    var lmtd = Math.abs(dT1 - dT2) < 1e-7 ? dT1 : (dT1 - dT2) / Math.log(dT1 / dT2);
    var Qlmtd = Ufoul * p.area * lmtd;
    var lmtdRelErr = Math.abs(Qw - Qlmtd) / Math.max(1e-9, Qw);

    var a = Ufoul * p.area * (1.0 / Ch - 1.0 / Cc);
    var profile = [];
    for (var i = 0; i <= 40; i++) {
      var xi = i / 40.0;
      var thX, tcX;
      if (Math.abs(a) < 1e-7) {
        thX = p.th_in - (Qw / Ch) * xi;
        tcX = tcOut - (Qw / Cc) * xi;
      } else {
        var dTx = dT1 * Math.exp(-a * xi);
        thX = p.th_in - ((1.0 / Ch) / (1.0 / Ch - 1.0 / Cc)) * (dT1 - dTx);
        tcX = thX - dTx;
      }
      profile.push({ xi: xi, th: thX, tc: tcX });
    }

    return {
      Ch: Ch, Cc: Cc, Cmin: Cmin, Cr: Cr,
      Uclean: Uclean, Ufoul: Ufoul, rf: rf,
      ntu: ntu, eps: eps, Qkw: Qw / 1e3,
      thOut: thOut, tcOut: tcOut,
      approach: dT2, lmtd: lmtd, lmtdRelErr: lmtdRelErr,
      cleanMarginPct: ((Uclean / Ufoul) - 1.0) * 100.0,
      profile: profile
    };
  }

  function drawCanvas(p, res, cleanRes, sweep) {
    var cv = $("#hx-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(320, (cv.parentElement.clientWidth || 680) - 12);
    var H = 275;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    cv.style.height = H + "px";
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var split = Math.round(W * 0.50);
    // Left panel: Axial counter-flow temperature distribution T(ξ)
    var lL = 46, lR = split - 18, lT = 30, lB = H - 34;
    var lW = lR - lL, lH = lB - lT;
    var tMin = Math.floor(Math.min(p.tc_in, res.thOut) - 2);
    var tMax = Math.ceil(Math.max(p.th_in, p.t_limit) + 2);
    var X1 = function (xi) { return lL + xi * lW; };
    var Y1 = function (T) { return lT + (1 - (T - tMin) / Math.max(1, tMax - tMin)) * lH; };

    ctx.font = "11px monospace";
    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Counter-Flow Axial Profile T(x/L)", lL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.lineWidth = 1;
    ctx.fillStyle = "#9c9284";
    for (var k = 0; k <= 4; k++) {
      var tv = tMin + (tMax - tMin) * k / 4;
      var yy = Y1(tv);
      ctx.beginPath(); ctx.moveTo(lL, yy); ctx.lineTo(lR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(tv.toFixed(0) + "°C", lL - 5, yy + 3);
    }
    for (var gx = 0; gx <= 4; gx++) {
      var xx = X1(gx / 4);
      ctx.beginPath(); ctx.moveTo(xx, lT); ctx.lineTo(xx, lB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText((gx * 0.25).toFixed(2), xx, lB + 15);
    }

    function drawCurve(arr, key, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      arr.forEach(function (pt, idx) {
        var px = X1(pt.xi), py = Y1(pt[key]);
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    drawCurve(cleanRes.profile, "th", "rgba(244,190,87,0.42)", 1.5, [4, 3]);
    drawCurve(cleanRes.profile, "tc", "rgba(110,231,183,0.42)", 1.5, [4, 3]);
    drawCurve(res.profile, "th", "#f4be57", 2.4, null);
    drawCurve(res.profile, "tc", "#6ee7b7", 2.2, null);

    // Right panel: Fouling degradation T_h,out(R_f)
    var rL = split + 46, rR = W - 16, rT = 30, rB = H - 34;
    var rW = rR - rL, rH = rB - rT;
    var rfMax = 3.0;
    var sMin = Math.floor(Math.min(cleanRes.thOut, p.tc_in + 2) - 1);
    var sMax = Math.ceil(Math.max(sweep[sweep.length - 1].thOut, p.t_limit + 2) + 1);
    var X2 = function (rf) { return rL + (rf / rfMax) * rW; };
    var Y2 = function (T) { return rT + (1 - (T - sMin) / Math.max(1, sMax - sMin)) * rH; };

    ctx.fillStyle = "#d49b54";
    ctx.textAlign = "left";
    ctx.fillText("Fouling Degradation T_h,out vs R_f (×10⁻⁴)", rL, 16);

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.fillStyle = "#9c9284";
    for (var j = 0; j <= 4; j++) {
      var tv2 = sMin + (sMax - sMin) * j / 4;
      var yy2 = Y2(tv2);
      ctx.beginPath(); ctx.moveTo(rL, yy2); ctx.lineTo(rR, yy2); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(tv2.toFixed(1) + "°C", rL - 5, yy2 + 3);
    }
    for (var rfv = 0; rfv <= 3; rfv += 1) {
      var xx2 = X2(rfv);
      ctx.beginPath(); ctx.moveTo(xx2, rT); ctx.lineTo(xx2, rB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(rfv.toFixed(1), xx2, rB + 15);
    }

    // Secondary supply ceiling line
    var yLim = Y2(p.t_limit);
    if (yLim >= rT && yLim <= rB) {
      ctx.save();
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = "rgba(248,113,113,0.85)";
      ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(rL, yLim); ctx.lineTo(rR, yLim); ctx.stroke();
      ctx.fillStyle = "#fca5a5";
      ctx.textAlign = "right";
      ctx.fillText("Supply Limit " + p.t_limit.toFixed(1) + "°C", rR - 3, yLim - 5);
      ctx.restore();
    }

    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    sweep.forEach(function (pt, idx) {
      var px = X2(pt.rf_e4), py = Y2(pt.thOut);
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();

    // Active operating marker
    var mx = X2(Math.min(rfMax, p.rf_e4));
    var my = Y2(res.thOut);
    ctx.fillStyle = res.thOut <= p.t_limit ? "#6ee7b7" : "#f87171";
    ctx.beginPath(); ctx.arc(mx, my, 5, 0, Math.PI * 2); ctx.fill();
  }

  function buildLatex(p, res) {
    return [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{Counter-Flow Brazed-Plate CDU Heat Exchanger $\\varepsilon$--NTU Summary}",
      "\\begin{tabular}{lll}",
      "\\toprule",
      "Quantity & Value & Basis \\\\",
      "\\midrule",
      "Transferred Duty $Q$ & " + res.Qkw.toFixed(2) + "~kW & $\\varepsilon C_{\\min}(T_{h,\\mathrm{in}}-T_{c,\\mathrm{in}})$ \\\\",
      "Effectiveness $\\varepsilon$ / NTU / $C_r$ & " + (res.eps * 100).toFixed(2) + "\\% / " + res.ntu.toFixed(3) + " / " + res.Cr.toFixed(4) + " & Counter-flow exact \\\\",
      "Overall $U_{\\mathrm{clean}}$ / $U_{\\mathrm{foul}}$ & " + res.Uclean.toFixed(1) + " / " + res.Ufoul.toFixed(1) + "~W\\,m$^{-2}$\\,K$^{-1}$ & $R_f = " + p.rf_e4.toFixed(2) + "\\times 10^{-4}$~m$^2$\\,K\\,W$^{-1}$ \\\\",
      "Secondary Supply $T_{h,\\mathrm{out}}$ & " + res.thOut.toFixed(2) + "~$^\\circ$C & Approach $\\Delta T_{\\mathrm{app}} = " + res.approach.toFixed(2) + "$~K \\\\",
      "Facility Return $T_{c,\\mathrm{out}}$ / LMTD & " + res.tcOut.toFixed(2) + "~$^\\circ$C / " + res.lmtd.toFixed(2) + "~K & $|Q_{\\varepsilon}-Q_{\\mathrm{LMTD}}|/Q = " + res.lmtdRelErr.toExponential(2) + "$ \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
  }

  async function updateCert(p, res) {
    var payload = {
      schema: "periastra.workbench.cdu_hx_ntu.v1",
      inputs: p,
      results: {
        duty_kw: Number(res.Qkw.toFixed(3)),
        effectiveness_pct: Number((res.eps * 100).toFixed(3)),
        ntu: Number(res.ntu.toFixed(4)),
        capacity_ratio: Number(res.Cr.toFixed(5)),
        u_clean_w_m2k: Number(res.Uclean.toFixed(2)),
        u_foul_w_m2k: Number(res.Ufoul.toFixed(2)),
        th_out_c: Number(res.thOut.toFixed(3)),
        tc_out_c: Number(res.tcOut.toFixed(3)),
        approach_k: Number(res.approach.toFixed(3)),
        lmtd_k: Number(res.lmtd.toFixed(3)),
        lmtd_closure_rel_err: Number(res.lmtdRelErr.toExponential(3))
      }
    };
    var canon = JSON.stringify(payload);
    var sha = "unavailable-non-https";
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      sha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var el = $("#hx-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Verification Certificate: " + sha;
    lastCert = Object.assign({}, payload, { sha256: sha });
  }

  function render() {
    var p = readParams();
    var res = solvePoint(p);
    var cleanRes = solvePoint(p, 0.0);
    var sweep = [];
    for (var i = 0; i <= 30; i++) {
      var rfe = i * 0.1;
      var s = solvePoint(p, rfe * 1e-4);
      sweep.push({ rf_e4: rfe, thOut: s.thOut, Qkw: s.Qkw });
    }

    var pill = $("#hx-status-pill");
    if (pill) {
      if (res.thOut <= p.t_limit) {
        pill.className = "of-pill is-ok";
        pill.textContent = "THERMAL ENVELOPE SATISFIED · T_h,out = " + res.thOut.toFixed(2) + "°C ≤ " + p.t_limit.toFixed(1) + "°C";
      } else {
        pill.className = "of-pill is-warn";
        pill.textContent = "APPROACH EXCEEDED · T_h,out = " + res.thOut.toFixed(2) + "°C > " + p.t_limit.toFixed(1) + "°C (INCREASE AREA OR CLEAN PLATES)";
      }
    }

    $("#hx-out-q").textContent = res.Qkw.toFixed(1) + " kW (Clean " + cleanRes.Qkw.toFixed(1) + " kW)";
    $("#hx-out-eps").textContent = (res.eps * 100).toFixed(2) + "% · NTU " + res.ntu.toFixed(2);
    $("#hx-out-thout").textContent = res.thOut.toFixed(2) + " °C (ΔT_app " + res.approach.toFixed(2) + " K)";
    $("#hx-out-u").textContent = res.Ufoul.toFixed(0) + " / " + res.Uclean.toFixed(0) + " W/m²K";
    $("#hx-out-lmtd").textContent = res.lmtd.toFixed(2) + " K · C_r = " + res.Cr.toFixed(3);
    $("#hx-out-err").textContent = res.lmtdRelErr.toExponential(2) + " · +" + res.cleanMarginPct.toFixed(1) + "% fouling R";

    var texEl = $("#hx-latex");
    if (texEl) texEl.textContent = buildLatex(p, res);

    drawCanvas(p, res, cleanRes, sweep);
    updateCert(p, res);
    root._last = { p: p, res: res, cleanRes: cleanRes, sweep: sweep };
  }

  $$("[data-hx-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-hx-preset");
      if (!PRESETS[k]) return;
      $$("[data-hx-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[k]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#hx-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#hx-share-url");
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

  var copyTexBtn = $("#hx-copy-latex");
  if (copyTexBtn) {
    copyTexBtn.addEventListener("click", function () {
      var txt = $("#hx-latex") ? $("#hx-latex").textContent : "";
      if (window.PeriastraCopy) window.PeriastraCopy(txt, copyTexBtn, "LaTeX Table Copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  var csvBtn = $("#hx-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._last) return;
      var lines = ["x_over_L,t_secondary_fouled_c,t_facility_fouled_c,t_secondary_clean_c,t_facility_clean_c"];
      root._last.res.profile.forEach(function (pt, idx) {
        var cp = root._last.cleanRes.profile[idx];
        lines.push([pt.xi.toFixed(4), pt.th.toFixed(3), pt.tc.toFixed(3), cp.th.toFixed(3), cp.tc.toFixed(3)].join(","));
      });
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-cdu-hx-axial-profile.csv";
      a.click();
    });
  }

  var jsonBtn = $("#hx-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-cdu-hx-ntu-certificate.json";
      a.click();
    });
  }

  var rafResize = 0;
  window.addEventListener("resize", function () {
    if (rafResize) return;
    rafResize = window.requestAnimationFrame(function () {
      rafResize = 0;
      if (root._last) drawCanvas(root._last.p, root._last.res, root._last.cleanRes, root._last.sweep);
    });
  }, { passive: true });

  loadFromQuery();
  render();
})();
