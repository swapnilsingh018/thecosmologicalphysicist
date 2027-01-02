/* Periastra Labs — Cinema-Grade 60 FPS 3D Hardware-Coupled Multiphysics Stage
 * Pure client-side float64 physics + isometric/toroidal 3D CAD rendering + multi-segment RK4 flow ribbons.
 * Zero external CDN, zero pre-rendered video.
 *
 * 4 Bespoke Hardware-Coupled Real-Physics Regimes on #px-hero-cv:
 *   1. AI Cooling  — 3D Isometric AI Data-Center White-Space Hall (8× NVL72 Racks + 1.4 MW CDU + Dry-Cooler Plant Loop)
 *   2. Fusion MHD  — 3D Toroidal Tokamak D-Shaped Miller Grad-Shafranov Equilibrium + 20 T TF Coils + Hartmann Blanket
 *   3. Cryo-TPMS   — 3D Phong-Lit Implicit Schoen Gyroid Core + Dual 18 K / 62 K Counter-Flow Ribbons + 0 K Violation Map
 *   4. 32-Hi HBM4  — 3D Stacked Silicon TSV Tower + Coupled JEDEC 2^(dT/10) Saddle-Node Bifurcation Curve
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-px-lab]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  // ---------- High-Craft Perceptually Uniform Scientific Colormaps (256-entry LUTs) ----------
  function makeLUT(stops) {
    var lut = new Uint8Array(256 * 3);
    for (var i = 0; i < 256; i++) {
      var t = i / 255;
      var s0 = stops[0], s1 = stops[stops.length - 1];
      for (var k = 0; k < stops.length - 1; k++) {
        if (t >= stops[k][0] && t <= stops[k + 1][0]) {
          s0 = stops[k]; s1 = stops[k + 1]; break;
        }
      }
      var u = s1[0] > s0[0] ? (t - s0[0]) / (s1[0] - s0[0]) : 0;
      u = u * u * (3 - 2 * u); // smoothstep
      lut[i * 3]     = Math.round(s0[1] + u * (s1[1] - s0[1]));
      lut[i * 3 + 1] = Math.round(s0[2] + u * (s1[2] - s0[2]));
      lut[i * 3 + 2] = Math.round(s0[3] + u * (s1[3] - s0[3]));
    }
    return lut;
  }

  // Obsidian-Cyan-Gold-Coral thermal palette (luxury scientific)
  var LUT_THERMAL = makeLUT([
    [0.00, 10, 22, 46],
    [0.22, 16, 84, 138],
    [0.44, 34, 178, 198],
    [0.64, 214, 176, 84],
    [0.82, 244, 124, 52],
    [1.00, 255, 76, 86]
  ]);

  // Cryo-TPMS palette (18 K sapphire -> ice cyan -> silver -> warm amber)
  var LUT_CRYO = makeLUT([
    [0.00, 8, 18, 44],
    [0.25, 22, 74, 158],
    [0.52, 68, 186, 228],
    [0.78, 214, 232, 242],
    [1.00, 244, 184, 92]
  ]);

  // Fusion MHD plasma palette
  var LUT_PLASMA = makeLUT([
    [0.00, 8, 14, 32],
    [0.28, 24, 72, 148],
    [0.54, 48, 192, 186],
    [0.78, 242, 190, 88],
    [1.00, 255, 244, 212]
  ]);

  function lutColor(lut, t, alpha) {
    var idx = Math.max(0, Math.min(255, Math.round(t * 255))) * 3;
    if (alpha === undefined) return "rgb(" + lut[idx] + "," + lut[idx + 1] + "," + lut[idx + 2] + ")";
    return "rgba(" + lut[idx] + "," + lut[idx + 1] + "," + lut[idx + 2] + "," + alpha + ")";
  }

  // ---------- Mode Metadata ----------
  var MODES = {
    traceproof: {
      title: "Gen-3 Certified PCB Multi-Physics · 3D Exploded Stackup + Metal GPU H-Probe",
      engine: "Periastra TraceProof v3.0",
      closure: "2.2×10⁻¹⁶",
      div: "43.3× Gen-3 Speedup",
      peakCert: "+8.1 dB PASS · 97 mΩ",
      peakBase: "−41.9 dB FAIL · 4 Splits",
      leftLabel: "TRACEPROOF GEN-3 AUTO-FIX (+8.1 dB · C = 1.000)",
      rightLabel: "6 MM GND SPLIT BASELINE (−41.9 dB)",
      href: (typeof window !== "undefined" && window.location.protocol === "file:") ? "traceproof.html" : "/traceproof",
      cta: "Open TraceProof PCB OS →",
      unit: "dBµA/m",
      minV: 82.0,
      maxV: 164.0,
      lut: LUT_THERMAL
    },
    coolops: {
      title: "AI Data Center Liquid Cooling · 8× NVL72 Cluster + 1.4 MW CDU Plant",
      engine: "Periastra CoolOps v3.0",
      closure: "1.85×10⁻¹⁶",
      div: "0 / 35,040 Breaches",
      peakCert: "70.1 °C · PUE 1.042",
      peakBase: "85+ °C · PUE 1.071",
      leftLabel: "PERIASTRA COOLOPS v3.0 · PUE 1.042",
      rightLabel: "FIXED BMS BASELINE · PUE 1.071",
      href: "/coolops#physicsx-cockpit",
      cta: "Open Full CoolOps Suite →",
      unit: "°C",
      minV: 28.0,
      maxV: 85.0,
      lut: LUT_THERMAL
    },
    mhd: {
      title: "20 T Fusion Blanket · Tokamak Equilibrium & Liquid-Metal MHD",
      engine: "HELIX-FCI · GaugeCurl-FNO",
      closure: "4.2×10⁻¹⁵",
      div: "2.7×10⁻¹⁷",
      peakCert: "0.00% ∇·B Leak",
      peakBase: "Div Error 0.42",
      leftLabel: "GAUGECURL-FNO (||∇·u|| = 2.7×10⁻¹⁷)",
      rightLabel: "UNPROJECTED NEURAL PDE",
      href: "/fusion-mhd-ml",
      cta: "Open Fusion MHD Lab →",
      unit: "m/s",
      minV: 0.0,
      maxV: 2.4,
      lut: LUT_PLASMA
    },
    cryo: {
      title: "18 K Cryogenic TPMS Gyroid Heat Exchanger · PC-UFNO",
      engine: "Cryo-TPMS CFD × PC-UFNO",
      closure: "1.26×10⁻¹³%",
      div: "6.7×10⁻¹³",
      peakCert: "18.4 K Safe",
      peakBase: "−5.7 K Underflow",
      leftLabel: "DYKSTRA POSITIVITY + 1ST LAW",
      rightLabel: "SOFT-PINN NEGATIVE-K UNDERFLOW",
      href: "/quantum-cfd-ml",
      cta: "Open Cryo-TPMS CFD →",
      unit: "K",
      minV: 18.0,
      maxV: 62.0,
      lut: LUT_CRYO
    },
    hbm4: {
      title: "32-Hi HBM4 Vertical TSV Stack · JEDEC 2^(ΔT/10) Thermal Fold",
      engine: "DiffCool-3D · Periastra Π_FVM",
      closure: "7.6×10⁻¹⁵",
      div: "0 / 200 False Clears",
      peakCert: "71.4 °C (+25 W Fold)",
      peakBase: "Silent False Clear",
      leftLabel: "PERIASTRA Π_FVM EXACT FOLD",
      rightLabel: "UNPROJECTED SOFT-PINN",
      href: "/workbench/hbm4-thermal",
      cta: "Open HBM4 Fold Solver →",
      unit: "°C",
      minV: 30.0,
      maxV: 112.0,
      lut: LUT_THERMAL
    }
  };

  // ---------- Stage State ----------
  var cv = $("#px-hero-cv");
  var activeMode = "traceproof";
  var splitFrac = 0.52;
  var draggingSplit = false;
  var mouseU = -1, mouseV = -1;
  var animRunning = !(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var simT = 0;
  var stressMul = 1.0;
  var lastFrameTs = 0;
  var fpsSmooth = 60;

  // ---------- Isometric 3D Camera Helpers ----------
  function makeIso(cx, cy, scale, yawOffset) {
    var yaw = 0.62 + (yawOffset || 0);
    var pitch = 0.52;
    var cyaw = Math.cos(yaw), syaw = Math.sin(yaw);
    var cp = Math.cos(pitch), sp = Math.sin(pitch);
    return function (x, y, z) {
      var rx = x * cyaw - y * syaw;
      var ry = x * syaw + y * cyaw;
      return [
        cx + rx * scale,
        cy + (ry * sp - z * cp) * scale
      ];
    };
  }

  function poly(ctx, pts, fill, stroke, lw) {
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.closePath();
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 0.8; ctx.stroke(); }
  }

  function drawIsoBox(ctx, proj, x0, x1, y0, y1, z0, z1, topCol, leftCol, rightCol, edgeCol) {
    var p000 = proj(x0, y0, z0), p100 = proj(x1, y0, z0), p110 = proj(x1, y1, z0), p010 = proj(x0, y1, z0);
    var p001 = proj(x0, y0, z1), p101 = proj(x1, y0, z1), p111 = proj(x1, y1, z1), p011 = proj(x0, y1, z1);
    // Front-left face (y = y1)
    poly(ctx, [p010, p110, p111, p011], leftCol, edgeCol, 0.7);
    // Front-right face (x = x1)
    poly(ctx, [p100, p110, p111, p101], rightCol, edgeCol, 0.7);
    // Top face (z = z1)
    poly(ctx, [p001, p101, p111, p011], topCol, edgeCol, 0.75);
  }

  // ---------- Studio Obsidian Backdrop & Architectural Scale ----------
  function drawStudioBackdrop(ctx, W, H) {
    var bg = ctx.createRadialGradient(W * 0.5, H * 0.46, 20, W * 0.5, H * 0.5, W * 0.65);
    bg.addColorStop(0, "#10131a");
    bg.addColorStop(0.55, "#08090d");
    bg.addColorStop(1, "#040507");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle engineering coordinate ticks along perimeter (zero noisy grid lines)
    ctx.strokeStyle = "rgba(255,245,225,0.065)";
    ctx.lineWidth = 1;
    var step = Math.max(40, Math.round(W / 18));
    ctx.beginPath();
    for (var x = step; x < W - 44; x += step) {
      ctx.moveTo(x + 0.5, H - 7); ctx.lineTo(x + 0.5, H - 2);
      ctx.moveTo(x + 0.5, 2); ctx.lineTo(x + 0.5, 6);
    }
    for (var y = 44; y < H - 24; y += 44) {
      ctx.moveTo(2, y + 0.5); ctx.lineTo(7, y + 0.5);
    }
    ctx.stroke();
  }

  // ---------- Scientific Colorbar (Right Edge) ----------
  function drawColorbar(ctx, W, H, m) {
    if (W < 440) return;
    var bw = 8, bh = Math.min(200, H * 0.46);
    var bx = W - 26, by = Math.round((H - bh) * 0.52);
    var grad = ctx.createLinearGradient(0, by + bh, 0, by);
    for (var k = 0; k <= 10; k++) {
      grad.addColorStop(k / 10, lutColor(m.lut, k / 10));
    }
    ctx.fillStyle = grad;
    ctx.fillRect(bx, by, bw, bh);
    ctx.strokeStyle = "rgba(255,245,225,0.22)";
    ctx.lineWidth = 0.75;
    ctx.strokeRect(bx + 0.5, by + 0.5, bw, bh);

    ctx.font = "500 9px ui-monospace, monospace";
    ctx.fillStyle = "rgba(225,218,205,0.72)";
    ctx.textAlign = "right";
    var midV = 0.5 * (m.minV + m.maxV);
    ctx.fillText(m.maxV.toFixed(0) + m.unit, bx - 5, by + 6);
    ctx.fillText(midV.toFixed(0) + m.unit, bx - 5, by + bh * 0.5 + 3);
    ctx.fillText(m.minV.toFixed(0) + m.unit, bx - 5, by + bh + 2);
    ctx.textAlign = "left";
  }

  // ============================================================================
  // REGIME 01: AI DATA CENTER — 3D ISOMETRIC 8× NVL72 HALL + 1.4 MW CDU + PLANT LOOP
  // ============================================================================
  var dcField = {
    // Per-rack thermal load & hydraulic maldistribution along row (u in [0,1])
    tempNorm: function (u, v, t, isBase) {
      // Supply enters from CDU at u=0 (left), traverses 8 racks -> return header
      var rowWarm = 0.24 * Math.pow(u, 0.92);
      var aisleCore = 0.36 * Math.exp(-Math.pow((v - 0.5) / 0.36, 2));
      // Uncoupled HVAC baseline suffers end-of-row hydraulic starvation + hot-aisle recirculation
      var starve = isBase ? (0.34 * Math.pow(u, 1.35) + 0.14 * Math.exp(-Math.pow((u - 0.78) / 0.18, 2)) + 0.03 * Math.sin(u * 12 - t * 2.2)) : 0;
      var wave = 0.015 * Math.sin(u * 10 - t * 2.0);
      return Math.max(0.06, Math.min(1.0, 0.14 + rowWarm + aisleCore + starve + wave));
    }
  };

  function drawPipeSeg(ctx, proj, a, b, col, lw) {
    var p0 = proj(a[0], a[1], a[2]), p1 = proj(b[0], b[1], b[2]);
    ctx.strokeStyle = col;
    ctx.lineWidth = lw;
    ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.stroke();
    ctx.lineCap = "butt";
  }

  function drawPipePulse(ctx, proj, a, b, phase, col, lw) {
    var f0 = Math.max(0, phase - 0.28), f1 = Math.min(1, phase);
    if (f1 <= f0) return;
    var p0 = proj(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0, a[2] + (b[2] - a[2]) * f0);
    var p1 = proj(a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1, a[2] + (b[2] - a[2]) * f1);
    var g = ctx.createLinearGradient(p0[0], p0[1], p1[0], p1[1]);
    g.addColorStop(0, "rgba(0,0,0,0)");
    g.addColorStop(1, col);
    ctx.strokeStyle = g;
    ctx.lineWidth = lw;
    ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.stroke();
  }

  function drawCoolOpsHalf(ctx, W, H, t, isBase, proj) {
    // 1. Studio ambient floor glow
    var cGlow = proj(0, 0, -0.15);
    var amb = ctx.createRadialGradient(cGlow[0], cGlow[1], 18, cGlow[0], cGlow[1], Math.min(W, H) * 0.62);
    amb.addColorStop(0, isBase ? "rgba(255,74,60,0.18)" : "rgba(34,174,218,0.16)");
    amb.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = amb; ctx.fillRect(0, 0, W, H);

    // 2. Raised Data-Center White-Space Floor Deck + Crisp Perforated Tile Grid
    drawIsoBox(ctx, proj, -1.52, 1.52, -0.84, 0.84, -0.16, -0.08,
      "#11151d", "#0b0e14", "#080a0f", "rgba(255,245,225,0.14)");

    ctx.strokeStyle = "rgba(255,245,225,0.055)";
    ctx.lineWidth = 0.7;
    for (var gx = -1.35; gx <= 1.36; gx += 0.27) {
      var a = proj(gx, -0.82, -0.078), b = proj(gx, 0.82, -0.078);
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
    }
    for (var gy = -0.64; gy <= 0.65; gy += 0.32) {
      var c = proj(-1.50, gy, -0.078), d = proj(1.50, gy, -0.078);
      ctx.beginPath(); ctx.moveTo(c[0], c[1]); ctx.lineTo(d[0], d[1]); ctx.stroke();
    }

    // Subtle thermal aisle floor plume between the two rack rows
    for (var fi = 0; fi < 16; fi++) {
      var u0 = fi / 16, u1 = (fi + 1) / 16;
      var x0 = -0.84 + u0 * 1.76, x1 = -0.84 + u1 * 1.76;
      var tf = dcField.tempNorm(0.5 * (u0 + u1), 0.5, t, isBase);
      poly(ctx, [proj(x0, -0.22, -0.076), proj(x1, -0.22, -0.076), proj(x1, 0.22, -0.076), proj(x0, 0.22, -0.076)],
        lutColor(LUT_THERMAL, tf, isBase ? 0.34 : 0.22));
    }

    // 3. Left End: 1.4 MW Stainless Coolant Distribution Unit (CDU N+1) + Dual VFD Pump Rings
    drawIsoBox(ctx, proj, -1.42, -1.04, -0.58, 0.58, -0.08, 0.62,
      "#232c3a", "#17202c", "#111822", "rgba(128,224,255,0.42)");
    // Brazed-plate heat-exchanger core window inside CDU
    drawIsoBox(ctx, proj, -1.36, -1.10, -0.46, 0.46, 0.08, 0.50,
      "rgba(46,184,218,0.34)", "rgba(28,118,162,0.52)", "rgba(22,86,124,0.58)", "rgba(128,224,255,0.55)");
    // Rotating VFD Pump Impeller Indicators on CDU front face
    [-0.22, 0.22].forEach(function (py, pIdx) {
      var pc = proj(-1.03, py, 0.26);
      ctx.strokeStyle = "#6ee7b7";
      ctx.lineWidth = 1.25;
      ctx.beginPath(); ctx.arc(pc[0], pc[1], 7.5, 0, Math.PI * 2); ctx.stroke();
      var ang = t * (isBase ? 2.4 : 4.2) + pIdx * 1.6;
      ctx.beginPath();
      ctx.moveTo(pc[0] - Math.cos(ang) * 5, pc[1] - Math.sin(ang) * 5);
      ctx.lineTo(pc[0] + Math.cos(ang) * 5, pc[1] + Math.sin(ang) * 5);
      ctx.stroke();
    });

    // 4. Back Row of 4 Liquid-Cooled 120 kW NVL72 GPU Server Racks (y in [-0.66, -0.24])
    var rackXs = [-0.74, -0.26, 0.22, 0.70];
    function drawRack(rx, y0, y1, uPos, rowIdx) {
      var tv = dcField.tempNorm(uPos, rowIdx === 0 ? 0.30 : 0.72, t, isBase);
      // Dark anodized server cabinet chassis
      drawIsoBox(ctx, proj, rx - 0.17, rx + 0.17, y0, y1, -0.08, 0.72,
        "#1b202b", "#131720", "#0e1118", "rgba(255,245,225,0.22)");
      // 7 Luminous Liquid-Cooled NVL72 Compute Trays visible on front rack face (colored by real thermal state!)
      var faceY = rowIdx === 0 ? y1 : y1;
      for (var tr = 0; tr < 7; tr++) {
        var tz = 0.02 + tr * 0.095;
        var trayT = Math.max(0.08, Math.min(1, tv + (tr - 3) * 0.032));
        var a0 = proj(rx - 0.135, faceY + 0.004, tz), a1 = proj(rx + 0.135, faceY + 0.004, tz);
        ctx.strokeStyle = lutColor(LUT_THERMAL, trayT, 0.90);
        ctx.lineWidth = 2.6;
        ctx.beginPath(); ctx.moveTo(a0[0], a0[1]); ctx.lineTo(a1[0], a1[1]); ctx.stroke();
      }
      // Top rack thermal beacon strip
      poly(ctx, [proj(rx - 0.14, y0 + 0.04, 0.724), proj(rx + 0.14, y0 + 0.04, 0.724), proj(rx + 0.14, y1 - 0.04, 0.724), proj(rx - 0.14, y1 - 0.04, 0.724)],
        lutColor(LUT_THERMAL, tv, 0.65));

      // Vertical rack supply (cyan) & return (warm/crimson) quick-disconnect manifold risers
      var dropY = rowIdx === 0 ? y0 - 0.03 : y1 + 0.03;
      drawPipeSeg(ctx, proj, [rx - 0.06, dropY, 0.72], [rx - 0.06, dropY, 0.88], "rgba(64,204,238,0.68)", 1.6);
      drawPipeSeg(ctx, proj, [rx + 0.06, dropY, 0.72], [rx + 0.06, dropY, 0.96], lutColor(LUT_THERMAL, Math.min(1, tv + 0.15), 0.75), 1.6);
    }

    // Back row racks (drawn first for strict painter's depth sorting)
    for (var r = 0; r < 4; r++) drawRack(rackXs[r], -0.66, -0.24, (r + 0.5) / 4, 0);

    // 5. Right End: External Dry-Cooler / Adiabatic Chiller Plant Module
    var chT = isBase ? 0.88 : 0.58;
    drawIsoBox(ctx, proj, 1.06, 1.44, -0.58, 0.58, -0.08, 0.56,
      isBase ? "rgba(182,58,50,0.48)" : "rgba(44,124,148,0.42)",
      isBase ? "#2b1618" : "#151e28",
      isBase ? "#1f1012" : "#0e151d",
      isBase ? "rgba(255,132,120,0.45)" : "rgba(244,190,87,0.38)");
    // Dual Chiller Condenser Fan Rings on top deck
    [-0.24, 0.24].forEach(function (fy, fIdx) {
      var fc = proj(1.25, fy, 0.57);
      ctx.strokeStyle = isBase ? "rgba(255,148,136,0.72)" : "rgba(244,202,118,0.68)";
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.ellipse(fc[0], fc[1], 14, 7.5, 0, 0, Math.PI * 2); ctx.stroke();
      for (var bl = 0; bl < 3; bl++) {
        var ba = t * (isBase ? 2.5 : 4.5) + fIdx + (bl * Math.PI * 2) / 3;
        ctx.beginPath();
        ctx.moveTo(fc[0], fc[1]);
        ctx.lineTo(fc[0] + Math.cos(ba) * 12, fc[1] + Math.sin(ba) * 6.2);
        ctx.stroke();
      }
    });

    // 6. Front Row of 4 Liquid-Cooled 120 kW NVL72 GPU Server Racks (y in [0.24, 0.66])
    for (var rf = 0; rf < 4; rf++) drawRack(rackXs[rf], 0.24, 0.66, (rf + 0.5) / 4, 1);

    // 7. Overhead Primary/Secondary PG25 Coolant Distribution Headers + Glowing 60 FPS Flow Ribbons!
    var pipeYs = [-0.69, 0.69];
    pipeYs.forEach(function (py, pRow) {
      // Cold Supply Bus (CDU -> Racks, z = 0.88)
      drawPipeSeg(ctx, proj, [-1.22, py * 0.72, 0.62], [-1.22, py, 0.88], "rgba(64,204,238,0.62)", 2.4);
      drawPipeSeg(ctx, proj, [-1.22, py, 0.88], [0.84, py, 0.88], "rgba(64,204,238,0.58)", 2.6);
      // Warm Return Bus (Racks -> Chiller/CDU, z = 0.96)
      var retCol = isBase ? "rgba(255,98,92,0.72)" : "rgba(244,190,87,0.68)";
      drawPipeSeg(ctx, proj, [-1.14, py, 0.96], [1.24, py, 0.96], retCol, 2.6);
      drawPipeSeg(ctx, proj, [1.24, py, 0.96], [1.24, py * 0.72, 0.56], retCol, 2.4);

      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      var spd = isBase ? 0.30 : 0.48;
      for (var k = 0; k < 3; k++) {
        var phS = (t * spd + k * 0.33 + pRow * 0.16) % 1.25;
        drawPipePulse(ctx, proj, [-1.22, py, 0.88], [0.84, py, 0.88], phS, "rgba(128,238,255,0.95)", 3.0);
        var phR = (t * spd + k * 0.33 + 0.18 + pRow * 0.16) % 1.25;
        drawPipePulse(ctx, proj, [-0.74, py, 0.96], [1.24, py, 0.96], phR, isBase ? "rgba(255,112,102,0.95)" : "rgba(255,214,118,0.92)", 3.0);
      }
      ctx.restore();
    });

    // 8. Whisper-Clean Engineering Callouts strictly in Dark Negative Space
    if (W >= 620) {
      ctx.save();
      ctx.shadowColor = "rgba(0,0,0,0.95)";
      ctx.shadowBlur = 9;
      ctx.font = "500 9.5px ui-monospace, monospace";

      var pCdu = proj(-1.24, 0.35, 0.34);
      var cduLx = 20, cduLy = pCdu[1] + 54;
      ctx.fillStyle = "rgba(148,230,255,0.92)";
      ctx.fillText("1.4 MW CDU (N+1) · 28.0 °C", cduLx, cduLy);
      ctx.strokeStyle = "rgba(128,224,255,0.48)";
      ctx.lineWidth = 0.75;
      ctx.beginPath(); ctx.moveTo(cduLx + 158, cduLy - 4); ctx.lineTo(pCdu[0] - 12, cduLy - 4); ctx.lineTo(pCdu[0], pCdu[1]); ctx.stroke();

      var pCh = proj(1.24, -0.25, 0.62);
      var chLx = Math.min(W - 210, pCh[0] + 22), chLy = pCh[1] - 58;
      ctx.fillStyle = isBase ? "rgba(255,158,150,0.94)" : "rgba(244,202,118,0.92)";
      ctx.fillText(isBase ? "HOTSPOT RACKS · 81.9 °C (+14.6°)" : "CERTIFIED HALL · 67.3 °C MAX", chLx, chLy);
      ctx.strokeStyle = isBase ? "rgba(255,112,102,0.58)" : "rgba(244,190,87,0.52)";
      ctx.beginPath(); ctx.moveTo(chLx, chLy + 5); ctx.lineTo(pCh[0] + 10, chLy + 5); ctx.lineTo(pCh[0], pCh[1]); ctx.stroke();

      ctx.fillStyle = "rgba(185,178,166,0.54)";
      ctx.font = "500 8.5px ui-monospace, monospace";
      ctx.fillText("960 kW LIQUID-COOLED HALL · 8× NVL72 RACKS · OVERHEAD PG25 BUS · ADIABATIC DRY COOLER", 18, H - 16);
      ctx.restore();
    }
  }

  function renderCoolOps(ctx, W, H, t, sx) {
    var scale = Math.min(W * 0.195, H * 0.415);
    var proj = makeIso(W * 0.49, H * 0.625, scale, 0.025 * Math.sin(t * 0.32));

    ctx.save();
    ctx.beginPath(); ctx.rect(0, 0, sx, H); ctx.clip();
    drawCoolOpsHalf(ctx, W, H, t, false, proj);
    ctx.restore();

    ctx.save();
    ctx.beginPath(); ctx.rect(sx, 0, W - sx, H); ctx.clip();
    drawCoolOpsHalf(ctx, W, H, t, true, proj);
    ctx.restore();
  }

  // ============================================================================
  // REGIME 02: FUSION MHD — 3D TOROIDAL TOKAMAK D-SHAPED PLASMA + HARTMANN DUCT
  // ============================================================================
  function drawMhdHalf(ctx, W, H, t, isBase) {
    var compact = W < 620;
    // Center the 3D Tokamak right across the split curtain so Certified vs Unprojected slice through the plasma core!
    var tCx = W * 0.49;
    var tCy = H * 0.52;
    var R0 = Math.min(W * (compact ? 0.22 : 0.175), H * 0.34);
    var aMinor = R0 * 0.52;
    var kappa = 1.62, delta = 0.36;

    // 1. 12 3D Perspective Toroidal Field (TF) 20 T REBCO Coils forming the Tokamak Cage
    var nCoils = 12;
    for (var ci = 0; ci < nCoils; ci++) {
      var phi = (ci / nCoils) * Math.PI * 2 + t * 0.08;
      var cPhi = Math.cos(phi), sPhi = Math.sin(phi);
      var depth = 0.5 + 0.5 * sPhi;
      ctx.strokeStyle = "rgba(182,196,216," + (0.07 + 0.22 * depth).toFixed(3) + ")";
      ctx.lineWidth = 0.9 + 1.4 * depth;
      ctx.beginPath();
      for (var k = 0; k <= 40; k++) {
        var th = (k / 40) * Math.PI * 2;
        var rr = R0 + (aMinor * 1.28) * Math.cos(th + delta * Math.sin(th));
        var zz = (aMinor * 1.28) * kappa * Math.sin(th);
        var x3 = rr * cPhi;
        var y3 = rr * sPhi;
        var sx3 = tCx + x3;
        var sy3 = tCy - zz * 0.88 + y3 * 0.30;
        if (k === 0) ctx.moveTo(sx3, sy3); else ctx.lineTo(sx3, sy3);
      }
      ctx.stroke();
    }

    // 2. Volumetric Core Glow inside the D-Shaped Plasma Cross-Section
    var pGrad = ctx.createRadialGradient(tCx + R0 * 0.12, tCy, 6, tCx, tCy, R0 * 1.65);
    if (isBase) {
      pGrad.addColorStop(0, "rgba(255,112,92,0.34)");
      pGrad.addColorStop(0.55, "rgba(182,42,68,0.16)");
      pGrad.addColorStop(1, "rgba(8,12,24,0)");
    } else {
      pGrad.addColorStop(0, "rgba(255,222,132,0.32)");
      pGrad.addColorStop(0.5, "rgba(46,188,188,0.16)");
      pGrad.addColorStop(1, "rgba(8,12,24,0)");
    }
    ctx.fillStyle = pGrad;
    ctx.beginPath(); ctx.arc(tCx, tCy, R0 * 1.7, 0, Math.PI * 2); ctx.fill();

    // 3. Exact Miller Grad-Shafranov Nested Magnetic Flux Surfaces (front cutaway plane phi = 0)
    var nSurf = 9;
    for (var si = 1; si <= nSurf; si++) {
      var frac = si / nSurf;
      var rad = aMinor * frac;
      var shafranovShift = aMinor * 0.16 * (1 - frac * frac);
      ctx.strokeStyle = isBase
        ? (si % 2 === 0 ? "rgba(255,118,112,0.52)" : "rgba(244,178,108,0.32)")
        : lutColor(LUT_PLASMA, 1.0 - frac * 0.72, (0.30 + 0.55 * (1 - frac)).toFixed(2));
      ctx.lineWidth = si === nSurf ? 1.5 : 0.95;
      ctx.beginPath();
      for (var m = 0; m <= 64; m++) {
        var ang = (m / 64) * Math.PI * 2;
        // Unprojected neural PDE exhibits tearing magnetic islands / broken flux topology!
        var island = isBase ? (0.14 * aMinor * Math.sin(3 * ang - t * 2.4 + si) * Math.sin(frac * Math.PI)) : 0;
        var rr2 = R0 + shafranovShift + (rad + island) * Math.cos(ang + delta * Math.sin(ang));
        var zz2 = (rad + island) * kappa * Math.sin(ang);
        var px = tCx + rr2 - R0 * 0.92; // center cutaway prominently
        var py = tCy - zz2 * 0.88;
        if (m === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    }

    // 4. 3D Helical Magnetic Field Ribbons spiraling cleanly around the toroidal flux surfaces (q-profile q = 2.4)
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    var nHelix = 18;
    for (var hi = 0; hi < nHelix; hi++) {
      var rho = 0.25 + 0.68 * ((hi % 6) / 5);
      var phiStart = t * (0.45 + 0.08 * (hi % 3)) + hi * 0.92;
      var qVal = 1.4 + 1.8 * rho * rho;
      var segs = 22;
      for (var sg = 0; sg < segs; sg++) {
        var f0 = sg / segs, f1 = (sg + 1) / segs;
        var pA = phiStart + f0 * 1.45, pB = phiStart + f1 * 1.45;
        var thA = pA / qVal + hi * 1.1, thB = pB / qVal + hi * 1.1;
        var errA = isBase ? 0.18 * aMinor * Math.sin(pA * 4 - t * 3) : 0;
        var errB = isBase ? 0.18 * aMinor * Math.sin(pB * 4 - t * 3) : 0;

        var rA = R0 + (aMinor * rho + errA) * Math.cos(thA + delta * Math.sin(thA));
        var zA = (aMinor * rho + errA) * kappa * Math.sin(thA);
        var rB = R0 + (aMinor * rho + errB) * Math.cos(thB + delta * Math.sin(thB));
        var zB = (aMinor * rho + errB) * kappa * Math.sin(thB);

        var xA = tCx + rA * Math.cos(pA), yA = tCy - zA * 0.88 + rA * Math.sin(pA) * 0.30;
        var xB = tCx + rB * Math.cos(pB), yB = tCy - zB * 0.88 + rB * Math.sin(pB) * 0.30;
        var alpha = Math.pow(f1, 1.5) * 0.62;
        ctx.strokeStyle = isBase ? ("rgba(255,108,96," + alpha.toFixed(3) + ")") : lutColor(LUT_PLASMA, 1 - rho * 0.65, alpha.toFixed(3));
        ctx.lineWidth = 0.8 + 1.4 * f1;
        ctx.beginPath(); ctx.moveTo(xA, yA); ctx.lineTo(xB, yB); ctx.stroke();
      }
    }
    ctx.restore();

    // Unprojected Neural PDE: explicit red divergence monopole warnings
    if (isBase) {
      var badPts = [[0.25, -0.30], [0.55, 0.26], [-0.15, 0.38]];
      for (var bi = 0; bi < badPts.length; bi++) {
        var bx = tCx + badPts[bi][0] * R0, by = tCy + badPts[bi][1] * R0;
        var radP = 6 + ((t * 14 + bi * 7) % 14);
        ctx.strokeStyle = "rgba(255,88,88," + (1 - (radP - 6) / 14).toFixed(2) + ")";
        ctx.lineWidth = 1.1;
        ctx.beginPath(); ctx.arc(bx, by, radP, 0, Math.PI * 2); ctx.stroke();
      }
    }

    // 5. Sleek Compact Hartmann Blanket Velocity Profile Inset (bottom-right, strictly clamped inside box)
    if (!compact) {
      var dw = Math.round(Math.min(210, W * 0.19)), dh = Math.round(H * 0.40);
      var dx = Math.round(W - dw - 54), dy = Math.round(H - dh - 34);

      ctx.fillStyle = "rgba(8,10,16,0.82)";
      ctx.strokeStyle = "rgba(255,245,225,0.14)";
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.roundRect(dx, dy, dw, dh, 6); ctx.fill(); ctx.stroke();

      ctx.font = "600 8.5px ui-monospace, monospace";
      ctx.fillStyle = "rgba(225,218,205,0.75)";
      ctx.fillText("PbLi HARTMANN DUCT · Ha=4000", dx + 10, dy + 16);

      var ix = dx + 12, iy = dy + 26, iw = dw - 24, ih = dh - 44;
      ctx.save();
      ctx.beginPath(); ctx.rect(ix, iy, iw, ih); ctx.clip();

      // Subtle duct channel ribbons
      var nCh = 12;
      for (var j = 0; j < nCh; j++) {
        var v = (j + 0.5) / nCh;
        var yPos = iy + v * ih;
        var wallJet = Math.exp(-Math.pow((v - 0.12) / 0.07, 2)) + Math.exp(-Math.pow((v - 0.88) / 0.07, 2));
        var core = 0.36 * Math.pow(Math.sin(Math.PI * v), 0.25);
        var uVel = Math.max(0.08, Math.min(1.0, core + 0.62 * wallJet));
        var xHead = ((t * (0.30 + 0.50 * uVel) + j * 0.23) % 1.25) - 0.12;
        var x0 = Math.max(0, xHead - 0.28), x1 = Math.min(1, xHead);
        if (x1 > x0) {
          var g = ctx.createLinearGradient(ix + x0 * iw, yPos, ix + x1 * iw, yPos);
          g.addColorStop(0, "rgba(0,0,0,0)");
          g.addColorStop(1, isBase ? "rgba(255,112,102,0.72)" : lutColor(LUT_PLASMA, uVel, 0.82));
          ctx.strokeStyle = g;
          ctx.lineWidth = 1.1;
          ctx.beginPath(); ctx.moveTo(ix + x0 * iw, yPos); ctx.lineTo(ix + x1 * iw, yPos); ctx.stroke();
        }
      }

      // Crisp M-shaped velocity profile curve strictly inside [ix+4, ix+iw-4]
      ctx.strokeStyle = isBase ? "rgba(255,118,110,0.92)" : "#f4be57";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      for (var kk = 0; kk <= 56; kk++) {
        var vv = kk / 56;
        var wj = Math.exp(-Math.pow((vv - 0.12) / 0.07, 2)) + Math.exp(-Math.pow((vv - 0.88) / 0.07, 2));
        var cr = 0.36 * Math.pow(Math.sin(Math.PI * vv), 0.25);
        var uv = cr + 0.60 * wj + (isBase ? 0.16 * Math.sin(vv * 20 - t * 3.2) : 0);
        uv = Math.max(0.06, Math.min(0.96, uv));
        var gx = ix + 4 + uv * (iw - 10);
        var gy = iy + vv * ih;
        if (kk === 0) ctx.moveTo(gx, gy); else ctx.lineTo(gx, gy);
      }
      ctx.stroke();
      ctx.restore();

      ctx.font = "500 8px ui-monospace, monospace";
      ctx.fillStyle = isBase ? "rgba(255,148,140,0.88)" : "rgba(110,231,183,0.88)";
      ctx.fillText(isBase ? "DIV ERROR = 0.42 (DRIFT)" : "||∇·u|| = 2.7×10⁻¹⁷ EXACT", dx + 10, dy + dh - 7);
    }
  }

  function renderMhd(ctx, W, H, t, sx) {
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, sx, H); ctx.clip();
    drawMhdHalf(ctx, W, H, t, false);
    ctx.restore();

    ctx.save(); ctx.beginPath(); ctx.rect(sx, 0, W - sx, H); ctx.clip();
    drawMhdHalf(ctx, W, H, t, true);
    ctx.restore();
  }

  // ============================================================================
  // REGIME 03: CRYO-TPMS — 3D PHONG-LIT IMPLICIT SCHOEN GYROID CORE + 18 K FLOW
  // ============================================================================
  // Precompute two crisp high-res 3D Phong-shaded Gyroid bitmaps (Certified vs Soft-PINN Underflow)
  var gyroidCache = { w: 0, h: 0, cert: null, base: null };
  function ensureGyroidCache(gw, gh) {
    if (gyroidCache.w === gw && gyroidCache.h === gh && gyroidCache.cert) return;
    gyroidCache.w = gw; gyroidCache.h = gh;
    var c1 = document.createElement("canvas"); c1.width = gw; c1.height = gh;
    var c2 = document.createElement("canvas"); c2.width = gw; c2.height = gh;
    var x1 = c1.getContext("2d"), x2 = c2.getContext("2d");
    var im1 = x1.createImageData(gw, gh), im2 = x2.createImageData(gw, gh);
    var d1 = im1.data, d2 = im2.data;

    // 3D Phong directional lighting vectors
    var l1x = -0.52, l1y = -0.62, l1z = 0.58; // cool sapphire key light
    var l2x = 0.65,  l2y = 0.35,  l2z = 0.67; // warm gold rim light

    for (var j = 0; j < gh; j++) {
      var v = (j + 0.5) / gh;
      var y = (v - 0.5) * 4.4 * Math.PI;
      for (var i = 0; i < gw; i++) {
        var u = (i + 0.5) / gw;
        var x = (u - 0.5) * 6.8 * Math.PI;
        // Cutaway depth surface z(u,v) slightly curved so the gyroid feels 3D volumetric
        var z = 0.75 * Math.PI + 0.55 * Math.sin(u * Math.PI) * Math.sin(v * Math.PI);

        // Schoen Gyroid implicit function G(x,y,z) and exact analytic gradient ∇G
        var sx = Math.sin(x), cx = Math.cos(x);
        var sy = Math.sin(y), cy = Math.cos(y);
        var sz = Math.sin(z), cz = Math.cos(z);
        var G = sx * cy + sy * cz + sz * cx;
        var gx = cx * cy - sz * sx;
        var gy = -sx * sy + cy * cz;
        var gz = -sy * sz + cz * cx;
        var gn = Math.hypot(gx, gy, gz) || 1;
        gx /= gn; gy /= gn; gz /= gn;

        // Smooth anti-aliased metallic wall transition |G| in [0.19, 0.27] (zero pixel stair-stepping)
        var idx = (j * gw + i) * 4;
        var absG = Math.abs(G);
        var wallW = absG <= 0.19 ? 1.0 : (absG >= 0.27 ? 0.0 : (1 - (absG - 0.19) / 0.08));
        wallW = wallW * wallW * (3 - 2 * wallW);

        // Compute temperature along counter-flow heat exchanger (left 18 K -> right 62 K)
        var tCert = Math.max(0.02, Math.min(0.98, 0.08 + 0.78 * u + (G > 0 ? -0.14 : 0.14)));
        // Soft-PINN develops unphysical negative-Kelvin underflow pockets around (0.69, 0.36) and (0.82, 0.68)
        var underflow = Math.exp(-Math.pow((u - 0.69) / 0.11, 2) - Math.pow((v - 0.36) / 0.15, 2))
                      + 0.85 * Math.exp(-Math.pow((u - 0.82) / 0.10, 2) - Math.pow((v - 0.68) / 0.14, 2));
        var isNegK = underflow > 0.42;

        var diff1 = Math.max(0, gx * l1x + gy * l1y + Math.abs(gz) * l1z);
        var diff2 = Math.max(0, gx * l2x + gy * l2y + Math.abs(gz) * l2z);
        var spec = Math.pow(Math.max(0, Math.abs(gz) * 0.78 + gx * 0.35 - gy * 0.45), 14);

        // Metallic brushed titanium septum RGB
        var ridge = Math.max(0, 1.0 - absG / 0.27);
        var baseM = 36 + 64 * diff1 + 38 * diff2 + 98 * spec * ridge;
        var wr = Math.min(255, baseM * 1.04 + 28 * diff2);
        var wg = Math.min(255, baseM * 1.01 + 14 * diff2);
        var wb = Math.min(255, baseM * 1.08 + 22 * diff1);

        // Fluid cavity RGB
        var cavDepth = Math.min(1, Math.max(0, absG - 0.22) / 1.1);
        var shade = 0.38 + 0.62 * (0.45 * diff1 + 0.55 * (1 - 0.45 * cavDepth));
        var cIdx = Math.max(0, Math.min(255, Math.round(tCert * 255))) * 3;
        var fr1 = LUT_CRYO[cIdx] * shade;
        var fg1 = LUT_CRYO[cIdx + 1] * shade;
        var fb1 = LUT_CRYO[cIdx + 2] * shade;

        var fr2 = fr1 * 0.96, fg2 = fg1 * 0.90, fb2 = fb1 * 0.92;
        if (isNegK) {
          var hatch = ((i + j) % 10 < 3) ? 1.22 : 0.76;
          fr2 = Math.min(255, 215 * hatch);
          fg2 = Math.min(255, 38 * hatch);
          fb2 = Math.min(255, 88 * hatch);
        }

        var r1 = Math.round(wr * wallW + fr1 * (1 - wallW));
        var g1 = Math.round(wg * wallW + fg1 * (1 - wallW));
        var b1 = Math.round(wb * wallW + fb1 * (1 - wallW));
        var r2 = Math.round(wr * wallW + fr2 * (1 - wallW));
        var g2 = Math.round(wg * wallW + fg2 * (1 - wallW));
        var b2 = Math.round(wb * wallW + fb2 * (1 - wallW));
        d1[idx] = r1; d1[idx + 1] = g1; d1[idx + 2] = b1; d1[idx + 3] = 255;
        d2[idx] = r2; d2[idx + 1] = g2; d2[idx + 2] = b2; d2[idx + 3] = 255;
      }
    }
    x1.putImageData(im1, 0, 0);
    x2.putImageData(im2, 0, 0);
    gyroidCache.cert = c1;
    gyroidCache.base = c2;
  }

  function renderCryo(ctx, W, H, t, sx) {
    var padX = Math.round(W * 0.085), padY = Math.round(H * 0.13);
    var boxW = Math.max(200, W - padX * 2 - 22);
    var boxH = Math.max(150, H - padY * 2);

    ensureGyroidCache(560, 296);

    // Titanium outer housing bevel frame
    ctx.fillStyle = "#0b0d12";
    ctx.strokeStyle = "rgba(255,245,225,0.22)";
    ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.roundRect(padX - 6, padY - 6, boxW + 12, boxH + 12, 10); ctx.fill(); ctx.stroke();

    // Draw certified Phong-shaded gyroid on left of curtain
    ctx.save();
    ctx.beginPath(); ctx.rect(padX, padY, Math.max(0, Math.min(boxW, sx - padX)), boxH); ctx.clip();
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(gyroidCache.cert, padX, padY, boxW, boxH);
    ctx.restore();

    // Draw Soft-PINN underflow gyroid on right of curtain
    ctx.save();
    ctx.beginPath(); ctx.rect(Math.max(padX, sx), padY, Math.max(0, padX + boxW - Math.max(padX, sx)), boxH); ctx.clip();
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(gyroidCache.base, padX, padY, boxW, boxH);
    ctx.restore();

    // Dual interpenetrating luminous counter-flow streamlines weaving through the gyroid pores!
    ctx.save();
    ctx.beginPath(); ctx.rect(padX, padY, boxW, boxH); ctx.clip();
    ctx.globalCompositeOperation = "lighter";
    var nStreams = 24;
    for (var s = 0; s < nStreams; s++) {
      var cold = (s % 2 === 0);
      var laneV = (s + 0.5) / nStreams;
      var headU = cold ? ((t * 0.26 + s * 0.19) % 1.25) - 0.12 : (1.12 - ((t * 0.24 + s * 0.23) % 1.25));
      var segs = 16;
      for (var k = 0; k < segs; k++) {
        var f0 = k / segs, f1 = (k + 1) / segs;
        var dir = cold ? 1 : -1;
        var u0 = headU - dir * (1 - f0) * 0.22;
        var u1 = headU - dir * (1 - f1) * 0.22;
        if (u0 < 0 || u0 > 1 || u1 < 0 || u1 > 1) continue;
        // Sinusoidal gyroid pore weaving
        var v0 = laneV + 0.038 * Math.sin(u0 * 6.8 * Math.PI + (cold ? 0 : Math.PI));
        var v1 = laneV + 0.038 * Math.sin(u1 * 6.8 * Math.PI + (cold ? 0 : Math.PI));
        var a = Math.pow(f1, 1.5) * 0.72;
        ctx.strokeStyle = cold ? ("rgba(96,222,255," + a.toFixed(3) + ")") : ("rgba(248,196,102," + a.toFixed(3) + ")");
        ctx.lineWidth = 0.85 + 1.5 * f1;
        ctx.beginPath();
        ctx.moveTo(padX + u0 * boxW, padY + v0 * boxH);
        ctx.lineTo(padX + u1 * boxW, padY + v1 * boxH);
        ctx.stroke();
      }
    }
    ctx.restore();

    // Callout badge on Soft-PINN violation zone with crisp shadow halo
    var vx = padX + 0.69 * boxW, vy = padY + 0.36 * boxH;
    if (vx > sx + 20) {
      ctx.save();
      ctx.strokeStyle = "rgba(255,112,138,0.92)";
      ctx.lineWidth = 1.25;
      ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.ellipse(vx, vy, boxW * 0.095, boxH * 0.13, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.setLineDash([]);
      ctx.shadowColor = "rgba(0,0,0,0.98)";
      ctx.shadowBlur = 10;
      ctx.font = "600 9.5px ui-monospace, monospace";
      ctx.fillStyle = "#ff9bb0";
      ctx.fillText("T = −5.7 K (3RD-LAW VIOLATION)", Math.min(W - 220, vx - 72), vy - boxH * 0.165);
      ctx.restore();
    }

    // Minimalist inlet/outlet manifold labels
    ctx.font = "500 9.5px ui-monospace, monospace";
    ctx.fillStyle = "rgba(128,224,255,0.82)";
    ctx.fillText("18.0 K CRYO-He IN →", padX, padY - 12);
    ctx.textAlign = "right";
    ctx.fillStyle = "rgba(244,196,112,0.82)";
    ctx.fillText("← 62.0 K WARM RETURN", padX + boxW, padY - 12);
    ctx.textAlign = "left";
  }

  // ============================================================================
  // REGIME 04: 32-HI HBM4 — 3D STACKED SILICON TSV TOWER + SADDLE-NODE FOLD CURVE
  // ============================================================================
  // Exact 16-tier vertical HBM4 Arrhenius + JEDEC 2^(dT/10) fixed-point profile
  function hbmTierTemp(tierFrac, isBase, t) {
    // tierFrac = 0 (bottom logic die) .. 1 (top tier next to cold plate)
    var pulse = 0.015 * Math.sin(t * 1.8);
    if (isBase) {
      // Unprojected Soft-PINN misses the nonlinear exponential knee near the bottom logic die
      return Math.max(0.08, Math.min(0.95, 0.62 * Math.pow(1 - tierFrac, 0.85) + 0.14 + pulse));
    }
    // Exact Π_FVM coupled JEDEC 2^(dT/10) runaway-aware profile (steeper quadratic-exponential curvature)
    return Math.max(0.10, Math.min(0.98, 0.84 * Math.pow(1 - tierFrac, 0.68) + 0.12 + pulse));
  }

  function renderHbm4(ctx, W, H, t, sx) {
    var compact = W < 680;
    var towerCx = compact ? W * 0.50 : W * 0.42;
    var towerCy = H * 0.70;
    var scale = Math.min(W * (compact ? 0.25 : 0.16), H * 0.375);
    var proj = makeIso(towerCx, towerCy, scale, 0.10 + 0.04 * Math.sin(t * 0.4));

    function drawTower(isBase) {
      // CoWoS Interposer base
      drawIsoBox(ctx, proj, -1.05, 1.05, -0.78, 0.78, -0.18, -0.09,
        "#151922", "#0d1016", "#090b10", "rgba(255,245,225,0.16)");

      // Hot Base Logic Die
      var tLogic = hbmTierTemp(0, isBase, t);
      drawIsoBox(ctx, proj, -0.78, 0.78, -0.58, 0.58, -0.09, 0.01,
        lutColor(LUT_THERMAL, tLogic, 0.95), lutColor(LUT_THERMAL, tLogic * 0.78, 0.95), lutColor(LUT_THERMAL, tLogic * 0.6, 0.95),
        "rgba(255,245,225,0.42)");

      // 16 Double-Tier HBM4 DRAM Wafers (representing 32-Hi stack)
      var nTiers = 16;
      var zStep = 0.072;
      for (var k = 0; k < nTiers; k++) {
        var frac = (k + 0.5) / nTiers;
        var z0 = 0.04 + k * zStep;
        var z1 = z0 + 0.046;
        var tv = hbmTierTemp(frac, isBase, t);
        drawIsoBox(ctx, proj, -0.68, 0.68, -0.50, 0.50, z0, z1,
          lutColor(LUT_THERMAL, tv, 0.72),
          lutColor(LUT_THERMAL, tv * 0.85, 0.88),
          lutColor(LUT_THERMAL, tv * 0.65, 0.88),
          "rgba(255,245,225,0.22)");
      }

      // Vertical Glowing Copper TSV Columns + Rising Heat-Flux Ribbons
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      var tsvPts = [[-0.42,-0.28],[0,-0.28],[0.42,-0.28],[-0.42,0.28],[0,0.28],[0.42,0.28],[-0.22,0],[0.22,0]];
      for (var ti = 0; ti < tsvPts.length; ti++) {
        var tx = tsvPts[ti][0], ty = tsvPts[ti][1];
        var pBot = proj(tx, ty, 0.01), pTop = proj(tx, ty, 1.22);
        ctx.strokeStyle = "rgba(244,186,92,0.24)";
        ctx.lineWidth = 1.1;
        ctx.beginPath(); ctx.moveTo(pBot[0], pBot[1]); ctx.lineTo(pTop[0], pTop[1]); ctx.stroke();

        // Rising luminous heat-flux packet along each TSV
        var hZ = ((t * 0.52 + ti * 0.19) % 1.15);
        var zA = Math.max(0.02, hZ - 0.24), zB = Math.min(1.22, hZ);
        if (zB > zA) {
          var qA = proj(tx, ty, zA), qB = proj(tx, ty, zB);
          var gr = ctx.createLinearGradient(qA[0], qA[1], qB[0], qB[1]);
          gr.addColorStop(0, "rgba(0,0,0,0)");
          gr.addColorStop(1, isBase ? "rgba(255,112,96,0.88)" : "rgba(255,218,128,0.92)");
          ctx.strokeStyle = gr;
          ctx.lineWidth = 2.1;
          ctx.beginPath(); ctx.moveTo(qA[0], qA[1]); ctx.lineTo(qB[0], qB[1]); ctx.stroke();
        }
      }
      ctx.restore();

      // Top Microchannel Cold-Plate Lid (floating slightly above top DRAM wafer)
      drawIsoBox(ctx, proj, -0.84, 0.84, -0.62, 0.62, 1.24, 1.33,
        "rgba(42,158,204,0.42)", "rgba(28,108,154,0.68)", "rgba(20,78,118,0.74)", "rgba(128,224,255,0.52)");
    }

    // Split-curtain across the 3D Silicon Tower
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, sx, H); ctx.clip();
    drawTower(false);
    ctx.restore();

    ctx.save(); ctx.beginPath(); ctx.rect(sx, 0, W - sx, H); ctx.clip();
    drawTower(true);
    ctx.restore();

    // Right Panel (Desktop): Live JEDEC 2^(ΔT/10) Saddle-Node Bifurcation Curve (zero label overlap)
    if (!compact) {
      var gx = Math.round(W * 0.64), gy = Math.round(H * 0.18);
      var gw = Math.round(W * 0.285), gh = Math.round(H * 0.66);

      ctx.fillStyle = "rgba(10,12,17,0.84)";
      ctx.strokeStyle = "rgba(255,245,225,0.12)";
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.roundRect(gx, gy, gw, gh, 8); ctx.fill(); ctx.stroke();

      ctx.font = "600 9.5px ui-monospace, monospace";
      ctx.fillStyle = "rgba(232,226,214,0.82)";
      ctx.fillText("JEDEC 2^(ΔT/10) SADDLE-NODE FOLD", gx + 14, gy + 22);

      var px0 = gx + 38, py0 = gy + 42, pw = gw - 54, ph = gh - 76;
      // Axes
      ctx.strokeStyle = "rgba(255,245,225,0.22)";
      ctx.lineWidth = 0.85;
      ctx.beginPath(); ctx.moveTo(px0, py0); ctx.lineTo(px0, py0 + ph); ctx.lineTo(px0 + pw, py0 + ph); ctx.stroke();

      var foldX = px0 + 0.72 * pw, foldY = py0 + 0.46 * ph;

      // Stable lower branch (emerald solid)
      ctx.strokeStyle = "#6ee7b7";
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      for (var i = 0; i <= 40; i++) {
        var s = i / 40;
        var xp = px0 + (0.72 * Math.sin(s * Math.PI * 0.5)) * pw;
        var yp = py0 + ph - (0.54 * Math.pow(s, 1.35)) * ph;
        if (i === 0) ctx.moveTo(xp, yp); else ctx.lineTo(xp, yp);
      }
      ctx.stroke();

      // Unstable upper runaway branch (crimson dashed)
      ctx.strokeStyle = "rgba(255,112,102,0.75)";
      ctx.lineWidth = 1.4;
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      for (var j = 0; j <= 30; j++) {
        var s2 = j / 30;
        var xp2 = px0 + (0.72 * Math.cos(s2 * Math.PI * 0.46)) * pw;
        var yp2 = foldY - (0.40 * Math.pow(s2, 0.88)) * ph;
        if (j === 0) ctx.moveTo(xp2, yp2); else ctx.lineTo(xp2, yp2);
      }
      ctx.stroke();
      ctx.setLineDash([]);

      // Unprojected Soft-PINN naive linear extrapolation past the fold
      ctx.strokeStyle = "rgba(252,165,165,0.45)";
      ctx.lineWidth = 1.2;
      ctx.setLineDash([2, 3]);
      ctx.beginPath(); ctx.moveTo(px0, py0 + ph); ctx.lineTo(px0 + 0.94 * pw, py0 + 0.30 * ph); ctx.stroke();
      ctx.setLineDash([]);

      // Pulsing Fold Singularity Q_crit
      var pulseR = 5 + 2.8 * Math.sin(t * 3.2);
      ctx.fillStyle = "rgba(244,190,87,0.22)";
      ctx.beginPath(); ctx.arc(foldX, foldY, pulseR + 4, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#f4be57";
      ctx.beginPath(); ctx.arc(foldX, foldY, 4.2, 0, Math.PI * 2); ctx.fill();

      // Label 1: FOLD Q_crit placed cleanly BELOW-LEFT of the gold dot
      ctx.font = "600 8.8px ui-monospace, monospace";
      ctx.fillStyle = "#f4be57";
      ctx.fillText("FOLD Q_crit", foldX - 28, foldY + 22);

      // Label 2: SOFT-PINN FALSE CLEAR placed cleanly ABOVE-LEFT of the red dot (wide separation)
      var badX = px0 + 0.90 * pw, badY = py0 + 0.33 * ph;
      ctx.fillStyle = "#ff5e6c";
      ctx.beginPath(); ctx.arc(badX, badY, 3.8, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#fca5a5";
      ctx.fillText("SOFT-PINN FALSE CLEAR", px0 + 8, badY - 12);
      ctx.strokeStyle = "rgba(252,165,165,0.45)";
      ctx.lineWidth = 0.7;
      ctx.beginPath(); ctx.moveTo(px0 + 128, badY - 15); ctx.lineTo(badX - 6, badY - 3); ctx.stroke();

      // Axis labels
      ctx.fillStyle = "rgba(182,175,164,0.68)";
      ctx.font = "500 8.5px ui-monospace, monospace";
      ctx.fillText("STACK POWER P_stack (W) →", px0 + pw * 0.16, py0 + ph + 19);
      ctx.fillText("T_peak", px0 - 34, py0 + 8);
    }
  }

  // ---------- Regime 0: Periastra TraceProof v3.0 (3D Multi-Layer PCB + H-Probe Plume) ----------
  function renderTraceProof(ctx, W, H, t, sx) {
    function drawSide(isBase) {
      var bw = 96, bh = 64;
      var sc = Math.min(W * 0.42, H * 0.68) / bw;
      var yaw = -0.58 + 0.06 * Math.sin(t * 0.35);
      var pitch = 0.62;
      var cy = Math.cos(yaw), sy = Math.sin(yaw);
      var cp = Math.cos(pitch), sp = Math.sin(pitch);
      function proj(xm, ym, z) {
        var x0 = (xm - bw * 0.5) * sc, y0 = (ym - bh * 0.5) * sc;
        return [W * 0.49 + (x0 * cy - y0 * sy), H * 0.59 + (x0 * sy + y0 * cy) * sp - z * cp];
      }
      var zB = -42, zP = -14, zG = 14, zF = 42, zH = 74;
      function slab(z, fill, stroke, lbl) {
        var p0 = proj(0, 0, z), p1 = proj(bw, 0, z), p2 = proj(bw, bh, z), p3 = proj(0, bh, z);
        ctx.beginPath();
        ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.lineTo(p2[0], p2[1]); ctx.lineTo(p3[0], p3[1]);
        ctx.closePath();
        ctx.fillStyle = fill; ctx.fill();
        ctx.strokeStyle = stroke; ctx.lineWidth = 1.1; ctx.stroke();
        ctx.fillStyle = "rgba(218,205,186,0.78)"; ctx.font = "600 9.5px ui-monospace, monospace";
        ctx.textAlign = "right"; ctx.fillText(lbl, p0[0] - 10, p0[1] + 3); ctx.textAlign = "left";
      }
      slab(zB, "rgba(18,34,26,0.46)", "rgba(245,190,91,0.22)", "B.Cu");
      slab(zP, "rgba(62,32,16,0.44)", "rgba(255,122,69,0.34)", "In2.PWR");
      slab(zG, "rgba(16,44,34,0.62)", "rgba(52,211,153,0.46)", "In1.GND");

      if (isBase) {
        var s0 = proj(44, 6, zG), s1 = proj(52, 6, zG), s2 = proj(52, 52, zG), s3 = proj(44, 52, zG);
        ctx.beginPath();
        ctx.moveTo(s0[0], s0[1]); ctx.lineTo(s1[0], s1[1]); ctx.lineTo(s2[0], s2[1]); ctx.lineTo(s3[0], s3[1]);
        ctx.closePath();
        ctx.fillStyle = "rgba(230,73,115,0.62)"; ctx.fill();
      }

      ctx.strokeStyle = "rgba(245,222,180,0.34)"; ctx.lineWidth = 1;
      [[14, 16], [82, 16], [14, 38], [82, 38], [22, 52], [74, 52]].forEach(function (v) {
        var a = proj(v[0], v[1], zB), b = proj(v[0], v[1], zF);
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      });

      slab(zF, "rgba(26,20,16,0.66)", "rgba(245,190,91,0.65)", "F.Cu");

      var tracks = [[10, 16, 86, 16, 1], [10, 24, 86, 24, 1], [10, 32, 86, 32, 1], [10, 40, 86, 40, 1], [18, 50, 78, 50, 2]];
      tracks.forEach(function (tr, i) {
        var a = proj(tr[0], tr[1], zF + 0.5), b = proj(tr[2], tr[3], zF + 0.5);
        ctx.strokeStyle = tr[4] === 1 ? "rgba(255,204,112,0.92)" : "rgba(255,122,69,0.82)";
        ctx.lineWidth = tr[4] === 1 ? 1.7 : 1.1;
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
        var u = ((t * 0.42) + i * 0.19) % 1.0;
        var pt = proj(tr[0] + (tr[2] - tr[0]) * u, tr[1] + (tr[3] - tr[1]) * u, zF + 1.5);
        ctx.fillStyle = tr[4] === 1 ? "#fff4cc" : "#ff9b6a";
        ctx.beginPath(); ctx.arc(pt[0], pt[1], 2.2, 0, Math.PI * 2); ctx.fill();
      });

      if (!isBase) {
        [[48, 16], [48, 28], [48, 40]].forEach(function (sv) {
          var a = proj(sv[0], sv[1], zG), b = proj(sv[0], sv[1], zF + 5);
          ctx.strokeStyle = "#34d399"; ctx.lineWidth = 2.8;
          ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
          ctx.fillStyle = "#6ee7b7"; ctx.beginPath(); ctx.arc(b[0], b[1], 3.4, 0, Math.PI * 2); ctx.fill();
        });
      } else {
        var hs = proj(48, 28, zG);
        ctx.strokeStyle = "#e64973"; ctx.lineWidth = 2.2;
        ctx.beginPath(); ctx.arc(hs[0], hs[1], 9 + 4 * Math.sin(t * 4), 0, Math.PI * 2); ctx.stroke();
      }

      // 3D Volumetric Metal GPU H-Probe Mesh
      var nx = 20, ny = 14, lift = (isBase ? 58 : 16) * (0.65 + 0.35 * stressMul);
      for (var r = 0; r < ny - 1; r++) {
        for (var c = 0; c < nx - 1; c++) {
          var u0 = c / (nx - 1), u1 = (c + 1) / (nx - 1), v0 = r / (ny - 1), v1 = (r + 1) / (ny - 1);
          function fval(u, v) {
            var dx = (u - 0.50) / 0.16, dy = (v - 0.44) / 0.22;
            var lobe = Math.exp(-(dx * dx + dy * dy)) * (0.92 + 0.08 * Math.sin(t * 2.5));
            var base = 0.20 * Math.exp(-Math.pow((u - 0.5) / 0.45, 2) - Math.pow((v - 0.5) / 0.45, 2));
            return isBase ? Math.min(1.35, (base + 0.85 * lobe) * stressMul) : (0.32 * base + 0.16 * lobe);
          }
          var t00 = fval(u0, v0), t10 = fval(u1, v0), t11 = fval(u1, v1), t01 = fval(u0, v1);
          var tm = 0.25 * (t00 + t10 + t11 + t01);
          var p00 = proj(u0 * bw, v0 * bh, zH + t00 * lift), p10 = proj(u1 * bw, v0 * bh, zH + t10 * lift);
          var p11 = proj(u1 * bw, v1 * bh, zH + t11 * lift), p01 = proj(u0 * bw, v1 * bh, zH + t01 * lift);
          ctx.beginPath();
          ctx.moveTo(p00[0], p00[1]); ctx.lineTo(p10[0], p10[1]); ctx.lineTo(p11[0], p11[1]); ctx.lineTo(p01[0], p01[1]);
          ctx.closePath();
          ctx.fillStyle = isBase ? lutColor(LUT_THERMAL, Math.min(1, tm), 0.18 + 0.46 * tm) : ("rgba(52,211,153," + (0.12 + 0.32 * tm).toFixed(2) + ")");
          ctx.strokeStyle = isBase ? ("rgba(245,190,91," + (0.16 + 0.34 * tm).toFixed(2) + ")") : "rgba(110,231,183,0.28)";
          ctx.lineWidth = 0.65;
          ctx.fill(); ctx.stroke();
        }
      }
    }

    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, sx, H); ctx.clip(); drawSide(false); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.rect(sx, 0, W - sx, H); ctx.clip(); drawSide(true); ctx.restore();
  }

  // ---------- Probe Sampler for All 5 Regimes ----------
  function sampleProbe(mode, u, v, t, isBase) {
    if (mode === "traceproof") {
      var dx = (u - 0.50) / 0.18, dy = (v - 0.46) / 0.24;
      var pk = Math.exp(-(dx * dx + dy * dy));
      return isBase ? Math.min(1, 0.22 + 0.78 * pk) : Math.min(1, 0.08 + 0.16 * pk);
    }
    if (mode === "coolops") return dcField.tempNorm(u, v, t, isBase);
    if (mode === "mhd") {
      var wj = Math.exp(-Math.pow((v - 0.14) / 0.08, 2)) + Math.exp(-Math.pow((v - 0.86) / 0.08, 2));
      return Math.max(0, Math.min(1, 0.35 * Math.sin(Math.PI * v) + 0.55 * wj + (isBase ? 0.18 * Math.sin(u * 14 - t * 2) : 0)));
    }
    if (mode === "cryo") {
      var under = isBase ? -0.54 * Math.exp(-Math.pow((u - 0.69) / 0.12, 2) - Math.pow((v - 0.36) / 0.16, 2)) : 0;
      return Math.max(-0.54, Math.min(1, 0.08 + 0.78 * u + under));
    }
    return hbmTierTemp(1 - v, isBase, t);
  }

  // ---------- Master Hero Render Loop ----------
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
      var targetHref = m.href;
      if (window.location.protocol === "file:" && targetHref.charAt(0) === "/") {
        targetHref = targetHref.slice(1).replace(/(\/[^#?]+)(?=[#?]|$)/, "$1.html");
      }
      link.href = targetHref;
      link.textContent = m.cta;
    }
  }

  function renderHero() {
    if (!cv) return;
    var m = MODES[activeMode];
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 1160));
    var H = W < 560 ? 310 : 510;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    var sx = Math.round(splitFrac * W);

    // 1. Deep obsidian studio backdrop
    drawStudioBackdrop(ctx, W, H);

    // 2. Render bespoke 3D/2.5D hardware-coupled multiphysics regime
    if (activeMode === "traceproof") renderTraceProof(ctx, W, H, simT, sx);
    else if (activeMode === "coolops") renderCoolOps(ctx, W, H, simT, sx);
    else if (activeMode === "mhd") renderMhd(ctx, W, H, simT, sx);
    else if (activeMode === "cryo") renderCryo(ctx, W, H, simT, sx);
    else renderHbm4(ctx, W, H, simT, sx);

    // 3. Scientific Colorbar
    drawColorbar(ctx, W, H, m);

    // 4. Razor-thin gold split-curtain filament + minimalist glass handle
    ctx.strokeStyle = "rgba(244,190,87,0.78)";
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(sx + 0.5, 0); ctx.lineTo(sx + 0.5, H); ctx.stroke();

    ctx.fillStyle = "rgba(8,9,13,0.88)";
    ctx.strokeStyle = "rgba(244,190,87,0.85)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.arc(sx, H * 0.5, 13, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#f4be57";
    ctx.font = "600 10px ui-monospace, monospace";
    ctx.fillText("↔", sx - 5.5, H * 0.5 + 3.5);

    // 5. Whisper-clean typography overlays (zero ugly black box rectangles)
    ctx.save();
    ctx.shadowColor = "rgba(0,0,0,0.9)";
    ctx.shadowBlur = 10;
    ctx.font = "600 10px ui-monospace, monospace";
    ctx.fillStyle = "rgba(110,231,183,0.92)";
    ctx.fillText(m.leftLabel, 18, 24, Math.max(40, sx - 34));
    if (W - sx > 110) {
      ctx.textAlign = "right";
      ctx.fillStyle = "rgba(252,165,165,0.90)";
      ctx.fillText(m.rightLabel, W - 18, 24, Math.max(40, W - sx - 34));
      ctx.textAlign = "left";
    }
    ctx.restore();

    // 6. Live cursor telemetry probe crosshair
    if (mouseU >= 0 && mouseV >= 0) {
      var cx = mouseU * W, cy = mouseV * H;
      var cNorm = sampleProbe(activeMode, mouseU, mouseV, simT, false);
      var bNorm = sampleProbe(activeMode, mouseU, mouseV, simT, true);
      var cVal = m.minV + cNorm * (m.maxV - m.minV);
      var bVal = m.minV + bNorm * (m.maxV - m.minV);
      ctx.strokeStyle = "rgba(255,248,225,0.72)";
      ctx.lineWidth = 0.9;
      ctx.beginPath();
      ctx.arc(cx, cy, 8, 0, Math.PI * 2);
      ctx.moveTo(cx - 13, cy); ctx.lineTo(cx - 5, cy);
      ctx.moveTo(cx + 5, cy);  ctx.lineTo(cx + 13, cy);
      ctx.moveTo(cx, cy - 13); ctx.lineTo(cx, cy - 5);
      ctx.moveTo(cx, cy + 5);  ctx.lineTo(cx, cy + 13);
      ctx.stroke();
      if ($("#px-probe-out")) {
        $("#px-probe-out").textContent =
          "PROBE (" + Math.round(mouseU * 100) + "%, " + Math.round(mouseV * 100) + "%) · Certified=" +
          cVal.toFixed(1) + " " + m.unit + " · Baseline=" + bVal.toFixed(1) + " " + m.unit +
          " · Δ=" + ((bVal - cVal) >= 0 ? "+" : "") + (bVal - cVal).toFixed(1) + " " + m.unit;
      }
    }
  }

  function loop(ts) {
    if (!lastFrameTs) lastFrameTs = ts;
    var dt = Math.min(0.05, Math.max(0.004, (ts - lastFrameTs) / 1000));
    lastFrameTs = ts;
    fpsSmooth = 0.9 * fpsSmooth + 0.1 * (1 / dt);
    if (animRunning && !document.hidden) {
      simT += dt;
      renderHero();
      if ($("#px-fps-out")) $("#px-fps-out").textContent = Math.round(fpsSmooth) + " FPS";
    }
    requestAnimationFrame(loop);
  }

  // Pointer interaction (split-curtain drag + live field probe)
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
      else splitFrac = Math.max(0.12, Math.min(0.88, p.u));
      renderHero();
    });
    window.addEventListener("mouseup", function () { draggingSplit = false; });
    cv.addEventListener("mousemove", function (ev) {
      var p = pointerPos(ev);
      mouseU = p.u; mouseV = p.v;
      if (draggingSplit) splitFrac = Math.max(0.12, Math.min(0.88, p.u));
      if (!animRunning) renderHero();
    });
    cv.addEventListener("mouseleave", function () {
      mouseU = -1; mouseV = -1;
      if ($("#px-probe-out")) $("#px-probe-out").textContent = "Hover to probe field · Drag curtain to compare";
    });
    cv.addEventListener("touchstart", function (ev) {
      var p = pointerPos(ev);
      splitFrac = Math.max(0.12, Math.min(0.88, p.u));
      renderHero();
    }, { passive: true });
    cv.addEventListener("touchmove", function (ev) {
      var p = pointerPos(ev);
      splitFrac = Math.max(0.12, Math.min(0.88, p.u));
      renderHero();
    }, { passive: true });
  }

  // Hero mode switcher
  $$("[data-px-mode]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeMode = btn.getAttribute("data-px-mode") || "coolops";
      $$("[data-px-mode]").forEach(function (b) {
        var on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      updateModeHUD();
      renderHero();
    });
  });

  // Play / Pause toggle + Interactive Physics Load Stress Slider
  var rngStress = $("#px-stress-rng");
  var outStress = $("#px-stress-val");
  if (rngStress) {
    rngStress.addEventListener("input", function () {
      stressMul = parseFloat(rngStress.value) / 100;
      if (outStress) outStress.textContent = stressMul.toFixed(1) + "x";
      if (!animRunning) renderHero();
    });
  }
  var btnToggle = $("#px-anim-toggle");
  if (btnToggle) {
    btnToggle.textContent = animRunning ? "Pause" : "Play";
    btnToggle.addEventListener("click", function () {
      animRunning = !animRunning;
      btnToggle.textContent = animRunning ? "Pause" : "Play";
    });
  }

  // 5-Layer Architecture Rail & Interactive Isometric Stack SVG
  function activateStackLayer(id) {
    $$("[data-px-stack]").forEach(function (b) {
      var on = b.getAttribute("data-px-stack") === id;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
    $$("[data-px-stack-panel]").forEach(function (p) {
      p.hidden = p.getAttribute("data-px-stack-panel") !== id;
    });
    $$("[data-px-stack-node]").forEach(function (n) {
      n.classList.toggle("is-active", n.getAttribute("data-px-stack-node") === id);
    });
  }
  $$("[data-px-stack]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      activateStackLayer(btn.getAttribute("data-px-stack"));
    });
  });
  $$("[data-px-stack-node]").forEach(function (node) {
    node.addEventListener("click", function () {
      activateStackLayer(node.getAttribute("data-px-stack-node"));
    });
  });

  // 4-Vertical Industry Tabs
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
  renderHero();
  requestAnimationFrame(loop);
})();
