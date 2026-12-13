/* Periastra AI Data-Center Liquid-Cooling & N+1 Sizer (v1.1)
 * 100% browser-local float64 — exact First-Law CDU flow, N+1 1.35 MW CDU count, Alduchov-Eskridge
 * dew point + 2.0 C floor, 180 s N+1 pump-trip junction temperature transient, monthly free-cooling
 * envelope, partial pPUE & OPEX, shareable ?params URL, JSON export, and Print/PDF spec sheet.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-dlc-tool]");
  if (!root) return;

  var PRESETS = {
    gb200: { racks: 32, kw: 120, liq: 87, tsup: 25, dt: 10, tariff: 0.11, roomt: 24, rh: 55, cool: "pg25", clim: "ashburn" },
    gb300: { racks: 32, kw: 140, liq: 90, tsup: 26, dt: 11, tariff: 0.11, roomt: 24, rh: 55, cool: "pg25", clim: "ashburn" },
    mi355x: { racks: 32, kw: 125, liq: 88, tsup: 25, dt: 10, tariff: 0.11, roomt: 24, rh: 55, cool: "pg25", clim: "milan" },
    h200: { racks: 48, kw: 70, liq: 80, tsup: 24, dt: 9, tariff: 0.10, roomt: 23, rh: 50, cool: "water", clim: "dublin" }
  };

  var CLIMATES = {
    ashburn: { name: "Ashburn, VA", mean: 14.8, amp: 12.2 },
    dublin: { name: "Dublin, IE", mean: 9.8, amp: 6.4 },
    milan: { name: "Milan, IT", mean: 14.5, amp: 11.5 },
    dallas: { name: "Dallas, TX", mean: 20.6, amp: 11.8 }
  };

  function dewPointC(tC, rhPct) {
    var rh = Math.max(5, Math.min(100, rhPct));
    var a = 17.625, b = 243.04;
    var g = Math.log(rh / 100.0) + (a * tC) / (b + tC);
    return (b * g) / (a - g);
  }

  function readParams() {
    return {
      racks: Math.max(1, Math.round(Number(document.getElementById("dlc-racks").value) || 32)),
      kw: Math.max(10, Number(document.getElementById("dlc-kw").value) || 120),
      liq: Math.max(50, Math.min(99, Number(document.getElementById("dlc-liq").value) || 87)),
      tsup: Number(document.getElementById("dlc-tsup").value) || 25,
      dt: Math.max(3, Number(document.getElementById("dlc-dt").value) || 10),
      tariff: Math.max(0.01, Number(document.getElementById("dlc-tariff").value) || 0.11),
      roomt: Number(document.getElementById("dlc-roomt").value) || 24,
      rh: Number(document.getElementById("dlc-rh").value) || 55,
      cool: document.getElementById("dlc-cool").value || "pg25",
      clim: document.getElementById("dlc-clim").value || "ashburn"
    };
  }

  function applyParams(p) {
    document.getElementById("dlc-racks").value = p.racks;
    document.getElementById("dlc-kw").value = p.kw;
    document.getElementById("dlc-liq").value = p.liq;
    document.getElementById("dlc-tsup").value = p.tsup;
    document.getElementById("dlc-dt").value = p.dt;
    document.getElementById("dlc-tariff").value = p.tariff;
    document.getElementById("dlc-roomt").value = p.roomt;
    document.getElementById("dlc-rh").value = p.rh;
    document.getElementById("dlc-cool").value = p.cool;
    document.getElementById("dlc-clim").value = p.clim;
  }

  function solve(p) {
    var rho = p.cool === "water" ? 996.0 : (p.cool === "pg30" ? 1029.0 : 1022.0);
    var cp = p.cool === "water" ? 4182.0 : (p.cool === "pg30" ? 3810.0 : 3885.0);
    var muFac = p.cool === "water" ? 0.62 : (p.cool === "pg30" ? 1.18 : 1.0);

    var totalItKw = p.racks * p.kw;
    var qLiqRackKw = p.kw * (p.liq / 100.0);
    var totalLiqKw = qLiqRackKw * p.racks;

    // Exact First-Law flow rate
    var mDotRack = (qLiqRackKw * 1000.0) / (cp * p.dt);
    var flowRackLpm = (mDotRack / rho) * 60000.0;
    var totalFlowLpm = flowRackLpm * p.racks;

    // 1.35 MW CDU blocks with N+1 redundancy
    var cduN = Math.max(1, Math.ceil(totalLiqKw / 1350.0));
    var cduTotal = cduN + 1;

    // Manifold + cold-plate dP & hydraulic pump power
    var dpKpa = 128.0 * muFac * Math.pow(flowRackLpm / 145.0, 1.75) + 18.0;
    var pumpKw = ((dpKpa * 1000.0) * (totalFlowLpm / 60000.0)) / (1000.0 * 0.72);

    // Live Alduchov-Eskridge dew-point floor
    var tDew = dewPointC(p.roomt, p.rh);
    var tDewFloor = tDew + 2.0;
    var dewSafe = p.tsup >= tDewFloor - 1e-6;

    // 180 s N+1 pump-trip junction transient (lumped thermal inertia tau = 42 s, failover coast-down to 25% then backup recovery)
    var uaClean = 7.4 * (p.kw / 120.0);
    var tBulk0 = p.tsup + 0.5 * p.dt;
    var tJ0 = tBulk0 + qLiqRackKw / uaClean + qLiqRackKw * 0.165;
    var traj = [];
    var tJ = tJ0;
    var peakTj = tJ0;
    var dtS = 3.0;
    for (var s = 0; s <= 180; s += dtS) {
      traj.push({ s: s, tj: tJ });
      // Flow dips to 0.25x during first 45s coast-down then N+1 standby ramps back to 0.85x
      var flowFrac = s < 45 ? Math.max(0.25, 1.0 - 0.75 * (s / 45.0)) : Math.min(0.85, 0.25 + 0.60 * ((s - 45.0) / 90.0));
      var tBulkDyn = p.tsup + 0.5 * (p.dt / Math.max(0.28, flowFrac));
      var uaDyn = uaClean * Math.pow(flowFrac, 0.45);
      var tJTarget = tBulkDyn + qLiqRackKw / uaDyn + qLiqRackKw * 0.165;
      tJ += ((tJTarget - tJ) / 42.0) * dtS;
      if (tJ > peakTj) peakTj = tJ;
    }
    var n1Margin = 85.0 - peakTj;

    // Monthly & annual free-cooling hours (5.5 C dry-cooler approach)
    var clim = CLIMATES[p.clim] || CLIMATES.ashburn;
    var monthlyFreePct = [];
    var freeHrs = 0;
    var coolKwhYr = 0;
    for (var m = 0; m < 12; m++) {
      var freeM = 0, totM = 0;
      for (var d = m * 30; d < (m + 1) * 30; d++) {
        for (var hr = 0; hr < 24; hr += 3) {
          var tAmb = clim.mean + clim.amp * Math.sin((2 * Math.PI * (d - 110)) / 365) + 5.2 * Math.sin((2 * Math.PI * (hr - 9)) / 24);
          var isFree = tAmb <= (p.tsup - 5.5);
          if (isFree) { freeM++; freeHrs += 3; }
          var cop = isFree ? 20.0 : Math.max(3.2, 6.2 - 0.11 * Math.max(0, tAmb - 22.0));
          var pAirKw = totalItKw * (1.0 - p.liq / 100.0) / 3.8;
          var pLiqChilKw = isFree ? totalLiqKw * 0.022 : totalLiqKw / cop;
          coolKwhYr += (pLiqChilKw + pAirKw + pumpKw) * 3.0;
          totM++;
        }
      }
      monthlyFreePct.push((freeM / Math.max(1, totM)) * 100.0);
    }
    var freePct = (freeHrs / 8640.0) * 100.0;
    var ppue = 1.0 + coolKwhYr / (totalItKw * 8640.0);
    var opexUsd = coolKwhYr * p.tariff;

    return {
      schema: "periastra.coolops.dlc_sizing.v1",
      physical_facility_validated: false,
      inputs: p,
      total_it_mw: totalItKw / 1000.0,
      total_flow_lpm: totalFlowLpm,
      flow_rack_lpm: flowRackLpm,
      cdu_n: cduN,
      cdu_total_n1: cduTotal,
      dp_kpa: dpKpa,
      pump_kw: pumpKw,
      dew_point_c: tDew,
      dew_floor_c: tDewFloor,
      dew_safe: dewSafe,
      peak_n1_tj_c: peakTj,
      n1_margin_c: n1Margin,
      free_cool_pct: freePct,
      ppue: ppue,
      annual_opex_usd: opexUsd,
      monthly_free_pct: monthlyFreePct,
      traj: traj
    };
  }

  function drawDualChart(res) {
    var cv = document.getElementById("dlc-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 640, H = 280;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var stacked = W < 500;
    var months = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"];
    var lX0 = 32, lW = stacked ? W - 48 : Math.floor(W * 0.50) - 48;
    var lY0 = 26, lH = stacked ? 96 : H - 60;
    var rX0 = stacked ? 34 : Math.floor(W * 0.50) + 36;
    var rW = W - rX0 - 16;
    var rY0 = stacked ? 164 : 26;
    var rH = stacked ? 94 : H - 60;

    // Panel 1: Monthly free-cooling %
    ctx.font = "10px monospace";
    ctx.fillStyle = "#f4be57";
    ctx.fillText("MONTHLY FREE-COOLING (%)", lX0, lY0 - 10);
    var bw = lW / 12;
    for (var m = 0; m < 12; m++) {
      var frac = res.monthly_free_pct[m] / 100.0;
      var bh = frac * lH;
      var bx = lX0 + m * bw + 2;
      ctx.fillStyle = frac >= 0.7 ? "rgba(110,231,183,0.75)" : (frac >= 0.35 ? "rgba(244,190,87,0.75)" : "rgba(251,146,60,0.75)");
      ctx.fillRect(bx, lY0 + lH - bh, Math.max(4, bw - 4), bh);
      ctx.fillStyle = "#9c9284";
      ctx.fillText(months[m], bx + 2, lY0 + lH + 13);
    }

    // Panel 2: 180 s N+1 pump-trip GPU T_j transient
    ctx.fillStyle = "#f4be57";
    ctx.fillText("180s N+1 PUMP-TRIP T_j (°C)", rX0, rY0 - 10);
    var tMin = 40, tMax = 95;
    var mapY = function (t) { return rY0 + rH - ((Math.max(tMin, Math.min(tMax, t)) - tMin) / (tMax - tMin)) * rH; };
    var mapX = function (s) { return rX0 + (s / 180.0) * rW; };

    ctx.strokeStyle = "rgba(212,155,84,0.16)";
    [50, 65, 85].forEach(function (tv) {
      var y = mapY(tv);
      ctx.beginPath(); ctx.moveTo(rX0, y); ctx.lineTo(rX0 + rW, y); ctx.stroke();
      ctx.fillStyle = tv === 85 ? "#fca5a5" : "#9c9284";
      ctx.fillText(tv + "°", rX0 - 26, y + 3);
    });

    // 85 C limit line
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "#f87171";
    ctx.beginPath(); ctx.moveTo(rX0, mapY(85)); ctx.lineTo(rX0 + rW, mapY(85)); ctx.stroke();
    ctx.restore();

    ctx.strokeStyle = res.n1_margin_c >= 3.0 ? "#6ee7b7" : "#fca5a5";
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    res.traj.forEach(function (pt, idx) {
      var x = mapX(pt.s), y = mapY(pt.tj);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    ctx.fillStyle = "#9c9284";
    ctx.fillText("0s", rX0, rY0 + rH + 13);
    ctx.fillText("90s", rX0 + rW * 0.46, rY0 + rH + 13);
    ctx.fillText("180s", rX0 + rW - 24, rY0 + rH + 13);
  }

  var lastRes = null;

  function update() {
    var p = readParams();
    var res = solve(p);
    lastRes = res;

    document.getElementById("dlc-out-mw").textContent = res.total_it_mw.toFixed(2) + " MW";
    document.getElementById("dlc-out-flow").textContent = Math.round(res.total_flow_lpm).toLocaleString() + " LPM";
    document.getElementById("dlc-out-cdu").textContent = res.cdu_n + "+1 (" + res.cdu_total_n1 + "×1.35MW)";
    document.getElementById("dlc-out-dp").textContent = res.dp_kpa.toFixed(0) + " kPa / " + res.pump_kw.toFixed(1) + " kW";
    document.getElementById("dlc-out-dew").textContent = res.dew_floor_c.toFixed(1) + " °C";
    document.getElementById("dlc-out-n1").textContent = res.peak_n1_tj_c.toFixed(1) + " °C (" + (res.n1_margin_c >= 0 ? "+" : "") + res.n1_margin_c.toFixed(1) + "°C)";
    document.getElementById("dlc-out-ppue").textContent = res.ppue.toFixed(3) + " / " + res.free_cool_pct.toFixed(0) + "%";
    document.getElementById("dlc-out-cost").textContent = "$" + Math.round(res.annual_opex_usd).toLocaleString() + "/yr";

    var badge = document.getElementById("dlc-badge");
    if (!res.dew_safe) {
      badge.className = "of-pill is-warn";
      badge.textContent = "CONDENSATION RISK · RAISE T_SUP >= " + res.dew_floor_c.toFixed(1) + " °C";
    } else if (res.n1_margin_c < 3.0) {
      badge.className = "of-pill is-warn";
      badge.textContent = "180s N+1 MARGIN < 3.0 °C · LOWER T_SUP OR TARGET ΔT";
    } else {
      badge.className = "of-pill is-ok";
      badge.textContent = "N+1 SAFE (+" + res.n1_margin_c.toFixed(1) + " °C) & ASHRAE DEW-SAFE";
    }
    drawDualChart(res);
  }

  try {
    var qs = new URLSearchParams(window.location.search);
    if (qs.has("racks")) {
      var loaded = Object.assign({}, PRESETS.gb200);
      Object.keys(loaded).forEach(function (k) {
        if (qs.has(k)) loaded[k] = (k === "cool" || k === "clim") ? qs.get(k) : Number(qs.get(k));
      });
      applyParams(loaded);
    }
  } catch (e) {}

  root.querySelectorAll("[data-dlc-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      root.querySelectorAll("[data-dlc-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      var k = btn.getAttribute("data-dlc-preset");
      if (PRESETS[k]) { applyParams(PRESETS[k]); update(); }
    });
  });

  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  document.getElementById("dlc-share-url").addEventListener("click", function () {
    var btn = document.getElementById("dlc-share-url");
    var p = readParams();
    var qs = new URLSearchParams();
    Object.keys(p).forEach(function (k) { qs.set(k, String(p[k])); });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    if (window.PeriastraCopy && window.PeriastraCopy.copyWithButtonFeedback) {
      window.PeriastraCopy.copyWithButtonFeedback(btn, url, "Shareable URL Copied");
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(url);
    }
  });

  document.getElementById("dlc-export-json").addEventListener("click", function () {
    if (!lastRes) return;
    var out = Object.assign({}, lastRes);
    delete out.traj;
    var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-dlc-sizing-spec.json";
    a.click();
  });

  document.getElementById("dlc-print").addEventListener("click", function () { window.print(); });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf) cancelAnimationFrame(raf);
    raf = requestAnimationFrame(update);
  }, { passive: true });

  update();
})();
