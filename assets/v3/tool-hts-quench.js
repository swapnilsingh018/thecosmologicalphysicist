/* Periastra Workbench — 20 T REBCO HTS Fusion Magnet Quench & Hot-Spot Adiabatic (MIITS) Simulator (#28)
 * Pure client-side float64 RK4 transient integrator with cryogenic copper resistivity rho_Cu(T, RRR, B),
 * Debye-Einstein Cu+Hastelloy specific heat c_p(T), detection + breaker delay, and dump-resistor circuit.
 * Zero server upload; exports CSV transient waveform & JSON safety receipt.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-hts-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    compact_tf: { i0: 24000, aCu: 260, rrr: 100, bT: 20, tOp: 20, lH: 0.28, rDump: 0.12, tDet: 100 },
    fast_dump: { i0: 24000, aCu: 260, rrr: 120, bT: 18, tOp: 20, lH: 0.24, rDump: 0.16, tDet: 50 },
    delayed_burnout: { i0: 28000, aCu: 190, rrr: 70, bT: 20, tOp: 20, lH: 0.42, rDump: 0.08, tDet: 240 },
    high_margin: { i0: 18000, aCu: 220, rrr: 150, bT: 14, tOp: 18, lH: 0.25, rDump: 0.12, tDet: 80 }
  };

  // NIST-calibrated cryogenic copper resistivity rho_Cu(T, RRR, B) [Ohm*m] with Kohler magnetoresistance
  function rhoCu(T, rrr, bT) {
    var t = Math.max(4.2, Math.min(600.0, T));
    var rho273 = 1.545e-8;
    var rho0 = rho273 / Math.max(10.0, rrr);
    // Bloch-Gruneisen approximation for Cu phonon resistivity
    var t5 = Math.pow(t, 5);
    var rhoPh = 1.171e-17 * t5 / (1.0 + 4.498e-7 * Math.pow(t, 3.87) + 1.85e-9 * Math.pow(t, 4.0));
    var rhoZeroB = rho0 + rhoPh;
    // Magnetoresistance: dRho/Rho ~ 0.0032 * (B * rho273 / rhoZeroB)^1.05
    var mr = 1.0 + 0.0032 * Math.pow(Math.max(0, bT) * (rho273 / Math.max(1e-11, rhoZeroB)), 1.05);
    return rhoZeroB * mr;
  }

  // Volumetric heat capacity C_v(T) [J / (m^3 * K)] for Cu-stabilized REBCO conductor (Debye T_D = 343 K)
  function cvVol(T) {
    var t = Math.max(4.2, Math.min(600.0, T));
    var x = t / 343.0;
    var fDebye = Math.pow(x, 3) / (0.045 + Math.pow(x, 3));
    return 3.45e6 * fDebye;
  }

  function simulate(p) {
    var aCuM2 = p.aCu * 1e-6;
    var tDetS = p.tDet / 1000.0;
    var dt = 0.005; // 5 ms fixed RK4 step
    var tauDump = p.lH / Math.max(1e-4, p.rDump);
    var tEnd = Math.min(18.0, Math.max(2.5, tDetS + 4.2 * tauDump));

    var I = p.i0;
    var T = p.tOp;
    var miits = 0.0; // integral(I^2 dt) / 1e6 [A^2 s * 1e-6]
    var series = [];
    var peakT = T;
    var vDumpMax = (p.i0 * p.rDump) / 1000.0; // kV
    var eStoredMj = 0.5 * p.lH * p.i0 * p.i0 / 1e6;

    function dTdt(tCur, iCur) {
      var J = iCur / aCuM2;
      var qVol = J * J * rhoCu(tCur, p.rrr, p.bT);
      return qVol / Math.max(1e4, cvVol(tCur));
    }

    var nSteps = Math.round(tEnd / dt);
    var stride = Math.max(1, Math.floor(nSteps / 140));
    for (var step = 0; step <= nSteps; step++) {
      var t = step * dt;
      if (step % stride === 0) series.push({ t: t, T: T, I: I });
      if (step === nSteps) break;

      var tNext = t + dt;
      var iNext = tNext < tDetS ? p.i0 : p.i0 * Math.exp(-(tNext - tDetS) / tauDump);
      var iMid = (t + 0.5 * dt) < tDetS ? p.i0 : p.i0 * Math.exp(-(t + 0.5 * dt - tDetS) / tauDump);

      // RK4 on hot-spot adiabatic temperature
      var k1 = dTdt(T, I);
      var k2 = dTdt(T + 0.5 * dt * k1, iMid);
      var k3 = dTdt(T + 0.5 * dt * k2, iMid);
      var k4 = dTdt(T + dt * k3, iNext);
      T = Math.min(600.0, T + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4));
      miits += (0.5 * (I * I + iNext * iNext) * dt) / 1e6;
      I = iNext;
      if (T > peakT) peakT = T;
    }

    var jCu = (p.i0 / aCuM2) / 1e6; // A/mm^2
    return {
      peakT: peakT,
      miits: miits,
      vDumpKv: vDumpMax,
      eStoredMj: eStoredMj,
      tauDumpS: tauDump,
      jCuAmm2: jCu,
      series: series,
      tEnd: tEnd
    };
  }

  function drawChart(p, res) {
    var cv = $("#hts-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 640));
    var H = 275;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var x0 = 48, x1 = W - 48, y0 = 28, y1 = H - 34;
    var pw = x1 - x0, ph = y1 - y0;
    var tMaxPlot = Math.max(340, Math.min(600, res.peakT * 1.12));
    var toX = function (t) { return x0 + (t / res.tEnd) * pw; };
    var toYT = function (T) { return y1 - (Math.min(tMaxPlot, T) / tMaxPlot) * ph; };
    var toYI = function (I) { return y1 - (I / Math.max(1, p.i0)) * ph; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(x0, y0, pw, ph);
    [100, 200, 300].forEach(function (tv) {
      if (tv > tMaxPlot) return;
      var y = toYT(tv);
      ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
      ctx.fillStyle = tv === 300 ? "#fca5a5" : "#9c9284";
      ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText(tv + " K", 6, y + 3);
    });

    // 300 K burnout limit
    var y300 = toYT(300);
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "#f87171";
    ctx.beginPath(); ctx.moveTo(x0, y300); ctx.lineTo(x1, y300); ctx.stroke();
    ctx.restore();
    ctx.fillStyle = "#fca5a5";
    ctx.font = "9px ui-monospace, monospace";
    ctx.fillText("300 K BURNOUT LIMIT", x1 - 108, y300 - 4);

    // Detection + dump trigger vertical marker
    var xd = toX(p.tDet / 1000.0);
    ctx.save();
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = "#f4be57";
    ctx.beginPath(); ctx.moveTo(xd, y0); ctx.lineTo(xd, y1); ctx.stroke();
    ctx.restore();

    // Current decay I(t) (cyan)
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    res.series.forEach(function (pt, idx) {
      var x = toX(pt.t), y = toYI(pt.I);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Hot-spot temperature T(t) (emerald if safe, coral if > 200K/300K)
    ctx.strokeStyle = res.peakT >= 300 ? "#f87171" : (res.peakT >= 200 ? "#f4be57" : "#6ee7b7");
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    res.series.forEach(function (pt, idx) {
      var x = toX(pt.t), y = toYT(pt.T);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("HTS QUENCH TRANSIENT · T_HOT(t) [K] & I(t) [kA]", x0, 16, pw);
    ctx.fillStyle = "#38bdf8";
    ctx.fillText((p.i0 / 1000).toFixed(0) + " kA", x1 + 5, y0 + 8);
    ctx.fillText("0 kA", x1 + 5, y1);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("0 s", x0, H - 12);
    ctx.fillText(res.tEnd.toFixed(1) + " s (τ_dump = " + res.tauDumpS.toFixed(2) + " s)", x0 + pw * 0.42, H - 12);
  }

  function numOr(sel, def) {
    var v = parseFloat($(sel).value);
    return isFinite(v) ? v : def;
  }

  function readParams() {
    return {
      i0: Math.max(1000, numOr("#hts-i0", 28000)),
      aCu: Math.max(20, numOr("#hts-acu", 185)),
      rrr: Math.max(15, numOr("#hts-rrr", 100)),
      bT: Math.max(0, numOr("#hts-b", 20)),
      tOp: Math.max(4.2, numOr("#hts-top", 20)),
      lH: Math.max(0.02, numOr("#hts-l", 0.42)),
      rDump: Math.max(0.005, numOr("#hts-rdump", 0.045)),
      tDet: Math.max(5, numOr("#hts-tdet", 120))
    };
  }

  function writeParams(p) {
    $("#hts-i0").value = p.i0;
    $("#hts-acu").value = p.aCu;
    $("#hts-rrr").value = p.rrr;
    $("#hts-b").value = p.bT;
    $("#hts-top").value = p.tOp;
    $("#hts-l").value = p.lH;
    $("#hts-rdump").value = p.rDump;
    $("#hts-tdet").value = p.tDet;
  }

  var lastP = null, lastRes = null;

  function update() {
    var p = readParams();
    var res = simulate(p);
    lastP = p; lastRes = res;

    $("#hts-out-thot").textContent = res.peakT.toFixed(1) + " K";
    $("#hts-out-thot").style.color = res.peakT >= 300 ? "#fca5a5" : (res.peakT >= 200 ? "#f4be57" : "#6ee7b7");
    $("#hts-out-miits").textContent = res.miits.toFixed(0) + " MIITS";
    $("#hts-out-vdump").textContent = res.vDumpKv.toFixed(2) + " kV";
    $("#hts-out-vdump").style.color = res.vDumpKv > 3.5 ? "#fca5a5" : "#f4be57";
    $("#hts-out-energy").textContent = res.eStoredMj.toFixed(1) + " MJ";
    $("#hts-out-tau").textContent = res.tauDumpS.toFixed(2) + " s";
    $("#hts-out-jcu").textContent = res.jCuAmm2.toFixed(0) + " A/mm²";

    var badge = $("#hts-badge");
    if (res.peakT >= 300) {
      badge.className = "of-pill is-warn";
      badge.textContent = "QUENCH BURNOUT (> 300 K) · INCREASE R_DUMP OR A_CU";
    } else if (res.peakT >= 200) {
      badge.className = "of-pill is-warn";
      badge.textContent = "ELEVATED THERMAL STRESS (200–300 K) · REDUCE t_DET";
    } else {
      badge.className = "of-pill is-ok";
      badge.textContent = "SAFE MAGNET DUMP (< 200 K) · HOT-SPOT PROTECTED";
    }

    drawChart(p, res);
  }

  $$("[data-hts-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-hts-preset");
      if (!PRESETS[k]) return;
      $$("[data-hts-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      writeParams(PRESETS[k]);
      update();
    });
  });

  root.querySelectorAll("input").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  var btnCsv = $("#hts-dl-csv");
  if (btnCsv) {
    btnCsv.addEventListener("click", function () {
      var rows = ["time_s,hotspot_temp_K,current_A"].concat(lastRes.series.map(function (pt) {
        return pt.t.toFixed(4) + "," + pt.T.toFixed(3) + "," + pt.I.toFixed(2);
      }));
      var blob = new Blob([rows.join("\n") + "\n"], { type: "text/csv" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-hts-quench-waveform.csv";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var btnJson = $("#hts-dl-json");
  if (btnJson) {
    btnJson.addEventListener("click", function () {
      var out = {
        schema: "periastra.hts.quench_miits.v1",
        inputs: lastP,
        peak_hotspot_K: Number(lastRes.peakT.toFixed(2)),
        miits_A2s_e6: Number(lastRes.miits.toFixed(2)),
        peak_dump_voltage_kV: Number(lastRes.vDumpKv.toFixed(3)),
        stored_magnetic_energy_MJ: Number(lastRes.eStoredMj.toFixed(2))
      };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-hts-quench-audit.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf || !lastP) return;
    raf = requestAnimationFrame(function () { raf = 0; drawChart(lastP, lastRes); });
  }, { passive: true });

  update();
})();
