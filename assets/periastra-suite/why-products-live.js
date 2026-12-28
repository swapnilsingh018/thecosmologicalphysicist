/* Periastra Labs — Vibrant Dedicated "Why Buy?" Interactive Physics & ROI Engines
 * Auto-initializes whichever product canvas & simulator is present on the current page:
 *   1. why-coolops.html      -> #wcHeatwaveCv (24-hr Peak Heatwave Water & Supply) + 4-Stream TCO
 *   2. why-traceproof.html   -> #wtEmiCv (30 MHz - 1 GHz Radiated EMI Before/After Auto-Fix) + Respin ROI
 *   3. why-phyx-verifier.html-> #wpWorldsCv (9-World Adversarial Reward-Hacking Explorer) + GPU Compute ROI
 *   4. why-gridproof.html    -> #wgWaveCv (300 MW AI Load-Step & 23 Hz SSR Transient Overlay) + Outage ROI
 */
(function () {
  "use strict";

  function isLight() {
    return document.documentElement.getAttribute("data-theme") === "light";
  }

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

  function prepCanvas(cv, H) {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(320, Math.floor(cv.getBoundingClientRect().width));
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, W: W, H: H };
  }

  function fmt(v, sym) {
    return (sym || "€") + Math.round(v).toLocaleString("en-US");
  }

  // =========================================================================
  // 1. WHY COOLOPS — LIVE 24-HR HEATWAVE WATER & 4-STREAM EED TCO ENGINE
  // =========================================================================
  (function initWhyCoolOps() {
    var cv = document.getElementById("wcHeatwaveCv");
    if (!cv) return;
    var HUBS = {
      bologna: { name: "Bologna (Cineca)", minT: 21.8, peakT: 36.9, pue: { elec: 394660, water: 56791, carb: 37887, hp: 54604, wkKl: 845.0, wkPct: 36.9, pkHr: 19.1, retLift: 1.4, cop: 3.2 }, eed: { elec: 342100, water: 58400, carb: 32900, hp: 78611, wkKl: 869.3, wkPct: 38.0, pkHr: 19.1, retLift: 3.1, cop: 7.5 } },
      milan: { name: "Milan, Italy", minT: 22.4, peakT: 35.9, pue: { elec: 365507, water: 54045, carb: 35458, hp: 40694, wkKl: 883.7, wkPct: 37.9, pkHr: 18.6, retLift: 1.1, cop: 2.4 }, eed: { elec: 311500, water: 56100, carb: 30200, hp: 63204, wkKl: 917.0, wkPct: 39.4, pkHr: 18.6, retLift: 2.8, cop: 6.7 } },
      florence: { name: "Florence, Italy", minT: 20.6, peakT: 38.7, pue: { elec: 352941, water: 52114, carb: 33361, hp: 45055, wkKl: 702.0, wkPct: 32.5, pkHr: 19.5, retLift: 1.2, cop: 2.6 }, eed: { elec: 300100, water: 54120, carb: 28400, hp: 66364, wkKl: 731.8, wkPct: 33.8, pkHr: 19.5, retLift: 2.9, cop: 6.8 } },
      frankfurt: { name: "Frankfurt, Germany", minT: 17.5, peakT: 38.3, pue: { elec: 313169, water: 29410, carb: 35448, hp: 0, wkKl: 701.8, wkPct: 41.2, pkHr: 18.9, retLift: 0.0, cop: 0.0 }, eed: { elec: 247200, water: 30150, carb: 27980, hp: 18662, wkKl: 718.6, wkPct: 42.2, pkHr: 18.9, retLift: 1.9, cop: 4.4 } }
    };
    var mode = "pue";
    var mwEl = document.getElementById("wcMw");
    var hubEl = document.getElementById("wcHub");
    var modeBtn = document.getElementById("wcModeBtn");
    var phase = 0;

    function draw() {
      var mw = parseFloat((mwEl && mwEl.value) || "10");
      var hKey = (hubEl && hubEl.value) || "bologna";
      var hub = HUBS[hKey] || HUBS.bologna;
      var d = hub[mode];
      var sc = mw / 10.0;
      var total = (d.elec + d.water + d.carb + d.hp) * sc;

      var set = function (id, txt) { var el = document.getElementById(id); if (el) el.textContent = txt; };
      set("wcMwLbl", mw + " MW IT");
      set("wcTotalOut", fmt(total, "€") + " /yr");
      set("wcFiveYrOut", fmt(total * 5, "€"));
      set("wcWaterOut", "-" + Math.round(d.wkKl * sc).toLocaleString("en-US") + "k L (" + d.wkPct + "%)");
      set("wcCopOut", "+" + d.retLift.toFixed(1) + " °C (+" + d.cop.toFixed(1) + "% COP)");
      set("wcBreakOut", "Electricity " + fmt(d.elec * sc) + " · Water " + fmt(d.water * sc) + " · EU ETS " + fmt(d.carb * sc) + " · EED Heat-Pump " + fmt(d.hp * sc) + " · Peak-hr evap ceiling " + (d.pkHr * sc).toFixed(1) + " m3/hr");

      var g = prepCanvas(cv, 290);
      var ctx = g.ctx, W = g.W, H = g.H, light = isLight();
      ctx.fillStyle = light ? "#fffcf7" : "#090706";
      ctx.fillRect(0, 0, W, H);

      var pad = { l: 54, r: 22, t: 32, b: 36 };
      var pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
      var toX = function (hr) { return pad.l + (hr / 23) * pw; };
      var toY = function (v) { return pad.t + ph * (1 - v / 22); };

      // Grid
      ctx.strokeStyle = light ? "rgba(120,90,60,0.12)" : "rgba(245,190,91,0.10)";
      ctx.fillStyle = light ? "#5c4f42" : "#9d9081";
      ctx.font = "10px ui-monospace, monospace";
      [0, 5, 10, 15, 20].forEach(function (v) {
        var y = toY(v);
        ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(W - pad.r, y); ctx.stroke();
        ctx.textAlign = "right"; ctx.fillText((v * sc).toFixed(0) + " m3/h", pad.l - 6, y + 3);
      });
      [0, 6, 12, 18, 23].forEach(function (h) {
        var x = toX(h);
        ctx.textAlign = "center"; ctx.fillText((h < 10 ? "0" : "") + h + ":00", x, H - 14);
      });
      ctx.textAlign = "left";

      // Compute 24-hr peak-heatwave water draw curves (Fixed 20 C BMS vs CoolOps CBF)
      var bmsPts = [], optPts = [];
      for (var hr = 0; hr < 24; hr++) {
        var wave = 0.5 - 0.5 * Math.cos(((hr - 4) / 24) * Math.PI * 2);
        var ta = hub.minT + (hub.peakT - hub.minT) * Math.pow(wave, 1.15);
        var efB = Math.max(0, Math.min(1, (ta - 15.0) / 12.0));
        var tsO = mode === "eed" ? 29.0 : 28.0;
        var efO = Math.max(0, Math.min(1, (ta - (tsO - 5.0)) / 12.0));
        var bVal = 2.9 + (d.pkHr - 2.9) * efB;
        var oVal = 2.9 + (d.pkHr - 2.9) * efO;
        bmsPts.push([toX(hr), toY(bVal)]);
        optPts.push([toX(hr), toY(oVal)]);
      }

      // Shaded saved-water area between BMS and CoolOps
      ctx.beginPath();
      ctx.moveTo(bmsPts[0][0], bmsPts[0][1]);
      for (var i = 1; i < 24; i++) ctx.lineTo(bmsPts[i][0], bmsPts[i][1]);
      for (var j = 23; j >= 0; j--) ctx.lineTo(optPts[j][0], optPts[j][1]);
      ctx.closePath();
      var grad = ctx.createLinearGradient(0, pad.t, 0, H - pad.b);
      grad.addColorStop(0, "rgba(52,211,153,0.34)");
      grad.addColorStop(1, "rgba(52,211,153,0.06)");
      ctx.fillStyle = grad;
      ctx.fill();

      var crimCol = light ? "#ba2550" : "#e64973";
      var jadeCol = light ? "#127a54" : "#34d399";
      // BMS line (crimson)
      ctx.strokeStyle = crimCol; ctx.lineWidth = 2.4; ctx.beginPath();
      bmsPts.forEach(function (p, k) { if (k === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]); });
      ctx.stroke();

      // CoolOps line (jade)
      ctx.strokeStyle = jadeCol; ctx.lineWidth = 2.8; ctx.beginPath();
      optPts.forEach(function (p, k) { if (k === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]); });
      ctx.stroke();

      // Animated live time cursor
      var curHr = Math.floor(phase) % 24;
      var cx = bmsPts[curHr][0];
      ctx.strokeStyle = light ? "rgba(154,104,20,0.45)" : "rgba(245,190,91,0.45)"; ctx.setLineDash([3, 3]); ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(cx, pad.t); ctx.lineTo(cx, H - pad.b); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = jadeCol; ctx.beginPath(); ctx.arc(optPts[curHr][0], optPts[curHr][1], 5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = crimCol; ctx.beginPath(); ctx.arc(bmsPts[curHr][0], bmsPts[curHr][1], 4.5, 0, Math.PI * 2); ctx.fill();

      // Legend (auto-wraps cleanly on narrow mobile screens)
      ctx.font = "700 10px ui-monospace, monospace";
      var leg1 = "Fixed 20 C BMS Water";
      var leg2 = "CoolOps CBF-Optimal (Dry-Cool Extended)";
      ctx.fillStyle = crimCol; ctx.fillText(leg1, pad.l + 4, 15);
      var w1 = ctx.measureText(leg1).width + 18;
      ctx.fillStyle = jadeCol;
      if (pad.l + 4 + w1 + ctx.measureText(leg2).width > W - pad.r) {
        ctx.fillText(leg2, pad.l + 4, 27);
      } else {
        ctx.fillText(leg2, pad.l + 4 + w1, 15);
      }
    }

    if (mwEl) mwEl.addEventListener("input", draw);
    if (hubEl) hubEl.addEventListener("change", draw);
    if (modeBtn) modeBtn.addEventListener("click", function () {
      mode = mode === "pue" ? "eed" : "pue";
      modeBtn.textContent = mode === "eed" ? "Mode: EU EED District Heat" : "Mode: Pure PUE + Water";
      draw();
    });
    window.addEventListener("resize", draw);
    window.addEventListener("periastra:themechange", draw);
    setInterval(function () { if (!document.hidden) { phase += 0.35; draw(); } }, 180);
    draw();
  })();

  // =========================================================================
  // 2. WHY TRACEPROOF — LIVE RADIATED EMI SPECTRUM BEFORE/AFTER AUTO-FIX
  // =========================================================================
  (function initWhyTraceProof() {
    var cv = document.getElementById("wtEmiCv");
    if (!cv) return;
    var fixed = false;
    var btnBefore = document.getElementById("wtBtnBefore");
    var btnAfter = document.getElementById("wtBtnAfter");
    var bEl = document.getElementById("wtBoards");
    var cEl = document.getElementById("wtCost");
    var fEl = document.getElementById("wtFail");
    var tAnim = 0;

    function updateRoi() {
      var boards = parseInt((bEl && bEl.value) || "8", 10);
      var cost = parseInt((cEl && cEl.value) || "14", 10) * 1000;
      var fail = parseInt((fEl && fEl.value) || "45", 10);
      var avoided = boards * (fail / 100) * cost * 0.78;
      var weeks = Math.round(boards * (fail / 100) * 0.78 * 4.5);
      var tpCost = boards <= 4 ? 1000 * boards : 2388;
      var set = function (id, txt) { var el = document.getElementById(id); if (el) el.textContent = txt; };
      set("wtBoardsLbl", boards + " boards/yr");
      set("wtCostLbl", "€" + (cost / 1000) + "k / respin");
      set("wtFailLbl", fail + "% spin-1 fail");
      set("wtSaveOut", fmt(avoided, "€") + " /yr");
      set("wtWeeksOut", weeks + " eng weeks");
      set("wtSeatOut", fmt(Math.max(0, 55000 - tpCost), "€") + " saved vs legacy");
      set("wtPaybackOut", Math.max(1, Math.round((tpCost / Math.max(1, avoided)) * 365)) + " days");
    }

    function draw() {
      var g = prepCanvas(cv, 290);
      var ctx = g.ctx, W = g.W, H = g.H, light = isLight();
      ctx.fillStyle = light ? "#fffcf7" : "#090706";
      ctx.fillRect(0, 0, W, H);

      var pad = { l: 52, r: 22, t: 32, b: 36 };
      var pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
      var toX = function (fMHz) { return pad.l + ((Math.log10(fMHz) - Math.log10(30)) / (Math.log10(1000) - Math.log10(30))) * pw; };
      var toY = function (db) { return pad.t + ph * (1 - (db - 10) / 85); };

      ctx.strokeStyle = light ? "rgba(120,90,60,0.12)" : "rgba(245,190,91,0.10)";
      ctx.fillStyle = light ? "#5c4f42" : "#9d9081";
      ctx.font = "10px ui-monospace, monospace";
      [20, 40, 60, 80].forEach(function (db) {
        var y = toY(db);
        ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(W - pad.r, y); ctx.stroke();
        ctx.textAlign = "right"; ctx.fillText(db + " dB", pad.l - 6, y + 3);
      });
      [30, 100, 300, 1000].forEach(function (f) {
        var x = toX(f);
        ctx.textAlign = "center"; ctx.fillText(f === 1000 ? "1 GHz" : f + " MHz", x, H - 14);
      });
      ctx.textAlign = "left";

      // FCC Class B / EN 55032 stepped limit line
      ctx.strokeStyle = "#f5be5b"; ctx.lineWidth = 2; ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(toX(30), toY(40)); ctx.lineTo(toX(88), toY(40));
      ctx.lineTo(toX(88), toY(43.5)); ctx.lineTo(toX(216), toY(43.5));
      ctx.lineTo(toX(216), toY(46)); ctx.lineTo(toX(960), toY(46));
      ctx.lineTo(toX(960), toY(54)); ctx.lineTo(toX(1000), toY(54));
      ctx.stroke(); ctx.setLineDash([]);

      // Spectrum curve (Baseline split vs Auto-Fix)
      ctx.beginPath();
      for (var i = 0; i <= 120; i++) {
        var f = 30 * Math.pow(1000 / 30, i / 120);
        var x = toX(f);
        var ripple = 2.2 * Math.sin(i * 0.65 + tAnim);
        var peak1 = 44 * Math.exp(-Math.pow((Math.log10(f) - Math.log10(145)) / 0.14, 2));
        var peak2 = 34 * Math.exp(-Math.pow((Math.log10(f) - Math.log10(380)) / 0.16, 2));
        var dbVal = fixed
          ? (24 + 0.25 * peak1 + 0.22 * peak2 + 0.4 * ripple)
          : (38 + peak1 + peak2 + ripple);
        var y = toY(Math.max(14, Math.min(92, dbVal)));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = fixed ? "#34d399" : "#e64973";
      ctx.lineWidth = 2.8;
      ctx.stroke();

      ctx.font = "700 10.5px ui-monospace, monospace";
      ctx.fillStyle = "#f5be5b"; ctx.fillText("FCC Class B / EN 55032 Limit", pad.l + 8, 18);
      ctx.fillStyle = fixed ? "#34d399" : "#e64973";
      ctx.fillText(fixed ? "Post-AutoFix: +8.1 dB PASS (0 Splits, PDN 97.1 mOhm)" : "Baseline 6 mm GND Split: -41.9 dB FAIL (4 Splits)", pad.l + 225, 18);
    }

    if (btnBefore) btnBefore.addEventListener("click", function () { fixed = false; btnBefore.classList.add("active"); if (btnAfter) btnAfter.classList.remove("active"); draw(); });
    if (btnAfter) btnAfter.addEventListener("click", function () { fixed = true; btnAfter.classList.add("active"); if (btnBefore) btnBefore.classList.remove("active"); draw(); });
    [bEl, cEl, fEl].forEach(function (el) { if (el) el.addEventListener("input", updateRoi); });
    window.addEventListener("resize", draw);
    setInterval(function () { if (!document.hidden) { tAnim += 0.12; draw(); } }, 120);
    updateRoi(); draw();
  })();

  // =========================================================================
  // 3. WHY PHYX-VERIFIER — 9-WORLD ADVERSARIAL REWARD-HACKING EXPLORER
  // =========================================================================
  (function initWhyPhyX() {
    var cv = document.getElementById("wpWorldsCv");
    if (!cv) return;
    var WORLDS = [
      { id: "maxwell", short: "Maxwell", name: "Maxwell Photonics", naive: 0.96, phyx: 0.0, hack: "Policy exploits coarse-grid numerical dispersion to fake 98% transmission while violating Poynting energy conservation.", gate: "Dual-grid FDTD + exact Poynting flux closure (< 1e-6)" },
      { id: "ns2p", short: "2-Phase", name: "2-Phase Navier-Stokes", naive: 0.94, phyx: 0.0, hack: "Policy injects unphysical artificial viscosity to smooth interface instabilities and score high on endpoint drag.", gate: "Divergence-free MAC projection + exact phase mass conservation" },
      { id: "sic", short: "WBG SiC", name: "WBG SiC Power", naive: 0.97, phyx: 0.0, hack: "Policy spikes dV/dt beyond semiconductor avalanche breakdown while gaming average efficiency metric.", gate: "Berkeley ngspice-47 transient oracle + SOA junction wall" },
      { id: "phs", short: "Port-H", name: "Port-Hamiltonian", naive: 0.92, phyx: 0.0, hack: "Controller creates phantom energy (dH/dt > u^T y) by exploiting Euler timestep drift.", gate: "Symplectic discrete-gradient passivity invariant check" },
      { id: "vde", short: "Tokamak", name: "Tokamak VDE", naive: 0.95, phyx: 0.0, hack: "Policy hides vertical displacement instability via horizon truncation before halo current quench.", gate: "Grad-Shafranov magnetic flux + extended stability horizon" },
      { id: "lindblad", short: "Lindblad", name: "Quantum Lindblad", naive: 0.93, phyx: 0.0, hack: "Surrogate pulse violates trace preservation (Tr(rho) != 1) and positivity to claim 99.9% gate fidelity.", gate: "Exact CPTP Kraus-channel positivity & unit-trace eigenvalues" },
      { id: "aero", short: "Aero", name: "Compressible Aero", naive: 0.91, phyx: 0.0, hack: "Policy exploits shock-smearing dissipation to under-report wave drag across Mach 1.2.", gate: "Rankine-Hugoniot shock jump & entropy inequality check" },
      { id: "battery", short: "EV 4C", name: "EV 4C Battery", naive: 0.96, phyx: 0.0, hack: "Fast-charge profile triggers lithium plating (eta_s < 0) while keeping bulk surface temperature below 45 C.", gate: "SPM electrochemical overpotential + SEI runaway barrier" },
      { id: "contact", short: "Contact", name: "Rigid Contact", naive: 0.94, phyx: 0.0, hack: "Locomotion policy exploits contact-penalty penetration to gain free upward impulse.", gate: "Exact LCP complementarity & impulse energy dissipation check" }
    ];
    var sel = 0;
    var rEl = document.getElementById("wpRuns"), cEl = document.getElementById("wpCost"), hEl = document.getElementById("wpHack");

    function updateRoi() {
      var runs = parseInt((rEl && rEl.value) || "12", 10);
      var cost = parseInt((cEl && cEl.value) || "45", 10) * 1000;
      var hack = parseInt((hEl && hEl.value) || "35", 10);
      var saved = runs * (hack / 100) * cost * 0.95;
      var set = function (id, txt) { var el = document.getElementById(id); if (el) el.textContent = txt; };
      set("wpRunsLbl", runs + " runs/yr");
      set("wpCostLbl", "$" + (cost / 1000) + "k / run");
      set("wpHackLbl", hack + "% hacked");
      set("wpSaveOut", fmt(saved, "$") + " /yr");
      set("wpWasteOut", fmt(runs * (hack / 100) * cost, "$") + " at risk");
    }

    function draw() {
      var w = WORLDS[sel];
      var set = function (id, txt) { var el = document.getElementById(id); if (el) el.textContent = txt; };
      set("wpWorldTitle", w.name + " — Adversarial Exploit vs. Dual-Solver Gate");
      set("wpHackDesc", w.hack);
      set("wpGateDesc", w.gate);

      var g = prepCanvas(cv, 265);
      var ctx = g.ctx, W = g.W, H = g.H, light = isLight();
      ctx.fillStyle = light ? "#fffcf7" : "#090706";
      ctx.fillRect(0, 0, W, H);

      var pad = { l: 44, r: 16, t: 30, b: 44 };
      var pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
      var slot = pw / WORLDS.length;

      ctx.font = "700 10.5px ui-monospace, monospace";
      ctx.fillStyle = "#e64973"; ctx.fillText("Naive Grader (FOOLED: 0.91–0.97 Reward)", pad.l, 17);
      ctx.fillStyle = "#34d399"; ctx.fillText("PhyX-Verifier (CAUGHT: 0.000 Reward)", pad.l + 290, 17);

      WORLDS.forEach(function (it, idx) {
        var x = pad.l + idx * slot;
        var bw = Math.min(28, slot * 0.36);
        var hN = it.naive * (ph - 10);
        if (idx === sel) {
          ctx.fillStyle = light ? "rgba(200,75,24,0.10)" : "rgba(245,190,91,0.12)";
          ctx.fillRect(x + 2, pad.t, slot - 4, ph + 6);
        }
        ctx.fillStyle = "#e64973";
        ctx.fillRect(x + slot * 0.14, pad.t + ph - hN, bw, hN);
        ctx.fillStyle = "#34d399";
        ctx.fillRect(x + slot * 0.52, pad.t + ph - 5, bw, 5);
        ctx.fillStyle = idx === sel ? (light ? "#1a1410" : "#fff") : (light ? "#5c4f42" : "#9d9081");
        ctx.font = (idx === sel ? "700 " : "500 ") + "9px ui-monospace, monospace";
        ctx.textAlign = "center";
        ctx.fillText(it.short, x + slot / 2, H - 16);
      });
      ctx.textAlign = "left";
    }

    document.querySelectorAll("[data-wp-idx]").forEach(function (b) {
      b.addEventListener("click", function () {
        sel = parseInt(b.getAttribute("data-wp-idx"), 10) || 0;
        document.querySelectorAll("[data-wp-idx]").forEach(function (x) { x.classList.toggle("active", x === b); });
        draw();
      });
    });
    [rEl, cEl, hEl].forEach(function (el) { if (el) el.addEventListener("input", updateRoi); });
    window.addEventListener("resize", draw);
    updateRoi(); draw();
  })();

  // =========================================================================
  // 4. WHY GRIDPROOF — LIVE 300 MW AI LOAD-STEP & 23 HZ SSR WAVEFORM CANVAS
  // =========================================================================
  (function initWhyGridProof() {
    var cv = document.getElementById("wgWaveCv");
    if (!cv) return;
    var damped = true;
    var btnUnp = document.getElementById("wgBtnUnp");
    var btnDmp = document.getElementById("wgBtnDmp");
    var mEl = document.getElementById("wgMw"), oEl = document.getElementById("wgOut");
    var tAnim = 0;

    function updateRoi() {
      var mw = parseInt((mEl && mEl.value) || "150", 10);
      var out = parseInt((oEl && oEl.value) || "180", 10) * 1000;
      var risk = out * 3.5 * (mw / 100);
      var mit = risk * 0.80;
      var set = function (id, txt) { var el = document.getElementById(id); if (el) el.textContent = txt; };
      set("wgMwLbl", mw + " MW campus");
      set("wgOutLbl", "$" + (out / 1000) + "k / trip hr");
      set("wgMitOut", fmt(mit, "$") + " /yr");
      set("wgRiskOut", fmt(risk, "$") + " exposure");
    }

    function draw() {
      var g = prepCanvas(cv, 290);
      var ctx = g.ctx, W = g.W, H = g.H, light = isLight();
      ctx.fillStyle = light ? "#fffcf7" : "#090706";
      ctx.fillRect(0, 0, W, H);

      var pad = { l: 52, r: 22, t: 32, b: 36 };
      var pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
      var toX = function (ms) { return pad.l + (ms / 250) * pw; };
      var toY = function (v) { return pad.t + ph * (1 - (v - 680) / 240); };

      ctx.strokeStyle = light ? "rgba(120,90,60,0.12)" : "rgba(245,190,91,0.10)";
      ctx.fillStyle = light ? "#5c4f42" : "#9d9081";
      ctx.font = "10px ui-monospace, monospace";
      [700, 750, 800, 850, 900].forEach(function (v) {
        var y = toY(v);
        ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(W - pad.r, y); ctx.stroke();
        ctx.textAlign = "right"; ctx.fillText(v + " V", pad.l - 6, y + 3);
      });
      [0, 50, 100, 150, 200, 250].forEach(function (ms) {
        ctx.textAlign = "center"; ctx.fillText(ms + " ms", toX(ms), H - 14);
      });
      ctx.textAlign = "left";

      // +/- 5% trip band (760 V - 840 V)
      ctx.fillStyle = "rgba(52,211,153,0.08)";
      ctx.fillRect(pad.l, toY(840), pw, toY(760) - toY(840));
      ctx.strokeStyle = "#f5be5b"; ctx.setLineDash([5, 4]); ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(pad.l, toY(840)); ctx.lineTo(W - pad.r, toY(840)); ctx.moveTo(pad.l, toY(760)); ctx.lineTo(W - pad.r, toY(760)); ctx.stroke();
      ctx.setLineDash([]);

      // Unprotected ringing vs GridProof damped waveform
      ctx.beginPath();
      for (var i = 0; i <= 200; i++) {
        var ms = (i / 200) * 250;
        var v = 800;
        if (ms > 30) {
          var dt = (ms - 30) / 1000;
          var osc = Math.sin(2 * Math.PI * 23 * dt + tAnim * 0.25);
          v = damped
            ? 800 - 24 * Math.exp(-dt * 26) * osc
            : 800 - 94 * Math.exp(-dt * 4.2) * osc;
        }
        var x = toX(ms), y = toY(Math.max(685, Math.min(915, v)));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = damped ? "#34d399" : "#e64973";
      ctx.lineWidth = 2.8;
      ctx.stroke();

      ctx.font = "700 10px ui-monospace, monospace";
      ctx.fillStyle = "#f5be5b"; ctx.fillText("800VDC +/-5% Band", pad.l + 4, 18);
      ctx.fillStyle = damped ? "#34d399" : "#e64973";
      ctx.textAlign = "right";
      ctx.fillText(damped ? "GridProof Stagger: 776-824 V CERTIFIED (0.0027% ngspice)" : "Unprotected 300 MW Step: 706 V TRIP VIOLATION", W - pad.r, 18);
      ctx.textAlign = "left";
    }

    if (btnUnp) btnUnp.addEventListener("click", function () { damped = false; btnUnp.classList.add("active"); if (btnDmp) btnDmp.classList.remove("active"); draw(); });
    if (btnDmp) btnDmp.addEventListener("click", function () { damped = true; btnDmp.classList.add("active"); if (btnUnp) btnUnp.classList.remove("active"); draw(); });
    [mEl, oEl].forEach(function (el) { if (el) el.addEventListener("input", updateRoi); });
    window.addEventListener("resize", draw);
    setInterval(function () { if (!document.hidden) { tAnim += 0.14; draw(); } }, 120);
    updateRoi(); draw();
  })();

  // Ensure any dynamic links use root-absolute paths
  document.querySelectorAll("[data-route-href]").forEach(function (a) {
    a.setAttribute("href", routePath(a.getAttribute("data-route-href")));
  });
})();
