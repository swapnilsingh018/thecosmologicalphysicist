/* Periastra Interactive ASHRAE W1-W5 Data-Center Psychrometric & Free-Cooling Explorer (v1.0)
 * 100% browser-local float64 — exact Alduchov-Eskridge saturation pressure, ASHRAE humidity ratio W,
 * moist-air enthalpy h, Stull wet-bulb T_wb, barometric altitude correction, ASHRAE A1 recommended
 * polygon, liquid-cooling W17-W45 dew-safe bands, and 6-hub 365-day climate scatter overlay.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-psychro-tool]");
  if (!root) return;

  function pAtmKpa(altM) {
    return 101.325 * Math.pow(1.0 - 2.25577e-5 * Math.max(0, Math.min(4000, altM)), 5.25588);
  }
  function pSatKpa(tC) {
    return 0.61094 * Math.exp((17.625 * tC) / (tC + 243.04));
  }
  function dewPointC(tC, rhPct) {
    var rh = Math.max(1, Math.min(100, rhPct));
    var g = Math.log(rh / 100.0) + (17.625 * tC) / (243.04 + tC);
    return (243.04 * g) / (17.625 - g);
  }
  function wetBulbC(tC, rhPct) {
    var rh = Math.max(5, Math.min(100, rhPct));
    return (
      tC * Math.atan(0.151977 * Math.sqrt(rh + 8.313659)) +
      Math.atan(tC + rh) -
      Math.atan(rh - 1.676331) +
      0.00391838 * Math.pow(rh, 1.5) * Math.atan(0.023101 * rh) -
      4.686035
    );
  }
  function humidityRatioGkg(tC, rhPct, patm) {
    var pw = Math.min(patm * 0.95, (rhPct / 100.0) * pSatKpa(tC));
    return 621.945 * (pw / Math.max(1.0, patm - pw));
  }
  function enthalpyKjKg(tC, wGkg) {
    var w = wGkg / 1000.0;
    return 1.006 * tC + w * (2501.0 + 1.86 * tC);
  }

  var HUBS = {
    milan: { name: "Milan, IT", tm: 14.5, ta: 11.5, rh: 68 },
    texas: { name: "West Texas, US", tm: 22.5, ta: 12.0, rh: 48 },
    ashburn: { name: "Ashburn, VA", tm: 14.8, ta: 12.2, rh: 66 },
    dublin: { name: "Dublin, IE", tm: 9.8, ta: 6.4, rh: 78 },
    frankfurt: { name: "Frankfurt, DE", tm: 11.2, ta: 10.5, rh: 72 },
    singapore: { name: "Singapore, SG", tm: 27.8, ta: 1.8, rh: 82 }
  };

  function sampleClimate(hubKey, patm) {
    var hub = HUBS[hubKey] || HUBS.milan;
    var pts = [];
    for (var d = 0; d < 365; d += 2) {
      for (var hr = 3; hr < 24; hr += 6) {
        var s = Math.sin((2 * Math.PI * (d - 110)) / 365);
        var di = Math.sin((2 * Math.PI * (hr - 9)) / 24);
        var t = hub.tm + hub.ta * s + 5.2 * di;
        var rh = Math.max(15, Math.min(95, hub.rh - 13 * di - 6 * s));
        var w = humidityRatioGkg(t, rh, patm);
        pts.push({ t: t, rh: rh, w: w, tdew: dewPointC(t, rh) });
      }
    }
    return pts;
  }

  function classifyAshrae(tSup) {
    if (tSup <= 17) return "W17 (Chiller Required)";
    if (tSup <= 27) return "W27 (High Free-Cool)";
    if (tSup <= 32) return "W32 (Mostly Dry-Cooler)";
    if (tSup <= 40) return "W40 (All-Year Dry-Cooler)";
    return "W45+ (Warm-Water Direct)";
  }

  var state = { tDb: 25.0, rh: 50.0, altM: 0, tSup: 26.0, hub: "milan" };
  var lastState = null;

  function drawChart(patm, climPts) {
    var cv = document.getElementById("psy-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 680, H = 350;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var padL = 42, padR = 54, padT = 26, padB = 34;
    var pW = W - padL - padR, pH = H - padT - padB;
    var tMin = 0, tMax = 50, wMin = 0, wMax = 30;
    var mapX = function (t) { return padL + ((t - tMin) / (tMax - tMin)) * pW; };
    var mapY = function (w) { return padT + pH - ((Math.max(wMin, Math.min(wMax, w)) - wMin) / (wMax - wMin)) * pH; };

    // Grid lines: Dry-bulb T and Humidity Ratio W
    ctx.strokeStyle = "rgba(212,155,84,0.12)";
    ctx.lineWidth = 1;
    ctx.font = "10px monospace";
    for (var tv = 0; tv <= 50; tv += 5) {
      var x = mapX(tv);
      var wSat = Math.min(wMax, humidityRatioGkg(tv, 100, patm));
      ctx.beginPath(); ctx.moveTo(x, mapY(0)); ctx.lineTo(x, mapY(wSat)); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      if (W >= 380 || tv % 10 === 0) ctx.fillText(tv + "°C", x - 10, H - 12);
    }
    for (var wv = 0; wv <= 30; wv += 5) {
      var y = mapY(wv);
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(padL + pW, y); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.fillText(wv + " g/kg", padL + pW + 6, y + 3);
    }

    // Constant RH curves (20, 40, 60, 80, 100%)
    [20, 40, 60, 80, 100].forEach(function (rh) {
      ctx.strokeStyle = rh === 100 ? "#f4be57" : "rgba(212,155,84,0.28)";
      ctx.lineWidth = rh === 100 ? 2.0 : 1.0;
      ctx.beginPath();
      var started = false;
      for (var t = 0; t <= 50; t += 0.5) {
        var w = humidityRatioGkg(t, rh, patm);
        if (w > wMax) break;
        var px = mapX(t), py = mapY(w);
        if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
      }
      ctx.stroke();
    });

    // ASHRAE Recommended Air Envelope (18-27 C, Dew Point 5.5-15 C, RH <= 60%)
    ctx.fillStyle = "rgba(87,191,161,0.16)";
    ctx.strokeStyle = "rgba(110,231,183,0.75)";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    var wLo = humidityRatioGkg(5.5, 100, patm);
    var wHi = humidityRatioGkg(15.0, 100, patm);
    ctx.moveTo(mapX(18), mapY(wLo));
    ctx.lineTo(mapX(27), mapY(wLo));
    ctx.lineTo(mapX(27), mapY(Math.min(wHi, humidityRatioGkg(27, 60, patm))));
    for (var ta = 27; ta >= 18; ta -= 1) {
      ctx.lineTo(mapX(ta), mapY(Math.min(wHi, humidityRatioGkg(ta, 60, patm))));
    }
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Liquid-cooling supply dew-point floor horizontal line: W_max = W_sat(T_sup - 2.0 C)
    var tDewMax = Math.max(0, state.tSup - 2.0);
    var wDewLim = Math.min(wMax, humidityRatioGkg(tDewMax, 100, patm));
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "#fca5a5";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(mapX(tDewMax), mapY(wDewLim));
    ctx.lineTo(padL + pW, mapY(wDewLim));
    ctx.stroke();
    ctx.restore();
    ctx.fillStyle = "#fca5a5";
    var dewLbl = W < 440 ? ("Dew Floor <=" + tDewMax.toFixed(0) + "°C") : ("T_sup=" + state.tSup.toFixed(0) + "°C Dew Floor (T_dew<=" + tDewMax.toFixed(0) + "°C)");
    var dewX = Math.min(padL + pW - (W < 440 ? 96 : 210), mapX(tDewMax) + 6);
    ctx.fillText(dewLbl, Math.max(padL + 4, dewX), Math.max(padT + 12, mapY(wDewLim) - 5), pW - 8);

    // 365-day climate hub cloud
    for (var i = 0; i < climPts.length; i++) {
      var c = climPts[i];
      if (c.t < tMin || c.t > tMax || c.w > wMax) continue;
      var free = c.t <= state.tSup - 5.5;
      ctx.fillStyle = free ? "rgba(110,231,183,0.45)" : "rgba(244,190,87,0.45)";
      ctx.beginPath();
      ctx.arc(mapX(c.t), mapY(c.w), 2.1, 0, Math.PI * 2);
      ctx.fill();
    }

    // Active operating point crosshair
    var wNow = humidityRatioGkg(state.tDb, state.rh, patm);
    var ox = mapX(state.tDb), oy = mapY(wNow);
    ctx.strokeStyle = "#fff5dc";
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(ox, oy, 6, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = "#f4be57";
    ctx.beginPath(); ctx.arc(ox, oy, 2.8, 0, Math.PI * 2); ctx.fill();

    // Title
    ctx.fillStyle = "#f4be57";
    ctx.font = "700 10.5px monospace";
    var pHdr = W < 440 ? ("ASHRAE PSYCHROMETRIC (" + patm.toFixed(1) + " kPa)") : ("ASHRAE PSYCHROMETRIC CHART (P=" + patm.toFixed(2) + " kPa) · EMERALD=FREE-COOL · AMBER=CHILLER");
    ctx.fillText(pHdr, padL, 15, W - padL - 8);
  }

  function update() {
    state.tDb = Number(document.getElementById("psy-tdb").value);
    state.rh = Number(document.getElementById("psy-rh").value);
    state.altM = Number(document.getElementById("psy-alt").value);
    state.tSup = Number(document.getElementById("psy-tsup").value);
    state.hub = document.getElementById("psy-hub").value;

    var patm = pAtmKpa(state.altM);
    var w = humidityRatioGkg(state.tDb, state.rh, patm);
    var td = dewPointC(state.tDb, state.rh);
    var twb = wetBulbC(state.tDb, state.rh);
    var h = enthalpyKjKg(state.tDb, w);
    var minSafeTsup = td + 2.0;
    var dewMargin = state.tSup - td;
    var climPts = sampleClimate(state.hub, patm);
    var freeCnt = climPts.filter(function (c) { return c.t <= state.tSup - 5.5; }).length;
    var freePct = (freeCnt / Math.max(1, climPts.length)) * 100.0;

    document.getElementById("psy-out-td").textContent = td.toFixed(2) + " °C";
    document.getElementById("psy-out-twb").textContent = twb.toFixed(2) + " °C";
    document.getElementById("psy-out-w").textContent = w.toFixed(2) + " g/kg";
    document.getElementById("psy-out-h").textContent = h.toFixed(2) + " kJ/kg";
    document.getElementById("psy-out-min").textContent = minSafeTsup.toFixed(2) + " °C (" + (dewMargin >= 2.0 ? "+" : "") + dewMargin.toFixed(1) + "° margin)";
    document.getElementById("psy-out-free").textContent = freePct.toFixed(1) + "% · " + classifyAshrae(state.tSup);

    var pill = document.getElementById("psy-status-pill");
    if (dewMargin < 2.0) {
      pill.className = "of-pill is-warn";
      pill.textContent = "CONDENSATION RISK · T_sup=" + state.tSup.toFixed(1) + "°C < Dew+2°C (" + minSafeTsup.toFixed(1) + "°C)";
    } else {
      pill.className = "of-pill is-ok";
      pill.textContent = "DEW-SAFE (+" + dewMargin.toFixed(1) + " °C MARGIN) · " + classifyAshrae(state.tSup);
    }

    lastState = {
      schema: "periastra.psychrometrics.v1",
      t_db_c: state.tDb, rh_pct: state.rh, altitude_m: state.altM, p_atm_kpa: Number(patm.toFixed(3)),
      t_dew_c: Number(td.toFixed(3)), t_wb_c: Number(twb.toFixed(3)),
      humidity_ratio_g_kg: Number(w.toFixed(3)), enthalpy_kj_kg: Number(h.toFixed(3)),
      t_sup_c: state.tSup, min_safe_t_sup_c: Number(minSafeTsup.toFixed(3)),
      hub: state.hub, annual_dry_free_cooling_pct: Number(freePct.toFixed(1))
    };
    drawChart(patm, climPts);
  }

  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  // Click chart to move dry-bulb / RH operating point directly
  var cv = document.getElementById("psy-cv");
  cv.addEventListener("click", function (ev) {
    var rect = cv.getBoundingClientRect();
    var padL = 42, padR = 54, padT = 26, padB = 34;
    var tx = ((ev.clientX - rect.left - padL) / Math.max(1, rect.width - padL - padR)) * 50;
    var wy = (1 - (ev.clientY - rect.top - padT) / Math.max(1, rect.height - padT - padB)) * 30;
    var tClamped = Math.max(2, Math.min(48, tx));
    var patm = pAtmKpa(state.altM);
    var wSat = humidityRatioGkg(tClamped, 100, patm);
    var rhEst = Math.max(10, Math.min(98, (wy / Math.max(0.5, wSat)) * 100));
    document.getElementById("psy-tdb").value = tClamped.toFixed(1);
    document.getElementById("psy-rh").value = Math.round(rhEst);
    update();
  });

  document.getElementById("psy-dl-json").addEventListener("click", function () {
    if (!lastState) return;
    var blob = new Blob([JSON.stringify(lastState, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-psychrometric-state.json";
    a.click();
  });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf) cancelAnimationFrame(raf);
    raf = requestAnimationFrame(update);
  }, { passive: true });

  update();
})();
