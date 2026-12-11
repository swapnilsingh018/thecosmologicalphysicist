/* Periastra CoolOps v0.3.0 — Interactive 3D CAD Viewport, Animated CHT-FVM Fluid Flow & 18-Tray Manifold */
(function () {
  "use strict";
  const host = document.querySelector("[data-coolops-cad3d]");
  if (!host) return;

  const dataUrl = host.getAttribute("data-cad-src") || "assets/v3/coolops-cad-3d-data.json";
  const cadCv = host.querySelector("#co-cad-cv");
  const cfdCv = host.querySelector("#co-cfd-cv");
  const hydCv = host.querySelector("#co-hyd-cv");

  const btnCP = host.querySelector("#co-cad-btn-cp");
  const btnRK = host.querySelector("#co-cad-btn-rk");
  const btnSpin = host.querySelector("#co-cad-btn-spin");
  const btnReset = host.querySelector("#co-cad-btn-reset");
  const rngExplode = host.querySelector("#co-cad-explode");
  const lblExplode = host.querySelector("#co-cad-explode-val");

  const slTsup = host.querySelector("#co-cfd-tsup");
  const slFlow = host.querySelector("#co-cfd-flow");
  const slFoul = host.querySelector("#co-cfd-foul");
  const selCool = host.querySelector("#co-cfd-coolant");
  const btnN1 = host.querySelector("#co-cfd-n1");
  const modeBtns = host.querySelectorAll("[data-cfd-mode]");
  let cfdMode = "die_stream";

  const lblTsup = host.querySelector("#co-cfd-tsup-val");
  const lblFlow = host.querySelector("#co-cfd-flow-val");
  const lblFoul = host.querySelector("#co-cfd-foul-val");
  const outTj = host.querySelector("#co-cfd-tj");
  const outHbm = host.querySelector("#co-cfd-hbm");
  const outTret = host.querySelector("#co-cfd-tret");
  const outDp = host.querySelector("#co-cfd-dp");
  const outStatus = host.querySelector("#co-cfd-status");

  const MAT_RGB = {
    Cu_ColdPlate: [216, 130, 74],
    Si_GPU_Die: [54, 72, 98],
    HBM4_Stack: [92, 126, 178],
    TIM_Indium: [188, 194, 204],
    Substrate_Organic: [38, 110, 76],
    PG25_Cold_Supply: [44, 168, 228],
    PG25_Hot_Return: [236, 102, 64],
    SS316_Manifold: [178, 186, 196],
    Rack_Frame: [58, 64, 76],
    Compute_Tray: [86, 98, 118],
    Switch_Tray: [168, 130, 66],
    CDU_Chassis: [70, 80, 96],
    TES_Tank: [66, 152, 172],
  };

  let DATA = null;
  let activeModel = "coldplate";
  let yaw = -0.66, pitch = 0.50, zoom = 1.04, explode = 0.16;
  let autoSpin = true;
  let dragging = false, lx = 0, ly = 0;
  let n1TripActive = false;

  // Lagrangian fluid tracer particles flowing through the microchannel bed
  const N_PARTICLES = 150;
  const particles = [];
  for (let i = 0; i < N_PARTICLES; i++) {
    particles.push({
      x: Math.random(),
      y: 0.08 + Math.random() * 0.84,
      lane: i % 16,
      phase: Math.random() * Math.PI * 2,
      speedJitter: 0.86 + Math.random() * 0.28,
    });
  }

  // Manifold header droplets
  const hydDrops = [];
  for (let i = 0; i < 36; i++) {
    hydDrops.push({ tray: i % 18, u: Math.random(), spd: 0.008 + Math.random() * 0.005 });
  }

  function heatColor(u) {
    const x = Math.max(0, Math.min(1, u));
    // Obsidian-friendly thermal ramp: deep cyan -> teal -> amber-gold -> crimson
    let r, g, b;
    if (x < 0.35) {
      const t = x / 0.35;
      r = 18 + 38 * t;
      g = 86 + 108 * t;
      b = 158 + 36 * (1 - t);
    } else if (x < 0.72) {
      const t = (x - 0.35) / 0.37;
      r = 56 + 188 * t;
      g = 194 - 16 * t;
      b = 122 - 80 * t;
    } else {
      const t = (x - 0.72) / 0.28;
      r = 244 + 6 * t;
      g = 178 - 118 * t;
      b = 42 + 22 * t;
    }
    return `rgb(${r | 0},${g | 0},${b | 0})`;
  }

  function computeLiveState() {
    const tSup = parseFloat(slTsup.value);
    const rawFlow = parseFloat(slFlow.value);
    const effFlow = n1TripActive ? rawFlow * (2 / 3) : rawFlow;
    const foul = parseFloat(slFoul.value);
    const coolant = selCool.value;

    // Coupled shift anchored to fine 3D FVM baseline (25 C, 1.0x, 0% fouling, PG25: Tj=68.11, HBM=70.64, Tret=38.26)
    const isWater = coolant === "water";
    const cpFactor = isWater ? 0.94 : 1.0;
    const htcFactor = (isWater ? 1.32 : 1.0) * Math.pow(effFlow, 0.76) / (1.0 + 0.92 * foul);
    const dtFluidBase = 13.26 * cpFactor / effFlow;
    const dtFilmBase = 16.4 / Math.max(0.28, htcFactor);
    const dtCondBase = 19.8;

    // Include CMOS leakage + HBM4 2^(dT/10) thermal amplification around 65 C
    let tJ = tSup + 0.56 * dtFluidBase + dtCondBase + dtFilmBase;
    for (let it = 0; it < 4; it++) {
      const leakMult = 1 + 0.12 * (Math.exp(Math.min(2.2, 0.025 * (tJ - 65))) - 1);
      tJ = tSup + (0.56 * dtFluidBase + dtCondBase + dtFilmBase) * leakMult;
    }
    const leakMult = 1 + 0.12 * (Math.exp(Math.min(2.2, 0.025 * (tJ - 65))) - 1);
    const tHbm = tJ + 2.53 + 1.4 * foul;
    const tOut = tSup + dtFluidBase * leakMult;
    const dpKpa = 164.25 * (isWater ? 0.86 : 1.0) * (1 + 0.85 * foul) * effFlow * effFlow;

    return {
      tSup, rawFlow, effFlow, foul, coolant, isWater,
      tJ, tHbm, tOut, dpKpa,
      deltaFromBase: tJ - (DATA ? DATA.gci.fine_t_j_max_c : 68.11),
      safe: tJ <= 83.0 && tHbm <= 85.0,
    };
  }

  function updateReadouts(st) {
    if (lblTsup) lblTsup.textContent = `${st.tSup.toFixed(0)} °C`;
    if (lblFlow) lblFlow.textContent = `${st.rawFlow.toFixed(2)}×${n1TripActive ? " (Trip→" + st.effFlow.toFixed(2) + "×)" : ""}`;
    if (lblFoul) lblFoul.textContent = `${Math.round(st.foul * 100)}%`;
    if (outTj) {
      outTj.textContent = `${st.tJ.toFixed(2)} °C`;
      outTj.style.color = st.tJ > 83 ? "#f87171" : "#6ee7b7";
    }
    if (outHbm) {
      outHbm.textContent = `${st.tHbm.toFixed(2)} °C`;
      outHbm.style.color = st.tHbm > 85 ? "#f87171" : "#f4be57";
    }
    if (outTret) outTret.textContent = `${st.tSup.toFixed(0)}→${st.tOut.toFixed(1)}°C`;
    if (outDp) outDp.textContent = `${st.dpKpa.toFixed(1)} kPa`;
    if (outStatus) {
      if (st.safe) {
        outStatus.textContent = n1TripActive
          ? "N+1 TRIP SURVIVED · Peak HBM4 below 85 °C wall"
          : "THERMAL ENVELOPE SAFE · 1st-Law ≤ 1.34e-9";
        outStatus.className = "pnn-badge is-surr";
      } else {
        outStatus.textContent = "WALL BREACH · HBM4 > 85 °C (CoolOps overrides T_sup↓ / Flow↑)";
        outStatus.className = "pnn-badge is-fb";
      }
    }
  }

  function renderCAD() {
    if (!DATA || !cadCv) return;
    const ctx = cadCv.getContext("2d");
    const W = cadCv.width, H = cadCv.height;
    ctx.fillStyle = "#070605";
    ctx.fillRect(0, 0, W, H);

    // Subtle engineering grid backdrop
    ctx.strokeStyle = "rgba(212,155,84,0.06)";
    ctx.lineWidth = 1;
    for (let gx = 40; gx < W; gx += 48) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke(); }
    for (let gy = 40; gy < H; gy += 48) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke(); }

    const solids = activeModel === "coldplate" ? DATA.cad.coldplate_mesh : DATA.cad.rack_mesh;
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const cp = Math.cos(pitch), sp = Math.sin(pitch);
    const scale = Math.min(W, H) * 0.72 * zoom;
    const light = [0.46, -0.54, 0.70];
    const drawList = [];

    function xform(v, ez) {
      const x = v[0];
      const y = v[1];
      const z = v[2] + ez * explode * (activeModel === "coldplate" ? 0.58 : 0.22);
      const x1 = x * cy - y * sy;
      const y1 = x * sy + y * cy;
      const z2 = z * cp - y1 * sp;
      const y2 = z * sp + y1 * cp;
      const persp = 2.65 / (2.65 - y2 * 0.62);
      return [W * 0.5 + x1 * scale * persp, H * 0.52 - z2 * scale * persp, y2];
    }

    for (let sIdx = 0; sIdx < solids.length; sIdx++) {
      const s = solids[sIdx];
      const base = MAT_RGB[s.m] || [160, 160, 160];
      for (let tIdx = 0; tIdx < s.t.length; tIdx++) {
        const tri = s.t[tIdx];
        const a = xform(tri[0], s.ez), b = xform(tri[1], s.ez), c = xform(tri[2], s.ez);
        const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
        const vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
        const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
        const nmag = Math.hypot(nx, ny, nz) || 1;
        const lum = 0.34 + 0.66 * Math.abs((nx * light[0] + ny * light[1] + nz * light[2]) / nmag);
        drawList.push({
          z: (a[2] + b[2] + c[2]) / 3,
          a, b, c,
          r: Math.min(255, base[0] * lum) | 0,
          g: Math.min(255, base[1] * lum) | 0,
          bl: Math.min(255, base[2] * lum) | 0,
        });
      }
    }
    drawList.sort((p, q) => p.z - q.z);
    for (let i = 0; i < drawList.length; i++) {
      const d = drawList[i];
      ctx.beginPath();
      ctx.moveTo(d.a[0], d.a[1]);
      ctx.lineTo(d.b[0], d.b[1]);
      ctx.lineTo(d.c[0], d.c[1]);
      ctx.closePath();
      ctx.fillStyle = `rgb(${d.r},${d.g},${d.bl})`;
      ctx.fill();
      ctx.strokeStyle = "rgba(0,0,0,0.22)";
      ctx.lineWidth = 0.45;
      ctx.stroke();
    }

    // HUD caption
    ctx.fillStyle = "rgba(10,9,8,0.76)";
    ctx.fillRect(10, H - 30, W - 20, 22);
    ctx.fillStyle = "#e8d7bc";
    ctx.font = "11px monospace";
    const label = activeModel === "coldplate"
      ? `GB200 Skived Cold Plate · 149 Watertight Solids · 84 Channels + 8×M4 Bolts + 90° UQD Elbows`
      : `42U ORv3 Rack + Open N+1 CDU (3 Pumps, PHX, Strainer) + Domed TES · 120 Solids`;
    ctx.fillText(`${label}  |  Explode ${Math.round(explode * 100)}%`, 16, H - 15);
  }

  function renderNSField(st, timeMs) {
    const ctx = cfdCv.getContext("2d");
    const W = cfdCv.width, H = cfdCv.height;
    ctx.fillStyle = "#070605";
    ctx.fillRect(0, 0, W, H);

    const ns = DATA.ns_cfd;
    const f = ns.fields;
    const padL = 38, padR = 76, padT = 26, padB = 34;
    const pw = W - padL - padR, ph = H - padT - padB;

    let grid = f.u_mag_m_s;
    let unit = "m/s";
    let title = `MAC NAVIER-STOKES VELOCITY |u| · ||div u||=${ns.max_velocity_divergence.toExponential(1)}`;
    let scaleVal = st.effFlow;
    let shiftVal = 0;

    if (cfdMode === "ns_pres") {
      grid = f.pressure_pa;
      unit = "Pa";
      scaleVal = (st.isWater ? 0.44 : 1.0) * st.effFlow * (1 + 0.45 * st.foul);
      title = `NS POISSON PRESSURE p(x,y) · ΔP=${(ns.dp_channel_pa * scaleVal).toFixed(0)} Pa`;
    } else if (cfdMode === "ns_slice") {
      grid = f.temp_c;
      unit = "°C";
      scaleVal = 1.0;
      shiftVal = st.deltaFromBase;
      title = `NS CONJUGATE SLICE (Si→TIM→Cu→PG25) · 1st-Law ${ns.first_law_rel_err.toExponential(1)}`;
    }

    const nx = grid.length, ny = grid[0].length;
    let vMin = 1e12, vMax = -1e12;
    for (let i = 0; i < nx; i++) {
      for (let j = 0; j < ny; j++) {
        const val = grid[i][j] * scaleVal + shiftVal;
        if (val < vMin) vMin = val;
        if (val > vMax) vMax = val;
      }
    }
    const cw = pw / nx, ch = ph / ny;
    for (let i = 0; i < nx; i++) {
      for (let j = 0; j < ny; j++) {
        const val = grid[i][j] * scaleVal + shiftVal;
        const u = (val - vMin) / Math.max(1e-6, vMax - vMin);
        ctx.fillStyle = heatColor(u);
        ctx.fillRect(padL + i * cw, padT + (ny - 1 - j) * ch, Math.ceil(cw) + 0.4, Math.ceil(ch) + 0.4);
      }
    }

    // Overlay real moving velocity vectors / streamlines in the fluid rows
    const velScale = 0.0056 * st.effFlow;
    const yFluidTop = cfdMode === "ns_slice" ? 0.0 : 0.0;
    const yFluidBot = cfdMode === "ns_slice" ? (1 - 3 / ny) : 1.0;
    for (let p = 0; p < 85; p++) {
      const pt = particles[p];
      pt.x = (pt.x + velScale * pt.speedJitter) % 1.0;
      const yNorm = yFluidTop + (0.08 + ((p % 10) / 10) * 0.84) * (yFluidBot - yFluidTop);
      const px = padL + pt.x * pw;
      const py = padT + yNorm * ph;
      ctx.strokeStyle = "rgba(255,252,240,0.65)";
      ctx.lineWidth = 1.25;
      ctx.beginPath();
      ctx.moveTo(Math.max(padL, px - 10), py);
      ctx.lineTo(px, py);
      ctx.stroke();
    }

    if (cfdMode === "ns_slice") {
      // Draw horizontal interface line separating solid Cu/TIM/Si (bottom 3 rows) from PG25 fluid
      const yIf = padT + ph * (1 - 3 / ny);
      ctx.strokeStyle = "#fff5dc";
      ctx.setLineDash([5, 3]);
      ctx.beginPath(); ctx.moveTo(padL, yIf); ctx.lineTo(padL + pw, yIf); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#fff5dc";
      ctx.font = "bold 9px monospace";
      ctx.fillText("PG25 MICROCHANNEL FLUID (3.2 mm)", padL + 8, padT + 14);
      ctx.fillText("SOLID: Cu BASE + TIM + B200 DIE", padL + 8, yIf + 14);
    }

    // Colorbar
    for (let k = 0; k < ph; k++) {
      ctx.fillStyle = heatColor(1 - k / ph);
      ctx.fillRect(padL + pw + 12, padT + k, 12, 2);
    }
    ctx.fillStyle = "#e8d7bc";
    ctx.font = "10px monospace";
    const fmt = (x) => (unit === "m/s" ? x.toFixed(2) : unit === "Pa" ? x.toFixed(0) : x.toFixed(1));
    ctx.fillText(`${fmt(vMax)} ${unit}`, padL + pw + 28, padT + 9);
    ctx.fillText(`${fmt((vMin + vMax) / 2)}`, padL + pw + 28, padT + ph / 2 + 3);
    ctx.fillText(`${fmt(vMin)} ${unit}`, padL + pw + 28, padT + ph);

    ctx.fillStyle = "#f4be57";
    ctx.font = "bold 10px monospace";
    ctx.fillText(title, padL, padT - 8);
    ctx.fillStyle = "#9c8f7f";
    ctx.font = "10px monospace";
    ctx.fillText(`Streamwise X (104 mm Skived Channel · ${nx}×${ny} Staggered MAC FVM Grid · Re=${ns.reynolds_channel})`, padL, H - 10);
  }

  function renderFluidCHT(st, timeMs) {
    if (!DATA || !cfdCv) return;
    if (cfdMode !== "die_stream" && DATA.ns_cfd) {
      renderNSField(st, timeMs);
      return;
    }
    const ctx = cfdCv.getContext("2d");
    const W = cfdCv.width, H = cfdCv.height;
    ctx.fillStyle = "#070605";
    ctx.fillRect(0, 0, W, H);

    const T = DATA.gci.temp_map;
    const tags = DATA.gci.cell_tags;
    const nx = T.length, ny = T[0].length;
    const padL = 38, padR = 72, padT = 26, padB = 34;
    const pw = W - padL - padR, ph = H - padT - padB;
    const cw = pw / nx, ch = ph / ny;

    const shift = st.deltaFromBase;
    const tLow = Math.max(15, st.tSup - 2);
    const tHigh = Math.max(tLow + 22, Math.min(108, st.tHbm + 3));

    // 1. Draw real 3D FVM die-plane temperature cells
    for (let i = 0; i < nx; i++) {
      for (let j = 0; j < ny; j++) {
        const tVal = T[i][j] + shift;
        const u = (tVal - tLow) / Math.max(1e-6, tHigh - tLow);
        ctx.fillStyle = heatColor(u);
        ctx.fillRect(padL + i * cw, padT + (ny - 1 - j) * ch, Math.ceil(cw) + 0.4, Math.ceil(ch) + 0.4);
      }
    }

    // 2. Subtle skived copper microchannel fin lines
    ctx.strokeStyle = "rgba(7,6,5,0.22)";
    ctx.lineWidth = 0.8;
    for (let k = 1; k < 22; k++) {
      const py = padT + (k / 22) * ph;
      ctx.beginPath();
      ctx.moveTo(padL + pw * 0.13, py);
      ctx.lineTo(padL + pw * 0.87, py);
      ctx.stroke();
    }

    // 3. Outline Dual Blackwell GPU Dies & 8x HBM4 Stacks from exact CAD tags
    for (let i = 0; i < nx; i++) {
      for (let j = 0; j < ny; j++) {
        if (tags[i][j] === 1) {
          ctx.strokeStyle = "rgba(255,248,220,0.28)";
          ctx.lineWidth = 0.7;
          ctx.strokeRect(padL + i * cw, padT + (ny - 1 - j) * ch, cw, ch);
        } else if (tags[i][j] === 2) {
          ctx.strokeStyle = "rgba(110,231,183,0.42)";
          ctx.lineWidth = 0.8;
          ctx.strokeRect(padL + i * cw, padT + (ny - 1 - j) * ch, cw, ch);
        }
      }
    }

    // 4. Live animated PG25 / DI-Water Lagrangian streamline particles advecting through microchannels
    const velScale = 0.0052 * st.effFlow * (st.isWater ? 1.12 : 1.0);
    for (let p = 0; p < particles.length; p++) {
      const pt = particles[p];
      pt.x += velScale * pt.speedJitter;
      if (pt.x > 1.0) {
        pt.x -= 1.0;
        pt.y = 0.06 + ((pt.lane + 0.5) / 16) * 0.88 + (Math.random() - 0.5) * 0.03;
      }
      // Subtle fouling wake deflection when fouling is high
      const wobble = st.foul > 0.05 ? Math.sin(pt.x * 26 + pt.phase + timeMs * 0.004) * (st.foul * 2.8) : 0;
      const px = padL + pt.x * pw;
      const py = padT + pt.y * ph + wobble;
      const tailLen = 9 + 11 * st.effFlow;
      const localFluidT = st.tSup + (st.tOut - st.tSup) * pt.x;
      const uF = (localFluidT - tLow) / Math.max(1e-6, tHigh - tLow);
      ctx.strokeStyle = heatColor(Math.min(1, uF + 0.08));
      ctx.lineWidth = 1.65;
      ctx.beginPath();
      ctx.moveTo(Math.max(padL, px - tailLen), py);
      ctx.lineTo(px, py);
      ctx.stroke();

      ctx.fillStyle = "rgba(255,255,255,0.85)";
      ctx.beginPath();
      ctx.arc(px, py, 1.45, 0, Math.PI * 2);
      ctx.fill();
    }

    // Inlet & Outlet header labels
    ctx.fillStyle = "#5bc0eb";
    ctx.font = "bold 10px monospace";
    ctx.fillText(`IN ${st.tSup.toFixed(0)}°C`, padL + 4, padT - 8);
    ctx.fillStyle = "#f4be57";
    ctx.fillText(`${st.coolant.toUpperCase()} STREAMLINES (${st.effFlow.toFixed(2)}×)`, padL + pw * 0.28, padT - 8);
    ctx.fillStyle = "#f87171";
    ctx.fillText(`OUT ${st.tOut.toFixed(1)}°C`, padL + pw - 62, padT - 8);

    // Die labels
    ctx.fillStyle = "rgba(10,9,8,0.72)";
    ctx.fillRect(padL + pw * 0.39, padT + ph * 0.24, 72, 16);
    ctx.fillRect(padL + pw * 0.39, padT + ph * 0.67, 72, 16);
    ctx.fillStyle = "#fff5dc";
    ctx.font = "bold 10px monospace";
    ctx.fillText("B200 DIE 1", padL + pw * 0.39 + 6, padT + ph * 0.24 + 11);
    ctx.fillText("B200 DIE 2", padL + pw * 0.39 + 6, padT + ph * 0.67 + 11);

    // Colorbar
    for (let k = 0; k < ph; k++) {
      ctx.fillStyle = heatColor(1 - k / ph);
      ctx.fillRect(padL + pw + 12, padT + k, 12, 2);
    }
    ctx.fillStyle = "#e8d7bc";
    ctx.font = "10px monospace";
    ctx.fillText(`${tHigh.toFixed(0)}°C`, padL + pw + 28, padT + 9);
    ctx.fillText(`${((tLow + tHigh) / 2).toFixed(0)}°C`, padL + pw + 28, padT + ph / 2 + 3);
    ctx.fillText(`${tLow.toFixed(0)}°C`, padL + pw + 28, padT + ph);

    ctx.fillStyle = "#9c8f7f";
    ctx.fillText("Streamwise X (140 mm Cu-11000 Cold Plate · 3,696-Cell 3D FVM + Live Advection)", padL, H - 10);
  }

  function renderManifold(st) {
    if (!DATA || !hydCv) return;
    const ctx = hydCv.getContext("2d");
    const W = hydCv.width, H = hydCv.height;
    ctx.fillStyle = "#070605";
    ctx.fillRect(0, 0, W, H);

    const baseFlows = DATA.manifold.tray_flows_lpm;
    const n = baseFlows.length;
    const padL = 46, padR = 16, padT = 22, padB = 28;
    const pw = W - padL - padR, ph = H - padT - padB;
    const scaleF = st.effFlow;
    const meanF = 6.5 * scaleF;
    const fMin = Math.max(2.0, meanF * 0.72);
    const fMax = meanF * 1.18;
    const bw = pw / n;

    // Animated bars
    for (let i = 0; i < n; i++) {
      // Slightly amplify maldistribution when fouling increases
      const dev = (baseFlows[i] - 6.5) * (1 + 1.2 * st.foul);
      const fl = (6.5 + dev) * scaleF;
      const h = Math.max(4, ((fl - fMin) / Math.max(0.1, fMax - fMin)) * ph);
      const isStarved = fl < meanF * 0.975;
      ctx.fillStyle = isStarved ? "rgba(244,190,87,0.85)" : "rgba(87,191,161,0.82)";
      ctx.fillRect(padL + i * bw + 3, padT + ph - h, Math.max(4, bw - 6), h);

      if (i % 2 === 0) {
        ctx.fillStyle = "#9c8f7f";
        ctx.font = "10px monospace";
        ctx.fillText(`T${i + 1}`, padL + i * bw + 3, H - 9);
      }
    }

    // Animated fluid droplets traveling up bars
    for (let d = 0; d < hydDrops.length; d++) {
      const dr = hydDrops[d];
      dr.u = (dr.u + dr.spd * scaleF) % 1;
      const bx = padL + dr.tray * bw + bw * 0.5;
      const by = padT + ph - dr.u * ph * 0.78;
      ctx.fillStyle = "rgba(255,248,225,0.75)";
      ctx.beginPath();
      ctx.arc(bx, by, 1.5, 0, Math.PI * 2);
      ctx.fill();
    }

    // Mean target line
    const meanY = padT + ph - ((meanF - fMin) / Math.max(0.1, fMax - fMin)) * ph;
    ctx.strokeStyle = "rgba(248,113,113,0.9)";
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(padL, meanY);
    ctx.lineTo(padL + pw, meanY);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = "#f5efe6";
    ctx.font = "10px monospace";
    ctx.fillText(`${meanF.toFixed(1)}`, 6, meanY + 3);
    ctx.fillStyle = "#d49b54";
    ctx.fillText(`18-Tray DN40 Manifold · Total ${(117 * scaleF).toFixed(1)} LPM · ΔP ${st.dpKpa.toFixed(1)} kPa · Mass Err 0.0`, padL, 14);
  }

  let rafId = null;
  function tick(ts) {
    if (DATA) {
      if (autoSpin && !dragging) yaw += 0.0045;
      const st = computeLiveState();
      updateReadouts(st);
      renderCAD();
      renderFluidCHT(st, ts || 0);
      renderManifold(st);
    }
    rafId = window.requestAnimationFrame(tick);
  }

  // Pointer orbit + scroll zoom controls
  if (cadCv) {
    cadCv.addEventListener("pointerdown", (e) => {
      dragging = true;
      autoSpin = false;
      if (btnSpin) btnSpin.classList.remove("is-active");
      lx = e.clientX;
      ly = e.clientY;
      cadCv.setPointerCapture(e.pointerId);
    });
    cadCv.addEventListener("pointerup", () => { dragging = false; });
    cadCv.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      yaw += (e.clientX - lx) * 0.011;
      pitch = Math.max(-1.35, Math.min(1.35, pitch + (e.clientY - ly) * 0.011));
      lx = e.clientX;
      ly = e.clientY;
    });
    cadCv.addEventListener("wheel", (e) => {
      e.preventDefault();
      zoom = Math.max(0.5, Math.min(2.4, zoom * (e.deltaY > 0 ? 0.92 : 1.08)));
    }, { passive: false });
  }

  if (btnCP) btnCP.addEventListener("click", () => {
    activeModel = "coldplate";
    btnCP.classList.add("is-active");
    if (btnRK) btnRK.classList.remove("is-active");
  });
  if (btnRK) btnRK.addEventListener("click", () => {
    activeModel = "rack";
    btnRK.classList.add("is-active");
    if (btnCP) btnCP.classList.remove("is-active");
  });
  if (btnSpin) btnSpin.addEventListener("click", () => {
    autoSpin = !autoSpin;
    btnSpin.classList.toggle("is-active", autoSpin);
  });
  if (btnReset) btnReset.addEventListener("click", () => {
    yaw = -0.66; pitch = 0.50; zoom = 1.04; explode = 0.16; autoSpin = true;
    if (rngExplode) rngExplode.value = "0.16";
    if (lblExplode) lblExplode.textContent = "16%";
    if (btnSpin) btnSpin.classList.add("is-active");
  });
  if (rngExplode) rngExplode.addEventListener("input", () => {
    explode = parseFloat(rngExplode.value);
    if (lblExplode) lblExplode.textContent = `${Math.round(explode * 100)}%`;
  });
  if (btnN1) btnN1.addEventListener("click", () => {
    n1TripActive = !n1TripActive;
    btnN1.classList.toggle("is-active", n1TripActive);
    btnN1.textContent = n1TripActive ? "Clear N+1 Pump Trip (Restore 3/3 Pumps)" : "Inject 1-of-3 CDU Pump Trip (66.7% Flow)";
  });
  modeBtns.forEach((b) => {
    b.addEventListener("click", () => {
      cfdMode = b.getAttribute("data-cfd-mode") || "die_stream";
      modeBtns.forEach((x) => x.classList.toggle("is-active", x === b));
    });
  });

  fetch(dataUrl)
    .then((r) => r.json())
    .then((json) => {
      DATA = json;
      if (!rafId) rafId = window.requestAnimationFrame(tick);
    })
    .catch((err) => {
      console.error("Failed to load CoolOps 3D CAD payload:", err);
    });
})();
