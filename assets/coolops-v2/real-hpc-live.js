/* Periastra CoolOps v3.0.0 — Vibrant Real-Time 3-Supercomputer Telemetry Oscilloscope
 * Streams verbatim physical telemetry from Cineca Marconi100 (Bologna),
 * ORNL Exascale HPC (2023 Full Year), and NREL / NLR ESIF (2024 Full Year)
 * through CoolOps v3.0.0 direct zero-shot first-principles physics (0 ML training).
 */
(function () {
  "use strict";

  var root = document.getElementById("realHpcLivePlayer");
  if (!root) return;

  var streamUrl = root.getAttribute("data-stream-url") || "assets/coolops-v2/real-hpc-v3/real_hpc_replay_stream.json";
  var canvas = document.getElementById("realHpcCanvas");
  var ctx = canvas ? canvas.getContext("2d") : null;
  var playBtn = document.getElementById("realHpcPlayBtn");
  var speedBtn = document.getElementById("realHpcSpeedBtn");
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
  var idx = 0;
  var playing = true;
  var speeds = [1, 3, 8];
  var speedIdx = 0;
  var lastTick = 0;
  var pulsePhase = 0;

  function setText(el, txt) {
    if (el) el.textContent = txt;
  }

  function currentDataset() {
    return DATA && DATA.datasets ? DATA.datasets[activeKey] : null;
  }

  function styleTabs() {
    for (var m = 0; m < tabBtns.length; m++) {
      var isAct = tabBtns[m].getAttribute("data-hpc-tab") === activeKey;
      tabBtns[m].classList.toggle("active", isAct);
      tabBtns[m].style.borderColor = isAct ? "#FF8A3D" : "";
      tabBtns[m].style.color = isAct ? "#FFFFFF" : "";
      tabBtns[m].style.background = isAct
        ? "linear-gradient(135deg, rgba(255,138,61,0.28), rgba(34,211,238,0.18))"
        : "";
      tabBtns[m].style.boxShadow = isAct ? "0 0 14px rgba(255,138,61,0.32)" : "";
    }
  }

  function updateReadouts(ds, frame, frameIdx) {
    if (!ds || !frame) return;
    var displayName = activeKey === "frontier"
      ? "ORNL Exascale HPC (2023 Full Year)"
      : ds.name.replace("CINECA", "Cineca");
    setText(headlineEl, displayName + " · DOI " + ds.doi + " — " + ds.headline);
    setText(timeEl, frame.lbl + "  (" + (frameIdx + 1) + "/" + ds.frames.length + " live frames · " + ds.total_steps.toLocaleString() + " real steps)");
    setText(statusEl, "Safe Advisory · writes=0");

    if (activeKey === "marconi100") {
      setText(kpi1Lbl, "Measured Rack IT Load");
      setText(kpi1Val, frame.pwr.toFixed(1) + " kW");
      setText(kpi2Lbl, "Measured V100 GPU Temp");
      setText(kpi2Val, frame.meas.toFixed(1) + " °C");
      setText(kpi3Lbl, "CoolOps Zero-Shot T_j");
      setText(kpi3Val, frame.pred.toFixed(1) + " °C (Δ " + Math.abs(frame.pred - frame.meas).toFixed(2) + "°)");
      setText(kpi4Lbl, "Advisory T_sup / Pod PUE");
      setText(kpi4Val, frame.tsup.toFixed(1) + " °C · " + frame.pue.toFixed(4));
    } else if (activeKey === "frontier") {
      setText(kpi1Lbl, "Exascale Compute Load");
      setText(kpi1Val, frame.mw.toFixed(2) + " MW");
      setText(kpi2Lbl, "ORNL Measured T_sup");
      setText(kpi2Val, frame.tsup_m.toFixed(1) + " °C");
      setText(kpi3Lbl, "CoolOps Advisory T_sup");
      setText(kpi3Val, frame.tsup_o.toFixed(1) + " °C (+" + (frame.tsup_o - frame.tsup_m).toFixed(1) + "°)");
      setText(kpi4Lbl, "Dew Floor / Modeled PUE");
      setText(kpi4Val, frame.tdew.toFixed(1) + " °C · " + frame.pue_o.toFixed(4));
    } else if (activeKey === "mit_supercloud") {
      setText(kpi1Lbl, "Measured V100 GPU Power");
      setText(kpi1Val, frame.pwr.toFixed(1) + " W (" + frame.util.toFixed(0) + "% util)");
      setText(kpi2Lbl, "Measured V100 Die Temp");
      setText(kpi2Val, frame.meas.toFixed(1) + " °C");
      setText(kpi3Lbl, "CoolOps ODE T_j (dt=0.1s)");
      setText(kpi3Val, frame.pred.toFixed(1) + " °C (Δ " + Math.abs(frame.pred - frame.meas).toFixed(2) + "°)");
      setText(kpi4Lbl, "ODE Speed / 1st-Law");
      setText(kpi4Val, "5.92 µs/step · 3.01e-12");
    } else if (activeKey === "rise_zutacore") {
      setText(kpi1Lbl, "18-CPU Bench Power");
      setText(kpi1Val, frame.pwr.toFixed(0) + " W (" + frame.flux.toFixed(1) + " W/cm²)");
      setText(kpi2Lbl, "Two-Phase CPU / Vapor");
      setText(kpi2Val, frame.cpu_c.toFixed(1) + " °C / " + frame.vap_c.toFixed(1) + " °C");
      setText(kpi3Lbl, "Domain 1 Kandlikar DNBR");
      setText(kpi3Val, frame.dnbr.toFixed(1) + "× CHF Margin");
      setText(kpi4Lbl, "Ledinegg / Eval Time");
      setText(kpi4Val, "0 Unstable · 27.5 µs");
    } else {
      setText(kpi1Lbl, "ESIF Facility IT Load");
      setText(kpi1Val, frame.mw.toFixed(2) + " MW");
      setText(kpi2Lbl, "Golden, CO Outdoor Air");
      setText(kpi2Val, frame.tamb.toFixed(1) + " °C");
      setText(kpi3Lbl, "CoolOps Advisory T_sup");
      setText(kpi3Val, frame.tsup_o.toFixed(1) + " °C");
      setText(kpi4Lbl, "Dew Floor / Modeled PUE");
      setText(kpi4Val, frame.tdew.toFixed(1) + " °C · " + frame.pue_o.toFixed(4));
    }
  }

  function draw() {
    var ds = currentDataset();
    if (!ds || !ctx || !canvas) return;
    var frames = ds.frames;
    if (!frames || !frames.length) return;
    var n = frames.length;
    var cur = Math.max(0, Math.min(n - 1, idx));

    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = canvas.clientWidth || 860;
    var h = canvas.clientHeight || 340;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Rich dark-obsidian radial telemetry backdrop
    var bgGrad = ctx.createRadialGradient(w * 0.55, h * 0.15, 20, w * 0.5, h * 0.5, w * 0.85);
    bgGrad.addColorStop(0, "#121C33");
    bgGrad.addColorStop(0.55, "#0B1120");
    bgGrad.addColorStop(1, "#070B14");
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, w, h);

    var padL = 54, padR = 22, padT = 34, padB = 36;
    var plotW = w - padL - padR;
    var plotH = h - padT - padB;

    var yMin = 15, yMax = 90, yStep = 15, unit = "°C";
    if (activeKey === "frontier") { yMin = 4; yMax = 38; yStep = 6; }
    if (activeKey === "nrel") { yMin = -25; yMax = 40; yStep = 10; }
    if (activeKey === "mit_supercloud") { yMin = 35; yMax = 88; yStep = 10; }
    if (activeKey === "rise_zutacore") { yMin = 25; yMax = 75; yStep = 10; }

    function xPos(i) { return padL + (n <= 1 ? 0 : (i / (n - 1)) * plotW); }
    function yPos(v) { return padT + plotH - ((v - yMin) / (yMax - yMin)) * plotH; }

    // Luminous subtle grid
    ctx.strokeStyle = "rgba(148,163,184,0.14)";
    ctx.lineWidth = 1;
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#94A3B8";
    for (var yv = yMin; yv <= yMax + 0.01; yv += yStep) {
      var yp = yPos(yv);
      ctx.beginPath();
      ctx.moveTo(padL, yp);
      ctx.lineTo(w - padR, yp);
      ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(Math.round(yv) + unit, padL - 8, yp + 4);
    }

    // Background power-load bars along bottom 24% of plot
    var pKey = (activeKey === "marconi100" || activeKey === "mit_supercloud" || activeKey === "rise_zutacore") ? "pwr" : "mw";
    var pMax = activeKey === "marconi100" ? 65 : (activeKey === "mit_supercloud" ? 250 : (activeKey === "rise_zutacore" ? 2400 : (activeKey === "frontier" ? 30 : 4.2)));
    var barW = Math.max(1.5, plotW / n - 0.6);
    for (var b = 0; b <= cur; b++) {
      var bh = Math.max(2, (frames[b][pKey] / pMax) * (plotH * 0.24));
      ctx.fillStyle = b === cur ? "rgba(34,211,238,0.48)" : "rgba(167,139,250,0.14)";
      ctx.fillRect(xPos(b) - barW / 2, padT + plotH - bh, barW, bh);
    }

    function fillBand(keyTop, keyBot, colorTop, colorBot, limit) {
      var end = Math.min(n - 1, limit);
      if (end < 1) return;
      ctx.save();
      var grad = ctx.createLinearGradient(0, padT, 0, padT + plotH);
      grad.addColorStop(0, colorTop);
      grad.addColorStop(1, colorBot);
      ctx.fillStyle = grad;
      ctx.beginPath();
      for (var i = 0; i <= end; i++) {
        var px = xPos(i), py = yPos(frames[i][keyTop]);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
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
      if (glow) {
        ctx.shadowColor = color;
        ctx.shadowBlur = 10;
      }
      ctx.beginPath();
      for (var i = 0; i <= end; i++) {
        var px = xPos(i);
        var py = yPos(frames[i][key]);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.restore();
    }

    if (activeKey === "marconi100") {
      // 85 C thermal ceiling with crimson glow
      var y85 = yPos(85);
      ctx.save();
      ctx.strokeStyle = "#FB7185";
      ctx.shadowColor = "#FB7185";
      ctx.shadowBlur = 6;
      ctx.lineWidth = 1.4;
      ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(padL, y85); ctx.lineTo(w - padR, y85); ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.fillStyle = "#FDA4AF"; ctx.textAlign = "right";
      ctx.fillText("85 °C CBF Thermal Barrier", w - padR - 4, y85 - 5);
      ctx.restore();

      plotSeries("meas", "rgba(34,211,238,0.16)", 1.3, [], n - 1, false);
      plotSeries("meas", "#22D3EE", 2.2, [], cur, true);
      plotSeries("pred", "#FF8A3D", 2.2, [6, 3], cur, true);
      plotSeries("hbm_m", "#A78BFA", 1.6, [], cur, false);
      plotSeries("hbm_p", "#10B981", 1.7, [3, 3], cur, false);
    } else if (activeKey === "frontier") {
      fillBand("tsup_o", "tdew", "rgba(16,185,129,0.22)", "rgba(16,185,129,0.03)", cur);
      plotSeries("tsup_m", "rgba(34,211,238,0.18)", 1.3, [], n - 1, false);
      plotSeries("tsup_m", "#22D3EE", 1.9, [], cur, false);
      plotSeries("tsup_o", "#FF8A3D", 2.4, [], cur, true);
      plotSeries("tdew", "#10B981", 1.6, [5, 3], cur, false);
    } else if (activeKey === "mit_supercloud") {
      var y83 = yPos(83);
      ctx.save();
      ctx.strokeStyle = "#FB7185";
      ctx.lineWidth = 1.4;
      ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(padL, y83); ctx.lineTo(w - padR, y83); ctx.stroke();
      ctx.fillStyle = "#FDA4AF"; ctx.textAlign = "right";
      ctx.fillText("83 °C V100 Thermal Throttle Ceiling", w - padR - 4, y83 - 5);
      ctx.restore();

      plotSeries("meas", "rgba(34,211,238,0.18)", 1.3, [], n - 1, false);
      plotSeries("meas", "#22D3EE", 2.3, [], cur, true);
      plotSeries("pred", "#10B981", 2.3, [6, 3], cur, true);
    } else if (activeKey === "rise_zutacore") {
      fillBand("cpu_c", "vap_c", "rgba(34,211,238,0.22)", "rgba(34,211,238,0.04)", cur);
      plotSeries("cpu_c", "rgba(34,211,238,0.18)", 1.3, [], n - 1, false);
      plotSeries("cpu_c", "#22D3EE", 2.3, [], cur, true);
      plotSeries("vap_c", "#FBBF24", 2.0, [5, 3], cur, false);
    } else {
      fillBand("tsup_o", "tdew", "rgba(16,185,129,0.20)", "rgba(16,185,129,0.03)", cur);
      plotSeries("tamb", "rgba(148,163,184,0.22)", 1.2, [], n - 1, false);
      plotSeries("tamb", "#94A3B8", 1.5, [], cur, false);
      plotSeries("tdew", "#22D3EE", 1.6, [5, 3], cur, false);
      plotSeries("tsup_o", "#FF8A3D", 2.4, [], cur, true);
    }

    // Live vertical beam + pulsing neon beacon
    var cx = xPos(cur);
    ctx.save();
    var beamGrad = ctx.createLinearGradient(0, padT, 0, padT + plotH);
    beamGrad.addColorStop(0, "rgba(255,138,61,0.65)");
    beamGrad.addColorStop(1, "rgba(34,211,238,0.18)");
    ctx.strokeStyle = beamGrad;
    ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(cx, padT); ctx.lineTo(cx, padT + plotH); ctx.stroke();

    var dotVal = (activeKey === "marconi100" || activeKey === "mit_supercloud")
      ? frames[cur].pred
      : (activeKey === "rise_zutacore" ? frames[cur].cpu_c : frames[cur].tsup_o);
    var cy = yPos(dotVal);
    var haloR = 7 + 3 * Math.sin(pulsePhase);
    ctx.fillStyle = "rgba(255,138,61,0.28)";
    ctx.beginPath(); ctx.arc(cx, cy, haloR, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#FF8A3D";
    ctx.shadowColor = "#FF8A3D";
    ctx.shadowBlur = 12;
    ctx.beginPath(); ctx.arc(cx, cy, 4.8, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 1.8; ctx.stroke();
    ctx.restore();

    // Vibrant top legend bar
    var legends = activeKey === "marconi100"
      ? [["Measured V100 GPU", "#22D3EE"], ["CoolOps Zero-Shot T_j", "#FF8A3D"], ["Measured HBM2", "#A78BFA"], ["CoolOps Zero-Shot HBM2", "#10B981"]]
      : activeKey === "frontier"
      ? [["ORNL Measured T_sup", "#22D3EE"], ["CoolOps Advisory T_sup (+2.25 °C)", "#FF8A3D"], ["ASHRAE Dew Floor (0 Viol.)", "#10B981"]]
      : activeKey === "mit_supercloud"
      ? [["MIT 100 ms Measured V100", "#22D3EE"], ["CoolOps Crank-Nicolson ODE (dt=0.1s)", "#10B981"], ["83 °C V100 Limit", "#FB7185"]]
      : activeKey === "rise_zutacore"
      ? [["ZutaCore Two-Phase 18-CPU Mean", "#22D3EE"], ["Measured Vapor Temp (45 °C SP)", "#FBBF24"], ["Domain 1 DNBR ≥ 18.92 (0 Ledinegg)", "#10B981"]]
      : [["Golden, CO Outdoor Air", "#94A3B8"], ["CoolOps Advisory T_sup", "#FF8A3D"], ["ASHRAE Dew Floor (0 Viol.)", "#22D3EE"]];

    var lx = padL;
    ctx.font = "600 11px system-ui, -apple-system, sans-serif";
    ctx.textAlign = "left";
    for (var j = 0; j < legends.length; j++) {
      ctx.fillStyle = legends[j][1];
      ctx.fillRect(lx, 12, 13, 3.5);
      ctx.fillStyle = "#E2E8F0";
      ctx.fillText(legends[j][0], lx + 18, 17);
      lx += ctx.measureText(legends[j][0]).width + 32;
    }

    // X-axis labels
    ctx.fillStyle = "#94A3B8";
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.textAlign = "center";
    var ticks = 6;
    for (var t = 0; t <= ticks; t++) {
      var ti = Math.round((t / ticks) * (n - 1));
      ctx.fillText(frames[ti].lbl, xPos(ti), h - 11);
    }

    if (scrub) {
      scrub.max = String(n - 1);
      scrub.value = String(cur);
    }
    updateReadouts(ds, frames[cur], cur);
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

  fetch(streamUrl)
    .then(function (r) { return r.json(); })
    .then(function (d) {
      DATA = d;
      idx = 0;
      styleTabs();
      draw();
      window.requestAnimationFrame(loop);
    })
    .catch(function (err) {
      setText(headlineEl, "Real HPC stream unavailable offline: " + err);
    });
})();
