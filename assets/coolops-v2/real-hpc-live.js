/* Periastra CoolOps v3.0.0 (e08635e) — Theme-Matched Dynamic 4-Archive Pure Liquid-Cooling Telemetry Player
 * Streams verbatim physical telemetry from 4 pure liquid-cooled HPC & D2C lab archives:
 *   1. Cineca Marconi100 (Bologna, Italy)
 *   2. ORNL Exascale HPC (Full 2023 Year)
 *   3. NREL / NLR ESIF HPC (Full 2024 Year)
 *   4. RISE Sweden / ZutaCore HyperCool Two-Phase D2C Lab
 * Supports live switching between Commercial Hybrid-Chiller (plant_has_chiller=True)
 * and Chiller-Free Free-Cooling (plant_has_chiller=False), and syncs live with site Light/Dark theme.
 */
(function () {
  "use strict";

  var root = document.getElementById("realHpcLivePlayer");
  if (!root) return;

  function resolveStreamUrl(raw) {
    var fallback = "/assets/coolops-v2/real-hpc-v3/real_hpc_replay_stream.json?v=20261228r4";
    if (!raw) return window.location.protocol === "file:" ? "assets/coolops-v2/real-hpc-v3/real_hpc_replay_stream.json" : fallback;
    if (window.location.protocol === "file:") return raw;
    if (raw.indexOf("http://") === 0 || raw.indexOf("https://") === 0 || raw.indexOf("/") === 0) return raw;
    var clean = raw.replace(/^(\.\.\/)+/, "");
    return clean.indexOf("assets/") === 0 ? "/" + clean : raw;
  }

  var streamUrl = resolveStreamUrl(root.getAttribute("data-stream-url"));
  var canvas = document.getElementById("realHpcCanvas");
  var ctx = canvas ? canvas.getContext("2d") : null;
  var playBtn = document.getElementById("realHpcPlayBtn");
  var speedBtn = document.getElementById("realHpcSpeedBtn");
  var plantBtn = document.getElementById("realHpcPlantBtn");
  var plantBanner = document.getElementById("rhPlantModeNote");
  var scrub = document.getElementById("realHpcScrub");
  var tabBtns = root.querySelectorAll("[data-hpc-tab]");

  var kpi1Lbl = document.getElementById("rhKpi1Lbl");
  var kpi1Val = document.getElementById("rhKpi1Val");
  var kpi2Lbl = document.getElementById("rhKpi2Lbl");
  var kpi2Val = document.getElementById("rhKpi2Val");
  var kpi3Lbl = document.getElementById("rhKpi3Lbl");
  var kpi3Val = document.getElementById("rhKpi3Val");
  var kpi4Lbl = document.getElementById("rhKpi4Lbl");
  var kpi4Val = document.getElementById("rhKpi4Val");
  var statusEl = document.getElementById("rhStatusPill");
  var headlineEl = document.getElementById("rhHeadline");
  var timeEl = document.getElementById("rhTimeLbl");

  var DATA = null;
  var activeKey = "marconi100";
  var plantMode = "hybrid_chiller"; // "hybrid_chiller" | "chiller_free"
  var idx = 0;
  var playing = true;
  var speeds = [1, 3, 8];
  var speedIdx = 0;
  var lastTick = 0;
  var pulsePhase = 0;

  function isLight() {
    return document.documentElement.getAttribute("data-theme") === "light";
  }

  function palette() {
    if (isLight()) {
      return {
        bg0: "#fffcf7",
        bg1: "#faf5ed",
        bg2: "#f3eadc",
        grid: "rgba(154,104,20,0.13)",
        axisText: "#4e4238",
        legendText: "#1a1410",
        copper: "#c84b18",
        copperGlow: "rgba(200,75,24,0.22)",
        cyan: "#9a6814",
        cyanGhost: "rgba(154,104,20,0.22)",
        jade: "#127a54",
        jadeBandTop: "rgba(18,122,84,0.16)",
        jadeBandBot: "rgba(18,122,84,0.03)",
        violet: "#786a5c",
        gold: "#b4690e",
        crimson: "#ba2550",
        barCur: "rgba(200,75,24,0.42)",
        barPast: "rgba(154,104,20,0.14)",
        dotStroke: "#1a1410",
        tabBg: "rgba(200,75,24,0.12)",
        tabText: "#7c2d12",
      };
    }
    return {
      bg0: "#171310",
      bg1: "#120f0d",
      bg2: "#090807",
      grid: "rgba(245,190,91,0.11)",
      axisText: "#c4b8a6",
      legendText: "#f6f0e6",
      copper: "#ff7a45",
      copperGlow: "rgba(255,122,69,0.32)",
      cyan: "#f5be5b",
      cyanGhost: "rgba(245,190,91,0.20)",
      jade: "#34d399",
      jadeBandTop: "rgba(52,211,153,0.19)",
      jadeBandBot: "rgba(52,211,153,0.03)",
      violet: "#e8d5b5",
      gold: "#f5be5b",
      crimson: "#e64973",
      barCur: "rgba(255,122,69,0.48)",
      barPast: "rgba(245,190,91,0.13)",
      dotStroke: "#f6f0e6",
      tabBg: "linear-gradient(135deg, rgba(255,122,69,0.24), rgba(245,190,91,0.14))",
      tabText: "#f6f0e6",
    };
  }

  function setText(el, txt) {
    if (el) el.textContent = txt;
  }

  function currentDataset() {
    return DATA && DATA.datasets ? DATA.datasets[activeKey] : null;
  }

  function currentArchive() {
    return DATA && DATA.archives ? DATA.archives[activeKey] : null;
  }

  function fmtSignedPct(val, invertSign) {
    var v = invertSign ? -val : val;
    return (v > 0 ? "+" : "") + v.toFixed(2) + "%";
  }

  function fmtUsd(val) {
    if (val >= 1000000) return "$" + (val / 1000000).toFixed(2) + "M/yr";
    return "$" + Math.round(val / 1000).toLocaleString() + "k/yr";
  }

  function syncConsistentTable() {
    if (!DATA || !DATA.archives) return;
    var modeKey = plantMode;
    var keys = ["marconi100", "ornl_exascale", "nrel_esif", "rise_zutacore"];
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      var a = DATA.archives[k];
      if (!a || !a[modeKey]) continue;
      var m = a[modeKey];
      var cCool = document.querySelector('[data-rh-cell="' + k + ':cool"]');
      var cWall = document.querySelector('[data-rh-cell="' + k + ':wall"]');
      var cUsd  = document.querySelector('[data-rh-cell="' + k + ':usd"]');
      var cSafe = document.querySelector('[data-rh-cell="' + k + ':safe"]');
      if (cCool) {
        if (modeKey === "hybrid_chiller") {
          cCool.textContent = "-" + m.cooling_energy_saved_pct.toFixed(1) + "% cooling (chiller -" + m.chiller_saved_pct.toFixed(1) + "%)";
        } else {
          cCool.textContent = "Pump " + (m.pump_saved_pct >= 0 ? "-" : "+") + Math.abs(m.pump_saved_pct).toFixed(1) + "% · IT leak " + (m.it_leakage_saved_pct >= 0 ? "-" : "+") + Math.abs(m.it_leakage_saved_pct).toFixed(2) + "%";
        }
      }
      if (cWall) cWall.textContent = "-" + m.net_wall_plug_saved_pct.toFixed(2) + "% net";
      if (cUsd)  cUsd.textContent = fmtUsd(m.annualized_10mw_usd_saved) + " (" + Math.round(m.annualized_10mw_mwh_saved).toLocaleString() + " MWh)";
      if (cSafe) {
        var bTot = m.bms_dew_breaches + m.bms_n1_failures + m.bms_tj_breaches;
        cSafe.textContent = (bTot > 0 ? bTot + " BMS fails -> 0" : "0 breaches") + " · " + m.avg_step_ms.toFixed(2) + " ms";
      }
    }
    if (plantBtn) {
      plantBtn.textContent = modeKey === "hybrid_chiller"
        ? "Mode: Hybrid-Chiller ⇄ Chiller-Free"
        : "Mode: Chiller-Free ⇄ Hybrid-Chiller";
    }
    if (plantBanner) {
      plantBanner.textContent = modeKey === "hybrid_chiller"
        ? "Active Mode: Commercial Hybrid-Chiller Liquid AI Plant (plant_has_chiller=True) — CoolOps floats coolant warm to eliminate mechanical chiller trimming (-50% to -70% cooling, -3.6% to -10.2% net wall-plug)."
        : "Active Mode: Chiller-Free Warm-Water / Cooling-Tower Plant (plant_has_chiller=False, 0 mechanical chiller) — CoolOps trims CDU pumps and lowers silicon leakage via free cooling (-0.27% to -2.74% net wall-plug, $39k-$268k/yr per 10 MW).";
    }
  }

  function styleTabs() {
    var p = palette();
    for (var m = 0; m < tabBtns.length; m++) {
      var isAct = tabBtns[m].getAttribute("data-hpc-tab") === activeKey;
      tabBtns[m].classList.toggle("active", isAct);
      tabBtns[m].style.borderColor = isAct ? p.copper : "";
      tabBtns[m].style.color = isAct ? p.tabText : "";
      tabBtns[m].style.background = isAct ? p.tabBg : "";
      tabBtns[m].style.boxShadow = isAct ? "0 0 12px " + p.copperGlow : "";
    }
  }

  function updateReadouts(ds, arch, frame, frameIdx) {
    if (!ds || !arch || !frame) return;
    var m = arch[plantMode];
    var isHyb = plantMode === "hybrid_chiller";
    var tsupO = isHyb ? frame.h_tsup : frame.c_tsup;
    var bWall = isHyb ? frame.h_b_wall : frame.c_b_wall;
    var oWall = isHyb ? frame.h_o_wall : frame.c_o_wall;
    var stepSavePct = bWall > 0 ? ((bWall - oWall) / bWall) * 100.0 : 0.0;

    setText(
      headlineEl,
      ds.name + " · DOI " + ds.doi + " — " +
      (isHyb ? "Hybrid-Chiller" : "Chiller-Free") +
      " Net Wall-Plug -" + m.net_wall_plug_saved_pct.toFixed(2) + "% (" + fmtUsd(m.annualized_10mw_usd_saved) + " / 10 MW) · " + m.avg_step_ms.toFixed(2) + " ms/step"
    );
    setText(timeEl, frame.lbl + "  (" + (frameIdx + 1) + "/" + ds.frames.length + " live frames · " + ds.total_steps.toLocaleString() + " real liquid steps)");
    setText(statusEl, "Safe Advisory · writes=0");

    if (activeKey === "marconi100") {
      setText(kpi1Lbl, "Measured Rack IT Load");
      setText(kpi1Val, frame.pwr.toFixed(1) + " kW (144 V100s)");
      setText(kpi2Lbl, "Measured vs Zero-Shot T_j");
      setText(kpi2Val, frame.meas.toFixed(1) + " vs " + frame.pred.toFixed(1) + " °C");
      setText(kpi3Lbl, "CoolOps Advisory T_sup");
      setText(kpi3Val, tsupO.toFixed(1) + " °C (BMS 20.0 °C)");
      setText(kpi4Lbl, "Live Wall-Plug Saved");
      setText(kpi4Val, fmtSignedPct(stepSavePct, true) + " (" + fmtUsd(m.annualized_10mw_usd_saved) + ")");
    } else if (activeKey === "ornl_exascale") {
      setText(kpi1Lbl, "Exascale Liquid IT Load");
      setText(kpi1Val, frame.mw.toFixed(2) + " MW (PG35)");
      setText(kpi2Lbl, "ORNL Measured vs Dew");
      setText(kpi2Val, frame.tsup_m.toFixed(1) + " °C · Dew " + frame.t_dew.toFixed(1) + " °C");
      setText(kpi3Lbl, "CoolOps Advisory T_sup");
      setText(kpi3Val, tsupO.toFixed(1) + " °C (0 dew fails)");
      setText(kpi4Lbl, "Live Wall-Plug Saved");
      setText(kpi4Val, fmtSignedPct(stepSavePct, true) + " (" + fmtUsd(m.annualized_10mw_usd_saved) + ")");
    } else if (activeKey === "nrel_esif") {
      setText(kpi1Lbl, "ESIF Liquid IT Load");
      setText(kpi1Val, frame.mw.toFixed(2) + " MW (Golden, CO)");
      setText(kpi2Lbl, "Outdoor Air / Dew Floor");
      setText(kpi2Val, frame.tamb.toFixed(1) + " °C / " + frame.t_dew.toFixed(1) + " °C");
      setText(kpi3Lbl, "CoolOps Advisory T_sup");
      setText(kpi3Val, tsupO.toFixed(1) + " °C (BMS 20.0 °C)");
      setText(kpi4Lbl, "Live Wall-Plug Saved");
      setText(kpi4Val, fmtSignedPct(stepSavePct, true) + " (" + fmtUsd(m.annualized_10mw_usd_saved) + ")");
    } else {
      setText(kpi1Lbl, "18-CPU Two-Phase Load");
      setText(kpi1Val, frame.pwr.toFixed(0) + " W (" + frame.flux.toFixed(1) + " W/cm²)");
      setText(kpi2Lbl, "Two-Phase CPU / Vapor");
      setText(kpi2Val, frame.cpu_c.toFixed(1) + " °C / " + frame.vap_c.toFixed(1) + " °C");
      setText(kpi3Lbl, "Domain 1 Kandlikar DNBR");
      setText(kpi3Val, frame.dnbr.toFixed(1) + "× CHF (0 Ledinegg)");
      setText(kpi4Lbl, "CoolOps T_sup / Wall-Plug");
      setText(kpi4Val, tsupO.toFixed(1) + " °C · " + fmtSignedPct(stepSavePct, true));
    }
  }

  function draw() {
    var ds = currentDataset();
    var arch = currentArchive();
    if (!ds || !arch || !ctx || !canvas) return;
    var frames = ds.frames;
    if (!frames || !frames.length) return;
    var n = frames.length;
    var cur = Math.max(0, Math.min(n - 1, idx));
    var p = palette();
    var isHyb = plantMode === "hybrid_chiller";
    var tsupKey = isHyb ? "h_tsup" : "c_tsup";

    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = canvas.clientWidth || 860;
    var h = canvas.clientHeight || 340;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    var bgGrad = ctx.createRadialGradient(w * 0.55, h * 0.15, 20, w * 0.5, h * 0.5, w * 0.85);
    bgGrad.addColorStop(0, p.bg0);
    bgGrad.addColorStop(0.55, p.bg1);
    bgGrad.addColorStop(1, p.bg2);
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, w, h);

    var padL = 54, padR = 34, padT = 36, padB = 36;
    var plotW = w - padL - padR;
    var plotH = h - padT - padB;

    var yMin = 10, yMax = 90, yStep = 15, unit = "°C";
    if (activeKey === "ornl_exascale") { yMin = 4; yMax = 38; yStep = 6; }
    if (activeKey === "nrel_esif") { yMin = -25; yMax = 40; yStep = 10; }
    if (activeKey === "rise_zutacore") { yMin = 15; yMax = 72; yStep = 10; }

    function xPos(i) { return padL + (n <= 1 ? 0 : (i / (n - 1)) * plotW); }
    function yPos(v) { return padT + plotH - ((v - yMin) / (yMax - yMin)) * plotH; }

    // Grid
    ctx.strokeStyle = p.grid;
    ctx.lineWidth = 1;
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = p.axisText;
    for (var yv = yMin; yv <= yMax + 0.01; yv += yStep) {
      var yp = yPos(yv);
      ctx.beginPath(); ctx.moveTo(padL, yp); ctx.lineTo(w - padR, yp); ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(Math.round(yv) + unit, padL - 8, yp + 4);
    }

    // Power bars along bottom 22%
    var pKey = (activeKey === "marconi100" || activeKey === "rise_zutacore") ? "pwr" : "mw";
    var pMax = activeKey === "marconi100" ? 65 : (activeKey === "rise_zutacore" ? 2400 : (activeKey === "ornl_exascale" ? 30 : 4.2));
    var barW = Math.max(1.5, plotW / n - 0.6);
    for (var b = 0; b <= cur; b++) {
      var bh = Math.max(2, (frames[b][pKey] / pMax) * (plotH * 0.22));
      ctx.fillStyle = b === cur ? p.barCur : p.barPast;
      ctx.fillRect(xPos(b) - barW / 2, padT + plotH - bh, barW, bh);
    }

    function fillBand(keyTop, keyBot, limit) {
      var end = Math.min(n - 1, limit);
      if (end < 1) return;
      ctx.save();
      var grad = ctx.createLinearGradient(0, padT, 0, padT + plotH);
      grad.addColorStop(0, p.jadeBandTop);
      grad.addColorStop(1, p.jadeBandBot);
      ctx.fillStyle = grad;
      ctx.beginPath();
      for (var i = 0; i <= end; i++) {
        var px = xPos(i), py = yPos(frames[i][keyTop]);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      for (var j = end; j >= 0; j--) {
        ctx.lineTo(xPos(j), yPos(frames[j][keyBot]));
      }
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    function plotSeries(key, color, width, dash, limit, glow) {
      var end = Math.min(n - 1, limit);
      if (end < 1) return;
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      ctx.lineJoin = "round";
      ctx.lineCap = "round";
      ctx.setLineDash(dash || []);
      if (glow && !isLight()) { ctx.shadowColor = color; ctx.shadowBlur = 9; }
      ctx.beginPath();
      for (var i = 0; i <= end; i++) {
        var px = xPos(i), py = yPos(frames[i][key]);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.restore();
    }

    function drawRefLine(val, color, label) {
      var yvLine = yPos(val);
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.3;
      ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(padL, yvLine); ctx.lineTo(w - padR, yvLine); ctx.stroke();
      ctx.fillStyle = color;
      ctx.textAlign = "right";
      ctx.font = "600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.fillText(label, w - padR - 4, yvLine - 5);
      ctx.restore();
    }

    if (activeKey === "marconi100") {
      drawRefLine(85, p.crimson, "85 °C CBF Thermal Barrier");
      plotSeries("meas", p.cyanGhost, 1.2, [], n - 1, false);
      plotSeries("meas", p.cyan, 2.2, [], cur, true);
      plotSeries("pred", p.copper, 2.2, [6, 3], cur, true);
      plotSeries("hbm_m", p.violet, 1.5, [], cur, false);
      plotSeries(tsupKey, p.jade, 1.8, [], cur, false);
    } else if (activeKey === "ornl_exascale") {
      drawRefLine(20.0, p.crimson, "Static BMS Fixed 20.0 °C (84 dew fails)");
      fillBand(tsupKey, "t_dew", cur);
      plotSeries("tsup_m", p.cyanGhost, 1.2, [], n - 1, false);
      plotSeries("tsup_m", p.cyan, 1.8, [], cur, false);
      plotSeries(tsupKey, p.copper, 2.4, [], cur, true);
      plotSeries("t_dew", p.jade, 1.6, [5, 3], cur, false);
    } else if (activeKey === "nrel_esif") {
      drawRefLine(20.0, p.crimson, "Static BMS Fixed 20.0 °C");
      fillBand(tsupKey, "t_dew", cur);
      plotSeries("tamb", "rgba(148,163,184,0.28)", 1.3, [], n - 1, false);
      plotSeries("tamb", p.axisText, 1.5, [], cur, false);
      plotSeries("t_dew", p.cyan, 1.6, [5, 3], cur, false);
      plotSeries(tsupKey, p.copper, 2.4, [], cur, true);
    } else {
      drawRefLine(20.0, p.crimson, "Static BMS 20.0 °C (473 dew fails)");
      fillBand("cpu_c", "vap_c", cur);
      plotSeries("cpu_c", p.cyanGhost, 1.2, [], n - 1, false);
      plotSeries("cpu_c", p.cyan, 2.2, [], cur, true);
      plotSeries("vap_c", p.gold, 1.9, [5, 3], cur, false);
      plotSeries(tsupKey, p.copper, 2.2, [], cur, true);
    }

    // Live vertical beam + beacon
    var cx = xPos(cur);
    ctx.save();
    ctx.strokeStyle = p.copper;
    ctx.globalAlpha = 0.55;
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(cx, padT); ctx.lineTo(cx, padT + plotH); ctx.stroke();
    ctx.globalAlpha = 1.0;

    var dotVal = activeKey === "marconi100" ? frames[cur].pred : frames[cur][tsupKey];
    var cy = yPos(dotVal);
    ctx.fillStyle = p.copperGlow;
    ctx.beginPath(); ctx.arc(cx, cy, 7 + 2.5 * Math.sin(pulsePhase), 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = p.copper;
    ctx.beginPath(); ctx.arc(cx, cy, 4.6, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = p.dotStroke; ctx.lineWidth = 1.6; ctx.stroke();
    ctx.restore();

    // Legend bar (auto-wraps cleanly on narrow mobile viewports)
    var modeLbl = isHyb ? "Hybrid" : "Chiller-Free";
    var legends = activeKey === "marconi100"
      ? [["Measured V100", p.cyan], ["CoolOps T_j", p.copper], ["HBM2", p.violet], ["T_sup (" + modeLbl + ")", p.jade]]
      : activeKey === "ornl_exascale"
      ? [["ORNL T_sup", p.cyan], ["CoolOps (" + modeLbl + ")", p.copper], ["Dew Floor", p.jade]]
      : activeKey === "nrel_esif"
      ? [["Outdoor Air", p.axisText], ["CoolOps (" + modeLbl + ")", p.copper], ["Dew Floor", p.cyan]]
      : [["2-Phase CPU", p.cyan], ["Vapor (45°C)", p.gold], ["CoolOps (" + modeLbl + ")", p.copper]];

    var lx = padL, ly = 13;
    ctx.font = "600 10.5px system-ui, -apple-system, sans-serif";
    ctx.textAlign = "left";
    for (var j = 0; j < legends.length; j++) {
      var itemW = ctx.measureText(legends[j][0]).width + 26;
      if (lx + itemW > w - padR && lx > padL) {
        lx = padL;
        ly += 14;
      }
      ctx.fillStyle = legends[j][1];
      ctx.fillRect(lx, ly, 12, 3.2);
      ctx.fillStyle = p.legendText;
      ctx.fillText(legends[j][0], lx + 16, ly + 4.5);
      lx += itemW;
    }

    // X-axis ticks (keep first and last labels strictly inside canvas bounds)
    ctx.fillStyle = p.axisText;
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    var ticks = 6;
    for (var t = 0; t <= ticks; t++) {
      var ti = Math.round((t / ticks) * (n - 1));
      ctx.textAlign = t === 0 ? "left" : (t === ticks ? "right" : "center");
      ctx.fillText(frames[ti].lbl, xPos(ti), h - 11);
    }

    if (scrub) {
      scrub.max = String(n - 1);
      scrub.value = String(cur);
    }
    updateReadouts(ds, arch, frames[cur], cur);
  }

  function loop(ts) {
    pulsePhase = (ts || 0) * 0.006;
    if (DATA) {
      var ds = currentDataset();
      var interval = 115 / speeds[speedIdx];
      if (playing && ds && ts - lastTick >= interval) {
        lastTick = ts;
        idx = (idx + 1) % ds.frames.length;
      }
      draw();
    }
    window.requestAnimationFrame(loop);
  }

  for (var k = 0; k < tabBtns.length; k++) {
    tabBtns[k].addEventListener("click", function (ev) {
      var key = ev.currentTarget.getAttribute("data-hpc-tab");
      if (!key || !DATA || !DATA.datasets[key]) return;
      activeKey = key;
      idx = 0;
      styleTabs();
      draw();
    });
  }

  if (plantBtn) {
    plantBtn.addEventListener("click", function () {
      plantMode = plantMode === "hybrid_chiller" ? "chiller_free" : "hybrid_chiller";
      syncConsistentTable();
      draw();
    });
  }

  if (playBtn) {
    playBtn.addEventListener("click", function () {
      playing = !playing;
      playBtn.textContent = playing ? "Pause Live Replay" : "Play Live Replay";
    });
  }

  if (speedBtn) {
    speedBtn.addEventListener("click", function () {
      speedIdx = (speedIdx + 1) % speeds.length;
      speedBtn.textContent = speeds[speedIdx] + "× Speed";
    });
  }

  if (scrub) {
    scrub.addEventListener("input", function () {
      playing = false;
      if (playBtn) playBtn.textContent = "Play Live Replay";
      idx = parseInt(scrub.value, 10) || 0;
      draw();
    });
  }

  window.addEventListener("resize", draw);
  window.addEventListener("periastra:themechange", function () {
    styleTabs();
    draw();
  });
  if (typeof MutationObserver !== "undefined") {
    new MutationObserver(function () {
      styleTabs();
      draw();
    }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  }

  fetch(streamUrl)
    .then(function (r) { return r.json(); })
    .then(function (d) {
      DATA = d;
      idx = 0;
      styleTabs();
      syncConsistentTable();
      draw();
      window.requestAnimationFrame(loop);
    })
    .catch(function (err) {
      setText(headlineEl, "Real liquid-cooling stream unavailable offline: " + err);
    });
})();
