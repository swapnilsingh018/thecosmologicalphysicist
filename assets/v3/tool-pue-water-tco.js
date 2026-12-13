/* Periastra Global AI Data-Center PUE, WUE & Carbon TCO Comparator (v1.0)
 * 100% browser-local float64 — side-by-side 5-year TCO comparison of Legacy Air-Cooled vs.
 * Direct-Liquid-Cooled (PG25/Water) AI clusters across 8 global grid-carbon and tariff hubs
 * with annual MWh, evaporative water m3, Scope 2 CO2 tonnes, shareable ?params URL & Print/PDF.
 * Honest note: planning-level modelled comparator (physical_facility_validated: false).
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-tco-tool]");
  if (!root) return;

  var HUBS = {
    ashburn: { name: "US East (Ashburn, VA)", tariff: 0.088, grid_g_kwh: 295, free_pct_air: 0.24, free_pct_dlc: 0.78 },
    texas: { name: "West Texas (ERCOT)", tariff: 0.064, grid_g_kwh: 345, free_pct_air: 0.14, free_pct_dlc: 0.61 },
    milan: { name: "Southern Europe (Milan)", tariff: 0.185, grid_g_kwh: 245, free_pct_air: 0.22, free_pct_dlc: 0.76 },
    frankfurt: { name: "Central Europe (Frankfurt)", tariff: 0.220, grid_g_kwh: 320, free_pct_air: 0.34, free_pct_dlc: 0.88 },
    dublin: { name: "Northern Europe (Dublin)", tariff: 0.175, grid_g_kwh: 265, free_pct_air: 0.48, free_pct_dlc: 0.96 },
    nordic: { name: "Nordics (Sweden / Hydro)", tariff: 0.048, grid_g_kwh: 24, free_pct_air: 0.62, free_pct_dlc: 0.99 },
    singapore: { name: "Southeast Asia (Singapore)", tariff: 0.195, grid_g_kwh: 408, free_pct_air: 0.02, free_pct_dlc: 0.28 },
    tokyo: { name: "East Asia (Tokyo, JP)", tariff: 0.172, grid_g_kwh: 440, free_pct_air: 0.21, free_pct_dlc: 0.72 }
  };

  function computeTCO(p) {
    var hub = HUBS[p.hub] || HUBS.ashburn;
    var itKw = p.itMw * 1000.0;
    var util = p.utilPct / 100.0;
    var itMwhYr = p.itMw * util * 8760.0;

    // 1. Legacy Air-Cooled DX / CRAH Chiller Baseline
    var pueAir = 1.44 - 0.14 * hub.free_pct_air;
    var totAirMwhYr = itMwhYr * pueAir;
    var wueAirL_kwh = 1.85 * (1.0 - 0.65 * hub.free_pct_air);
    var waterAirM3Yr = (itMwhYr * wueAirL_kwh); // MWh * (L/kWh) = m^3!
    var co2AirTonYr = (totAirMwhYr * 1000.0 * hub.grid_g_kwh) / 1e6;
    var elecAirUsdYr = totAirMwhYr * 1000.0 * p.tariff;
    var waterAirUsdYr = waterAirM3Yr * p.waterUsdM3;
    var carbonAirUsdYr = co2AirTonYr * p.carbonUsdTon;
    var capexAirUsd = itKw * 420.0; // $420/kW_IT mechanical + CRAH
    var tcoAir5 = capexAirUsd + 5.0 * (elecAirUsdYr + waterAirUsdYr + carbonAirUsdYr);

    // 2. Direct-Liquid-Cooled (DLC) High-Supply Dry-Cooler Cluster
    var pueDlc = 1.14 - 0.06 * hub.free_pct_dlc;
    var totDlcMwhYr = itMwhYr * pueDlc;
    var wueDlcL_kwh = 0.42 * (1.0 - 0.78 * hub.free_pct_dlc);
    var waterDlcM3Yr = itMwhYr * wueDlcL_kwh;
    var co2DlcTonYr = (totDlcMwhYr * 1000.0 * hub.grid_g_kwh) / 1e6;
    var elecDlcUsdYr = totDlcMwhYr * 1000.0 * p.tariff;
    var waterDlcUsdYr = waterDlcM3Yr * p.waterUsdM3;
    var carbonDlcUsdYr = co2DlcTonYr * p.carbonUsdTon;
    var capexDlcUsd = itKw * 560.0; // $560/kW_IT CDU + manifolds + dry coolers (incl. premium)
    var tcoDlc5 = capexDlcUsd + 5.0 * (elecDlcUsdYr + waterDlcUsdYr + carbonDlcUsdYr);

    var annSavings = (elecAirUsdYr + waterAirUsdYr + carbonAirUsdYr) - (elecDlcUsdYr + waterDlcUsdYr + carbonDlcUsdYr);
    var netCapexDelta = capexDlcUsd - capexAirUsd;
    var paybackYr = annSavings > 0 ? netCapexDelta / annSavings : 99.9;

    return {
      schema: "periastra.coolops.pue_water_tco.v1",
      physical_facility_validated: false,
      hub: p.hub,
      hub_name: hub.name,
      pue_air: pueAir,
      pue_dlc: pueDlc,
      wue_air: wueAirL_kwh,
      wue_dlc: wueDlcL_kwh,
      water_saved_m3_5yr: 5.0 * (waterAirM3Yr - waterDlcM3Yr),
      co2_saved_tons_5yr: 5.0 * (co2AirTonYr - co2DlcTonYr),
      tco_air_5yr_m: tcoAir5 / 1e6,
      tco_dlc_5yr_m: tcoDlc5 / 1e6,
      net_tco_savings_5yr_m: (tcoAir5 - tcoDlc5) / 1e6,
      annual_opex_savings_m: annSavings / 1e6,
      payback_yr: paybackYr
    };
  }

  function drawChart(res, tariff) {
    var cv = document.getElementById("tco-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 680, H = 260;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var padL = 56, padR = 18, padT = 30, padB = 34;
    var pW = W - padL - padR, pH = H - padT - padB;
    var keys = Object.keys(HUBS);
    var bw = pW / keys.length;

    // Compare 5-year DLC net savings ($M) across all 8 hubs
    var vals = keys.map(function (k) {
      var r = computeTCO({
        hub: k,
        itMw: Number(document.getElementById("tco-mw").value) || 20,
        utilPct: Number(document.getElementById("tco-util").value) || 85,
        tariff: k === res.hub ? tariff : HUBS[k].tariff,
        waterUsdM3: Number(document.getElementById("tco-wcost").value) || 3.2,
        carbonUsdTon: Number(document.getElementById("tco-ccost").value) || 65
      });
      return { key: k, sav: r.net_tco_savings_5yr_m, pue: r.pue_dlc };
    });
    var maxS = Math.max(1.0, Math.max.apply(null, vals.map(function (v) { return v.sav; }))) * 1.15;

    ctx.font = "700 10px monospace";
    ctx.fillStyle = "#f4be57";
    ctx.fillText("5-YEAR NET TCO SAVINGS: DIRECT LIQUID COOLING vs. AIR CHILLER ($M USD)", padL, 17);

    vals.forEach(function (v, idx) {
      var bh = (Math.max(0, v.sav) / maxS) * pH;
      var x = padL + idx * bw + 8;
      var y = padT + pH - bh;
      var isAct = v.key === res.hub;
      ctx.fillStyle = isAct ? "#6ee7b7" : "rgba(244,190,87,0.72)";
      ctx.fillRect(x, y, Math.max(12, bw - 16), bh);
      ctx.fillStyle = isAct ? "#fff5dc" : "#d6cec2";
      ctx.font = "700 9.5px monospace";
      ctx.fillText("$" + v.sav.toFixed(1) + "M", x, Math.max(padT + 10, y - 5));
      ctx.fillStyle = isAct ? "#6ee7b7" : "#9c9284";
      ctx.font = "9.5px monospace";
      ctx.fillText(v.key.slice(0, 6).toUpperCase(), x, H - 12);
    });
  }

  function update() {
    var hubKey = document.getElementById("tco-hub").value;
    var p = {
      hub: hubKey,
      itMw: Math.max(1, Number(document.getElementById("tco-mw").value) || 20),
      utilPct: Math.max(20, Math.min(100, Number(document.getElementById("tco-util").value) || 85)),
      tariff: Math.max(0.02, Number(document.getElementById("tco-tariff").value) || HUBS[hubKey].tariff),
      waterUsdM3: Math.max(0.5, Number(document.getElementById("tco-wcost").value) || 3.2),
      carbonUsdTon: Math.max(0, Number(document.getElementById("tco-ccost").value) || 65)
    };
    var res = computeTCO(p);

    document.getElementById("tco-out-pue").textContent = res.pue_dlc.toFixed(3) + " vs " + res.pue_air.toFixed(3);
    document.getElementById("tco-out-wue").textContent = res.wue_dlc.toFixed(2) + " vs " + res.wue_air.toFixed(2) + " L/kWh";
    document.getElementById("tco-out-sav").textContent = "$" + res.net_tco_savings_5yr_m.toFixed(2) + "M (5yr)";
    document.getElementById("tco-out-payback").textContent = res.payback_yr.toFixed(2) + " yrs";
    document.getElementById("tco-out-water").textContent = Math.round(res.water_saved_m3_5yr).toLocaleString() + " m³ saved";
    document.getElementById("tco-out-co2").textContent = Math.round(res.co2_saved_tons_5yr).toLocaleString() + " t CO₂ avoided";
    drawChart(res, p.tariff);
  }

  document.getElementById("tco-hub").addEventListener("change", function (e) {
    var h = HUBS[e.target.value];
    if (h) document.getElementById("tco-tariff").value = h.tariff;
    update();
  });
  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  document.getElementById("tco-share-url").addEventListener("click", function () {
    var qs = new URLSearchParams({
      hub: document.getElementById("tco-hub").value,
      mw: document.getElementById("tco-mw").value,
      util: document.getElementById("tco-util").value
    });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    if (window.PeriastraCopy) window.PeriastraCopy.copy(url, document.getElementById("tco-share-url"), "Shareable URL Copied");
    else if (navigator.clipboard) navigator.clipboard.writeText(url);
  });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf) cancelAnimationFrame(raf);
    raf = requestAnimationFrame(update);
  }, { passive: true });

  update();
})();
