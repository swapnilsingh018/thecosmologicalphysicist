/* Periastra Workbench — EV 21700 4C Fast-Charge ECM & Arrhenius SEI Thermal Runaway Simulator (#29)
 * Pure client-side float64 RK4 ODE solver coupling Equivalent Circuit Model R0(T, SOC),
 * First-Law lumped cell heat balance, and Hatchard/Kim Arrhenius SEI exothermic decomposition.
 * Zero server upload; exports CSV transient waveform & JSON safety receipt.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-ev-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    fast_4c_liquid: { capAh: 5.0, cRate: 4.0, r0mOhm: 22.0, htc: 95, tAmb: 26, soc0: 10, soc1: 80, derate: 1 },
    uncontrolled_5c: { capAh: 5.0, cRate: 5.2, r0mOhm: 28.0, htc: 32, tAmb: 38, soc0: 10, soc1: 85, derate: 0 },
    aged_cell_hot: { capAh: 4.6, cRate: 5.5, r0mOhm: 48.0, htc: 12, tAmb: 48, soc0: 10, soc1: 90, derate: 0 },
    winter_2c: { capAh: 5.0, cRate: 2.0, r0mOhm: 26.0, htc: 70, tAmb: 12, soc0: 15, soc1: 80, derate: 1 }
  };

  function simulate(p) {
    // 21700 cylindrical cell physical constants
    var massKg = 0.069;
    var cpJkgK = 980.0;
    var areaM2 = Math.PI * 0.021 * 0.070 + 2 * Math.PI * 0.0105 * 0.0105; // ~0.00531 m^2
    var capAs = p.capAh * 3600.0;

    // Arrhenius SEI decomposition parameters (Hatchard et al., J. Electrochem. Soc. 2001)
    var hSeiJ = 1650.0; // Total latent SEI exothermic enthalpy [J] scaled to 21700 cell
    var aSei = 1.667e15; // 1/s
    var eaOverR = 16240.0; // K (E_a = 1.35e5 J/mol)

    var dt = 0.05; // 0.05 s RK4 step keeps stiff Arrhenius SEI kinetics enthalpy-conserving
    var maxTsec = 3600;
    var nSteps = Math.round(maxTsec / dt);
    var T = p.tAmb;
    var soc = p.soc0 / 100.0;
    var socTarget = p.soc1 / 100.0;
    var cSei = 0.15; // dimensionless remaining SEI reactant fraction
    var peakT = T;
    var maxRateCmin = 0;
    var chargeTimeMin = null;
    var runawayTriggered = false;
    var series = [];

    function deriv(stT, stSoc, stCsei) {
      var charging = stSoc < socTarget && stT < 150.0;
      var cEff = charging ? p.cRate : 0.0;
      // Optional Periastra thermal derating controller keeps T <= 56 C
      if (charging && p.derate && stT > 48.0) {
        cEff = p.cRate * Math.max(0.28, 1.0 - (stT - 48.0) / 14.0);
      }
      var I = cEff * p.capAh;
      // Temperature-dependent internal resistance R0(T) [Ohm]
      var r0 = (p.r0mOhm * 1e-3) * Math.exp(1250.0 * (1.0 / (stT + 273.15) - 1.0 / 298.15));
      var qJoule = I * I * r0;
      var qCool = p.htc * areaM2 * (stT - p.tAmb);

      // Arrhenius SEI + secondary exothermic cascade above 95 C
      var tK = Math.max(250.0, stT + 273.15);
      var rateSei = aSei * Math.exp(-eaOverR / tK) * Math.max(0.0, stCsei);
      var qSei = hSeiJ * rateSei;
      var qCascade = stT > 95.0 ? 22.0 * Math.exp(Math.min(5.0, (stT - 95.0) / 14.0)) : 0.0;
      return {
        dT: (qJoule + qSei + qCascade - qCool) / (massKg * cpJkgK),
        dSoc: charging ? I / capAs : 0.0,
        dC: -rateSei,
        cEff: cEff,
        qW: qJoule + qSei + qCascade
      };
    }

    for (var k = 0; k <= nSteps; k++) {
      var s = k * dt;
      var k1 = deriv(T, soc, cSei);
      var dTmin = k1.dT * 60.0;

      if (k % 200 === 0 || (T > 95.0 && k % 20 === 0)) {
        series.push({ tMin: s / 60.0, T: T, soc: soc * 100.0, cEff: k1.cEff, qW: k1.qW });
      }
      if (T > peakT) peakT = T;
      if (dTmin > maxRateCmin) maxRateCmin = dTmin;
      if (T >= 115.0 || dTmin >= 12.0) runawayTriggered = true;
      if (chargeTimeMin === null && soc >= socTarget) chargeTimeMin = s / 60.0;

      if ((chargeTimeMin !== null && (s / 60.0) > chargeTimeMin + 6.0 && T < 85.0) || T >= 255.0 || k === nSteps) {
        if (T > 95.0 && (k % 20 !== 0)) {
          series.push({ tMin: s / 60.0, T: T, soc: soc * 100.0, cEff: k1.cEff, qW: k1.qW });
        }
        break;
      }

      var k2 = deriv(T + 0.5 * dt * k1.dT, soc + 0.5 * dt * k1.dSoc, cSei + 0.5 * dt * k1.dC);
      var k3 = deriv(T + 0.5 * dt * k2.dT, soc + 0.5 * dt * k2.dSoc, cSei + 0.5 * dt * k2.dC);
      var k4 = deriv(T + dt * k3.dT, soc + dt * k3.dSoc, cSei + dt * k3.dC);

      T = Math.min(260.0, T + (dt / 6.0) * (k1.dT + 2 * k2.dT + 2 * k3.dT + k4.dT));
      soc = Math.min(1.0, soc + (dt / 6.0) * (k1.dSoc + 2 * k2.dSoc + 2 * k3.dSoc + k4.dSoc));
      cSei = Math.max(0.0, cSei + (dt / 6.0) * (k1.dC + 2 * k2.dC + 2 * k3.dC + k4.dC));
    }

    return {
      peakT: peakT,
      maxRateCmin: maxRateCmin,
      chargeTimeMin: chargeTimeMin,
      finalSoc: soc * 100.0,
      seiConsumedPct: ((0.15 - cSei) / 0.15) * 100.0,
      runaway: runawayTriggered,
      series: series
    };
  }

  function drawChart(p, res) {
    var cv = $("#ev-cv");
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

    var x0 = 48, x1 = W - 46, y0 = 28, y1 = H - 34;
    var pw = x1 - x0, ph = y1 - y0;
    var tEnd = Math.max(8, res.series.length ? res.series[res.series.length - 1].tMin : 15);
    var maxT = Math.max(95, Math.min(260, res.peakT * 1.12));
    var toX = function (m) { return x0 + (m / tEnd) * pw; };
    var toYT = function (t) { return y1 - (Math.min(maxT, t) / maxT) * ph; };
    var toYS = function (s) { return y1 - (s / 100.0) * ph; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(x0, y0, pw, ph);
    [30, 60, 95, 150].forEach(function (tv) {
      if (tv > maxT) return;
      var y = toYT(tv);
      ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
      ctx.fillStyle = tv === 60 || tv === 95 ? "#fca5a5" : "#9c9284";
      ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText(tv + "°C", 6, y + 3);
    });

    // 60 C operational limit & 95 C SEI onset
    var y60 = toYT(60);
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "#f4be57";
    ctx.beginPath(); ctx.moveTo(x0, y60); ctx.lineTo(x1, y60); ctx.stroke();
    ctx.restore();
    ctx.fillStyle = "#f4be57";
    ctx.font = "9px ui-monospace, monospace";
    ctx.fillText("60°C SAFE LIMIT", x0 + 6, y60 - 4);

    // SOC curve (cyan)
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    res.series.forEach(function (pt, idx) {
      var x = toX(pt.tMin), y = toYS(pt.soc);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Temperature curve
    ctx.strokeStyle = res.runaway ? "#f87171" : (res.peakT > 60 ? "#f4be57" : "#6ee7b7");
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    res.series.forEach(function (pt, idx) {
      var x = toX(pt.tMin), y = toYT(pt.T);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("21700 4C FAST-CHARGE · T_CELL(t) [°C] & SOC(t) [%]", x0, 16, pw);
    ctx.fillStyle = "#38bdf8";
    ctx.fillText("100%", x1 + 4, y0 + 8);
    ctx.fillText("0%", x1 + 6, y1);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("0 min", x0, H - 12);
    ctx.fillText(tEnd.toFixed(1) + " min", x1 - 44, H - 12);
  }

  function numOr(sel, def) {
    var v = parseFloat($(sel).value);
    return isFinite(v) ? v : def;
  }

  function readParams() {
    return {
      capAh: Math.max(1.0, numOr("#ev-cap", 5.0)),
      cRate: Math.max(0.5, numOr("#ev-crate", 4.0)),
      r0mOhm: Math.max(4.0, numOr("#ev-r0", 14.5)),
      htc: Math.max(5.0, numOr("#ev-htc", 165)),
      tAmb: numOr("#ev-tamb", 25),
      soc0: Math.max(0, Math.min(80, numOr("#ev-soc0", 10))),
      soc1: Math.max(20, Math.min(100, numOr("#ev-soc1", 80))),
      derate: $("#ev-derate").value === "1" ? 1 : 0
    };
  }

  function writeParams(p) {
    $("#ev-cap").value = p.capAh;
    $("#ev-crate").value = p.cRate;
    $("#ev-r0").value = p.r0mOhm;
    $("#ev-htc").value = p.htc;
    $("#ev-tamb").value = p.tAmb;
    $("#ev-soc0").value = p.soc0;
    $("#ev-soc1").value = p.soc1;
    $("#ev-derate").value = String(p.derate);
  }

  var lastP = null, lastRes = null;

  function update() {
    var p = readParams();
    var res = simulate(p);
    lastP = p; lastRes = res;

    $("#ev-out-peak").textContent = res.peakT.toFixed(1) + " °C";
    $("#ev-out-peak").style.color = res.runaway ? "#fca5a5" : (res.peakT > 60 ? "#f4be57" : "#6ee7b7");
    $("#ev-out-time").textContent = res.chargeTimeMin !== null ? (res.chargeTimeMin.toFixed(1) + " min") : "Aborted / Incomplete";
    $("#ev-out-rate").textContent = res.maxRateCmin.toFixed(1) + " °C/min";
    $("#ev-out-sei").textContent = res.seiConsumedPct.toFixed(2) + "%";
    $("#ev-out-margin").textContent = (60.0 - res.peakT >= 0 ? "+" : "") + (60.0 - res.peakT).toFixed(1) + " °C";
    $("#ev-out-margin").style.color = res.peakT <= 60 ? "#6ee7b7" : "#fca5a5";
    $("#ev-out-soc").textContent = res.finalSoc.toFixed(1) + "%";

    var badge = $("#ev-badge");
    if (res.runaway) {
      badge.className = "of-pill is-warn";
      badge.textContent = "ARRHENIUS SEI THERMAL RUNAWAY TRIGGERED";
    } else if (res.peakT > 60.0) {
      badge.className = "of-pill is-warn";
      badge.textContent = "EXCEEDS 60°C FAST-CHARGE ENVELOPE · ENABLE DERATE";
    } else {
      badge.className = "of-pill is-ok";
      badge.textContent = "THERMALLY SAFE FAST CHARGE (≤ 60°C)";
    }

    drawChart(p, res);
  }

  $$("[data-ev-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-ev-preset");
      if (!PRESETS[k]) return;
      $$("[data-ev-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      writeParams(PRESETS[k]);
      update();
    });
  });

  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  var btnCsv = $("#ev-dl-csv");
  if (btnCsv) {
    btnCsv.addEventListener("click", function () {
      var rows = ["time_min,cell_temp_C,soc_pct,effective_c_rate,heat_gen_W"].concat(lastRes.series.map(function (pt) {
        return pt.tMin.toFixed(3) + "," + pt.T.toFixed(3) + "," + pt.soc.toFixed(2) + "," + pt.cEff.toFixed(3) + "," + pt.qW.toFixed(3);
      }));
      var blob = new Blob([rows.join("\n") + "\n"], { type: "text/csv" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-ev-4c-thermal-waveform.csv";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var btnJson = $("#ev-dl-json");
  if (btnJson) {
    btnJson.addEventListener("click", function () {
      var out = { schema: "periastra.ev.fastcharge_sei.v1", inputs: lastP, peak_temp_C: Number(lastRes.peakT.toFixed(2)), charge_time_min: lastRes.chargeTimeMin, max_dT_dt_C_per_min: Number(lastRes.maxRateCmin.toFixed(2)), runaway_triggered: lastRes.runaway };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-ev-4c-audit.json";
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
