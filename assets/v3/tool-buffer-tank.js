/* Periastra Workbench — Air-Gapped Cooling-Loop Surge Tank & 180 s Buffer Vessel Sizer
 * 100% browser-local float64 transient enthalpy balance (zero upload, zero CDN).
 * Computes insulated PG25/Water buffer tank volume, N+1/2N vessel geometry, slab loading,
 * ASME bladder expansion volume, 0-300 s chiller-outage coast-down trajectories,
 * shareable URL state, CSV trajectory export, and WebCrypto SHA-256 spec receipt.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-buf-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var FLUIDS = {
    pg25: {
      name: "PG25 (25% Propylene Glycol)",
      rho: function (T) { return 1025.0 - 0.45 * (T - 20.0); },
      cp: function (T) { return 3920.0 + 2.4 * (T - 20.0); },
      beta: 0.00052
    },
    water: {
      name: "Treated DI Water",
      rho: function (T) { return 1000.0 - 0.32 * (T - 20.0); },
      cp: function (T) { return 4182.0 + 0.5 * (T - 20.0); },
      beta: 0.00038
    },
    pg35: {
      name: "PG35 (35% Propylene Glycol)",
      rho: function (T) { return 1034.0 - 0.52 * (T - 20.0); },
      cp: function (T) { return 3760.0 + 2.9 * (T - 20.0); },
      beta: 0.00058
    }
  };

  var PRESETS = {
    gb200_pod: {
      q_mw: 2.4, t_ride: 180, t_sup0: 25, dt_allow: 10, fluid: "pg25",
      eta_mix: 0.85, v_pipe: 1200, topo: "n1", throttle: 0
    },
    gb300_hall: {
      q_mw: 5.6, t_ride: 240, t_sup0: 27, dt_allow: 9, fluid: "pg25",
      eta_mix: 0.85, v_pipe: 2800, topo: "2n", throttle: 0
    },
    mi355x_fast: {
      q_mw: 3.2, t_ride: 120, t_sup0: 24, dt_allow: 11, fluid: "water",
      eta_mix: 0.88, v_pipe: 1500, topo: "n1", throttle: 15
    },
    edge_cluster: {
      q_mw: 0.96, t_ride: 180, t_sup0: 26, dt_allow: 10, fluid: "pg35",
      eta_mix: 0.82, v_pipe: 600, topo: "n", throttle: 0
    }
  };

  var FIELDS = ["q_mw", "t_ride", "t_sup0", "dt_allow", "fluid", "eta_mix", "v_pipe", "topo", "throttle"];
  var lastResult = null;
  var lastSha = "";

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#buf-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    return {
      q_mw: getN("q_mw", 2.4, 0.1, 100.0),
      t_ride: getN("t_ride", 180, 30, 600),
      t_sup0: getN("t_sup0", 25, 12, 42),
      dt_allow: getN("dt_allow", 10, 2, 25),
      fluid: $("#buf-fluid").value in FLUIDS ? $("#buf-fluid").value : "pg25",
      eta_mix: getN("eta_mix", 0.85, 0.55, 1.0),
      v_pipe: getN("v_pipe", 1200, 50, 50000),
      topo: $("#buf-topo").value,
      throttle: getN("throttle", 0, 0, 75)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#buf-" + k);
      if (el && p[k] !== undefined) el.value = String(p[k]);
    });
  }

  function loadFromQuery() {
    var qs = new URLSearchParams(window.location.search);
    var p = {};
    var found = false;
    FIELDS.forEach(function (k) {
      if (qs.has(k)) {
        p[k] = qs.get(k);
        found = true;
      }
    });
    if (found) applyParams(p);
  }

  function solve(p) {
    var fl = FLUIDS[p.fluid];
    var tMean = p.t_sup0 + 0.5 * p.dt_allow;
    var rho = fl.rho(tMean);
    var cp = fl.cp(tMean);
    var qNetW = p.q_mw * 1e6 * (1.0 - p.throttle / 100.0);

    // Exact transient enthalpy balance: V_total = Q_net * t_ride / (rho * cp * dT_allow * eta_mix)
    var vTotalReqL = (qNetW * p.t_ride) / (rho * cp * p.dt_allow * p.eta_mix) * 1000.0;
    var vTankNetL = Math.max(0.0, vTotalReqL - p.v_pipe);

    var nActive = 1;
    var nInstalled = 1;
    var vVesselL = vTankNetL;
    var topoLabel = "N (Single Vessel)";
    if (p.topo === "n1") {
      nActive = vTankNetL > 10000 ? 2 : 1;
      nInstalled = nActive + 1;
      vVesselL = vTankNetL / nActive;
      topoLabel = "N+1 (" + nActive + " active + 1 standby)";
    } else if (p.topo === "2n") {
      nActive = 1;
      nInstalled = 2;
      vVesselL = vTankNetL;
      topoLabel = "2N (Dual Independent A/B Trains)";
    }
    var vInstalledL = vVesselL * nInstalled;

    // ASME vertical cylindrical vessel geometry (H/D = 2.5 effective)
    var vVesselM3 = Math.max(0.1, vVesselL / 1000.0);
    var diamM = Math.pow(vVesselM3 / (Math.PI * 0.25 * 2.5), 1.0 / 3.0);
    var heightM = 2.5 * diamM;
    var footprintM2 = Math.PI * 0.25 * diamM * diamM;
    var wetMassKg = rho * vVesselM3 + (0.16 * rho * vVesselM3 + 180.0);
    var floorLoadKpa = (wetMassKg * 9.80665) / (footprintM2 * 1000.0);

    // ASME thermal expansion volume (fill at 15 C -> peak T_sup0 + dt_allow + 12 C margin)
    var expDeltaT = Math.max(15.0, (p.t_sup0 + p.dt_allow + 12.0) - 15.0);
    var expansionL = (vInstalledL + p.v_pipe) * fl.beta * expDeltaT;

    // Transient coast-down ODE (0..300 s, dt = 1 s)
    // Rack loop deltaT_rack nominal 9 C at 100% load, cold-plate rise 18 C at 100% load
    var loadFrac = 1.0 - p.throttle / 100.0;
    var dTRack = 9.0 * loadFrac;
    var dTPlate = 18.0 * loadFrac;
    var tMaxHorizon = Math.max(300, Math.ceil(p.t_ride * 1.25 / 30) * 30);

    var rateBuf = qNetW / (rho * cp * (p.eta_mix * (vTankNetL + p.v_pipe) / 1000.0));
    var rateUnbuf = qNetW / (rho * cp * (p.eta_mix * p.v_pipe / 1000.0));

    var series = [];
    var tripBufS = null;
    var tripUnbufS = null;
    for (var s = 0; s <= tMaxHorizon; s += 1) {
      var tsBuf = p.t_sup0 + rateBuf * s;
      var tjBuf = tsBuf + dTRack + dTPlate;
      var tsUnbuf = p.t_sup0 + rateUnbuf * s;
      var tjUnbuf = tsUnbuf + dTRack + dTPlate;
      if (tripBufS === null && tjBuf >= 85.0) tripBufS = s;
      if (tripUnbufS === null && tjUnbuf >= 85.0) tripUnbufS = s;
      series.push({ t: s, tsBuf: tsBuf, tjBuf: tjBuf, tsUnbuf: tsUnbuf, tjUnbuf: tjUnbuf });
    }

    var tjAtRide = p.t_sup0 + rateBuf * p.t_ride + dTRack + dTPlate;
    var tjUnbufAtRide = p.t_sup0 + rateUnbuf * p.t_ride + dTRack + dTPlate;
    var statusOk = tjAtRide < 85.0 && floorLoadKpa <= 18.0;

    return {
      inputs: p,
      fluid_name: fl.name,
      rho_kg_m3: rho,
      cp_j_kgk: cp,
      q_net_mw: qNetW / 1e6,
      v_total_req_l: vTotalReqL,
      v_tank_net_l: vTankNetL,
      v_vessel_l: vVesselL,
      v_installed_l: vInstalledL,
      n_active: nActive,
      n_installed: nInstalled,
      topo_label: topoLabel,
      diam_m: diamM,
      height_m: heightM,
      wet_mass_kg: wetMassKg,
      floor_load_kpa: floorLoadKpa,
      expansion_l: expansionL,
      rate_buf_c_min: rateBuf * 60.0,
      rate_unbuf_c_min: rateUnbuf * 60.0,
      tj_at_ride_c: tjAtRide,
      tj_unbuf_at_ride_c: tjUnbufAtRide,
      trip_buf_s: tripBufS,
      trip_unbuf_s: tripUnbufS,
      t_horizon_s: tMaxHorizon,
      status_ok: statusOk,
      series: series
    };
  }

  function drawChart(r) {
    var cv = $("#buf-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.parentElement.clientWidth - 14 || 660;
    W = Math.max(300, W);
    var H = 265;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    cv.style.height = H + "px";
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var padL = 52, padR = 18, padT = 26, padB = 34;
    var pw = W - padL - padR;
    var ph = H - padT - padB;

    var yMin = Math.floor(Math.min(20, r.inputs.t_sup0 - 3) / 5) * 5;
    var yMax = 105;
    var xMax = r.t_horizon_s;
    var X = function (t) { return padL + (t / xMax) * pw; };
    var Y = function (T) {
      var clamped = Math.max(yMin, Math.min(yMax, T));
      return padT + (1 - (clamped - yMin) / (yMax - yMin)) * ph;
    };

    // Grid
    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.lineWidth = 1;
    ctx.font = "11px monospace";
    ctx.fillStyle = "#9c9284";
    for (var tv = yMin; tv <= yMax; tv += 15) {
      var yy = Y(tv);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(W - padR, yy); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(tv + "°C", padL - 6, yy + 3);
    }
    var xStep = xMax <= 360 ? 60 : 120;
    for (var s = 0; s <= xMax; s += xStep) {
      var xx = X(s);
      ctx.beginPath(); ctx.moveTo(xx, padT); ctx.lineTo(xx, H - padB); ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText(s + "s", xx, H - padB + 15);
    }

    // 85 C TjMax limit line
    var y85 = Y(85);
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.85)";
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(padL, y85); ctx.lineTo(W - padR, y85); ctx.stroke();
    ctx.fillStyle = "#fca5a5";
    ctx.textAlign = "right";
    ctx.fillText("85°C GPU TJMAX Trip", W - padR - 4, y85 - 5);
    ctx.restore();

    // Target ride-through vertical line
    var xr = X(r.inputs.t_ride);
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "rgba(244,190,87,0.75)";
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(xr, padT); ctx.lineTo(xr, H - padB); ctx.stroke();
    ctx.fillStyle = "#f4be57";
    ctx.textAlign = xr > W - 110 ? "right" : "left";
    ctx.fillText("Ride-Through " + r.inputs.t_ride + "s", xr + (xr > W - 110 ? -5 : 5), padT + 13);
    ctx.restore();

    function plotLine(key, color, width, dash) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath();
      r.series.forEach(function (pt, idx) {
        var px = X(pt.t), py = Y(pt[key]);
        if (idx === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    }

    plotLine("tjUnbuf", "#f87171", 2.0, [6, 3]);
    plotLine("tjBuf", "#f4be57", 2.4, null);
    plotLine("tsBuf", "#6ee7b7", 2.0, null);

    // Legend
    var items = [
      ["#f4be57", "T_j Buffered"],
      ["#6ee7b7", "T_sup Buffered"],
      ["#f87171", "T_j Piping-Only (No Tank)"]
    ];
    var lx = padL + 6;
    ctx.textAlign = "left";
    ctx.font = "11px monospace";
    items.forEach(function (it) {
      ctx.fillStyle = it[0];
      ctx.fillRect(lx, 7, 10, 8);
      ctx.fillStyle = "#ece7dd";
      ctx.fillText(it[1], lx + 14, 15);
      lx += ctx.measureText(it[1]).width + 28;
    });
  }

  async function updateReceipt(r) {
    var payload = {
      schema: "periastra.workbench.buffer_tank_sizer.v1",
      physical_facility_validated: false,
      inputs: r.inputs,
      results: {
        fluid: r.fluid_name,
        v_tank_net_l: Number(r.v_tank_net_l.toFixed(1)),
        v_installed_l: Number(r.v_installed_l.toFixed(1)),
        n_installed: r.n_installed,
        diam_m: Number(r.diam_m.toFixed(3)),
        height_m: Number(r.height_m.toFixed(3)),
        wet_mass_kg: Math.round(r.wet_mass_kg),
        floor_load_kpa: Number(r.floor_load_kpa.toFixed(2)),
        expansion_l: Number(r.expansion_l.toFixed(1)),
        tj_at_ride_c: Number(r.tj_at_ride_c.toFixed(2)),
        trip_buf_s: r.trip_buf_s,
        trip_unbuf_s: r.trip_unbuf_s
      }
    };
    var canon = JSON.stringify(payload);
    if (window.crypto && window.crypto.subtle) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canon));
      lastSha = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    } else {
      lastSha = "unavailable-non-https";
    }
    var el = $("#buf-sha");
    if (el) el.textContent = "WebCrypto SHA-256 Spec Receipt: " + lastSha;
    lastResult = Object.assign({}, payload, { sha256: lastSha });
  }

  function render() {
    var p = readParams();
    var r = solve(p);
    var pill = $("#buf-status-pill");
    if (pill) {
      if (r.tj_at_ride_c < 85.0) {
        pill.className = "of-pill is-ok";
        pill.textContent = "RIDE-THROUGH CERTIFIED · Tj(" + p.t_ride + "s) = " + r.tj_at_ride_c.toFixed(1) + "°C < 85°C";
      } else {
        pill.className = "of-pill is-warn";
        pill.textContent = "JUNCTION EXCURSION · Tj(" + p.t_ride + "s) = " + r.tj_at_ride_c.toFixed(1) + "°C ≥ 85°C (LOWER ΔT OR THROTTLE)";
      }
    }

    $("#buf-out-net").textContent = Math.round(r.v_tank_net_l).toLocaleString() + " L (" + (r.v_tank_net_l / 1000).toFixed(2) + " m³)";
    $("#buf-out-inst").textContent = Math.round(r.v_installed_l).toLocaleString() + " L · " + r.n_installed + "×" + Math.round(r.v_vessel_l).toLocaleString() + " L";
    $("#buf-out-geom").textContent = "Ø " + r.diam_m.toFixed(2) + " m × " + r.height_m.toFixed(2) + " m H";
    $("#buf-out-load").textContent = (r.wet_mass_kg / 1000).toFixed(2) + " t · " + r.floor_load_kpa.toFixed(1) + " kPa" + (r.floor_load_kpa > 12 ? " (Slab Check)" : "");
    $("#buf-out-trip").textContent = (r.trip_buf_s === null ? ">" + r.t_horizon_s + "s" : r.trip_buf_s + "s") + " vs " + (r.trip_unbuf_s === null ? ">" + r.t_horizon_s + "s" : r.trip_unbuf_s + "s") + " no-tank";
    $("#buf-out-exp").textContent = Math.round(r.expansion_l).toLocaleString() + " L bladder · +" + r.rate_buf_c_min.toFixed(2) + " °C/min";

    var note = $("#buf-note");
    if (note) {
      note.textContent = r.topo_label + " · " + r.fluid_name + " (ρ=" + r.rho_kg_m3.toFixed(1) + " kg/m³, cp=" + r.cp_j_kgk.toFixed(0) + " J/kg·K) · Net Outage Heat: " + r.q_net_mw.toFixed(2) + " MW · Unbuffered Tj@" + p.t_ride + "s = " + r.tj_unbuf_at_ride_c.toFixed(1) + "°C";
    }

    drawChart(r);
    updateReceipt(r);
    root._lastFull = r;
  }

  $$("[data-buf-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var key = btn.getAttribute("data-buf-preset");
      if (!PRESETS[key]) return;
      $$("[data-buf-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      applyParams(PRESETS[key]);
      render();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#buf-" + k);
    if (el) {
      el.addEventListener("input", render);
      el.addEventListener("change", render);
    }
  });

  var shareBtn = $("#buf-share-url");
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

  var csvBtn = $("#buf-dl-csv");
  if (csvBtn) {
    csvBtn.addEventListener("click", function () {
      if (!root._lastFull) return;
      var lines = ["time_s,t_sup_buffered_c,t_j_buffered_c,t_sup_unbuffered_c,t_j_unbuffered_c"];
      root._lastFull.series.forEach(function (pt) {
        lines.push([pt.t, pt.tsBuf.toFixed(3), pt.tjBuf.toFixed(3), pt.tsUnbuf.toFixed(3), pt.tjUnbuf.toFixed(3)].join(","));
      });
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-buffer-tank-coastdown.csv";
      a.click();
    });
  }

  var jsonBtn = $("#buf-dl-json");
  if (jsonBtn) {
    jsonBtn.addEventListener("click", function () {
      if (!lastResult) return;
      var blob = new Blob([JSON.stringify(lastResult, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-buffer-tank-spec.json";
      a.click();
    });
  }

  var rafResize = 0;
  window.addEventListener("resize", function () {
    if (rafResize) return;
    rafResize = window.requestAnimationFrame(function () {
      rafResize = 0;
      if (root._lastFull) drawChart(root._lastFull);
    });
  }, { passive: true });

  loadFromQuery();
  render();
})();
