/* Interactive 3D Electro-Thermal-Fluidic & TSV Datacenter Co-Design Visualizer
 * Zero external CDN dependencies. Pure 2D-canvas 3D painter's-algorithm projection
 * backed directly by verified FVM, Implicit Adjoint, and Stacking data in
 * assets/v3/gpu-datacenter-data.json.
 */
(() => {
  'use strict';

  const ASSET_ROOT = (document.documentElement.dataset.rootPrefix || (/^https?:$/i.test(location.protocol) ? '/' : ''));
  const DATA_URL = ASSET_ROOT + 'assets/v3/gpu-datacenter-data.json';
  let sharedDataPromise = null;

  function fetchDcData() {
    if (!sharedDataPromise) {
      sharedDataPromise = fetch(DATA_URL, { cache: 'no-cache' })
        .then((res) => (res.ok ? res.json() : null))
        .catch(() => null);
    }
    return sharedDataPromise;
  }

  function isLightTheme() {
    return document.documentElement.getAttribute('data-theme') === 'light';
  }

  function sizeCanvas(canvas, cssWidth, cssHeight) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const targetW = Math.round(cssWidth * dpr);
    const targetH = Math.round(cssHeight * dpr);
    if (canvas.width !== targetW || canvas.height !== targetH) {
      canvas.width = targetW;
      canvas.height = targetH;
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return ctx;
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  // Color ramps matching site's obsidian/gold + crisp scientific palettes
  function thermalColor(tNorm, alpha = 1) {
    const t = clamp(tNorm, 0, 1);
    let r, g, b;
    if (t < 0.25) {
      const k = t / 0.25;
      r = lerp(18, 34, k);
      g = lerp(42, 128, k);
      b = lerp(96, 178, k);
    } else if (t < 0.55) {
      const k = (t - 0.25) / 0.3;
      r = lerp(34, 212, k);
      g = lerp(128, 155, k);
      b = lerp(178, 84, k);
    } else if (t < 0.82) {
      const k = (t - 0.55) / 0.27;
      r = lerp(212, 238, k);
      g = lerp(155, 92, k);
      b = lerp(84, 48, k);
    } else {
      const k = (t - 0.82) / 0.18;
      r = lerp(238, 255, k);
      g = lerp(92, 214, k);
      b = lerp(48, 165, k);
    }
    return `rgba(${Math.round(r)},${Math.round(g)},${Math.round(b)},${alpha})`;
  }

  function coolantColor(tNorm, alpha = 0.88) {
    const t = clamp(tNorm, 0, 1);
    const r = lerp(22, 130, t);
    const g = lerp(115, 224, t);
    const b = lerp(175, 248, t);
    return `rgba(${Math.round(r)},${Math.round(g)},${Math.round(b)},${alpha})`;
  }

  function porosityColor(eps, alpha = 0.92) {
    const t = clamp((eps - 0.3) / 0.5, 0, 1);
    const r = lerp(28, 224, t);
    const g = lerp(58, 196, t);
    const b = lerp(102, 126, t);
    return `rgba(${Math.round(r)},${Math.round(g)},${Math.round(b)},${alpha})`;
  }

  function tsvColor(phi, alpha = 0.94) {
    const t = clamp((phi - 0.04) / 0.3, 0, 1);
    const r = lerp(26, 228, t);
    const g = lerp(36, 174, t);
    const b = lerp(74, 88, t);
    return `rgba(${Math.round(r)},${Math.round(g)},${Math.round(b)},${alpha})`;
  }

  // Fallback synthetic 20x20 grid if rendered cleanly before JSON response settles
  function makeFallbackFields() {
    const N = 20;
    const makeGrid = (fn) => {
      const arr = [];
      for (let j = 0; j < N; j++) {
        const row = [];
        for (let i = 0; i < N; i++) {
          row.push(fn(i / (N - 1), j / (N - 1)));
        }
        arr.push(row);
      }
      return arr;
    };
    const gauss = (x, y, cx, cy, s) =>
      Math.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s)));
    return {
      t_f_coupled_c: makeGrid((x, y) => 30 + 18 * x + 9 * gauss(x, y, 0.72, 0.5, 0.25)),
      t_logic_coupled_c: makeGrid((x, y) => 36 + 19 * x + 15 * gauss(x, y, 0.72, 0.5, 0.22)),
      t_mem_coupled_c: makeGrid((x, y) => 38 + 20 * x + 13 * gauss(x, y, 0.74, 0.52, 0.22)),
      t_logic_uniform_c: makeGrid((x, y) => 39 + 34 * x + 65 * gauss(x, y, 0.78, 0.5, 0.2)),
      t_mem_uniform_c: makeGrid((x, y) => 41 + 38 * x + 78 * gauss(x, y, 0.8, 0.5, 0.19)),
      eps_coupled: makeGrid((x, y) => 0.45 + 0.3 * gauss(x, y, 0.55, 0.5, 0.35)),
      phi_coupled: makeGrid((x, y) => 0.08 + 0.25 * gauss(x, y, 0.75, 0.5, 0.22)),
      u_coupled_ms: makeGrid((x, y) => 0.32 + 0.18 * gauss(x, y, 0.6, 0.5, 0.3)),
      v_coupled_ms: makeGrid((x, y) => (0.5 - y) * 0.09 * Math.sin(x * Math.PI)),
      u_uniform_ms: makeGrid(() => 0.25),
    };
  }

  function makeFallbackData() {
    const sweep = [
      { n_tiers: 8, raw_capacity_gb: 256, uniform_t_mem_c: 82.9, coupled_t_mem_c: 71.9, uniform_leak_ref_w: 229.9, coupled_leak_ref_w: 158.1, uniform_retention_min_x: 1.25, coupled_retention_min_x: 3.65, uniform_jedec_ok: true, coupled_jedec_ok: true },
      { n_tiers: 12, raw_capacity_gb: 384, uniform_t_mem_c: 100.7, coupled_t_mem_c: 71.8, uniform_leak_ref_w: 391.4, coupled_leak_ref_w: 162.8, uniform_retention_min_x: 0.24, coupled_retention_min_x: 3.69, uniform_jedec_ok: false, coupled_jedec_ok: true },
      { n_tiers: 16, raw_capacity_gb: 512, uniform_t_mem_c: 127.6, coupled_t_mem_c: 71.7, uniform_leak_ref_w: 699.4, coupled_leak_ref_w: 163.2, uniform_retention_min_x: 0.03, coupled_retention_min_x: 3.71, uniform_jedec_ok: false, coupled_jedec_ok: true },
      { n_tiers: 20, raw_capacity_gb: 640, uniform_t_mem_c: 156.2, coupled_t_mem_c: 71.8, uniform_leak_ref_w: 1015.9, coupled_leak_ref_w: 163.5, uniform_retention_min_x: 0.004, coupled_retention_min_x: 3.67, uniform_jedec_ok: false, coupled_jedec_ok: true },
      { n_tiers: 24, raw_capacity_gb: 768, uniform_t_mem_c: 180.5, coupled_t_mem_c: 73.2, uniform_leak_ref_w: 1185.0, coupled_leak_ref_w: 164.0, uniform_retention_min_x: 0.001, coupled_retention_min_x: 3.21, uniform_jedec_ok: false, coupled_jedec_ok: true },
      { n_tiers: 28, raw_capacity_gb: 896, uniform_t_mem_c: 201.9, coupled_t_mem_c: 75.5, uniform_leak_ref_w: 1245.5, coupled_leak_ref_w: 164.3, uniform_retention_min_x: 0.0002, coupled_retention_min_x: 2.53, uniform_jedec_ok: false, coupled_jedec_ok: true },
      { n_tiers: 32, raw_capacity_gb: 1024, uniform_t_mem_c: 222.4, coupled_t_mem_c: 77.9, uniform_leak_ref_w: 1280.4, coupled_leak_ref_w: 164.6, uniform_retention_min_x: 0.0001, coupled_retention_min_x: 1.98, uniform_jedec_ok: false, coupled_jedec_ok: true },
    ];
    const traj = [];
    for (let k = 0; k < 24; k++) {
      const f = Math.exp(-k / 4.2);
      traj.push({
        iter: k,
        t_max_mem_c: 71.8 + 84.4 * f,
        t_max_logic_c: 70.6 + 67.3 * f,
        p_leak_refresh_w: 163.5 + 852.4 * f,
        retention_min_x: 3.67 * (1 - 0.99 * f),
      });
    }
    return {
      pareto: { fields_20x20: makeFallbackFields(), adjoint_trajectory: traj },
      storage: { sweep },
    };
  }

  // Perspective 3D projector with camera azimuth (yaw) and elevation (pitch)
  function createProjector(cx, cy, scale, yaw, pitch) {
    const cyaw = Math.cos(yaw);
    const syaw = Math.sin(yaw);
    const cpitch = Math.cos(pitch);
    const spitch = Math.sin(pitch);
    const camDist = 5.4;

    return function project(x, y, z) {
      // Rotate around vertical axis Z (world coords: x,y in [-1,1], z is up)
      const xr = x * cyaw - y * syaw;
      const yr = x * syaw + y * cyaw;
      // Tilt pitch
      const y2 = yr * cpitch - z * spitch;
      const z2 = yr * spitch + z * cpitch;
      const depth = camDist + y2;
      const persp = camDist / Math.max(1.2, depth);
      return {
        x: cx + xr * scale * persp,
        y: cy - z2 * scale * persp,
        depth,
        persp,
      };
    };
  }

  function bilinearSample(grid, u, v) {
    const ny = grid.length;
    const nx = grid[0].length;
    const fx = clamp(u, 0, 1) * (nx - 1);
    const fy = clamp(v, 0, 1) * (ny - 1);
    const x0 = Math.floor(fx);
    const y0 = Math.floor(fy);
    const x1 = Math.min(nx - 1, x0 + 1);
    const y1 = Math.min(ny - 1, y0 + 1);
    const tx = fx - x0;
    const ty = fy - y0;
    const v00 = grid[y0][x0];
    const v10 = grid[y0][x1];
    const v01 = grid[y1][x0];
    const v11 = grid[y1][x1];
    return lerp(lerp(v00, v10, tx), lerp(v01, v11, tx), ty);
  }

  // Draw a 3D slab surface subdivided into MxM colored quads (Painter's sorted)
  function drawThermalSlab(ctx, project, grid, zTop, thickness, colorFn, opts = {}) {
    const res = opts.res || 16;
    const step = 2.0 / res;
    const cells = [];
    const light = isLightTheme();

    for (let j = 0; j < res; j++) {
      for (let i = 0; i < res; i++) {
        const u0 = -1 + i * step;
        const v0 = -1 + j * step;
        const u1 = u0 + step;
        const v1 = v0 + step;
        const val = bilinearSample(grid, (i + 0.5) / res, (j + 0.5) / res);
        const p0 = project(u0, v0, zTop);
        const p1 = project(u1, v0, zTop);
        const p2 = project(u1, v1, zTop);
        const p3 = project(u0, v1, zTop);
        const avgDepth = (p0.depth + p1.depth + p2.depth + p3.depth) * 0.25;
        cells.push({ p0, p1, p2, p3, val, avgDepth });
      }
    }
    cells.sort((a, b) => b.avgDepth - a.avgDepth);

    const gridEdge = opts.edgeAlpha ?? 0.22;
    for (let k = 0; k < cells.length; k++) {
      const c = cells[k];
      ctx.beginPath();
      ctx.moveTo(c.p0.x, c.p0.y);
      ctx.lineTo(c.p1.x, c.p1.y);
      ctx.lineTo(c.p2.x, c.p2.y);
      ctx.lineTo(c.p3.x, c.p3.y);
      ctx.closePath();
      ctx.fillStyle = colorFn(c.val);
      ctx.fill();
      if (gridEdge > 0) {
        ctx.strokeStyle = light
          ? `rgba(18,16,14,${gridEdge})`
          : `rgba(255,255,255,${gridEdge * 0.55})`;
        ctx.lineWidth = 0.45;
        ctx.stroke();
      }
    }

    // Subtle 3D extrusion rim for thickness feel
    if (thickness > 0.004) {
      const cornersTop = [
        project(-1, -1, zTop),
        project(1, -1, zTop),
        project(1, 1, zTop),
        project(-1, 1, zTop),
      ];
      const cornersBot = [
        project(-1, -1, zTop - thickness),
        project(1, -1, zTop - thickness),
        project(1, 1, zTop - thickness),
        project(-1, 1, zTop - thickness),
      ];
      const edges = [];
      for (let e = 0; e < 4; e++) {
        const en = (e + 1) % 4;
        const depth = (cornersTop[e].depth + cornersTop[en].depth) * 0.5;
        edges.push({ e, en, depth });
      }
      edges.sort((a, b) => b.depth - a.depth);
      // Draw front-two visible rim faces (smallest depth)
      for (let f = 2; f < 4; f++) {
        const { e, en } = edges[f];
        ctx.beginPath();
        ctx.moveTo(cornersTop[e].x, cornersTop[e].y);
        ctx.lineTo(cornersTop[en].x, cornersTop[en].y);
        ctx.lineTo(cornersBot[en].x, cornersBot[en].y);
        ctx.lineTo(cornersBot[e].x, cornersBot[e].y);
        ctx.closePath();
        ctx.fillStyle = opts.rimColor || (light ? 'rgba(42,38,34,0.65)' : 'rgba(22,22,26,0.88)');
        ctx.fill();
        ctx.strokeStyle = opts.outline || 'rgba(212,155,84,0.45)';
        ctx.lineWidth = 0.85;
        ctx.stroke();
      }
    }
  }

  // Draw glowing 3D Copper TSV Pillars bridging zLow -> zHigh weighted by phi_TSV(x,y)
  function drawTsvPillars(ctx, project, phiGrid, zLow, zHigh, timePhase) {
    const M = 7;
    const pillars = [];
    for (let j = 0; j < M; j++) {
      for (let i = 0; i < M; i++) {
        const u = (i + 0.5) / M;
        const v = (j + 0.5) / M;
        const phi = bilinearSample(phiGrid, u, v);
        const x = -0.84 + u * 1.68;
        const y = -0.84 + v * 1.68;
        const pBot = project(x, y, zLow);
        const pTop = project(x, y, zHigh);
        pillars.push({
          x,
          y,
          phi,
          pBot,
          pTop,
          depth: (pBot.depth + pTop.depth) * 0.5,
        });
      }
    }
    pillars.sort((a, b) => b.depth - a.depth);

    for (let k = 0; k < pillars.length; k++) {
      const pl = pillars[k];
      const norm = clamp((pl.phi - 0.04) / 0.28, 0.08, 1);
      const width = 1.2 + norm * 3.8;
      const pulse = 0.72 + 0.28 * Math.sin(timePhase * 2.4 + pl.x * 2 + pl.y * 2);
      ctx.beginPath();
      ctx.moveTo(pl.pBot.x, pl.pBot.y);
      ctx.lineTo(pl.pTop.x, pl.pTop.y);
      ctx.strokeStyle = `rgba(218,160,84,${0.32 + norm * 0.62 * pulse})`;
      ctx.lineWidth = width * pl.pBot.persp;
      ctx.lineCap = 'round';
      ctx.stroke();

      // Bright top micro-bump cap
      ctx.beginPath();
      ctx.arc(pl.pTop.x, pl.pTop.y, width * 0.52 * pl.pTop.persp, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(246,204,132,${0.4 + norm * 0.55})`;
      ctx.fill();
    }
  }

  // Animated 3D Streamline Tracer Particles flowing across Cold Plate (X -> +1)
  function createTracerPool(count) {
    const arr = [];
    for (let i = 0; i < count; i++) {
      arr.push({
        u: Math.random(),
        v: 0.06 + Math.random() * 0.88,
        tail: [],
      });
    }
    return arr;
  }

  function stepAndDrawTracers(ctx, project, uGrid, vGrid, tGrid, zPlane, tracers, dt) {
    for (let i = 0; i < tracers.length; i++) {
      const p = tracers[i];
      const ux = bilinearSample(uGrid, p.u, p.v);
      const vy = bilinearSample(vGrid, p.u, p.v);
      const tempC = bilinearSample(tGrid, p.u, p.v);

      p.tail.push({ u: p.u, v: p.v, t: tempC });
      if (p.tail.length > 9) p.tail.shift();

      p.u += (0.28 + ux * 0.95) * dt;
      p.v += vy * 1.15 * dt;
      if (p.u > 1.0 || p.v < 0.02 || p.v > 0.98) {
        p.u = 0.01 + Math.random() * 0.04;
        p.v = 0.05 + Math.random() * 0.9;
        p.tail.length = 0;
      }

      if (p.tail.length > 1) {
        for (let k = 1; k < p.tail.length; k++) {
          const a = p.tail[k - 1];
          const b = p.tail[k];
          const pa = project(-1 + a.u * 2, -1 + a.v * 2, zPlane + 0.015);
          const pb = project(-1 + b.u * 2, -1 + b.v * 2, zPlane + 0.015);
          const frac = k / p.tail.length;
          const heat = clamp((b.t - 30) / 36, 0, 1);
          const r = Math.round(lerp(56, 240, heat));
          const g = Math.round(lerp(212, 165, heat));
          const bl = Math.round(lerp(248, 86, heat));
          ctx.beginPath();
          ctx.moveTo(pa.x, pa.y);
          ctx.lineTo(pb.x, pb.y);
          ctx.strokeStyle = `rgba(${r},${g},${bl},${0.18 + 0.72 * frac})`;
          ctx.lineWidth = 1.1 + 1.5 * frac;
          ctx.stroke();
        }
      }
    }
  }

  // Draw crisp 3D callout labels anchored smoothly on the right margin of projected plane
  function drawLayerLabel(ctx, project, anchorY, zLevel, title, metric, accent) {
    const light = isLightTheme();
    const textAccent = light && accent === '#53c7e0' ? '#0e6280' : light && accent === '#d49b54' ? '#8c5616' : light && accent === '#f0b468' ? '#8c5616' : light && accent === '#e09250' ? '#8f4318' : accent;
    const edgePt = project(1.02, anchorY, zLevel);
    ctx.save();
    ctx.beginPath();
    ctx.arc(edgePt.x, edgePt.y, 3, 0, Math.PI * 2);
    ctx.fillStyle = textAccent;
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(edgePt.x, edgePt.y);
    ctx.lineTo(edgePt.x + 16, edgePt.y);
    ctx.strokeStyle = textAccent;
    ctx.lineWidth = 1.0;
    ctx.stroke();

    ctx.font = '600 11px ui-sans-serif, -apple-system, sans-serif';
    ctx.fillStyle = light ? '#191815' : '#ece7dd';
    ctx.textBaseline = 'bottom';
    ctx.fillText(title, edgePt.x + 20, edgePt.y - 1);

    ctx.font = '600 10px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.fillStyle = textAccent;
    ctx.textBaseline = 'top';
    ctx.fillText(metric, edgePt.x + 20, edgePt.y + 2);
    ctx.restore();
  }

  // =========================================================================
  // 1. QUANTUM-LAB HUB CARD MINI-VISUALIZER: [data-hub-dc]
  // =========================================================================
  function mountHubCard(canvas) {
    let data = makeFallbackData();
    fetchDcData().then((d) => {
      if (d && d.pareto && d.pareto.fields_20x20) data = d;
    });

    const tracers = createTracerPool(34);
    let lastTs = performance.now();
    let angle = 0.68;
    let rafId = 0;

    function frame(ts, once = false) {
      const dt = once ? 0 : Math.min(0.05, (ts - lastTs) / 1000);
      lastTs = ts;
      angle += dt * 0.24;

      const rect = canvas.getBoundingClientRect();
      const w = Math.max(280, rect.width || 420);
      const h = Math.max(170, rect.height || 220);
      const ctx = sizeCanvas(canvas, w, h);
      const light = isLightTheme();

      ctx.fillStyle = light ? '#f5efe6' : '#06070b';
      ctx.fillRect(0, 0, w, h);

      const f = data.pareto.fields_20x20;
      const proj = createProjector(w * 0.48, h * 0.56, Math.min(w, h) * 0.34, angle, 0.48);

      // Base cold-plate fluid + streamline tracers
      drawThermalSlab(
        ctx,
        proj,
        f.t_f_coupled_c,
        -0.46,
        0.06,
        (t) => coolantColor((t - 30) / 30, 0.9),
        { res: 12, edgeAlpha: 0.14 }
      );
      stepAndDrawTracers(ctx, proj, f.u_coupled_ms, f.v_coupled_ms, f.t_f_coupled_c, -0.44, tracers, dt);

      // Middle CMOS Logic Die
      drawThermalSlab(
        ctx,
        proj,
        f.t_logic_coupled_c,
        -0.06,
        0.045,
        (t) => thermalColor((t - 32) / 56, 0.94),
        { res: 12, edgeAlpha: 0.16, outline: 'rgba(212,155,84,0.5)' }
      );

      // Glowing Copper TSV Pillars connecting Logic -> Memory Stack
      drawTsvPillars(ctx, proj, f.phi_coupled, -0.05, 0.35, ts * 0.001);

      // Stacked upper memory dies (3 visual ribs + top thermal sheet)
      drawThermalSlab(
        ctx,
        proj,
        f.t_mem_coupled_c,
        0.38,
        0.08,
        (t) => thermalColor((t - 32) / 56, 0.96),
        { res: 12, edgeAlpha: 0.2, outline: 'rgba(240,180,104,0.6)' }
      );

      // Subtle floating status pill
      ctx.font = '600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
      ctx.fillStyle = light ? 'rgba(25,24,21,0.78)' : 'rgba(236,231,221,0.85)';
      ctx.fillText('20-Hi -> 32-Hi · T_mem 71.8 °C · -83.9% Leak', 12, h - 12);

      if (!once) {
        rafId = requestAnimationFrame(frame);
      }
    }

    frame(performance.now(), true);

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            if (!rafId) {
              lastTs = performance.now();
              rafId = requestAnimationFrame(frame);
            }
          } else if (rafId) {
            cancelAnimationFrame(rafId);
            rafId = 0;
          }
        });
      },
      { threshold: 0.05 }
    );
    observer.observe(canvas);
  }

  // =========================================================================
  // 2. FULL INTERACTIVE 3D CFD & STACKING EXPLORER: [data-dc-explorer]
  // =========================================================================
  function mountExplorer(root) {
    const stageCanvas = root.querySelector('[data-dc-stage]');
    const trajCanvas = root.querySelector('[data-dc-traj]');
    const scaleCanvas = root.querySelector('[data-dc-scale-chart]');
    if (!stageCanvas) return;

    let data = makeFallbackData();
    const state = {
      mode: 'coupled', // coupled | uniform | porosity | tsv
      view: 'exploded', // exploded | compact | top
      tiers: 20, // 8 | 12 | 16 | 20 | 24 | 28 | 32
      autoOrbit: true,
      yaw: 0.66,
      pitch: 0.44,
      targetYaw: 0.66,
      targetPitch: 0.44,
      explodeVal: 1.0,
      targetExplode: 1.0,
    };

    const tracers = createTracerPool(68);
    let dragging = false;
    let lastPt = { x: 0, y: 0 };

    function getSweepRow() {
      const arr = (data.storage && data.storage.sweep) || [];
      return arr.find((r) => r.n_tiers === state.tiers) || arr[3] || makeFallbackData().storage.sweep[3];
    }

    function updateKPIs() {
      const row = getSweepRow();
      const set = (k, val) => {
        const el = root.querySelector(`[data-dc-kpi="${k}"]`);
        if (el) el.textContent = val;
      };
      const isUniform = state.mode === 'uniform';
      const tMem = isUniform ? row.uniform_t_mem_c : row.coupled_t_mem_c;
      const leakW = isUniform ? row.uniform_leak_ref_w : row.coupled_leak_ref_w;
      const ret = isUniform ? row.uniform_retention_min_x : row.coupled_retention_min_x;
      const jedecOk = isUniform ? row.uniform_jedec_ok : row.coupled_jedec_ok;

      set('tier', `${row.n_tiers}-Hi · ${row.raw_capacity_gb} GB`);
      set('tmem', `${tMem.toFixed(1)} °C`);
      set('baseline', `${row.uniform_t_mem_c.toFixed(1)} °C`);
      set('leak', `${leakW.toFixed(1)} W`);
      set('ret', ret >= 0.1 ? `${ret.toFixed(2)}×` : `${ret.toExponential(1)}×`);
      set('status', jedecOk ? 'PASS ≤ 85 °C JEDEC' : 'THERMAL RUNAWAY');

      const badge = root.querySelector('[data-dc-hud]');
      if (badge) {
        const modeLabel =
          state.mode === 'coupled'
            ? 'DiffCool-3D Coupled (ε + φ_TSV)'
            : state.mode === 'uniform'
            ? 'Uniform Baseline (Thermal Runaway)'
            : state.mode === 'porosity'
            ? 'Carved Porosity ε(x, y) + Darcy Velocity'
            : 'Copper TSV Fill Fraction φ_TSV(x, y)';
        badge.innerHTML = `<strong>${modeLabel}</strong> · <span>${row.n_tiers}-Hi (${row.raw_capacity_gb} GB)</span> · <span>T_mem = ${tMem.toFixed(1)} °C</span> · <span>Yaw ${(state.yaw * 57.3).toFixed(0)}°</span> · Drag canvas to orbit 3D package`;
      }
    }

    // Bind interactive button groups cleanly
    root.querySelectorAll('[data-dc-mode]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.mode = btn.dataset.dcMode;
        root.querySelectorAll('[data-dc-mode]').forEach((b) =>
          b.setAttribute('aria-pressed', String(b === btn))
        );
        updateKPIs();
      });
    });

    root.querySelectorAll('[data-dc-view]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.view = btn.dataset.dcView;
        root.querySelectorAll('[data-dc-view]').forEach((b) =>
          b.setAttribute('aria-pressed', String(b === btn))
        );
        if (state.view === 'exploded') {
          state.targetExplode = 1.0;
          state.targetPitch = 0.44;
        } else if (state.view === 'compact') {
          state.targetExplode = 0.24;
          state.targetPitch = 0.38;
        } else {
          state.targetExplode = 0.65;
          state.targetPitch = 1.32;
          state.targetYaw = 0.02;
          state.autoOrbit = false;
          const orbBtn = root.querySelector('[data-dc-orbit]');
          if (orbBtn) {
            orbBtn.setAttribute('aria-pressed', 'false');
            orbBtn.textContent = 'Auto-Orbit: Off';
          }
        }
      });
    });

    root.querySelectorAll('[data-dc-tiers]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.tiers = parseInt(btn.dataset.dcTiers, 10) || 20;
        root.querySelectorAll('[data-dc-tiers]').forEach((b) =>
          b.setAttribute('aria-pressed', String(b === btn))
        );
        updateKPIs();
      });
    });

    const orbitBtn = root.querySelector('[data-dc-orbit]');
    if (orbitBtn) {
      orbitBtn.addEventListener('click', () => {
        state.autoOrbit = !state.autoOrbit;
        orbitBtn.setAttribute('aria-pressed', String(state.autoOrbit));
        orbitBtn.textContent = state.autoOrbit ? 'Auto-Orbit: On' : 'Auto-Orbit: Off';
      });
    }

    // Pointer orbit interactions (without hijacking vertical scroll)
    stageCanvas.addEventListener('pointerdown', (e) => {
      dragging = true;
      lastPt = { x: e.clientX, y: e.clientY };
      state.autoOrbit = false;
      if (orbitBtn) {
        orbitBtn.setAttribute('aria-pressed', 'false');
        orbitBtn.textContent = 'Auto-Orbit: Off';
      }
      stageCanvas.setPointerCapture?.(e.pointerId);
    });
    window.addEventListener('pointermove', (e) => {
      if (!dragging) return;
      const dx = e.clientX - lastPt.x;
      const dy = e.clientY - lastPt.y;
      lastPt = { x: e.clientX, y: e.clientY };
      state.targetYaw += dx * 0.008;
      state.targetPitch = clamp(state.targetPitch + dy * 0.007, 0.14, 1.42);
    });
    window.addEventListener('pointerup', () => {
      dragging = false;
    });

    // Bottom Chart A: IFT Adjoint Trajectory
    function drawTrajectoryChart(phase) {
      if (!trajCanvas) return;
      const rect = trajCanvas.getBoundingClientRect();
      const w = Math.max(260, rect.width || 480);
      const h = 210;
      const ctx = sizeCanvas(trajCanvas, w, h);
      const light = isLightTheme();

      ctx.fillStyle = light ? '#f8f4ec' : '#07080d';
      ctx.fillRect(0, 0, w, h);

      const traj = (data.pareto && data.pareto.adjoint_trajectory) || [];
      if (!traj.length) return;

      const pad = { l: 46, r: 18, t: 28, b: 28 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;

      // Grid & axes
      ctx.strokeStyle = light ? 'rgba(25,24,21,0.12)' : 'rgba(255,255,255,0.08)';
      ctx.lineWidth = 1;
      for (let g = 0; g <= 4; g++) {
        const yy = pad.t + (ph * g) / 4;
        ctx.beginPath();
        ctx.moveTo(pad.l, yy);
        ctx.lineTo(pad.l + pw, yy);
        ctx.stroke();
      }

      // 85 °C JEDEC ceiling line
      const y85 = pad.t + ph * (1 - (85 - 50) / 115);
      ctx.save();
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = '#ef6b6b';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(pad.l, y85);
      ctx.lineTo(pad.l + pw, y85);
      ctx.stroke();
      ctx.fillStyle = '#ef6b6b';
      ctx.font = '600 9.5px ui-monospace, monospace';
      ctx.fillText('85 °C JEDEC Wall', pad.l + pw - 96, y85 - 5);
      ctx.restore();

      // Temperature curve
      ctx.beginPath();
      traj.forEach((pt, idx) => {
        const x = pad.l + (pw * idx) / (traj.length - 1);
        const y = pad.t + ph * (1 - clamp((pt.t_max_mem_c - 50) / 115, 0, 1));
        if (idx === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.strokeStyle = '#d49b54';
      ctx.lineWidth = 2.4;
      ctx.stroke();

      // Animated marker moving across adjoint iterations
      const cursorIdx = Math.floor(((phase * 0.25) % 1) * traj.length);
      const curPt = traj[cursorIdx];
      const cx = pad.l + (pw * cursorIdx) / (traj.length - 1);
      const cy = pad.t + ph * (1 - clamp((curPt.t_max_mem_c - 50) / 115, 0, 1));
      ctx.beginPath();
      ctx.arc(cx, cy, 4.5, 0, Math.PI * 2);
      ctx.fillStyle = '#f8cb7e';
      ctx.fill();

      ctx.font = '600 10.5px ui-sans-serif, sans-serif';
      ctx.fillStyle = light ? '#191815' : '#ece7dd';
      ctx.fillText(
        w < 360 ? 'Adjoint Descent (156.2 → 71.8 °C)' : 'Adjoint Descent Trajectory (T_mem 156.2 → 71.8 °C)',
        pad.l,
        17
      );

      ctx.font = '500 9.5px ui-monospace, monospace';
      ctx.fillStyle = '#d49b54';
      ctx.fillText(`Iter ${curPt.iter}: ${curPt.t_max_mem_c.toFixed(1)} °C · ${curPt.p_leak_refresh_w.toFixed(0)} W`, pad.l + 4, pad.t + ph - 6);
    }

    // Bottom Chart B: 8-Hi -> 32-Hi Stacking Curve
    function drawScaleChart() {
      if (!scaleCanvas) return;
      const rect = scaleCanvas.getBoundingClientRect();
      const w = Math.max(260, rect.width || 480);
      const h = 210;
      const ctx = sizeCanvas(scaleCanvas, w, h);
      const light = isLightTheme();

      ctx.fillStyle = light ? '#f8f4ec' : '#07080d';
      ctx.fillRect(0, 0, w, h);

      const sweep = (data.storage && data.storage.sweep) || [];
      if (!sweep.length) return;

      const pad = { l: 46, r: 18, t: 28, b: 28 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;

      ctx.strokeStyle = light ? 'rgba(25,24,21,0.12)' : 'rgba(255,255,255,0.08)';
      ctx.lineWidth = 1;
      for (let g = 0; g <= 4; g++) {
        const yy = pad.t + (ph * g) / 4;
        ctx.beginPath();
        ctx.moveTo(pad.l, yy);
        ctx.lineTo(pad.l + pw, yy);
        ctx.stroke();
      }

      // 85 C threshold
      const y85 = pad.t + ph * (1 - (85 - 50) / 185);
      ctx.save();
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = '#ef6b6b';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(pad.l, y85);
      ctx.lineTo(pad.l + pw, y85);
      ctx.stroke();
      ctx.restore();

      const drawSeries = (key, color, width) => {
        ctx.beginPath();
        sweep.forEach((pt, idx) => {
          const x = pad.l + (pw * idx) / (sweep.length - 1);
          const y = pad.t + ph * (1 - clamp((pt[key] - 50) / 185, 0, 1));
          if (idx === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = color;
        ctx.lineWidth = width;
        ctx.stroke();
      };

      drawSeries('uniform_t_mem_c', '#e06469', 2.0);
      drawSeries('coupled_t_mem_c', '#53c7e0', 2.5);

      // Highlight actively selected tier column
      const activeIdx = sweep.findIndex((s) => s.n_tiers === state.tiers);
      if (activeIdx >= 0) {
        const row = sweep[activeIdx];
        const x = pad.l + (pw * activeIdx) / (sweep.length - 1);
        const yU = pad.t + ph * (1 - clamp((row.uniform_t_mem_c - 50) / 185, 0, 1));
        const yC = pad.t + ph * (1 - clamp((row.coupled_t_mem_c - 50) / 185, 0, 1));
        ctx.strokeStyle = 'rgba(212,155,84,0.4)';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(x, pad.t);
        ctx.lineTo(x, pad.t + ph);
        ctx.stroke();

        ctx.fillStyle = '#e06469';
        ctx.beginPath();
        ctx.arc(x, yU, 4, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#53c7e0';
        ctx.beginPath();
        ctx.arc(x, yC, 4.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.font = '500 9.5px ui-monospace, monospace';
        ctx.fillStyle = light ? '#191815' : '#ece7dd';
        ctx.fillText(
          `${row.n_tiers}-Hi: ${row.coupled_t_mem_c.toFixed(1)}°C vs ${row.uniform_t_mem_c.toFixed(1)}°C`,
          pad.l + 4,
          pad.t + 14
        );
      }

      ctx.font = '600 10.5px ui-sans-serif, sans-serif';
      ctx.fillStyle = light ? '#191815' : '#ece7dd';
      ctx.fillText(
        w < 360 ? 'Stacking Wall (8-Hi → 32-Hi)' : 'Stacking Wall Sweep (8-Hi → 32-Hi HBM/NAND)',
        pad.l,
        17
      );
    }

    let lastTs = performance.now();
    let rafId = 0;

    function renderFrame(ts, once = false) {
      const dt = once ? 0 : Math.min(0.05, (ts - lastTs) / 1000);
      lastTs = ts;

      if (state.autoOrbit) state.targetYaw += dt * 0.22;
      state.yaw = lerp(state.yaw, state.targetYaw, 0.14);
      state.pitch = lerp(state.pitch, state.targetPitch, 0.14);
      state.explodeVal = lerp(state.explodeVal, state.targetExplode, 0.12);

      const rect = stageCanvas.getBoundingClientRect();
      const w = Math.max(320, rect.width || 720);
      const h = Math.max(320, Math.min(480, Math.round(w * 0.62)));
      const ctx = sizeCanvas(stageCanvas, w, h);
      const light = isLightTheme();

      ctx.fillStyle = light ? '#f4efe6' : '#030305';
      ctx.fillRect(0, 0, w, h);

      const fields = (data.pareto && data.pareto.fields_20x20) || makeFallbackFields();
      const sweepRow = getSweepRow();
      const ex = state.explodeVal;
      const isUniform = state.mode === 'uniform';
      const heatScale = (isUniform ? sweepRow.uniform_t_mem_c : sweepRow.coupled_t_mem_c) / (isUniform ? 156.2 : 71.8);

      const proj = createProjector(
        w * 0.41,
        h * 0.56,
        Math.min(w, h) * 0.34,
        state.yaw,
        state.pitch
      );

      // Compute Z-stack heights cleanly based on explodeVal & selected N-Hi tier
      const zFluid = -0.58 * ex - 0.18;
      const zLogic = -0.1 * ex - 0.06;
      const zTsvBase = zLogic + 0.04;
      const zTsvTop = 0.26 * ex + 0.04;
      const numVisualSlices = Math.max(2, Math.round(state.tiers / 4)); // 2..8 ribs representing 8-Hi..32-Hi

      // 1. Porous Cold-Plate Coolant / Permeability Plane
      if (state.mode === 'porosity') {
        drawThermalSlab(
          ctx,
          proj,
          fields.eps_coupled,
          zFluid,
          0.075,
          (eps) => porosityColor(eps, 0.94),
          { res: 16, edgeAlpha: 0.2 }
        );
      } else {
        const baseFluidField = fields.t_f_coupled_c;
        drawThermalSlab(
          ctx,
          proj,
          baseFluidField,
          zFluid,
          0.07,
          (t) =>
            isUniform
              ? thermalColor((t * 1.35 - 30) / 85, 0.9)
              : coolantColor((t - 30) / 34, 0.92),
          { res: 16, edgeAlpha: 0.16 }
        );
      }

      // Live Fluid Advection Streamlines inside Cold Plate
      const uField = isUniform ? fields.u_uniform_ms : fields.u_coupled_ms;
      const vField = fields.v_coupled_ms;
      stepAndDrawTracers(
        ctx,
        proj,
        uField,
        vField,
        fields.t_f_coupled_c,
        zFluid + 0.012,
        tracers,
        dt
      );

      // 2. Base CMOS Logic Compute Die
      const logicGrid = isUniform ? fields.t_logic_uniform_c : fields.t_logic_coupled_c;
      drawThermalSlab(
        ctx,
        proj,
        logicGrid,
        zLogic,
        0.045,
        (t) => thermalColor((t * lerp(1, heatScale, 0.4) - 32) / 110, 0.94),
        { res: 16, edgeAlpha: 0.18, outline: 'rgba(212,155,84,0.55)' }
      );

      // 3. Inter-Tier Copper TSV Thermal Highways (enhanced visibility in 'tsv' mode)
      const phiGrid =
        state.mode === 'uniform'
          ? fields.phi_coupled.map((row) => row.map(() => 0.12))
          : fields.phi_coupled;
      drawTsvPillars(
        ctx,
        proj,
        phiGrid,
        zTsvBase,
        zTsvTop,
        ts * (state.mode === 'tsv' ? 0.0024 : 0.001)
      );

      // 4. Stacked 3D Memory / Storage Dies (scales visually from 8-Hi -> 32-Hi!)
      const memGrid = isUniform ? fields.t_mem_uniform_c : fields.t_mem_coupled_c;
      const tierStep = (0.042 + 0.04 * ex) * (6 / Math.max(4, numVisualSlices));
      for (let s = 0; s < numVisualSlices; s++) {
        const zTier = zTsvTop + 0.03 + s * tierStep;
        const tierFrac = (s + 1) / numVisualSlices;
        const isTop = s === numVisualSlices - 1;
        if (state.mode === 'tsv' && isTop) {
          drawThermalSlab(
            ctx,
            proj,
            fields.phi_coupled,
            zTier,
            0.028,
            (phi) => tsvColor(phi, 0.95),
            { res: 16, edgeAlpha: 0.22 }
          );
        } else if (isTop || s % 2 === 0) {
          drawThermalSlab(
            ctx,
            proj,
            memGrid,
            zTier,
            isTop ? 0.038 : 0.022,
            (t) => {
              const effT = 30 + (t * heatScale - 30) * (0.72 + 0.28 * tierFrac);
              return thermalColor((effT - 30) / (isUniform ? 128 : 58), isTop ? 0.96 : 0.8);
            },
            {
              res: isTop ? 16 : 8,
              edgeAlpha: isTop ? 0.22 : 0.08,
              outline: isUniform ? 'rgba(239,107,107,0.65)' : 'rgba(240,180,104,0.55)',
            }
          );
        }
      }

      // Clean Callout Labels on Right Margin (Desktop / Wide Stages)
      if (w >= 460 && state.view !== 'top') {
        const zTopMem = zTsvTop + 0.03 + (numVisualSlices - 1) * tierStep;
        const tMemActual = isUniform ? sweepRow.uniform_t_mem_c : sweepRow.coupled_t_mem_c;
        drawLayerLabel(
          ctx,
          proj,
          -0.1,
          zTopMem,
          `${state.tiers}-Hi HBM/NAND Stack`,
          `Peak ${tMemActual.toFixed(1)} °C`,
          isUniform ? '#ef6b6b' : '#f0b468'
        );
        drawLayerLabel(
          ctx,
          proj,
          0.15,
          (zTsvBase + zTsvTop) * 0.5,
          'Copper TSV Array',
          isUniform ? 'Uniform φ=12%' : 'φ_TSV 5–34%',
          '#d49b54'
        );
        drawLayerLabel(
          ctx,
          proj,
          0.35,
          zLogic,
          'CMOS Compute Die',
          `1.60 kW + Leakage`,
          '#e09250'
        );
        drawLayerLabel(
          ctx,
          proj,
          0.55,
          zFluid,
          state.mode === 'porosity' ? 'Carved Porosity ε(x,y)' : 'Microchannel Coolant',
          `30 °C Inlet · 18.5 kPa`,
          '#53c7e0'
        );
      }

      // Draw trajectory & stacking curve alongside frame
      drawTrajectoryChart(ts * 0.001);
      drawScaleChart();

      if (!once) {
        rafId = requestAnimationFrame(renderFrame);
      }
    }

    fetchDcData().then((d) => {
      if (d && d.pareto && d.pareto.fields_20x20) {
        data = d;
        updateKPIs();
        if (!rafId) renderFrame(performance.now(), true);
      }
    });
    updateKPIs();
    renderFrame(performance.now(), true);

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            if (!rafId) {
              lastTs = performance.now();
              rafId = requestAnimationFrame(renderFrame);
            }
          } else if (rafId) {
            cancelAnimationFrame(rafId);
            rafId = 0;
          }
        });
      },
      { threshold: 0.05 }
    );
    observer.observe(root);
  }

  // =========================================================================
  // 3. ZERO-KNOWLEDGE ENCRYPTED DATACENTER REPRODUCIBLES VAULT
  // =========================================================================
  function initDatacenterVault(root) {
    if (!root) return;
    const form = root.querySelector('[data-dc-vault-form]');
    const pwInput = root.querySelector('input[type="password"]');
    const statusEl = root.querySelector('[data-dc-vault-status]');
    const unlockedWrap = root.querySelector('[data-dc-vault-unlocked]');
    const metaEl = root.querySelector('[data-dc-vault-meta]');
    const gridEl = root.querySelector('[data-dc-vault-grid]');
    const codeWrap = root.querySelector('[data-dc-vault-codebox]');
    const codeTitle = root.querySelector('[data-dc-vault-code-name]');
    const codePre = root.querySelector('[data-dc-vault-code-pre]');
    const lockBtn = root.querySelector('[data-dc-vault-lock]');
    if (!form || !pwInput) return;

    let urls = [];
    const wipe = () => {
      urls.forEach((u) => URL.revokeObjectURL(u));
      urls = [];
    };

    lockBtn?.addEventListener('click', () => {
      wipe();
      gridEl?.replaceChildren();
      if (codePre) codePre.textContent = '';
      if (codeWrap) codeWrap.hidden = true;
      if (unlockedWrap) unlockedWrap.hidden = true;
      form.hidden = false;
      pwInput.value = '';
      if (statusEl) statusEl.textContent = 'Source archive locked and decrypted buffers cleared.';
    });

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const pw = pwInput.value;
      if (!pw || pw.length < 10) {
        if (statusEl) statusEl.textContent = 'Use a password >= 10 chars.';
        return;
      }
      if (statusEl) statusEl.textContent = 'Decrypting AES-256-GCM source archive in local browser memory…';
      try {
        const resp = await fetch(ASSET_ROOT + 'assets/private/datacenter_reproducibles.bin', { cache: 'no-store' });
        if (!resp.ok) {
          if (statusEl) {
            statusEl.textContent =
              resp.status === 404
                ? 'Encrypted DiffCool-3D bundle is not published on this host yet.'
                : `Fetch error (HTTP ${resp.status}).`;
          }
          return;
        }
        const buf = await resp.arrayBuffer();
        const matKey = await crypto.subtle.importKey(
          'raw',
          new TextEncoder().encode(pw),
          'PBKDF2',
          false,
          ['deriveKey']
        );
        const key = await crypto.subtle.deriveKey(
          { name: 'PBKDF2', salt: buf.slice(0, 16), iterations: 310000, hash: 'SHA-256' },
          matKey,
          { name: 'AES-GCM', length: 256 },
          false,
          ['decrypt']
        );
        const plain = await crypto.subtle.decrypt(
          { name: 'AES-GCM', iv: buf.slice(16, 28) },
          key,
          buf.slice(28)
        );
        const payload = await new Response(
          new Blob([plain]).stream().pipeThrough(new DecompressionStream('gzip'))
        ).json();

        wipe();
        pwInput.value = '';
        gridEl?.replaceChildren();
        for (const f of payload.files || []) {
          let blob;
          if (f.isText) {
            blob = new Blob([f.content], { type: f.mime });
          } else {
            const bin = atob(f.content);
            const bytes = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
            blob = new Blob([bytes], { type: f.mime });
          }
          const url = URL.createObjectURL(blob);
          urls.push(url);
          const card = document.createElement('article');
          card.className = 'qc-vault-item';
          const top = document.createElement('div');
          const kEl = document.createElement('span');
          kEl.className = 'qc-vault-item-k';
          kEl.textContent = `${f.kind} · ${(f.sizeBytes / 1024).toFixed(1)} KB`;
          const h4 = document.createElement('h4');
          h4.textContent = f.name;
          const p = document.createElement('p');
          p.textContent = f.desc || '';
          const hsh = document.createElement('div');
          hsh.className = 'qc-vault-hash';
          hsh.textContent = `sha256: ${(f.sha256 || '').slice(0, 16)}…`;
          top.append(kEl, h4, p, hsh);

          const btns = document.createElement('div');
          btns.className = 'qc-vault-btns';
          const dl = document.createElement('a');
          dl.className = 'qc-chip';
          dl.href = url;
          dl.download = f.name;
          dl.textContent = 'Download';
          btns.appendChild(dl);
          if (f.isText) {
            const vb = document.createElement('button');
            vb.type = 'button';
            vb.className = 'qc-chip';
            vb.textContent = 'Inspect Source';
            vb.addEventListener('click', () => {
              if (codeTitle) codeTitle.textContent = f.name;
              if (codePre) codePre.textContent = f.content;
              if (codeWrap) codeWrap.hidden = false;
            });
            btns.appendChild(vb);
          }
          card.append(top, btns);
          gridEl?.appendChild(card);
        }
        if (metaEl) metaEl.textContent = `Unlocked ${(payload.files || []).length} DiffCool-3D artifacts locally`;
        if (statusEl) statusEl.textContent = '';
        form.hidden = true;
        if (unlockedWrap) unlockedWrap.hidden = false;
      } catch {
        if (statusEl) statusEl.textContent = 'Incorrect password — AES-GCM decryption rejected.';
      }
    });
  }

  function initLabFilter(root) {
    if (!root) return;
    const btns = root.querySelectorAll('[data-lab-filter]');
    const cards = root.querySelectorAll('[data-lab-domain]');
    const countEl = root.querySelector('[data-lab-count]');
    if (!btns.length || !cards.length) return;

    const applyFilter = (domain) => {
      let visible = 0;
      cards.forEach((card) => {
        const show = domain === 'all' || card.dataset.labDomain === domain;
        card.hidden = !show;
        card.style.display = show ? '' : 'none';
        if (show) visible += 1;
      });
      btns.forEach((b) =>
        b.setAttribute('aria-pressed', String(b.dataset.labFilter === domain))
      );
      if (countEl) {
        countEl.textContent =
          domain === 'all'
            ? `Showing ${visible} Active Modules · Continuously Expanded`
            : `Showing ${visible} Module${visible === 1 ? '' : 's'} in Selected Domain`;
      }
    };

    btns.forEach((b) => {
      b.addEventListener('click', () => applyFilter(b.dataset.labFilter));
    });
  }

  function initAll() {
    document.querySelectorAll('[data-lab-programs]').forEach(initLabFilter);
    document.querySelectorAll('[data-hub-dc]').forEach(mountHubCard);
    document.querySelectorAll('[data-dc-explorer]').forEach(mountExplorer);
    document.querySelectorAll('[data-dc-vault]').forEach(initDatacenterVault);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAll);
  } else {
    initAll();
  }
})();
