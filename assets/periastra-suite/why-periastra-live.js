/* Periastra Labs — Dynamic "Why Periastra?" Multi-Product ROI, TCO & Verification Engine
 * Interactive 4-product economics & cost-of-failure simulator + animated HTML5 canvas bar comparison
 * + filterable buyer comparison matrix. Zero external dependencies, theme-aware (dark/light).
 */
(function () {
  "use strict";

  var EU_COOLOPS = {
    florence: {
      name: "Florence, Italy", peakC: 38.7,
      pue: { elec: 352941, water: 52114, carbon: 33361, hp: 45055, wkSavedKl: 702.0, wkPct: 32.5, peakHr: 19.54, retLift: 1.2, copGain: 2.6 },
      eed: { elec: 300100, water: 54120, carbon: 28400, hp: 66364, wkSavedKl: 731.8, wkPct: 33.8, peakHr: 19.54, retLift: 2.9, copGain: 6.8 }
    },
    milan: {
      name: "Milan, Italy", peakC: 35.9,
      pue: { elec: 365507, water: 54045, carbon: 35458, hp: 40694, wkSavedKl: 883.7, wkPct: 37.9, peakHr: 18.64, retLift: 1.1, copGain: 2.4 },
      eed: { elec: 311500, water: 56100, carbon: 30200, hp: 63204, wkSavedKl: 917.0, wkPct: 39.4, peakHr: 18.64, retLift: 2.8, copGain: 6.7 }
    },
    bologna: {
      name: "Bologna (CINECA), Italy", peakC: 36.9,
      pue: { elec: 394660, water: 56791, carbon: 37887, hp: 54604, wkSavedKl: 845.0, wkPct: 36.9, peakHr: 19.10, retLift: 1.4, copGain: 3.2 },
      eed: { elec: 342100, water: 58400, carbon: 32900, hp: 78611, wkSavedKl: 869.3, wkPct: 38.0, peakHr: 19.10, retLift: 3.1, copGain: 7.5 }
    },
    frankfurt: {
      name: "Frankfurt, Germany", peakC: 38.3,
      pue: { elec: 313169, water: 29410, carbon: 35448, hp: 0, wkSavedKl: 701.8, wkPct: 41.2, peakHr: 18.94, retLift: 0.0, copGain: 0.0 },
      eed: { elec: 247200, water: 30150, carbon: 27980, hp: 18662, wkSavedKl: 718.6, wkPct: 42.2, peakHr: 18.94, retLift: 1.9, copGain: 4.4 }
    }
  };

  function routePath(p) {
    if (!p || p.charAt(0) === "/" || /^https?:\/\//i.test(p)) return p;
    if (window.location.protocol === "file:") return p;
    var hashParts = p.split("#");
    var baseAndQuery = hashParts[0].split("?");
    var base = baseAndQuery[0].replace(/^\.\//, "").replace(/\.html$/i, "");
    var query = baseAndQuery.length > 1 ? "?" + baseAndQuery.slice(1).join("?") : "";
    var hash = hashParts.length > 1 ? "#" + hashParts.slice(1).join("#") : "";
    return "/" + base + query + hash;
  }

  function fmtMoney(v, sym) {
    return (sym || "€") + Math.round(v).toLocaleString("en-US");
  }

  function isLight() {
    return document.documentElement.getAttribute("data-theme") === "light";
  }

  // Interactive 4-System ROI Simulator
  var activeSys = "coolops";
  var coolMode = "pue";

  var sysTabs = Array.prototype.slice.call(document.querySelectorAll("[data-why-sys]"));
  var ctrlPanels = Array.prototype.slice.call(document.querySelectorAll("[data-why-ctrl]"));
  var cv = document.getElementById("whyRoiCanvas");

  function drawChart(bars, unitPrefix) {
    if (!cv) return;
    var ctx = cv.getContext("2d");
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var rect = cv.getBoundingClientRect();
    var W = Math.max(320, Math.floor(rect.width));
    var H = 250;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var light = isLight();
    ctx.fillStyle = light ? "#fffcf7" : "#0b0907";
    ctx.fillRect(0, 0, W, H);

    var pad = { l: 24, r: 24, t: 30, b: 44 };
    var pw = W - pad.l - pad.r;
    var ph = H - pad.t - pad.b;
    var maxVal = Math.max.apply(null, bars.map(function (b) { return b.val; }).concat([1]));

    // Subtle grid lines
    ctx.strokeStyle = light ? "rgba(120,90,60,0.12)" : "rgba(245,190,91,0.12)";
    ctx.lineWidth = 1;
    for (var g = 0; g <= 3; g++) {
      var gy = pad.t + ph * (g / 3);
      ctx.beginPath();
      ctx.moveTo(pad.l, gy);
      ctx.lineTo(W - pad.r, gy);
      ctx.stroke();
    }

    var n = bars.length;
    var slotW = pw / n;
    var barW = Math.min(92, slotW * 0.56);

    bars.forEach(function (b, idx) {
      var bh = Math.max(6, (b.val / maxVal) * (ph - 10));
      var x = pad.l + idx * slotW + (slotW - barW) / 2;
      var y = pad.t + ph - bh;

      ctx.fillStyle = b.col;
      ctx.beginPath();
      ctx.roundRect ? ctx.roundRect(x, y, barW, bh, [6, 6, 0, 0]) : ctx.rect(x, y, barW, bh);
      ctx.fill();

      ctx.fillStyle = light ? "#1a1410" : "#f6f0e6";
      ctx.font = "700 11px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText(fmtMoney(b.val, unitPrefix), x + barW / 2, y - 8);

      ctx.fillStyle = light ? "#5c4f42" : "#b8ab9a";
      ctx.font = "600 10px ui-monospace, monospace";
      ctx.fillText(b.label, x + barW / 2, H - 16);
    });
    ctx.textAlign = "left";
  }

  function recalc() {
    var k1L = document.getElementById("whyK1Lbl"), k1V = document.getElementById("whyK1Val");
    var k2L = document.getElementById("whyK2Lbl"), k2V = document.getElementById("whyK2Val");
    var k3L = document.getElementById("whyK3Lbl"), k3V = document.getElementById("whyK3Val");
    var k4L = document.getElementById("whyK4Lbl"), k4V = document.getElementById("whyK4Val");
    var cta = document.getElementById("whyCtaBtn");
    var note = document.getElementById("whyChartNote");

    if (activeSys === "coolops") {
      var mw = parseFloat(document.getElementById("wCoMw").value || "10");
      var hubKey = document.getElementById("wCoHub").value || "bologna";
      var hub = EU_COOLOPS[hubKey] || EU_COOLOPS.bologna;
      var d = hub[coolMode];
      var s = mw / 10.0;
      var elec = d.elec * s;
      var water = d.water * s;
      var carb = d.carbon * s;
      var hp = d.hp * s;
      var totalYr = elec + water + carb + hp;
      var fiveYr = totalYr * 5.0;
      document.getElementById("wCoMwOut").textContent = mw + " MW IT";

      k1L.textContent = "Total 4-Stream Value / Yr"; k1V.textContent = fmtMoney(totalYr, "€");
      k2L.textContent = "5-Year Cumulative Value"; k2V.textContent = fmtMoney(fiveYr, "€");
      k3L.textContent = "Hottest-Week Water Cut"; k3V.textContent = "-" + Math.round(d.wkSavedKl * s).toLocaleString("en-US") + "k L (" + d.wkPct + "%)";
      k4L.textContent = "Return Lift / HP COP Gain"; k4V.textContent = "+" + d.retLift.toFixed(1) + " °C (+" + d.copGain.toFixed(1) + "% COP)";
      if (cta) { cta.href = routePath("coolops/deployment.html#pilot-request"); cta.textContent = "Scope 14-Day Read-Only Shadow Pilot ->"; }
      if (note) note.textContent = hub.name + " (2025 ERA5, peak " + hub.peakC + " °C): peak-hour evap ceiling " + (d.peakHr * s).toFixed(1) + " m3/hr. Verified 113/113 tests + 6/6 live Modbus/BACnet/Redfish FAT.";
      drawChart([
        { label: "Electricity", val: elec, col: "#ff7a45" },
        { label: "Water/Sewer", val: water, col: "#38bdf8" },
        { label: "EU ETS CO2", val: carb, col: "#34d399" },
        { label: "EED Heat-Pump", val: Math.max(1, hp), col: "#f5be5b" }
      ], "€");
    } else if (activeSys === "traceproof") {
      var boards = parseInt(document.getElementById("wTpBoards").value || "8", 10);
      var respin = parseInt(document.getElementById("wTpCost").value || "14", 10) * 1000;
      var failPct = parseInt(document.getElementById("wTpFail").value || "45", 10);
      document.getElementById("wTpBoardsOut").textContent = boards + " boards/yr";
      document.getElementById("wTpCostOut").textContent = "€" + (respin / 1000) + "k / respin";
      document.getElementById("wTpFailOut").textContent = failPct + "% spin-1 fail";

      var baselineLoss = boards * (failPct / 100) * respin;
      var avoided = baselineLoss * 0.78;
      var legacySeat = 55000;
      var tpCost = boards <= 4 ? 1000 * boards : 2388;
      var netSave = avoided + Math.max(0, legacySeat - tpCost);
      var weeks = Math.round(boards * (failPct / 100) * 0.78 * 4.5);

      k1L.textContent = "Avoided EMC Respin Loss / Yr"; k1V.textContent = fmtMoney(avoided, "€");
      k2L.textContent = "Schedule Recovered"; k2V.textContent = weeks + " eng weeks";
      k3L.textContent = "Software Cost vs. Legacy"; k3V.textContent = fmtMoney(tpCost, "€") + " vs. €55k";
      k4L.textContent = "Real-Board Speed Proof"; k4V.textContent = "677 ms (34 MB 8L)";
      if (cta) { cta.href = routePath("contact.html?preset=traceproof-sprint#inquire"); cta.textContent = "Book Pre-Compliance Review ->"; }
      if (note) note.textContent = "Verified on Antmicro 34 MB 8-layer Jetson Orin Baseboard (677 ms, Kirchhoff 1.45e-8) and OLIMEX ESP32-PoE (2.23 s) with Berkeley ngspice-47 PDN parity.";
      drawChart([
        { label: "Expected Respins", val: baselineLoss, col: "#e64973" },
        { label: "Legacy FEM Seat", val: legacySeat, col: "#94a3b8" },
        { label: "Avoided Loss", val: avoided, col: "#34d399" },
        { label: "TraceProof Cost", val: tpCost, col: "#f5be5b" }
      ], "€");
    } else if (activeSys === "phyx") {
      var runs = parseInt(document.getElementById("wPxRuns").value || "12", 10);
      var runCost = parseInt(document.getElementById("wPxCost").value || "45", 10) * 1000;
      var hackPct = parseInt(document.getElementById("wPxHack").value || "35", 10);
      document.getElementById("wPxRunsOut").textContent = runs + " runs/yr";
      document.getElementById("wPxCostOut").textContent = "$" + (runCost / 1000) + "k / run";
      document.getElementById("wPxHackOut").textContent = hackPct + "% hacked";

      var wasted = runs * (hackPct / 100) * runCost;
      var saved = wasted * 0.95;
      k1L.textContent = "Saved GPU Post-Training Spend"; k1V.textContent = fmtMoney(saved, "$");
      k2L.textContent = "Adversarial Hack Catch Rate"; k2V.textContent = "9 / 9 (100%)";
      k3L.textContent = "Naive Single-Solver Graders"; k3V.textContent = "9 / 9 Fooled";
      k4L.textContent = "Enterprise Diligence Gates"; k4V.textContent = "14 / 14 Pass (1.87 s)";
      if (cta) { cta.href = routePath("contact.html?preset=rlvr#inquire"); cta.textContent = "Scope 9-World RLVR Pilot ->"; }
      if (note) note.textContent = "Dual-solver physical-law worlds catch 9/9 reward hackers across GRPO/TRL pipelines (18/18 pytest suite verified).";
      drawChart([
        { label: "Total Compute", val: runs * runCost, col: "#94a3b8" },
        { label: "Hacked Waste", val: wasted, col: "#e64973" },
        { label: "Compute Saved", val: saved, col: "#34d399" }
      ], "$");
    } else {
      var gmw = parseInt(document.getElementById("wGpMw").value || "150", 10);
      var outK = parseInt(document.getElementById("wGpOut").value || "180", 10) * 1000;
      document.getElementById("wGpMwOut").textContent = gmw + " MW campus";
      document.getElementById("wGpOutOut").textContent = "$" + (outK / 1000) + "k / trip hr";

      var annualRisk = outK * 3.5 * (gmw / 100);
      var mitigated = annualRisk * 0.80;
      k1L.textContent = "Avoided Trip / Outage Exposure"; k1V.textContent = fmtMoney(mitigated, "$");
      k2L.textContent = "Metal GPU Screening Rate"; k2V.textContent = "343,000 sweeps/s";
      k3L.textContent = "Berkeley ngspice-47 Parity"; k3V.textContent = "0.0027% max delta";
      k4L.textContent = "Automated Verification"; k4V.textContent = "47 / 47 Pass";
      if (cta) { cta.href = routePath("contact.html#inquire"); cta.textContent = "Scope Substation EMT Pilot ->"; }
      if (note) note.textContent = "354-node IEEE 118-Bus 3-phase EMT in 164 ms + 120 m FDTD 800VDC busway + IEEE C37.111 COMTRADE export.";
      drawChart([
        { label: "Annual Trip Risk", val: annualRisk, col: "#e64973" },
        { label: "Risk Mitigated", val: mitigated, col: "#34d399" },
        { label: "Legacy EMT Suite", val: 95000, col: "#94a3b8" }
      ], "$");
    }
  }

  sysTabs.forEach(function (b) {
    b.addEventListener("click", function () {
      activeSys = b.getAttribute("data-why-sys");
      sysTabs.forEach(function (x) {
        var on = x === b;
        x.classList.toggle("active", on);
        x.setAttribute("aria-selected", on ? "true" : "false");
      });
      ctrlPanels.forEach(function (p) {
        p.hidden = p.getAttribute("data-why-ctrl") !== activeSys;
      });
      recalc();
    });
  });

  ["wCoMw", "wCoHub", "wTpBoards", "wTpCost", "wTpFail", "wPxRuns", "wPxCost", "wPxHack", "wGpMw", "wGpOut"].forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.addEventListener("input", recalc);
    if (el) el.addEventListener("change", recalc);
  });

  var coModeBtn = document.getElementById("wCoModeBtn");
  if (coModeBtn) {
    coModeBtn.addEventListener("click", function () {
      coolMode = coolMode === "pue" ? "eed" : "pue";
      coModeBtn.textContent = coolMode === "eed" ? "Mode: EU EED District Heat" : "Mode: Pure PUE + Water";
      recalc();
    });
  }

  // Filterable Buyer Comparison Matrix
  var mBtns = Array.prototype.slice.call(document.querySelectorAll("[data-why-filter]"));
  var mRows = Array.prototype.slice.call(document.querySelectorAll("[data-why-cat]"));
  mBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      var f = b.getAttribute("data-why-filter");
      mBtns.forEach(function (x) { x.classList.toggle("active", x === b); });
      mRows.forEach(function (r) {
        r.hidden = (f !== "all" && r.getAttribute("data-why-cat") !== f);
      });
    });
  });

  recalc();
  window.addEventListener("resize", recalc);
  var tBtn = document.getElementById("themeToggleBtn");
  if (tBtn) tBtn.addEventListener("click", function () { setTimeout(recalc, 40); });
})();
