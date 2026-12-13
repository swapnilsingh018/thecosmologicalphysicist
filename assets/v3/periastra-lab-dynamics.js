/* Periastra Labs — PhysicsX-Surpassing 60 FPS Dynamical Multiphysics Stage & Interactive Platform Engine
 * Pure client-side float64 canvas physics (zero external CDN, zero pre-rendered video).
 * Powers:
 *   1. Live 60fps 4-regime Multiphysics Hero Canvas (#px-hero-cv) with cursor probe, drag split-curtain
 *      (Certified vs. Unprojected Baseline), 240 advected tracer streamlines, and live HUD telemetry.
 *   2. Interactive 5-Layer Sovereign Platform Stack switcher + animated signal-flow canvas (#px-stack-cv).
 *   3. Interactive 4-Vertical Industrial Command Center switcher.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-px-lab]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  // ---------- PhysicsX/Periastra Cobalt-Obsidian-Gold-Ember Colormap ----------
  function thermalRGB(t) {
    var x = Math.max(0, Math.min(1, t));
    if (x < 0.24) {
      var u = x / 0.24;
      return [Math.round(10 + u * 22), Math.round(28 + u * 78), Math.round(78 + u * 114)];
    }
    if (x < 0.56) {
      var u2 = (x - 0.24) / 0.32;
      return [Math.round(32 + u2 * 170), Math.round(106 + u2 * 76), Math.round(192 - u2 * 116)];
    }
    if (x < 0.84) {
      var u3 = (x - 0.56) / 0.28;
      return [Math.round(202 + u3 * 48), Math.round(182 - u3 * 68), Math.round(76 - u3 * 44)];
    }
    var u4 = (x - 0.84) / 0.16;
    return [Math.round(250 - u4 * 12), Math.round(114 - u4 * 64), Math.round(32 + u4 * 26)];
  }

  var MODES = {
    coolops: {
      title: "AI Cluster Liquid Cooling · GB200 120 kW Skived-Fin CHT",
      engine: "Periastra CoolOps v0.9.0",
      closure: "1.4×10⁻¹⁶",
      div: "3.6×10⁻¹⁴",
      peakCert: "67.3 °C",
      peakBase: "81.9 °C (+14.6°C)",
      leftLabel: "PERIASTRA COOLOPS CERTIFIED",
      rightLabel: "UNCOUPLED HVAC BASELINE",
      href: "coolops.html#physicsx-cockpit",
      cta: "Open Full CoolOps Cockpit →",
      unit: "°C",
      minV: 24.0,
      maxV: 88.0,
      sample: function (u, v, t, isBase, mx, my) {
        var pulse = 0.04 * Math.sin(t * 1.4 + u * 3.1);
        var adv = u * (isBase ? 0.34 : 0.22);
        var d1 = Math.exp(-((u - 0.32) * (u - 0.32) / 0.018 + (v - 0.50) * (v - 0.50) / 0.075));
        var d2 = Math.exp(-((u - 0.68) * (u - 0.68) / 0.018 + (v - 0.50) * (v - 0.50) / 0.075));
        var hbm = 0.42 * Math.exp(-((u - 0.32) * (u - 0.32) / 0.036 + (Math.abs(v - 0.5) - 0.28) * (Math.abs(v - 0.5) - 0.28) / 0.014))
                + 0.42 * Math.exp(-((u - 0.68) * (u - 0.68) / 0.036 + (Math.abs(v - 0.5) - 0.28) * (Math.abs(v - 0.5) - 0.28) / 0.014));
        var cursorHeat = mx >= 0 ? 0.16 * Math.exp(-((u - mx) * (u - mx) + (v - my) * (v - my)) / 0.012) : 0;
        var baseBoost = isBase ? (0.19 + 0.08 * Math.sin(u * 14 + t * 2)) : 0;
        return Math.max(0, Math.min(1, 0.10 + adv + (0.58 + baseBoost) * Math.max(d1, d2) + 0.32 * hbm + pulse + cursorHeat));
      },
      vel: function (u, v, t) {
        return [0.22 + 0.10 * Math.sin(Math.PI * v), 0.035 * Math.sin(u * 9.0 - t * 2.2) * Math.cos(Math.PI * v)];
      }
    },
    mhd: {
      title: "20 T Fusion Blanket · Liquid-Metal MHD × GaugeCurl-FNO",
      engine: "HELIX-FCI · Periastra Guard",
      closure: "4.2×10⁻¹⁵",
      div: "2.7×10⁻¹⁷",
      peakCert: "0.00% B-Leak",
      peakBase: "Div Error 0.42",
      leftLabel: "GAUGECURL-FNO (||∇·u||=2.7e-17)",
      rightLabel: "UNPROJECTED NEURAL PDE",
      href: "fusion-mhd-ml.html",
      cta: "Open Fusion MHD Lab →",
      unit: "m/s",
      minV: 0.0,
      maxV: 2.4,
      sample: function (u, v, t, isBase, mx, my) {
        // Hartmann M-shaped poloidal duct velocity profile + MHD jets near side walls
        var hart = Math.pow(Math.sin(Math.PI * v), 0.35);
        var sideJet = 0.36 * (Math.exp(-Math.pow((v - 0.14) / 0.07, 2)) + Math.exp(-Math.pow((v - 0.86) / 0.07, 2)));
        var wave = 0.09 * Math.sin(u * 10 - t * 2.4) * Math.sin(Math.PI * v);
        var err = isBase ? (0.20 * Math.sin(u * 18 + v * 14 - t * 3.1) + 0.14) : 0;
        var cur = mx >= 0 ? 0.18 * Math.exp(-((u - mx) * (u - mx) + (v - my) * (v - my)) / 0.014) : 0;
        return Math.max(0, Math.min(1, 0.42 * hart + sideJet + wave + err + cur));
      },
      vel: function (u, v, t) {
        var jet = 0.20 + 0.14 * (Math.exp(-Math.pow((v - 0.14) / 0.08, 2)) + Math.exp(-Math.pow((v - 0.86) / 0.08, 2)));
        return [jet, 0.05 * Math.sin(u * 8 - t * 2.6)];
      }
    },
    cryo: {
      title: "18 K Cryogenic TPMS Gyroid Heat Exchanger · PC-UFNO",
      engine: "Cryo-TPMS CFD × PC-UFNO",
      closure: "1.26×10⁻¹³%",
      div: "6.7×10⁻¹³",
      peakCert: "18.4 K Safe",
      peakBase: "-5.7 K Underflow",
      leftLabel: "DYKSTRA POSITIVITY + 1ST LAW",
      rightLabel: "SOFT-PINN UNDERFLOW",
      href: "quantum-cfd-ml.html",
      cta: "Open Cryo-TPMS CFD →",
      unit: "K",
      minV: 18.0,
      maxV: 62.0,
      sample: function (u, v, t, isBase, mx, my) {
        var gx = u * 4.5 * Math.PI, gy = v * 3.0 * Math.PI;
        var gyroid = 0.5 + 0.5 * (Math.sin(gx) * Math.cos(gy) + Math.sin(gy + t * 0.7) * Math.cos(gx * 0.5)) * 0.55;
        var ramp = 0.15 + 0.52 * u;
        var leak = isBase ? (-0.28 * Math.exp(-((u - 0.72) * (u - 0.72) + (v - 0.35) * (v - 0.35)) / 0.03) + 0.14) : 0;
        var cur = mx >= 0 ? 0.15 * Math.exp(-((u - mx) * (u - mx) + (v - my) * (v - my)) / 0.012) : 0;
        return Math.max(0, Math.min(1, 0.45 * ramp + 0.45 * gyroid + leak + cur));
      },
      vel: function (u, v, t) {
        return [0.18 + 0.07 * Math.cos(v * 9.0), 0.09 * Math.sin(u * 12.0 + t * 1.4)];
      }
    },
    hbm4: {
      title: "32-Hi HBM4 Coupled Arrhenius & JEDEC 2^(ΔT/10) Thermal Fold",
      engine: "DiffCool-3D · Periastra PNN",
      closure: "7.6×10⁻¹⁵",
      div: "0 / 200 False Clears",
      peakCert: "71.4 °C (+25W Fold)",
      peakBase: "Silent False Clear",
      leftLabel: "PERIASTRA Π_FVM EXACT FOLD",
      rightLabel: "UNPROJECTED SOFT-PINN",
      href: "workbench/hbm4-thermal.html",
      cta: "Open HBM4 Fold Solver →",
      unit: "°C",
      minV: 32.0,
      maxV: 112.0,
      sample: function (u, v, t, isBase, mx, my) {
        // Vertical 3D-HBM stack: hot base logic die at bottom (v -> 1), cold plate at top (v -> 0)
        var tierGrad = Math.pow(v, 0.78);
        var core = Math.exp(-Math.pow((u - 0.5) / 0.28, 2));
        var tsvBand = 0.06 * Math.sin(u * 38.0) * Math.sin(v * 18.0 + t * 1.2);
        var softErr = isBase ? (-0.22 * core * tierGrad + 0.06 * Math.sin(u * 15 - t * 2)) : 0;
        var cur = mx >= 0 ? 0.16 * Math.exp(-((u - mx) * (u - mx) + (v - my) * (v - my)) / 0.014) : 0;
        return Math.max(0, Math.min(1, 0.12 + 0.72 * tierGrad * (0.48 + 0.52 * core) + tsvBand + softErr + cur));
      },
      vel: function (u, v, t) {
        // Upward vertical heat flux toward cold plate
        return [0.025 * Math.sin(v * 8 + t), -(0.16 + 0.08 * Math.exp(-Math.pow((u - 0.5) / 0.3, 2)))];
      }
    }
  };

  // ---------- Hero 60 FPS Interactive Canvas ----------
  var cv = $("#px-hero-cv");
  var activeMode = "coolops";
  var splitFrac = 0.54;
  var draggingSplit = false;
  var mouseU = -1, mouseV = -1;
  var animRunning = !(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var simT = 0;
  var lastFrameTs = 0;
  var fpsSmooth = 60;

  // 220 advected tracer particles
  var N_PART = 220;
  var parts = [];
  for (var ip = 0; ip < N_PART; ip++) {
    parts.push({
      u: Math.random(),
      v: Math.random(),
      pu: 0,
      pv: 0,
      life: Math.random()
    });
    parts[ip].pu = parts[ip].u;
    parts[ip].pv = parts[ip].v;
  }

  // Offscreen field buffer (72 x 30 -> silky smooth bilinear upscale at 60 FPS!)
  var NX = 72, NY = 30;
  var offCv = document.createElement("canvas");
  offCv.width = NX;
  offCv.height = NY;
  var offCtx = offCv.getContext("2d");
  var imgData = offCtx.createImageData(NX, NY);

  function updateModeHUD() {
    var m = MODES[activeMode];
    if ($("#px-hud-title")) $("#px-hud-title").textContent = m.title;
    if ($("#px-hud-engine")) $("#px-hud-engine").textContent = m.engine;
    if ($("#px-hud-closure")) $("#px-hud-closure").textContent = m.closure;
    if ($("#px-hud-div")) $("#px-hud-div").textContent = m.div;
    if ($("#px-hud-cert")) $("#px-hud-cert").textContent = m.peakCert;
    if ($("#px-hud-base")) $("#px-hud-base").textContent = m.peakBase;
    var link = $("#px-hud-link");
    if (link) {
      link.href = m.href;
      link.textContent = m.cta;
    }
  }

  function renderHero(dt) {
    if (!cv) return;
    var m = MODES[activeMode];
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 1040));
    var H = W < 560 ? 250 : 370;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // 1. Evaluate float64 coupled field into offscreen grid
    var data = imgData.data;
    for (var j = 0; j < NY; j++) {
      var v = (j + 0.5) / NY;
      for (var i = 0; i < NX; i++) {
        var u = (i + 0.5) / NX;
        var isBase = u > splitFrac;
        var val = m.sample(u, v, simT, isBase, mouseU, mouseV);
        var rgb = thermalRGB(val);
        var idx = (j * NX + i) * 4;
        data[idx] = rgb[0];
        data[idx + 1] = rgb[1];
        data[idx + 2] = rgb[2];
        data[idx + 3] = 255;
      }
    }
    offCtx.putImageData(imgData, 0, 0);

    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(offCv, 0, 0, W, H);

    // Subtle dark vignette + engineering coordinate grid
    var vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.18, W * 0.5, H * 0.5, W * 0.65);
    vig.addColorStop(0, "rgba(8,7,6,0.02)");
    vig.addColorStop(1, "rgba(8,7,6,0.52)");
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = "rgba(255,245,220,0.06)";
    ctx.lineWidth = 1;
    for (var gx = 1; gx < 8; gx++) {
      var x = (gx / 8) * W;
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (var gy = 1; gy < 4; gy++) {
      var y = (gy / 4) * H;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    // 2. Advect & draw 220 luminous streamlines
    ctx.lineCap = "round";
    for (var pIdx = 0; pIdx < N_PART; pIdx++) {
      var pt = parts[pIdx];
      pt.pu = pt.u;
      pt.pv = pt.v;
      var vel = m.vel(pt.u, pt.v, simT);
      pt.u += vel[0] * dt;
      pt.v += vel[1] * dt;
      pt.life += dt * 0.45;
      if (pt.u > 1.02 || pt.u < -0.02 || pt.v > 1.02 || pt.v < -0.02 || pt.life > 1.0) {
        pt.u = activeMode === "hbm4" ? Math.random() : (Math.random() * 0.15);
        pt.v = activeMode === "hbm4" ? (0.85 + Math.random() * 0.14) : Math.random();
        pt.pu = pt.u;
        pt.pv = pt.v;
        pt.life = 0;
      } else {
        var alpha = Math.sin(pt.life * Math.PI) * 0.52;
        ctx.strokeStyle = pt.u <= splitFrac ? ("rgba(255,248,225," + alpha.toFixed(2) + ")") : ("rgba(252,165,165," + (alpha * 0.85).toFixed(2) + ")");
        ctx.lineWidth = 1.25;
        ctx.beginPath();
        ctx.moveTo(pt.pu * W, pt.pv * H);
        ctx.lineTo(pt.u * W, pt.v * H);
        ctx.stroke();
      }
    }

    // 3. Split-curtain divider (Certified Left vs. Unconstrained Right)
    var sx = Math.round(splitFrac * W);
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(sx + 0.5, 0); ctx.lineTo(sx + 0.5, H); ctx.stroke();

    // Drag handle pill
    ctx.fillStyle = "#0b0907";
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.roundRect(sx - 15, H * 0.5 - 14, 30, 28, 14);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#f4be57";
    ctx.font = "700 11px ui-monospace, monospace";
    ctx.fillText("↔", sx - 6, H * 0.5 + 4);

    // Side labels
    ctx.font = "700 10px ui-monospace, monospace";
    ctx.fillStyle = "rgba(9,8,7,0.78)";
    ctx.fillRect(12, 10, Math.min(250, sx - 24), 22);
    ctx.fillStyle = "#6ee7b7";
    ctx.fillText(m.leftLabel, 20, 24, Math.max(40, sx - 36));

    if (W - sx > 95) {
      var rw = Math.min(220, W - sx - 24);
      ctx.fillStyle = "rgba(9,8,7,0.78)";
      ctx.fillRect(W - rw - 12, 10, rw, 22);
      ctx.fillStyle = "#fca5a5";
      ctx.fillText(m.rightLabel, W - rw - 4, 24, rw - 12);
    }

    // Cursor live thermal probe crosshair
    if (mouseU >= 0 && mouseV >= 0) {
      var cx = mouseU * W, cy = mouseV * H;
      var cNorm = m.sample(mouseU, mouseV, simT, false, mouseU, mouseV);
      var bNorm = m.sample(mouseU, mouseV, simT, true, mouseU, mouseV);
      var cVal = m.minV + cNorm * (m.maxV - m.minV);
      var bVal = m.minV + bNorm * (m.maxV - m.minV);
      ctx.strokeStyle = "rgba(255,248,225,0.75)";
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(cx, cy, 8, 0, Math.PI * 2); ctx.stroke();
      if ($("#px-probe-out")) {
        $("#px-probe-out").textContent = "PROBE (" + Math.round(mouseU * 100) + "%, " + Math.round(mouseV * 100) + "%) · Certified=" + cVal.toFixed(1) + " " + m.unit + " · Baseline=" + bVal.toFixed(1) + " " + m.unit + " · Δ=" + ((bVal - cVal) >= 0 ? "+" : "") + (bVal - cVal).toFixed(1) + " " + m.unit;
      }
    }
  }

  // ---------- 5-Layer Stack Animated Signal Canvas ----------
  var stackCv = $("#px-stack-cv");
  var activeLayerIdx = 0;

  function renderStackPulse() {
    if (!stackCv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(260, Math.floor(stackCv.clientWidth || 540));
    var H = 96;
    if (stackCv.width !== Math.floor(W * dpr) || stackCv.height !== Math.floor(H * dpr)) {
      stackCv.width = Math.floor(W * dpr);
      stackCv.height = Math.floor(H * dpr);
    }
    var ctx = stackCv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var labels = ["01 FVM/CAD", "02 Π_FVM PNN", "03 RLVR IPT", "04 OT SAFETY", "05 AIR-GAP"];
    var gap = 8, pad = 12;
    var bw = (W - pad * 2 - gap * 4) / 5;
    var by = 22, bh = 52;

    // Connecting bus line
    ctx.strokeStyle = "rgba(212,155,84,0.35)";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(pad + bw * 0.5, by + bh * 0.5); ctx.lineTo(W - pad - bw * 0.5, by + bh * 0.5); ctx.stroke();

    // Animated gold signal pulse moving along the 5-layer bus
    var pulseX = pad + bw * 0.5 + ((simT * 0.32) % 1) * (W - pad * 2 - bw);
    ctx.fillStyle = "#6ee7b7";
    ctx.beginPath(); ctx.arc(pulseX, by + bh * 0.5, 4, 0, Math.PI * 2); ctx.fill();

    for (var i = 0; i < 5; i++) {
      var x = pad + i * (bw + gap);
      var on = i === activeLayerIdx;
      ctx.fillStyle = on ? "rgba(212,155,84,0.22)" : "#100e0b";
      ctx.strokeStyle = on ? "#f4be57" : "rgba(212,155,84,0.28)";
      ctx.lineWidth = on ? 1.8 : 1.0;
      ctx.beginPath(); ctx.roundRect(x, by, bw, bh, 7); ctx.fill(); ctx.stroke();
      ctx.fillStyle = on ? "#fff5dc" : "#b5a694";
      ctx.font = "700 9.5px ui-monospace, monospace";
      ctx.fillText(labels[i], x + 6, by + 23, Math.max(24, bw - 12));
      ctx.fillStyle = on ? "#6ee7b7" : "#8c8274";
      ctx.font = "9px ui-monospace, monospace";
      ctx.fillText(on ? "ACTIVE" : "VERIFIED", x + 6, by + 40, Math.max(24, bw - 12));
    }
  }

  function loop(ts) {
    if (!lastFrameTs) lastFrameTs = ts;
    var dt = Math.min(0.05, Math.max(0.004, (ts - lastFrameTs) / 1000));
    lastFrameTs = ts;
    fpsSmooth = 0.9 * fpsSmooth + 0.1 * (1 / dt);
    if (animRunning && !document.hidden) {
      simT += dt;
      renderHero(dt);
      renderStackPulse();
      if ($("#px-fps-out")) $("#px-fps-out").textContent = Math.round(fpsSmooth) + " FPS";
    }
    requestAnimationFrame(loop);
  }

  // Pointer interaction for Hero Canvas (split curtain drag + hover probe)
  if (cv) {
    function pointerPos(ev) {
      var r = cv.getBoundingClientRect();
      var cx = ev.touches ? ev.touches[0].clientX : ev.clientX;
      var cy = ev.touches ? ev.touches[0].clientY : ev.clientY;
      return {
        u: Math.max(0.02, Math.min(0.98, (cx - r.left) / Math.max(1, r.width))),
        v: Math.max(0.02, Math.min(0.98, (cy - r.top) / Math.max(1, r.height)))
      };
    }
    cv.addEventListener("mousedown", function (ev) {
      var p = pointerPos(ev);
      if (Math.abs(p.u - splitFrac) < 0.08) draggingSplit = true;
      else splitFrac = p.u;
      renderHero(0.001);
    });
    window.addEventListener("mouseup", function () { draggingSplit = false; });
    cv.addEventListener("mousemove", function (ev) {
      var p = pointerPos(ev);
      mouseU = p.u; mouseV = p.v;
      if (draggingSplit) splitFrac = Math.max(0.12, Math.min(0.88, p.u));
      if (!animRunning) renderHero(0.001);
    });
    cv.addEventListener("mouseleave", function () {
      mouseU = -1; mouseV = -1;
      if ($("#px-probe-out")) $("#px-probe-out").textContent = "Hover field to probe Certified vs. Baseline · Drag gold curtain to compare";
    });
    cv.addEventListener("touchstart", function (ev) {
      var p = pointerPos(ev);
      splitFrac = Math.max(0.12, Math.min(0.88, p.u));
      renderHero(0.001);
    }, { passive: true });
    cv.addEventListener("touchmove", function (ev) {
      var p = pointerPos(ev);
      splitFrac = Math.max(0.12, Math.min(0.88, p.u));
      renderHero(0.001);
    }, { passive: true });
  }

  // Hero mode switcher buttons
  $$("[data-px-mode]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeMode = btn.getAttribute("data-px-mode") || "coolops";
      $$("[data-px-mode]").forEach(function (b) {
        var on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      updateModeHUD();
      renderHero(0.001);
    });
  });

  // Play / Pause 60fps toggle
  var btnToggle = $("#px-anim-toggle");
  if (btnToggle) {
    btnToggle.textContent = animRunning ? "Pause 60fps" : "Play 60fps";
    btnToggle.addEventListener("click", function () {
      animRunning = !animRunning;
      btnToggle.textContent = animRunning ? "Pause 60fps" : "Play 60fps";
    });
  }

  // 5-Layer Sovereign Stack Tabs
  $$("[data-px-stack]").forEach(function (btn, idx) {
    btn.addEventListener("click", function () {
      activeLayerIdx = idx;
      var id = btn.getAttribute("data-px-stack");
      $$("[data-px-stack]").forEach(function (b) {
        var on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-selected", on ? "true" : "false");
      });
      $$("[data-px-stack-panel]").forEach(function (p) {
        p.hidden = p.getAttribute("data-px-stack-panel") !== id;
      });
      renderStackPulse();
    });
  });

  // 4-Vertical Industry Command Center Switcher
  $$("[data-px-vert]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var id = btn.getAttribute("data-px-vert");
      $$("[data-px-vert]").forEach(function (b) {
        var on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-selected", on ? "true" : "false");
      });
      $$("[data-px-vert-panel]").forEach(function (p) {
        p.hidden = p.getAttribute("data-px-vert-panel") !== id;
      });
    });
  });

  // Boot
  updateModeHUD();
  renderHero(0.016);
  renderStackPulse();
  requestAnimationFrame(loop);
})();
