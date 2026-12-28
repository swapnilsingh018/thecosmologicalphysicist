/* Periastra CoolOps v3.0.0 — Real-Time 3-Supercomputer Telemetry Replay Canvas
 * Plays verbatim extracted physical telemetry from CINECA Marconi100 (Bologna),
 * Oak Ridge Frontier (2023 Full Year), and NREL / NLR ESIF (2024 Full Year)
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

  function setText(el, txt) {
    if (el) el.textContent = txt;
  }

  function currentDataset() {
    return DATA && DATA.datasets ? DATA.datasets[activeKey] : null;
  }

  function updateReadouts(ds, frame, frameIdx) {
    if (!ds || !frame) return;
    setText(headlineEl, ds.name + " · DOI " + ds.doi + " — " + ds.headline);
    setText(timeEl, frame.lbl + "  (" + (frameIdx + 1) + "/" + ds.frames.length + " live frames · " + ds.total_steps.toLocaleString() + " real steps)");
    setText(statusEl, "SAFE_ADVISORY_ONLY · writes=0");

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
      setText(kpi1Lbl, "Frontier Exascale Load");
      setText(kpi1Val, frame.mw.toFixed(2) + " MW");
      setText(kpi2Lbl, "Frontier Measured T_sup");
      setText(kpi2Val, frame.tsup_m.toFixed(1) + " °C");
      setText(kpi3Lbl, "CoolOps Advisory T_sup");
      setText(kpi3Val, frame.tsup_o.toFixed(1) + " °C (+" + (frame.tsup_o - frame.tsup_m).toFixed(1) + "°)");
      setText(kpi4Lbl, "Dew Floor / Modeled PUE");
      setText(kpi4Val, frame.tdew.toFixed(1) + " °C · " + frame.pue_o.toFixed(4));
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
    var h = canvas.clientHeight || 310;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Background & grid
    ctx.fillStyle = "#FAF9F6";
    ctx.fillRect(0, 0, w, h);

    var padL = 52, padR = 20, padT = 28, padB = 34;
    var plotW = w - padL - padR;
    var plotH = h - padT - padB;

    var yMin = 15, yMax = 90, yStep = 15, unit = "°C";
    if (activeKey === "frontier") { yMin = 4; yMax = 38; yStep = 6; }
    if (activeKey === "nrel") { yMin = -25; yMax = 40; yStep = 10; }

    function xPos(i) { return padL + (n <= 1 ? 0 : (i / (n - 1)) * plotW); }
    function yPos(v) { return padT + plotH - ((v - yMin) / (yMax - yMin)) * plotH; }

    ctx.strokeStyle = "#E6E2DA";
    ctx.lineWidth = 1;
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#71717A";
    for (var yv = yMin; yv <= yMax + 0.01; yv += yStep) {
      var yp = yPos(yv);
      ctx.beginPath();
      ctx.moveTo(padL, yp);
      ctx.lineTo(w - padR, yp);
      ctx.stroke();
      ctx.textAlign = "right";
      ctx.fillText(Math.round(yv) + unit, padL - 7, yp + 4);
    }

    // Subtle full-trace preview in background
    function plotSeries(key, color, width, dash, limit) {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      ctx.setLineDash(dash || []);
      ctx.beginPath();
      var end = Math.min(n - 1, limit);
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
      // 85 C thermal ceiling
      var y85 = yPos(85);
      ctx.save();
      ctx.strokeStyle = "#B91C1C";
      ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(padL, y85); ctx.lineTo(w - padR, y85); ctx.stroke();
      ctx.fillStyle = "#B91C1C"; ctx.textAlign = "right";
      ctx.fillText("85 °C CBF Barrier", w - padR - 4, y85 - 5);
      ctx.restore();

      plotSeries("meas", "rgba(24,24,27,0.16)", 1.3, [], n - 1);
      plotSeries("meas", "#18181B", 2.1, [], cur);
      plotSeries("pred", "#B45309", 2.0, [6, 3], cur);
      plotSeries("hbm_m", "#1D4ED8", 1.5, [], cur);
      plotSeries("hbm_p", "#047857", 1.5, [3, 3], cur);
    } else if (activeKey === "frontier") {
      plotSeries("tsup_m", "rgba(29,78,216,0.18)", 1.3, [], n - 1);
      plotSeries("tsup_m", "#1D4ED8", 1.9, [], cur);
      plotSeries("tsup_o", "#B45309", 2.2, [], cur);
      plotSeries("tdew", "#047857", 1.5, [5, 3], cur);
    } else {
      plotSeries("tamb", "rgba(82,82,91,0.22)", 1.2, [], n - 1);
      plotSeries("tamb", "#52525B", 1.5, [], cur);
      plotSeries("tdew", "#1D4ED8", 1.5, [5, 3], cur);
      plotSeries("tsup_o", "#B45309", 2.2, [], cur);
    }

    // Live vertical cursor & glowing active marker
    var cx = xPos(cur);
    ctx.save();
    ctx.strokeStyle = "rgba(180,83,9,0.45)";
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(cx, padT); ctx.lineTo(cx, padT + plotH); ctx.stroke();
    var dotVal = activeKey === "marconi100" ? frames[cur].pred : frames[cur].tsup_o;
    var cy = yPos(dotVal);
    ctx.fillStyle = "#B45309";
    ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 2; ctx.stroke();
    ctx.restore();

    // Legend strip along top
    var legends = activeKey === "marconi100"
      ? [["Measured V100 GPU", "#18181B"], ["CoolOps Zero-Shot T_j", "#B45309"], ["Measured HBM2", "#1D4ED8"], ["CoolOps Zero-Shot HBM2", "#047857"]]
      : activeKey === "frontier"
      ? [["Frontier Measured T_sup", "#1D4ED8"], ["CoolOps Advisory T_sup (+2.25 °C)", "#B45309"], ["ASHRAE Dew Floor (0 Viol.)", "#047857"]]
      : [["Golden, CO Outdoor Air", "#52525B"], ["CoolOps Advisory T_sup", "#B45309"], ["ASHRAE Dew Floor (0 Viol.)", "#1D4ED8"]];

    var lx = padL;
    ctx.font = "600 11px system-ui, -apple-system, sans-serif";
    ctx.textAlign = "left";
    for (var j = 0; j < legends.length; j++) {
      ctx.fillStyle = legends[j][1];
      ctx.fillRect(lx, 10, 12, 3);
      ctx.fillStyle = "#27272A";
      ctx.fillText(legends[j][0], lx + 16, 15);
      lx += ctx.measureText(legends[j][0]).width + 32;
    }

    // X-axis labels
    ctx.fillStyle = "#71717A";
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.textAlign = "center";
    var ticks = 6;
    for (var t = 0; t <= ticks; t++) {
      var ti = Math.round((t / ticks) * (n - 1));
      ctx.fillText(frames[ti].lbl, xPos(ti), h - 10);
    }

    if (scrub) {
      scrub.max = String(n - 1);
      scrub.value = String(cur);
    }
    updateReadouts(ds, frames[cur], cur);
  }

  function loop(ts) {
    if (playing && DATA) {
      var ds = currentDataset();
      var interval = 120 / speeds[speedIdx];
      if (ds && ts - lastTick >= interval) {
        lastTick = ts;
        idx = (idx + 1) % ds.frames.length;
        draw();
      }
    }
    window.requestAnimationFrame(loop);
  }

  for (var k = 0; k < tabBtns.length; k++) {
    tabBtns[k].addEventListener("click", function (ev) {
      var key = ev.currentTarget.getAttribute("data-hpc-tab");
      if (!key || !DATA || !DATA.datasets[key]) return;
      activeKey = key;
      idx = 0;
      for (var m = 0; m < tabBtns.length; m++) {
        tabBtns[m].classList.toggle("active", tabBtns[m].getAttribute("data-hpc-tab") === key);
      }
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
      draw();
      window.requestAnimationFrame(loop);
    })
    .catch(function (err) {
      setText(headlineEl, "Real HPC stream unavailable offline: " + err);
    });
})();
