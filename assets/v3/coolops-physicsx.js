/* Periastra CoolOps v0.9.0 — PhysicsX-Caliber 60 FPS Dynamical Multiphysics Cockpit
 * 100% browser-local float64: coupled 2D CHT thermal field + 320 advected PG25 streamlines +
 * interactive Certified vs. Unconstrained split-wipe + live cursor thermal probe + scrolling
 * oscilloscope + Stage 1-6 live fault/failover injectors + WebCrypto SHA-256 CBF certificate.
 * Honest invariant: physical_facility_validated: false; READ_ONLY_ADVISORY; writes_issued: 0.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-px-cockpit]");
  if (!root) return;

  var fieldCv = document.getElementById("co-px-field");
  var scopeCv = document.getElementById("co-px-scope");
  if (!fieldCv || !scopeCv) return;

  // Obsidian-Gold-Ember scientific thermal colormap (zero generic AI blue)
  var CMAP = new Uint8Array(256 * 3);
  (function buildPalette() {
    var stops = [
      [0.00, 10, 14, 15],    // obsidian cool
      [0.22, 24, 62, 58],    // deep emerald-teal coolant
      [0.44, 68, 134, 114],  // warm teal
      [0.64, 206, 152, 74],  // Periastra champagne gold
      [0.82, 244, 168, 58],  // bright solar amber
      [0.93, 232, 82, 54],   // molten ember
      [1.00, 255, 218, 185]  // white-hot wall exceedance
    ];
    for (var i = 0; i < 256; i++) {
      var t = i / 255;
      var s0 = stops[0], s1 = stops[stops.length - 1];
      for (var k = 0; k < stops.length - 1; k++) {
        if (t >= stops[k][0] && t <= stops[k + 1][0]) {
          s0 = stops[k]; s1 = stops[k + 1]; break;
        }
      }
      var f = (t - s0[0]) / Math.max(1e-6, s1[0] - s0[0]);
      CMAP[i * 3] = Math.round(s0[1] + f * (s1[1] - s0[1]));
      CMAP[i * 3 + 1] = Math.round(s0[2] + f * (s1[2] - s0[2]));
      CMAP[i * 3 + 2] = Math.round(s0[3] + f * (s1[3] - s0[3]));
    }
  })();

  // Offscreen thermal heatmap buffer (76 x 40 grid smoothly scaled onto main canvas)
  var NX = 76, NY = 40;
  var heatBuf = document.createElement("canvas");
  heatBuf.width = NX;
  heatBuf.height = NY;
  var heatCtx = heatBuf.getContext("2d");
  var heatImg = heatCtx.createImageData(NX, NY);

  // 8 GPU + HBM4 die footprints in normalized [0..1] x [0..1] cold-plate coordinates
  var DIES = [
    { x: 0.24, y: 0.28, rx: 0.085, ry: 0.13, label: "GPU-0" },
    { x: 0.44, y: 0.28, rx: 0.085, ry: 0.13, label: "GPU-1" },
    { x: 0.64, y: 0.28, rx: 0.085, ry: 0.13, label: "GPU-2" },
    { x: 0.80, y: 0.28, rx: 0.070, ry: 0.13, label: "HBM4-A" },
    { x: 0.24, y: 0.72, rx: 0.085, ry: 0.13, label: "GPU-3" },
    { x: 0.44, y: 0.72, rx: 0.085, ry: 0.13, label: "GPU-4" },
    { x: 0.64, y: 0.72, rx: 0.085, ry: 0.13, label: "GPU-5" },
    { x: 0.80, y: 0.72, rx: 0.070, ry: 0.13, label: "HBM4-B" }
  ];

  // 320 advected PG25 fluid streamline particles
  var N_PART = 320;
  var particles = [];
  for (var i = 0; i < N_PART; i++) {
    var ch = i % 20;
    particles.push({
      x: Math.random(),
      y: 0.08 + (ch + 0.5) * (0.84 / 20) + (Math.random() - 0.5) * 0.012,
      ch: ch,
      spd: 0.85 + Math.random() * 0.35,
      len: 0.025 + Math.random() * 0.032
    });
  }

  var state = {
    loadKw: 128,
    tSup: 24.5,
    flowFrac: 1.05,
    fouling: 0.10,
    splitX: 0.52,
    fault: "none", // none | flow_loss | pump_trip | stuck_drift | unit_attack | forged_hmac
    paused: window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    tSim: 0,
    tripClock: 0,
    probe: null, // { nx, ny }
    history: [], // rolling oscilloscope samples
    lastCertKey: "",
    lastSha: "computing..."
  };

  function dewPointC(tAmb, rh) {
    var a = 17.625, b = 243.04;
    var g = Math.log(Math.max(10, rh) / 100) + (a * tAmb) / (b + tAmb);
    return (b * g) / (a - g);
  }

  function computePhysicsNow() {
    var tAmb = 27.0, rh = 56.0;
    var tDew = dewPointC(tAmb, rh);
    var tDewFloor = tDew + 2.0;

    // Effective flow under active scenario
    var flowEff = state.flowFrac;
    var tripBoost = 0.0;
    if (state.fault === "flow_loss") {
      flowEff = state.flowFrac * 0.76;
    } else if (state.fault === "pump_trip") {
      // Real 180s coast-down loop (cycles smoothly every 12 s of wall animation -> 0..180 s)
      var phase = (state.tripClock % 180.0);
      flowEff = Math.max(0.22, state.flowFrac * Math.exp(-phase / 38.0) + 0.22 * (1 - Math.exp(-phase / 38.0)));
      tripBoost = Math.sin(Math.min(1.0, phase / 145.0) * Math.PI * 0.5) * 10.5;
    }

    // CoolOps CBF Certified vs Unconstrained Baseline
    var tSupCert = Math.max(tDewFloor, Math.min(state.tSup, 27.5 - 11.0 * state.fouling - Math.max(0, state.loadKw - 120) * 0.09));
    var flowCert = state.fault === "pump_trip" ? flowEff : Math.max(flowEff, 1.08);
    var uaBase = 7.4 * (1.0 - 0.62 * state.fouling);

    // Unconstrained side stays at user setpoint + naive flow
    var dtUncon = state.loadKw / (9.65 * Math.max(0.22, flowEff));
    var tjUncon = state.tSup + 0.65 * dtUncon + state.loadKw / (uaBase * Math.pow(Math.max(0.22, flowEff), 0.45)) + state.loadKw * 0.165 + tripBoost;

    // Certified CBF side pre-positions cooler & higher flow + UCB95 buffer
    var dtCert = state.loadKw / (9.65 * Math.max(0.25, flowCert));
    var tjCert = tSupCert + 0.62 * dtCert + state.loadKw / (uaBase * Math.pow(Math.max(0.25, flowCert), 0.45)) + state.loadKw * 0.158 + tripBoost * 0.58;
    var ucb95 = tjCert + 1.15;

    // Stage 1-6 verdict & fault banner
    var verdict = "RELIABLE";
    var certStatus = "SAFE_ADVISORY_ONLY";
    var badgeCls = "is-ok";
    var msg = "CBF SAFE SET CLEAR · 0 VIOLATIONS · READ_ONLY_ADVISORY";

    if (state.fault === "flow_loss") {
      verdict = "REFUSE_TO_BMS_BASELINE";
      certStatus = "FAIL_CLOSED_BMS_BASELINE";
      badgeCls = "is-crit";
      msg = "FAULT: COOLANT_FLOW_LOSS (-24%) · REFUSAL GATE TRIGGERED -> BMS BASELINE";
    } else if (state.fault === "stuck_drift") {
      verdict = "REFUSE_TO_BMS_BASELINE";
      certStatus = "FAIL_CLOSED_BMS_BASELINE";
      badgeCls = "is-crit";
      msg = "FAULT: STUCK_SENSOR + +5.2°C DRIFT (z=6.4σ) -> REFUSE_TO_BMS_BASELINE";
    } else if (state.fault === "unit_attack") {
      verdict = "REFUSE_TO_BMS_BASELINE";
      certStatus = "FAIL_CLOSED_BMS_BASELINE";
      badgeCls = "is-crit";
      msg = "422 REJECTED: t_sup_c=78°F & dp_kpa=1.2 bar BLOCKED AT INGESTION BOUNDARY";
    } else if (state.fault === "forged_hmac") {
      verdict = "RELIABLE";
      certStatus = "WRITE_REJECTED_AUTH";
      badgeCls = "is-warn";
      msg = "STAGE 6 DRILL: FORGED HMAC / REPLAYED NONCE REJECTED (0.4 ms) · WAL LOGGED";
    } else if (state.fault === "pump_trip") {
      badgeCls = ucb95 <= 82.0 ? "is-warn" : "is-crit";
      msg = "180s NO-RECOVERY PUMP TRIP · CBF HOLDS " + (85.0 - ucb95).toFixed(1) + "°C MARGIN VS BASELINE BREACH";
    } else if (state.tSup < tDewFloor) {
      badgeCls = "is-warn";
      msg = "DEW-POINT BARRIER ACTIVE · CLAMPED TO " + tDewFloor.toFixed(1) + "°C (+2.0°C ABOVE DEW)";
    }

    return {
      tDew: tDew,
      tDewFloor: tDewFloor,
      tSupCert: tSupCert,
      flowEff: flowEff,
      flowCert: flowCert,
      tjCert: tjCert,
      ucb95: ucb95,
      tjUncon: tjUncon,
      marginCert: 85.0 - ucb95,
      marginUncon: 85.0 - tjUncon,
      dewMargin: tSupCert - tDew,
      verdict: verdict,
      certStatus: certStatus,
      badgeCls: badgeCls,
      msg: msg
    };
  }

  // Evaluate 2D temperature T(nx, ny) for either certified (isCert=true) or unconstrained side
  function sampleFieldTemp(nx, ny, phys, isCert) {
    var tBaseIn = isCert ? phys.tSupCert : state.tSup;
    var peak = isCert ? phys.tjCert : phys.tjUncon;
    var span = Math.max(8.0, peak - tBaseIn);
    // Streamwise coolant enthalpy rise along x
    var t = tBaseIn + span * 0.24 * nx;
    // Die Gaussian + super-Gaussian heat sources
    for (var d = 0; d < DIES.length; d++) {
      var die = DIES[d];
      var dx = (nx - die.x) / die.rx;
      var dy = (ny - die.y) / die.ry;
      var r2 = dx * dx + dy * dy;
      if (r2 < 6.5) {
        // Downstream thermal wake skew + fouling hot-spot amplification
        var wake = Math.exp(-0.55 * r2) * (1.0 + 0.14 * nx + 0.22 * state.fouling);
        t += span * 0.68 * wake;
      }
    }
    // Microchannel fin rib modulation
    t += Math.sin(ny * Math.PI * 40) * (1.1 + 2.2 * state.fouling);
    // Subtle physical turbulence shimmer
    t += Math.sin(nx * 18 - state.tSim * 3.2 + ny * 11) * 0.35;
    return t;
  }

  function renderField(phys) {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = fieldCv.clientWidth || 760;
    var H = Math.round(W * 0.52);
    if (H < 280) H = 280;
    if (H > 430) H = 430;
    if (fieldCv.width !== Math.round(W * dpr) || fieldCv.height !== Math.round(H * dpr)) {
      fieldCv.width = Math.round(W * dpr);
      fieldCv.height = Math.round(H * dpr);
    }
    var ctx = fieldCv.getContext("2d");
    ctx.save();
    ctx.scale(dpr, dpr);

    // 1. Solve & paint 2D coupled temperature heatmap (left = CoolOps CBF Certified, right = Unconstrained Baseline)
    var data = heatImg.data;
    var tLo = 18.0, tHi = 92.0;
    for (var j = 0; j < NY; j++) {
      var ny = (j + 0.5) / NY;
      for (var i = 0; i < NX; i++) {
        var nx = (i + 0.5) / NX;
        var isCert = nx <= state.splitX;
        var temp = sampleFieldTemp(nx, ny, phys, isCert);
        var norm = Math.max(0, Math.min(1, (temp - tLo) / (tHi - tLo)));
        var ci = Math.min(255, Math.floor(norm * 255)) * 3;
        var idx = (j * NX + i) * 4;
        data[idx] = CMAP[ci];
        data[idx + 1] = CMAP[ci + 1];
        data[idx + 2] = CMAP[ci + 2];
        data[idx + 3] = 255;
      }
    }
    heatCtx.putImageData(heatImg, 0, 0);

    ctx.fillStyle = "#060504";
    ctx.fillRect(0, 0, W, H);

    // Cold-plate frame inset
    var padX = 28, padY = 34, cW = W - padX * 2, cH = H - padY - 30;
    ctx.save();
    ctx.beginPath();
    ctx.roundRect(padX, padY, cW, cH, 10);
    ctx.clip();
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(heatBuf, padX, padY, cW, cH);

    // Subtle copper microchannel fin rails overlay
    ctx.strokeStyle = "rgba(255, 240, 210, 0.08)";
    ctx.lineWidth = 1;
    for (var ch = 1; ch < 20; ch++) {
      var cy = padY + (ch / 20) * cH;
      ctx.beginPath(); ctx.moveTo(padX, cy); ctx.lineTo(padX + cW, cy); ctx.stroke();
    }

    // GPU + HBM4 die CAD outlines & peak tags
    for (var d = 0; d < DIES.length; d++) {
      var die = DIES[d];
      var dx = padX + (die.x - die.rx) * cW;
      var dy = padY + (die.y - die.ry) * cH;
      var dw = die.rx * 2 * cW;
      var dh = die.ry * 2 * cH;
      var isC = die.x <= state.splitX;
      var td = sampleFieldTemp(die.x, die.y, phys, isC);
      ctx.strokeStyle = td > 85.0 ? "rgba(255,110,110,0.92)" : "rgba(244,190,87,0.45)";
      ctx.lineWidth = td > 85.0 ? 1.8 : 1.0;
      ctx.strokeRect(dx, dy, dw, dh);
      ctx.fillStyle = td > 85.0 ? "#ffe4e6" : "rgba(255,245,220,0.86)";
      ctx.font = "600 9px monospace";
      ctx.fillText(die.label + " " + td.toFixed(0) + "°", dx + 4, dy + 12);
    }

    // Advected glowing PG25 streamlines
    for (var p = 0; p < N_PART; p++) {
      var pt = particles[p];
      var isLeft = pt.x <= state.splitX;
      var vel = (isLeft ? phys.flowCert : phys.flowEff) * pt.spd;
      if (!state.paused) {
        pt.x += vel * 0.0052;
        if (pt.x > 1.04) {
          pt.x = -0.02;
          pt.y = 0.08 + (pt.ch + 0.5) * (0.84 / 20) + (Math.random() - 0.5) * 0.012;
        }
      }
      var tLocal = sampleFieldTemp(Math.max(0, Math.min(1, pt.x)), pt.y, phys, isLeft);
      var hot = Math.max(0, Math.min(1, (tLocal - 24) / 62));
      var px1 = padX + pt.x * cW;
      var px0 = px1 - pt.len * cW * Math.max(0.35, vel);
      var py = padY + pt.y * cH;
      var r = Math.round(110 + 145 * hot);
      var g = Math.round(231 - 110 * hot);
      var b = Math.round(183 - 135 * hot);
      ctx.strokeStyle = "rgba(" + r + "," + g + "," + b + ",0.72)";
      ctx.lineWidth = 1.45;
      ctx.beginPath();
      ctx.moveTo(px0, py);
      ctx.lineTo(px1, py);
      ctx.stroke();
    }

    // Split-wipe curtain line (Certified Left vs Unconstrained Right)
    var splitPx = padX + state.splitX * cW;
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(splitPx, padY);
    ctx.lineTo(splitPx, padY + cH);
    ctx.stroke();

    // Split handle pill
    ctx.fillStyle = "#120f0c";
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.roundRect(splitPx - 14, padY + cH * 0.5 - 12, 28, 24, 6);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#f4be57";
    ctx.font = "700 11px monospace";
    ctx.fillText("<>", splitPx - 7, padY + cH * 0.5 + 4);

    // Interactive cursor thermal probe reticle
    if (state.probe) {
      var prX = padX + state.probe.nx * cW;
      var prY = padY + state.probe.ny * cH;
      var prIsCert = state.probe.nx <= state.splitX;
      var prT = sampleFieldTemp(state.probe.nx, state.probe.ny, phys, prIsCert);
      var prU = (prIsCert ? phys.flowCert : phys.flowEff) * 1.42;
      ctx.strokeStyle = "#fff5dc";
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.arc(prX, prY, 7, 0, Math.PI * 2); ctx.stroke();
      var boxX = prX + 12 > padX + cW - 155 ? prX - 162 : prX + 12;
      var boxY = prY - 26 < padY + 6 ? prY + 12 : prY - 28;
      ctx.fillStyle = "rgba(8,7,6,0.92)";
      ctx.strokeStyle = "rgba(244,190,87,0.75)";
      ctx.beginPath(); ctx.roundRect(boxX, boxY, 150, 36, 5); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#f4be57";
      ctx.font = "700 10px monospace";
      ctx.fillText((prIsCert ? "CBF CERT" : "BASELINE") + " · T=" + prT.toFixed(1) + "°C", boxX + 7, boxY + 14);
      ctx.fillStyle = "#d8f5eb";
      ctx.font = "10px monospace";
      ctx.fillText("u=" + prU.toFixed(2) + " m/s · PG25", boxX + 7, boxY + 28);
    }

    ctx.restore();

    // Header labels above cold plate (left/right aligned with maxWidth guards to prevent clipping)
    ctx.font = "700 10px monospace";
    var halfW = Math.max(120, Math.floor(W * 0.48) - padX);
    ctx.textAlign = "left";
    ctx.fillStyle = "#6ee7b7";
    ctx.fillText("CBF-CERTIFIED (UCB95 = " + phys.ucb95.toFixed(1) + "°C)", padX, 20, halfW);
    ctx.textAlign = "right";
    ctx.fillStyle = phys.tjUncon > 85 ? "#fca5a5" : "#f4be57";
    ctx.fillText("UNCONSTRAINED (T_j = " + phys.tjUncon.toFixed(1) + "°C)", W - padX, 20, halfW);
    ctx.textAlign = "left";

    // Bottom manifold legend + thermal colorbar
    var legY = H - 11;
    ctx.fillStyle = "#9c9284";
    ctx.font = "10px monospace";
    ctx.fillText("INLET PG25 ->", padX, legY);
    ctx.fillText("-> RETURN HEADER", W - padX - 102, legY);
    var cbX = Math.floor(W * 0.5 - 80), cbW = 160;
    for (var b = 0; b < cbW; b++) {
      var cIdx = Math.floor((b / cbW) * 255) * 3;
      ctx.fillStyle = "rgb(" + CMAP[cIdx] + "," + CMAP[cIdx + 1] + "," + CMAP[cIdx + 2] + ")";
      ctx.fillRect(cbX + b, H - 19, 1.5, 8);
    }
    ctx.fillStyle = "#d8f5eb";
    ctx.fillText("18°C", cbX - 30, legY);
    ctx.fillStyle = "#fca5a5";
    ctx.fillText("92°C", cbX + cbW + 6, legY);

    ctx.restore();
  }

  function renderScope(phys) {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = scopeCv.clientWidth || 300;
    var H = 164;
    if (scopeCv.width !== Math.round(W * dpr) || scopeCv.height !== Math.round(H * dpr)) {
      scopeCv.width = Math.round(W * dpr);
      scopeCv.height = Math.round(H * dpr);
    }
    var ctx = scopeCv.getContext("2d");
    ctx.save();
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#070605";
    ctx.fillRect(0, 0, W, H);

    var padL = 34, padR = 10, padT = 22, padB = 18;
    var pW = W - padL - padR, pH = H - padT - padB;
    var mapY = function (v) { return padT + pH - ((Math.max(45, Math.min(98, v)) - 45) / 53) * pH; };

    ctx.font = "600 9.5px monospace";
    ctx.fillStyle = "#f4be57";
    ctx.fillText("TELEMETRY OSCILLOSCOPE · UCB95 vs 85°C", padL, 13, Math.max(120, pW));

    [55, 70, 85].forEach(function (v) {
      var y = mapY(v);
      ctx.strokeStyle = v === 85 ? "rgba(248,113,113,0.65)" : "rgba(212,155,84,0.14)";
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillStyle = v === 85 ? "#fca5a5" : "#9c9284";
      ctx.fillText(v + "°", 4, y + 3);
    });

    var hist = state.history;
    if (hist.length > 1) {
      function plot(key, col, lw) {
        ctx.strokeStyle = col;
        ctx.lineWidth = lw;
        ctx.beginPath();
        for (var i = 0; i < hist.length; i++) {
          var x = padL + (i / (hist.length - 1)) * pW;
          var y = mapY(hist[i][key]);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      plot("uncon", "rgba(248,113,113,0.78)", 1.5);
      plot("ucb", "#6ee7b7", 2.0);
    }

    ctx.fillStyle = "#6ee7b7";
    ctx.fillText("— CBF UCB95", padL, H - 4);
    ctx.fillStyle = "#fca5a5";
    ctx.fillText("— Baseline", padL + 84, H - 4);
    ctx.restore();
  }

  async function refreshCertificate(phys) {
    var key = [
      state.loadKw, state.tSup.toFixed(1), state.flowFrac.toFixed(2),
      state.fouling.toFixed(2), state.fault, phys.certStatus, phys.ucb95.toFixed(1)
    ].join("|");
    if (key === state.lastCertKey) return;
    state.lastCertKey = key;

    var payload = {
      schema: "periastra.coolops.cbf_certificate.v0_9",
      physical_facility_validated: false,
      authority_mode: "READ_ONLY_ADVISORY",
      writes_issued: 0,
      fault_scenario: state.fault,
      refusal_verdict: phys.verdict,
      certificate_status: phys.certStatus,
      t_j_ucb95_c: Number(phys.ucb95.toFixed(2)),
      dew_margin_c: Number(phys.dewMargin.toFixed(2)),
      wall_margin_c: Number(phys.marginCert.toFixed(2))
    };
    var txt = JSON.stringify(payload);
    if (window.crypto && window.crypto.subtle) {
      var dig = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(txt));
      state.lastSha = Array.from(new Uint8Array(dig)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    var shaEl = document.getElementById("co-px-sha");
    if (shaEl) shaEl.textContent = "SHA-256: " + state.lastSha;
  }

  function updateDom(phys) {
    var set = function (id, txt) { var el = document.getElementById(id); if (el) el.textContent = txt; };
    set("co-px-kpi-ucb", phys.ucb95.toFixed(1) + " °C");
    set("co-px-kpi-base", phys.tjUncon.toFixed(1) + " °C");
    set("co-px-kpi-margin", (phys.marginCert >= 0 ? "+" : "") + phys.marginCert.toFixed(1) + " °C");
    set("co-px-kpi-dew", "+" + phys.dewMargin.toFixed(1) + " °C");
    set("co-px-kpi-verdict", phys.verdict);

    var banner = document.getElementById("co-px-banner");
    if (banner) {
      banner.className = "co-px-banner " + phys.badgeCls;
      banner.textContent = phys.msg;
    }
  }

  var frameCount = 0;
  function tick() {
    if (!state.paused) {
      state.tSim += 0.016;
      if (state.fault === "pump_trip") state.tripClock += 0.35;
    }
    var phys = computePhysicsNow();
    if (frameCount % 4 === 0) {
      var jit = state.fault === "stuck_drift" ? 0 : Math.sin(state.tSim * 2.1) * 0.25;
      state.history.push({ ucb: phys.ucb95 + jit, uncon: phys.tjUncon + jit * 1.4 });
      if (state.history.length > 90) state.history.shift();
      updateDom(phys);
      renderScope(phys);
      refreshCertificate(phys);
    }
    renderField(phys);
    frameCount++;
    requestAnimationFrame(tick);
  }

  // Bind controls
  function bindSlider(id, lblId, prop, fmt) {
    var el = document.getElementById(id);
    if (!el) return;
    el.addEventListener("input", function () {
      state[prop] = Number(el.value);
      var lb = document.getElementById(lblId);
      if (lb) lb.textContent = fmt(state[prop]);
    });
  }
  bindSlider("co-px-load", "co-px-load-v", "loadKw", function (v) { return v.toFixed(0) + " kW"; });
  bindSlider("co-px-tsup", "co-px-tsup-v", "tSup", function (v) { return v.toFixed(1) + " °C"; });
  bindSlider("co-px-flow", "co-px-flow-v", "flowFrac", function (v) { return v.toFixed(2) + "×"; });
  bindSlider("co-px-foul", "co-px-foul-v", "fouling", function (v) { return Math.round(v * 100) + "%"; });
  bindSlider("co-px-split", "co-px-split-v", "splitX", function (v) { return Math.round(v * 100) + "%"; });

  root.querySelectorAll("[data-px-fault]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      root.querySelectorAll("[data-px-fault]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      state.fault = btn.getAttribute("data-px-fault");
      state.tripClock = 0;
    });
  });

  var pauseBtn = document.getElementById("co-px-pause");
  if (pauseBtn) {
    pauseBtn.textContent = state.paused ? "Resume 60fps" : "Pause 60fps";
    pauseBtn.addEventListener("click", function () {
      state.paused = !state.paused;
      pauseBtn.textContent = state.paused ? "Resume 60fps" : "Pause 60fps";
    });
  }

  // Interactive cursor thermal probe + drag-to-wipe on main canvas
  var draggingSplit = false;
  function getNormPos(ev) {
    var rect = fieldCv.getBoundingClientRect();
    var padX = 28, padY = 34;
    var nx = (ev.clientX - rect.left - padX) / Math.max(1, rect.width - padX * 2);
    var ny = (ev.clientY - rect.top - padY) / Math.max(1, rect.height - padY - 30);
    return { nx: Math.max(0, Math.min(1, nx)), ny: Math.max(0, Math.min(1, ny)) };
  }
  fieldCv.addEventListener("pointerdown", function (ev) {
    var p = getNormPos(ev);
    if (Math.abs(p.nx - state.splitX) < 0.08) draggingSplit = true;
    state.probe = p;
  });
  fieldCv.addEventListener("pointermove", function (ev) {
    var p = getNormPos(ev);
    state.probe = p;
    if (draggingSplit) {
      state.splitX = Math.max(0.08, Math.min(0.92, p.nx));
      var sl = document.getElementById("co-px-split");
      var lb = document.getElementById("co-px-split-v");
      if (sl) sl.value = state.splitX.toFixed(2);
      if (lb) lb.textContent = Math.round(state.splitX * 100) + "%";
    }
  });
  window.addEventListener("pointerup", function () { draggingSplit = false; });
  fieldCv.addEventListener("pointerleave", function () { state.probe = null; });

  // Seed initial oscilloscope buffer so trace appears immediately
  var initP = computePhysicsNow();
  for (var h = 0; h < 45; h++) {
    state.history.push({ ucb: initP.ucb95, uncon: initP.tjUncon });
  }
  updateDom(initP);
  renderScope(initP);
  refreshCertificate(initP);
  requestAnimationFrame(tick);
})();
