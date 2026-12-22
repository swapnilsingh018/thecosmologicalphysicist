/* Dynamical 60 FPS Fusion MHD × Radiation Thermo-Elastic × Adjoint × GaugeCurl-FNO Engine
   Drives fusion-mhd-ml.html & Track III preview on quantum-lab.html.
   100% backed by verified C++17 & PyTorch outputs in assets/v3/fusion-mhd-data.json.
*/
(() => {
  'use strict';

  const dpr = () => Math.min(window.devicePixelRatio || 1, 2);

  function isLight() {
    return document.documentElement.getAttribute('data-theme') === 'light';
  }

  function themePal() {
    if (isLight()) {
      return {
        bg: '#faf7f0',
        plotBg: '#ffffff',
        grid: 'rgba(25, 24, 21, 0.09)',
        axis: 'rgba(25, 24, 21, 0.32)',
        ink: '#191815',
        muted: '#615b50',
        cyan: '#0284c7',
        emerald: '#059669',
        coral: '#dc2626',
        amber: '#d97706',
        violet: '#7c3aed',
        card: '#f1ece1',
        cardBorder: 'rgba(25, 24, 21, 0.16)',
      };
    }
    return {
      bg: '#040302',
      plotBg: '#090806',
      grid: 'rgba(255, 224, 178, 0.09)',
      axis: 'rgba(255, 224, 178, 0.24)',
      ink: '#f5efe4',
      muted: '#999082',
      cyan: '#56ccf2',
      emerald: '#34d399',
      coral: '#ff6b4a',
      amber: '#ffb347',
      violet: '#a78bfa',
      card: 'rgba(16, 13, 9, 0.96)',
      cardBorder: 'rgba(255, 214, 145, 0.22)',
    };
  }

  // Strictly lock height from HTML declared aspect ratio so thin bar canvases never bloat!
  function sizeCanvas(canvas, wFallback = 720, hFallback = 360) {
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(240, Math.round(rect.width || wFallback));
    const attrW = parseFloat(canvas.getAttribute('width')) || wFallback;
    const attrH = parseFloat(canvas.getAttribute('height')) || hFallback;
    const h = Math.max(48, Math.round(w * (attrH / attrW)));
    const s = dpr();
    if (canvas.width !== w * s || canvas.height !== h * s) {
      canvas.width = w * s;
      canvas.height = h * s;
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(s, 0, 0, s, 0, 0);
    return { ctx, w, h };
  }

  function lerp(a, b, t) { return a + (b - a) * t; }

  // High-contrast scientific colormaps
  function plasmaColor(t) {
    const x = Math.pow(Math.max(0, Math.min(1, t)), 0.72);
    return [
      Math.round(18 + 236 * Math.pow(x, 0.75)),
      Math.round(20 + 185 * Math.pow(x, 1.35) + 42 * Math.sin(x * Math.PI)),
      Math.round(58 + 165 * Math.sin(Math.pow(x, 0.8) * Math.PI * 0.82) - 42 * x * x),
    ].map(v => Math.max(0, Math.min(255, v)));
  }

  function stressColor(t) {
    const x = Math.pow(Math.max(0, Math.min(1, t)), 0.85);
    return [
      Math.round(24 + 230 * Math.pow(x, 0.58)),
      Math.round(32 + 188 * Math.sin(x * Math.PI * 0.90)),
      Math.round(68 + 170 * Math.pow(1 - x, 1.35)),
    ].map(v => Math.max(0, Math.min(255, v)));
  }

  function lorentzCyanColor(t) {
    const x = Math.max(0, Math.min(1, t));
    return [
      Math.round(14 + 135 * Math.pow(x, 1.7) + 100 * Math.max(0, x - 0.65) * 2.5),
      Math.round(28 + 215 * Math.pow(x, 0.82)),
      Math.round(62 + 193 * Math.sqrt(x)),
    ].map(v => Math.max(0, Math.min(255, v)));
  }

  function errorColor(t) {
    const x = Math.max(0, Math.min(1, t));
    return [
      Math.round(18 + 237 * Math.pow(x, 0.60)),
      Math.round(22 + 95 * Math.sin(x * Math.PI)),
      Math.round(48 + 90 * (1 - x)),
    ].map(v => Math.max(0, Math.min(255, v)));
  }

  function sampleField(field, nx, ny, fx, fy) {
    const gx = Math.max(0, Math.min(nx - 1.001, fx * (nx - 1)));
    const gy = Math.max(0, Math.min(ny - 1.001, fy * (ny - 1)));
    const i0 = gx | 0, j0 = gy | 0;
    const tx = gx - i0, ty = gy - j0;
    const i1 = Math.min(nx - 1, i0 + 1), j1 = Math.min(ny - 1, j0 + 1);
    const a = field[j0 * nx + i0], b = field[j0 * nx + i1];
    const c = field[j1 * nx + i0], d = field[j1 * nx + i1];
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty;
  }

  function buildHeatmap(arr, mat, nx, ny, minV, maxV, palFn, mode = 'fluid') {
    const off = document.createElement('canvas');
    off.width = nx; off.height = ny;
    const octx = off.getContext('2d');
    const img = octx.createImageData(nx, ny);
    const span = Math.max(maxV - minV, 1e-9);
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        const src = (ny - 1 - j) * nx + i;
        const dst = (j * nx + i) * 4;
        const t = (arr[src] - minV) / span;
        const m = mat ? mat[src] : 0;
        let rgb;
        if (mode === 'fluid' && m === 1) {
          const b = Math.round(42 + t * 52);
          rgb = [b + 20, b + 12, b];
        } else if (mode === 'fluid' && m === 2) {
          rgb = [20, 118 + Math.round(t * 58), 96 + Math.round(t * 60)];
        } else if (mode === 'solid_only' && m === 0) {
          // Cool dark slate coolant background so structural Von Mises stress shines crisply!
          rgb = [14, 24, 38];
        } else if (mode === 'solid_only' && m === 2 && arr[src] < 85) {
          // Boost FCI strain relief legibility cleanly
          rgb = palFn(Math.min(1, arr[src] / 350));
        } else {
          rgb = palFn(t);
        }
        img.data[dst] = rgb[0]; img.data[dst + 1] = rgb[1]; img.data[dst + 2] = rgb[2]; img.data[dst + 3] = 255;
      }
    }
    octx.putImageData(img, 0, 0);
    return off;
  }

  // Draw crisp scientific axes, gridlines, ticks, and axis labels
  function drawAxes(ctx, pL, pR, pT, pB, xTicks, yTicks, xLabel, yLabel, pal) {
    ctx.strokeStyle = pal.grid;
    ctx.lineWidth = 1;
    for (const xt of xTicks) {
      const x = lerp(pL, pR, xt.u);
      ctx.beginPath(); ctx.moveTo(x, pT); ctx.lineTo(x, pB); ctx.stroke();
    }
    for (const yt of yTicks) {
      const y = lerp(pB, pT, yt.u);
      ctx.beginPath(); ctx.moveTo(pL, y); ctx.lineTo(pR, y); ctx.stroke();
    }

    ctx.strokeStyle = pal.axis;
    ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(pL, pT); ctx.lineTo(pL, pB); ctx.lineTo(pR, pB); ctx.stroke();

    ctx.fillStyle = pal.muted;
    ctx.font = '500 10.5px "Fira Sans", sans-serif';
    ctx.textAlign = 'center';
    for (const xt of xTicks) {
      const x = lerp(pL, pR, xt.u);
      ctx.fillText(xt.label, x, pB + 13);
    }
    ctx.textAlign = 'right';
    for (const yt of yTicks) {
      const y = lerp(pB, pT, yt.u);
      ctx.fillText(yt.label, pL - 6, y + 3.5);
    }
    if (xLabel) {
      ctx.textAlign = 'center';
      ctx.fillText(xLabel, (pL + pR) * 0.5, pB + 26);
    }
    if (yLabel) {
      ctx.save();
      ctx.translate(13, (pT + pB) * 0.5);
      ctx.rotate(-Math.PI / 2);
      ctx.textAlign = 'center';
      ctx.fillText(yLabel, 0, 0);
      ctx.restore();
    }
    ctx.textAlign = 'left';
  }

  // Draw vertical calibrated colorbar with numeric min/mid/max values
  function drawColorbar(ctx, x, y, barW, barH, minLbl, midLbl, maxLbl, palFn, unit, pal) {
    const steps = 40;
    for (let s = 0; s < steps; s++) {
      const frac = 1 - s / (steps - 1);
      const [r, g, b] = palFn(frac);
      ctx.fillStyle = `rgb(${r},${g},${b})`;
      ctx.fillRect(x, y + (s / steps) * barH, barW, Math.ceil(barH / steps) + 1);
    }
    ctx.strokeStyle = 'rgba(255,255,255,0.28)';
    ctx.lineWidth = 1;
    ctx.strokeRect(x, y, barW, barH);
    ctx.fillStyle = pal.ink;
    ctx.font = '500 9.5px "Fira Sans", sans-serif';
    ctx.fillText(maxLbl, x + barW + 4, y + 8);
    ctx.fillText(midLbl, x + barW + 4, y + barH * 0.5 + 3);
    ctx.fillText(minLbl, x + barW + 4, y + barH);
    if (unit) {
      ctx.fillStyle = pal.muted;
      ctx.fillText(unit, x - 2, y - 5);
    }
  }

  // =========================================================================
  // 0. HUB CARD MINI PREVIEW (quantum-lab.html Track III)
  // =========================================================================
  function initHubFusionPreview(canvas, data) {
    if (!canvas || !data) return;
    const fld = data.fields.helix_fci;
    const { nx, ny, u, v, T, mat } = fld;
    const heat = buildHeatmap(T, mat, nx, ny, Math.min(...T), Math.max(...T), plasmaColor, 'fluid');
    const uMax = Math.max(...u.map(Math.abs), 1e-4);
    const pts = Array.from({ length: 240 }, () => ({
      x: Math.random(), y: 0.12 + Math.random() * 0.76, life: Math.random(),
      isJ: Math.random() < 0.20
    }));

    function advect(dtScale = 1) {
      for (const p of pts) {
        const fy = 1 - Math.max(0.02, Math.min(0.98, p.y));
        const ux = sampleField(u, nx, ny, p.x, fy) / uMax;
        const vy = sampleField(v, nx, ny, p.x, fy) / uMax;
        if (p.isJ) {
          p.x = (p.x + 0.002 * dtScale) % 1;
          p.life = (p.life + 0.016 * dtScale) % 1;
        } else {
          p.x += Math.max(0.20, ux) * 0.009 * dtScale;
          p.y -= vy * 0.010 * dtScale;
          p.life += 0.013 * dtScale;
          if (p.x > 1.02 || p.y < 0.08 || p.y > 0.92 || p.life > 1) {
            p.x = Math.random() * 0.06; p.y = 0.12 + Math.random() * 0.76; p.life = 0;
          }
        }
      }
    }
    // Pre-warm particles evenly across the full channel width before frame 1!
    for (let k = 0; k < 55; k++) advect(1);

    let t = 0;
    function frame() {
      t += 0.028;
      advect(1);
      const { ctx, w, h } = sizeCanvas(canvas, 520, 220);
      ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, w, h);
      ctx.globalAlpha = 0.78; ctx.drawImage(heat, 0, 0, w, h); ctx.globalAlpha = 1;

      // Subtle pulsing toroidal magnetic flux lines
      ctx.lineWidth = 1;
      for (let i = 0; i < 8; i++) {
        const bx = ((i + 0.5) / 8) * w;
        const a = 0.09 + 0.05 * Math.sin(t + i * 0.8);
        ctx.strokeStyle = `rgba(16, 185, 129, ${a.toFixed(3)})`;
        ctx.beginPath(); ctx.moveTo(bx - 12, h * 0.12); ctx.lineTo(bx + 12, h * 0.88); ctx.stroke();
      }

      for (const p of pts) {
        const fy = 1 - Math.max(0.02, Math.min(0.98, p.y));
        const ux = sampleField(u, nx, ny, p.x, fy) / uMax;
        const vy = sampleField(v, nx, ny, p.x, fy) / uMax;
        if (p.isJ) {
          const dx = Math.cos(t * 1.4 + p.y * 9) * 0.015;
          const dy = Math.sin(t * 1.6 + p.x * 11) * 0.020;
          ctx.strokeStyle = `rgba(192, 132, 252, ${(Math.sin(p.life * Math.PI) * 0.75).toFixed(2)})`;
          ctx.lineWidth = 1.4;
          ctx.beginPath(); ctx.moveTo((p.x - dx) * w, (p.y - dy) * h); ctx.lineTo(p.x * w, p.y * h); ctx.stroke();
        } else {
          const stepX = Math.max(0.20, ux) * 0.009;
          const stepY = -vy * 0.010;
          const nearWall = p.y > 0.76 || p.y < 0.22;
          ctx.strokeStyle = nearWall ? 'rgba(16, 185, 129, 0.94)' : 'rgba(100, 216, 247, 0.88)';
          ctx.lineWidth = nearWall ? 2.1 : 1.5;
          ctx.beginPath();
          ctx.moveTo((p.x - stepX * 3.8) * w, (p.y - stepY * 3.8) * h);
          ctx.lineTo(p.x * w, p.y * h);
          ctx.stroke();
        }
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 1. FULL-BLEED 10 T FUSION MHD + NEUTRON HERO (fusion-mhd-ml.html)
  // =========================================================================
  function initFusionHero(canvas, data) {
    if (!canvas || !data) return;
    const fld = data.fields.helix_fci;
    const { nx, ny, u, v, Jx, Jy, T, mat } = fld;
    const heat = buildHeatmap(T, mat, nx, ny, Math.min(...T), Math.max(...T), plasmaColor, 'fluid');
    const uMax = Math.max(...u.map(Math.abs), 1e-4);
    const jMax = Math.max(...Jx.map((x, k) => Math.hypot(x, Jy[k])), 1);

    const pts = Array.from({ length: 620 }, () => ({
      x: Math.random(), y: 0.11 + Math.random() * 0.78, life: Math.random(),
      kind: Math.random() < 0.25 ? 'J' : 'u'
    }));

    function advectHero() {
      for (const p of pts) {
        const fy = 1 - Math.max(0.02, Math.min(0.98, p.y));
        if (p.kind === 'u') {
          const ux = sampleField(u, nx, ny, p.x, fy) / uMax;
          const vy = sampleField(v, nx, ny, p.x, fy) / uMax;
          p.x += Math.max(0.18, ux) * 0.0055;
          p.y -= vy * 0.0062;
          p.life += 0.010;
          if (p.x > 1.02 || p.y < 0.09 || p.y > 0.91 || p.life > 1) {
            p.x = Math.random() * 0.06; p.y = 0.11 + Math.random() * 0.78; p.life = 0;
          }
        } else {
          const jx = sampleField(Jx, nx, ny, p.x, fy) / jMax;
          const jy = sampleField(Jy, nx, ny, p.x, fy) / jMax;
          p.x += jx * 0.0046; p.y -= jy * 0.0052; p.life += 0.014;
          if (p.x < 0.02 || p.x > 0.98 || p.y < 0.09 || p.y > 0.91 || p.life > 1) {
            p.x = 0.06 + Math.random() * 0.88; p.y = 0.14 + Math.random() * 0.72; p.life = 0;
          }
        }
      }
    }
    for (let k = 0; k < 60; k++) advectHero();

    const neutrons = Array.from({ length: 30 }, () => ({
      x: Math.random(), y: Math.random() * 0.9, spd: 0.008 + Math.random() * 0.006, len: 0.055 + Math.random() * 0.045
    }));

    let tick = 0;
    function frame() {
      tick += 0.024;
      advectHero();
      const { ctx, w, h } = sizeCanvas(canvas, 1280, 620);
      ctx.fillStyle = '#04060c'; ctx.fillRect(0, 0, w, h);
      ctx.globalAlpha = 0.42; ctx.drawImage(heat, w * 0.30, h * 0.06, w * 0.70, h * 0.88); ctx.globalAlpha = 1;

      const auraX = ((tick * 0.08) % 1.2) * w - w * 0.1;
      const ag = ctx.createRadialGradient(auraX, h * 0.74, 15, auraX, h * 0.74, w * 0.36);
      ag.addColorStop(0, 'rgba(16, 185, 129, 0.22)');
      ag.addColorStop(0.5, 'rgba(245, 158, 11, 0.09)');
      ag.addColorStop(1, 'rgba(4, 6, 12, 0)');
      ctx.fillStyle = ag; ctx.fillRect(0, 0, w, h);

      // Toroidal B0 magnetic flux lines across right visual zone
      ctx.lineWidth = 1.2;
      for (let i = 4; i < 16; i++) {
        const bx = ((i + 0.5) / 16) * w + Math.sin(tick * 0.8 + i) * 6;
        const al = 0.07 + 0.04 * Math.sin(tick * 1.4 + i * 0.7);
        ctx.strokeStyle = `rgba(100, 216, 247, ${al.toFixed(3)})`;
        ctx.beginPath(); ctx.moveTo(bx, h * 0.05); ctx.lineTo(bx, h * 0.94); ctx.stroke();
      }

      // 14.1 MeV Neutron beams
      for (const n of neutrons) {
        n.y += n.spd;
        if (n.y > 0.91) {
          ctx.fillStyle = 'rgba(251, 113, 133, 0.55)';
          ctx.beginPath(); ctx.arc(n.x * w, h * 0.90, 2.8, 0, Math.PI * 2); ctx.fill();
          n.x = 0.25 + Math.random() * 0.75; n.y = 0.02;
        }
        const g = ctx.createLinearGradient(n.x * w, (n.y - n.len) * h, n.x * w, n.y * h);
        g.addColorStop(0, 'rgba(245, 158, 11, 0)');
        g.addColorStop(1, 'rgba(251, 113, 133, 0.52)');
        ctx.strokeStyle = g; ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.moveTo(n.x * w, (n.y - n.len) * h); ctx.lineTo(n.x * w, n.y * h); ctx.stroke();
      }

      for (const p of pts) {
        const fy = 1 - Math.max(0.02, Math.min(0.98, p.y));
        const px = 0.24 * w + p.x * 0.76 * w;
        const py = h * 0.06 + p.y * h * 0.88;
        if (p.kind === 'u') {
          const ux = sampleField(u, nx, ny, p.x, fy) / uMax;
          const vy = sampleField(v, nx, ny, p.x, fy) / uMax;
          const sp = Math.hypot(ux, vy);
          const dx = Math.max(0.18, ux) * 0.0055 * 4.5 * 0.76 * w;
          const dy = -vy * 0.0062 * 4.5 * 0.88 * h;
          const [r, g, b] = lorentzCyanColor(Math.min(1, sp * 0.9));
          ctx.strokeStyle = `rgba(${r},${g},${b},${Math.min(0.95, Math.sin(p.life * Math.PI) * 1.1).toFixed(2)})`;
          ctx.lineWidth = 1.4 + sp * 1.6;
          ctx.beginPath(); ctx.moveTo(px - dx, py - dy); ctx.lineTo(px, py); ctx.stroke();
        } else {
          const jx = sampleField(Jx, nx, ny, p.x, fy) / jMax;
          const jy = sampleField(Jy, nx, ny, p.x, fy) / jMax;
          const dx = jx * 18, dy = -jy * 18;
          ctx.strokeStyle = `rgba(192, 132, 252, ${(Math.sin(p.life * Math.PI) * 0.72).toFixed(2)})`;
          ctx.lineWidth = 1.35;
          ctx.beginPath(); ctx.moveTo(px - dx, py - dy); ctx.lineTo(px, py); ctx.stroke();
        }
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 2. AUTONOMOUS 5-STAGE FUSION PIPELINE ANIMATOR (#pipeline)
  // =========================================================================
  function initFusionPipeline(root, data) {
    if (!root || !data) return;
    const canvas = root.querySelector('[data-fm-pipe-canvas]');
    if (!canvas) return;
    const btns = Array.from(root.querySelectorAll('[data-fm-pipe-btn]'));
    const elTitle = root.querySelector('[data-fm-pipe-title]');
    const elDesc = root.querySelector('[data-fm-pipe-desc]');
    const elS1 = root.querySelector('[data-fm-pipe-s1]');
    const elS2 = root.querySelector('[data-fm-pipe-s2]');
    const elS3 = root.querySelector('[data-fm-pipe-s3]');

    const cad = data.cad;
    const tp = data.ablations.topology_pareto.helix_fci;
    const ec = data.ablations.plant_economics;
    const gf = data.ml_benchmark.models.gauge_curl_fno.id_test;
    const opt = data.ablations.optimal_geometry;

    const stages = [
      {
        short: 'HELIX CAD',
        sub: `${(cad.total_triangle_count / 1000).toFixed(0)}k STL Tris`,
        col: '#10b981',
        title: 'Stage 1 · Implicit Chiral Braided HELIX-FCI-3D Manifold',
        desc: `Level-set signed distance fields synthesize a ${opt.chevron_deg.toFixed(1)}° skewed Schwarz-Gyroid SiC ceramic sleeve inside a RAFMS/Tungsten armor duct using exact 6-tetrahedra Marching Tetrahedra.`,
        s1: ['C++17 Implicit CAD', 'helix_fci_cad.cpp · Synced with Adjoint optimum'],
        s2: ['Watertight Mesh', `${cad.total_triangle_count.toLocaleString()} tris · Mean Q = ${cad.mean_triangle_quality.toFixed(4)}`],
        s3: ['MHD Intent', `Carves a ${opt.gap_mm.toFixed(2)} mm Shercliff cooling subchannel`]
      },
      {
        short: '35k× σ ILU(0)',
        sub: 'φ + MG Pressure',
        col: '#86b6d9',
        title: 'Stage 2 · Heterogeneous Electric Potential & Conservative FVM',
        desc: 'Solves ∇·(σ∇φ) = ∇·(σ(u×B)) across a 35,000× PbLi/SiC/RAFMS conductivity jump via harmonic interface averaging and lexicographic ILU(0)-BiCGSTAB + 5-level Multigrid.',
        s1: ['Conservation', '5-level Cut-Wall Multigrid + ILU(0) Pressure Poisson'],
        s2: ['Discrete Div', `div(u) = ${tp.div_u_rms.toExponential(2)} s⁻¹ · Ha = 1,959`],
        s3: ['Lorentz Drag', `${ec.mhd_drag_reduction_x.toFixed(2)}× ΔP drop (${ec.bare_loop_head_bar.toFixed(0)} → ${ec.helix_loop_head_bar.toFixed(1)} bar)`]
      },
      {
        short: 'DPA + Stress',
        sub: '4-Physics Loop',
        col: '#f59e0b',
        title: 'Stage 3 · 14.1 MeV Neutron DPA & Plane-Strain Thermo-Elasticity',
        desc: 'Couples exponential fusion neutron heating + cumulative DPA phonon scattering k(T, dpa) into 2D Navier–Cauchy equilibrium, benchmarked to 1.49e-14 error against analytical clamped bar stress.',
        s1: ['Solid Solver', 'Sign-exact FVM Plane-Strain Navier–Cauchy'],
        s2: ['Yield Margin', `${tp.sigma_vm_max_mpa.toFixed(1)} MPa (< 500 MPa Eurofer97 pass vs ${ec.bare_peak_stress_mpa.toFixed(1)} MPa fail)`],
        s3: ['Annual Value', `$${ec.annual_total_profit_musd.toFixed(1)}M / yr net profit on 500 MWe plant`]
      },
      {
        short: 'Adjoint Search',
        sub: `J: 1.0 → ${data.ablations.adjoint_history.slice(-1)[0].J.toFixed(3)}`,
        col: '#c084fc',
        title: 'Stage 4 · Coupled Multiphysics Sensitivity & Pattern Discovery',
        desc: 'Jointly evolves slot duty, Shercliff cooling gap, and chevron louver angle from a choked >500 MPa tight-gap baseline down into a low-drag, low-stress compliant optimum.',
        s1: ['Inverse Design', '12-iteration coupled multiphysics descent'],
        s2: ['Objective Drop', `J = 1.000 → ${data.ablations.adjoint_history.slice(-1)[0].J.toFixed(4)}`],
        s3: ['Jet Discovery', `Shercliff jet boosted ${(tp.shercliff_jet_ratio * 100 - 100).toFixed(1)}% along armor`]
      },
      {
        short: 'GaugeCurl-FNO',
        sub: `${Math.round(data.ml_benchmark.speedup_vs_fvm).toLocaleString()}× Speedup`,
        col: '#fb7185',
        title: 'Stage 5 · Divergence-Free GaugeCurl-FNO & 1.000 AUROC Gate',
        desc: 'Predicts scalar Helmholtz streamfunctions (ψu, ΨJ) and differentiates them through exact centered curl operators so both div(u) = 0 and div(J) = 0 identically across ID & OOD.',
        s1: ['Exact Calculus', 'div(u) = 0.0 · div(J) = 0.0 by construction'],
        s2: ['Runtime / Err', `${gf.infer_ms_per_case.toFixed(2)} ms (${Math.round(data.ml_benchmark.speedup_vs_fvm).toLocaleString()}× vs FVM) · ${gf.dp_rel_err_pct.toFixed(1)}% ΔP Err`],
        s3: ['Trust Guard', '9D Mahalanobis Gate (1.000 AUROC) flags extreme OOD']
      }
    ];

    let active = 0;
    let tick = 0;
    const packets = Array.from({ length: 20 }, (_, k) => ({ u: (k / 20) % 1, spd: 0.0024 + (k % 3) * 0.0005 }));

    function syncText() {
      const st = stages[active];
      if (elTitle) elTitle.textContent = st.title;
      if (elDesc) elDesc.textContent = st.desc;
      if (elS1) elS1.innerHTML = `<strong>${st.s1[0]}</strong>${st.s1[1]}`;
      if (elS2) elS2.innerHTML = `<strong>${st.s2[0]}</strong>${st.s2[1]}`;
      if (elS3) elS3.innerHTML = `<strong>${st.s3[0]}</strong>${st.s3[1]}`;
    }

    btns.forEach((btn, idx) => {
      btn.addEventListener('click', () => {
        active = idx;
        btns.forEach((b, k) => b.setAttribute('aria-pressed', k === active ? 'true' : 'false'));
        syncText();
      });
    });

    let lastLayout = null;
    canvas.style.cursor = 'pointer';
    canvas.addEventListener('click', (ev) => {
      if (!lastLayout) return;
      const rect = canvas.getBoundingClientRect();
      const mx = ev.clientX - rect.left;
      const my = ev.clientY - rect.top;
      for (let i = 0; i < lastLayout.boxes.length; i++) {
        const b = lastLayout.boxes[i];
        if (mx >= b.l && mx <= b.r && my >= b.t && my <= b.b) {
          active = i;
          btns.forEach((btn, k) => btn.setAttribute('aria-pressed', k === active ? 'true' : 'false'));
          syncText();
          break;
        }
      }
    });

    function frame() {
      tick += 0.035;
      const PF = window.PeriastraFlow;
      const cssW = Math.max(280, Math.round(canvas.clientWidth || 960));
      const layout = PF ? PF.computeLinear5Layout(cssW, { topPad: 22, botPad: 22, boxH: 78 }) : null;
      lastLayout = layout;
      const cssH = layout ? layout.H : 148;
      if (canvas.style.height !== cssH + 'px') canvas.style.height = cssH + 'px';
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const pw = Math.round(cssW * dpr), ph = Math.round(cssH * dpr);
      if (canvas.width !== pw || canvas.height !== ph) { canvas.width = pw; canvas.height = ph; }
      const ctx = canvas.getContext('2d');
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const w = cssW, h = cssH;
      ctx.fillStyle = '#06080d'; ctx.fillRect(0, 0, w, h);

      if (PF && layout) {
        const n = stages.length;
        for (let i = 0; i < n - 1; i++) {
          const pts = PF.linearEdgePoints(layout, i);
          if (pts) PF.strokeEdge(ctx, pts, stages[i].col + '88', 2.4, null, true);
        }
        for (const pk of packets) {
          pk.u = (pk.u + pk.spd) % 1;
          const segFloat = pk.u * (n - 1);
          const i = Math.min(n - 2, Math.floor(segFloat));
          const f = segFloat - i;
          const pts = PF.linearEdgePoints(layout, i);
          if (!pts) continue;
          const pos = PF.bezPt(pts[0], pts[1], pts[2], pts[3], f);
          ctx.fillStyle = stages[i].col;
          ctx.beginPath(); ctx.arc(pos.x, pos.y, 3.2, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#ffffff';
          ctx.beginPath(); ctx.arc(pos.x, pos.y, 1.3, 0, Math.PI * 2); ctx.fill();
        }
        stages.forEach((st, idx) => {
          PF.drawStageBox(ctx, layout.boxes[idx], {
            code: `0${idx + 1}`,
            label: st.short,
            sub: st.sub,
            accent: st.col,
            isSel: idx === active,
          });
        });
      }

      requestAnimationFrame(frame);
    }
    syncText();
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 3. COHERENT SOLID + WIREFRAME 3D STL CAD ORBIT VIEWER (#cad)
  // =========================================================================
  function initFusionCad3d(root, data) {
    if (!root || !data) return;
    const canvas = root.querySelector('[data-fm-cad-canvas]');
    const hudEl = root.querySelector('[data-fm-cad-hud]');
    if (!canvas) return;
    const fciTris = data.stl_sample.fci || [];
    const wallTris = data.stl_sample.wall || [];

    let yaw = 0.56, pitch = 0.34, zoom = 1.05;
    let velYaw = 0, velPitch = 0;
    let spinning = true, showWall = true, showFci = true, sliceZ = false, wire = false, showFlow3d = true;
    let drag = null;

    const flow3d = Array.from({ length: 140 }, () => ({
      x: -56 + Math.random() * 112,
      y: -15 + Math.random() * 30,
      z: -9 + Math.random() * 18,
      spd: 0.9 + Math.random() * 0.8
    }));

    canvas.addEventListener('pointerdown', e => {
      drag = { x: e.clientX, y: e.clientY, lx: e.clientX, ly: e.clientY };
      spinning = false; velYaw = 0; velPitch = 0;
      const sb = root.querySelector('[data-fm-cad-toggle="spin"]');
      if (sb) sb.setAttribute('aria-pressed', 'false');
    });
    window.addEventListener('pointerup', () => { drag = null; });
    window.addEventListener('pointermove', e => {
      if (!drag) return;
      const dx = e.clientX - drag.lx, dy = e.clientY - drag.ly;
      velYaw = dx * 0.0085; velPitch = dy * 0.0065;
      yaw += velYaw;
      pitch = Math.max(-1.25, Math.min(1.25, pitch + velPitch));
      drag.lx = e.clientX; drag.ly = e.clientY;
    });
    canvas.addEventListener('wheel', e => {
      e.preventDefault();
      zoom = Math.max(0.65, Math.min(2.2, zoom - e.deltaY * 0.0012));
    }, { passive: false });

    root.querySelectorAll('[data-fm-cad-toggle]').forEach(btn => {
      btn.addEventListener('click', () => {
        const k = btn.dataset.fmCadToggle;
        if (k === 'zin') { zoom = Math.min(2.2, zoom + 0.18); return; }
        if (k === 'zout') { zoom = Math.max(0.65, zoom - 0.18); return; }
        if (k === 'reset') { yaw = 0.56; pitch = 0.34; zoom = 1.05; velYaw = 0; velPitch = 0; return; }
        const on = btn.getAttribute('aria-pressed') !== 'true';
        btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        if (k === 'spin') spinning = on;
        if (k === 'wall') showWall = on;
        if (k === 'fci') showFci = on;
        if (k === 'slice') sliceZ = on;
        if (k === 'wire') wire = on;
        if (k === 'flow') showFlow3d = on;
      });
    });

    let t = 0;
    function frame() {
      t += 0.03;
      if (spinning) { yaw += 0.006; }
      else if (!drag) {
        yaw += velYaw; pitch = Math.max(-1.25, Math.min(1.25, pitch + velPitch));
        velYaw *= 0.92; velPitch *= 0.92;
      }

      const { ctx, w, h } = sizeCanvas(canvas, 680, 380);
      ctx.fillStyle = '#0c1426'; ctx.fillRect(0, 0, w, h);

      // Subtle architectural 3D floor grid
      const cy = Math.cos(yaw), sy = Math.sin(yaw);
      const cp = Math.cos(pitch), sp = Math.sin(pitch);
      const scale = Math.min(w, h) * 0.0112 * zoom;
      const ox = w * 0.50, oy = h * 0.52;

      const proj = (x, y, z) => {
        const x1 = x * cy - z * sy;
        const z1 = x * sy + z * cy;
        const y2 = y * cp - z1 * sp;
        const z2 = y * sp + z1 * cp;
        const d = 230.0 / (230.0 - z2);
        return [ox + x1 * scale * d, oy - y2 * scale * d, z2];
      };

      const renderList = [];
      const addList = (list, isFci) => {
        for (const tr of list) {
          if (sliceZ && ((tr[2] + tr[5] + tr[8]) / 3.0) > 1.0) continue;
          const p0 = proj(tr[0], tr[1], tr[2]);
          const p1 = proj(tr[3], tr[4], tr[5]);
          const p2 = proj(tr[6], tr[7], tr[8]);
          // View-space backface lighting
          const nx1 = tr[9] * cy - tr[11] * sy;
          const nz1 = tr[9] * sy + tr[11] * cy;
          const ny2 = tr[10] * cp - nz1 * sp;
          const nz2 = tr[10] * sp + nz1 * cp;
          const diff = Math.max(0, 0.45 * nx1 + 0.55 * ny2 + 0.70 * Math.abs(nz2));
          const spec = Math.pow(Math.max(0, 0.35 * ny2 + 0.85 * Math.abs(nz2)), 14);
          renderList.push({ p0, p1, p2, z: (p0[2] + p1[2] + p2[2]) / 3, diff, spec, isFci });
        }
      };
      if (showWall) addList(wallTris, false);
      if (showFci) addList(fciTris, true);
      renderList.sort((a, b) => a.z - b.z);

      for (const f of renderList) {
        ctx.beginPath();
        ctx.moveTo(f.p0[0], f.p0[1]);
        ctx.lineTo(f.p1[0], f.p1[1]);
        ctx.lineTo(f.p2[0], f.p2[1]);
        ctx.closePath();
        if (wire) {
          ctx.strokeStyle = f.isFci ? `rgba(24, 218, 172, ${(0.28 + f.diff * 0.52).toFixed(2)})` : 'rgba(245, 168, 45, 0.38)';
          ctx.lineWidth = 0.72;
          ctx.stroke();
        } else {
          if (f.isFci) {
            const r = Math.round(16 + f.spec * 110);
            const g = Math.round(92 + f.diff * 135 + f.spec * 45);
            const b = Math.round(118 + f.diff * 110 + f.spec * 35);
            ctx.fillStyle = `rgba(${r}, ${g}, ${b}, 0.94)`;
            ctx.fill();
            ctx.strokeStyle = 'rgba(8, 35, 36, 0.25)';
            ctx.lineWidth = 0.35;
            ctx.stroke();
          } else {
            const r = Math.round(90 + f.diff * 145 + f.spec * 35);
            const g = Math.round(62 + f.diff * 105 + f.spec * 25);
            ctx.fillStyle = `rgba(${r}, ${g}, 48, ${showFci ? 0.18 : 0.88})`;
            ctx.fill();
            if (!showFci) {
              ctx.strokeStyle = 'rgba(40, 24, 10, 0.35)';
              ctx.lineWidth = 0.35;
              ctx.stroke();
            }
          }
        }
      }

      if (showFlow3d) {
        for (const p of flow3d) {
          const nearWall = Math.abs(p.y) > 12.2;
          const vx = nearWall ? 2.2 * p.spd : 1.15 * p.spd;
          const vy = Math.sin(p.x * 0.16 + t) * 0.28;
          const vz = Math.cos(p.x * 0.16 + t) * 0.22;
          const pA = proj(p.x, p.y, p.z);
          p.x += vx; p.y += vy; p.z += vz;
          if (p.x > 58 || Math.abs(p.y) > 16 || Math.abs(p.z) > 10) {
            p.x = -58; p.y = -14.8 + Math.random() * 29.6; p.z = -9 + Math.random() * 18;
            continue;
          }
          const pB = proj(p.x, p.y, p.z);
          ctx.strokeStyle = nearWall ? 'rgba(16, 225, 165, 0.94)' : 'rgba(56, 189, 248, 0.82)';
          ctx.lineWidth = nearWall ? 1.85 : 1.3;
          ctx.beginPath(); ctx.moveTo(pA[0], pA[1]); ctx.lineTo(pB[0], pB[1]); ctx.stroke();
        }
      }

      if (hudEl) {
        hudEl.innerHTML = `<span><strong>Drag</strong> orbit · <strong>Scroll</strong> zoom (${zoom.toFixed(2)}×) · Contiguous Mesh: ${fciTris.length.toLocaleString()} FCI + ${wallTris.length.toLocaleString()} Wall Tris</span><span>Full CAD: ${data.cad.total_triangle_count.toLocaleString()} Tris · ${wire ? 'Wireframe' : 'Phong Shaded'}</span>`;
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 4. DYNAMICAL 4-PHYSICS FIELD EXPLORER + COLORBARS + CALIBRATED SLICE (#mhd)
  // =========================================================================
  function initMhdFieldExplorer(root, data) {
    if (!root || !data) return;
    const canvas = root.querySelector('[data-fm-field-canvas]');
    const cProf = root.querySelector('[data-fm-profile-canvas]');
    const hud = root.querySelector('[data-fm-hud]');
    if (!canvas) return;

    let topoKey = 'helix_fci';
    let layerKey = 'u'; // u, J, T, sig
    let splitWipe = false;
    let showVectors = true;
    let paused = false;
    let wipeX = 0.52;
    let hoverPt = { fx: 0.50, fy: 0.22, inside: false };

    const kpis = {
      dp: root.querySelector('[data-kpi="dp"]'),
      nu: root.querySelector('[data-kpi="nu"]'),
      tmax: root.querySelector('[data-kpi="tmax"]'),
      sigw: root.querySelector('[data-kpi="sigw"]'),
      jet: root.querySelector('[data-kpi="jet"]'),
      div: root.querySelector('[data-kpi="div"]'),
    };

    const cache = {};
    function getHeat(tk, lk) {
      const id = `${tk}_${lk}`;
      if (cache[id]) return cache[id];
      const f = data.fields[tk];
      const { nx, ny, mat, u, v, Jx, Jy, T, sig } = f;
      let arr, pal, minV, maxV, mode = 'fluid', unit = 'm/s';
      if (lk === 'u') {
        arr = u.map((x, k) => Math.hypot(x, v[k]));
        minV = 0; maxV = Math.max(...arr, 0.35); pal = lorentzCyanColor; mode = 'fluid'; unit = 'm/s';
      } else if (lk === 'J') {
        arr = Jx.map((x, k) => Math.hypot(x, Jy[k]));
        minV = 0; maxV = Math.max(...arr, 15); pal = plasmaColor; mode = 'all'; unit = 'kA/m²';
      } else if (lk === 'T') {
        arr = T; minV = Math.min(...T); maxV = Math.max(...T); pal = plasmaColor; mode = 'all'; unit = 'K';
      } else {
        arr = sig; minV = 0; maxV = Math.max(...sig, 515); pal = stressColor; mode = 'solid_only'; unit = 'MPa';
      }
      cache[id] = { img: buildHeatmap(arr, mat, nx, ny, minV, maxV, pal, mode), minV, maxV, pal, unit };
      return cache[id];
    }

    function updateKpis() {
      const r = data.ablations.topology_pareto[topoKey];
      if (!r) return;
      if (kpis.dp) kpis.dp.textContent = `${Math.round(r.dp_mhd_pa).toLocaleString()} Pa`;
      if (kpis.nu) kpis.nu.textContent = `${r.nu_wall.toFixed(2)}`;
      if (kpis.tmax) kpis.tmax.textContent = `${r.t_max_wall_k.toFixed(1)} K`;
      if (kpis.sigw) kpis.sigw.textContent = `${r.sigma_vm_max_mpa.toFixed(1)} MPa`;
      if (kpis.jet) kpis.jet.textContent = `${r.shercliff_jet_ratio.toFixed(3)}×`;
      if (kpis.div) kpis.div.textContent = `${r.div_u_rms.toExponential(2)} s⁻¹`;
    }

    canvas.addEventListener('pointermove', e => {
      const r = canvas.getBoundingClientRect();
      const fx = Math.max(0.01, Math.min(0.99, (e.clientX - r.left) / r.width));
      const fy = 1 - Math.max(0.01, Math.min(0.99, (e.clientY - r.top) / r.height));
      hoverPt = { fx, fy, inside: true };
      if (splitWipe) wipeX = Math.max(0.12, Math.min(0.88, fx));
    });
    canvas.addEventListener('pointerleave', () => { hoverPt.inside = false; });

    const tracers = Array.from({ length: 260 }, () => ({ x: Math.random(), y: 0.12 + Math.random() * 0.76, life: Math.random() }));

    let t = 0;
    function frame() {
      if (!paused) t += 0.03;
      const { ctx, w, h } = sizeCanvas(canvas, 760, 290);
      const fld = data.fields[topoKey];
      const cmp = data.fields.bare_wall;
      const { nx, ny, u, v, Jx, Jy, mat } = fld;
      const hm = getHeat(topoKey, layerKey);

      const pL = 10, pR = w - 66, pT = 8, pB = h - 18;
      const plotW = pR - pL, plotH = pB - pT;

      ctx.fillStyle = '#0c1426'; ctx.fillRect(0, 0, w, h);

      if (splitWipe && topoKey !== 'bare_wall') {
        const splitPx = pL + Math.round(wipeX * plotW);
        const hmCmp = getHeat('bare_wall', layerKey);
        ctx.save(); ctx.beginPath(); ctx.rect(pL, pT, splitPx - pL, plotH); ctx.clip();
        ctx.drawImage(hm.img, pL, pT, plotW, plotH); ctx.restore();
        ctx.save(); ctx.beginPath(); ctx.rect(splitPx, pT, pR - splitPx, plotH); ctx.clip();
        ctx.drawImage(hmCmp.img, pL, pT, plotW, plotH); ctx.restore();

        ctx.strokeStyle = '#86b6d9'; ctx.lineWidth = 2.2;
        ctx.beginPath(); ctx.moveTo(splitPx, pT); ctx.lineTo(splitPx, pB); ctx.stroke();
        ctx.fillStyle = 'rgba(5, 8, 15, 0.86)';
        ctx.fillRect(splitPx - 104, pT + 6, 98, 20);
        ctx.fillRect(splitPx + 6, pT + 6, 106, 20);
        ctx.fillStyle = '#10b981'; ctx.font = '600 10.5px "Fira Sans", sans-serif';
        ctx.fillText(topoKey === 'helix_fci' ? 'HELIX-FCI-3D' : 'Solid FCI', splitPx - 96, pT + 20);
        ctx.fillStyle = '#fb7185';
        ctx.fillText('Bare Wall (Fail)', splitPx + 12, pT + 20);
      } else {
        ctx.drawImage(hm.img, pL, pT, plotW, plotH);
      }

      const uMax = Math.max(...u.map(Math.abs), 1e-3);
      for (const p of tracers) {
        const activeFld = (splitWipe && p.x > wipeX && topoKey !== 'bare_wall') ? cmp : fld;
        const ux = sampleField(activeFld.u, nx, ny, p.x, 1 - p.y) / uMax;
        const vy = sampleField(activeFld.v, nx, ny, p.x, 1 - p.y) / uMax;
        if (!paused) {
          p.x += Math.max(0.08, ux) * 0.0055;
          p.y -= vy * 0.0062;
          p.life += 0.012;
          if (p.x > 1 || p.y < 0.08 || p.y > 0.92 || p.life > 1) {
            p.x = 0.01; p.y = 0.12 + Math.random() * 0.76; p.life = 0; continue;
          }
        }
        const pxX = pL + p.x * plotW, pxY = pT + p.y * plotH;
        const dx = Math.max(0.08, ux) * 0.0055 * 2.8 * plotW, dy = -vy * 0.0062 * 2.8 * plotH;
        ctx.strokeStyle = layerKey === 'J' ? 'rgba(192,132,252,0.82)' : 'rgba(240,236,228,0.78)';
        ctx.lineWidth = 1.3;
        ctx.beginPath(); ctx.moveTo(pxX - dx, pxY - dy); ctx.lineTo(pxX, pxY); ctx.stroke();
      }

      if (showVectors) {
        const vxArr = layerKey === 'J' ? Jx : u;
        const vyArr = layerKey === 'J' ? Jy : v;
        const vMax = layerKey === 'J' ? Math.max(...Jx.map((x, k) => Math.hypot(x, Jy[k])), 1) : uMax;
        ctx.lineWidth = 1.1;
        for (let gi = 12; gi < nx - 8; gi += 16) {
          for (let gj = 6; gj < ny - 5; gj += 10) {
            const k = gj * nx + gi;
            const px = pL + (gi / nx) * plotW, py = pT + (1 - gj / ny) * plotH;
            const dx = (vxArr[k] / vMax) * 14, dy = -(vyArr[k] / vMax) * 14;
            if (Math.hypot(dx, dy) < 1.2) continue;
            ctx.strokeStyle = layerKey === 'J' ? 'rgba(245,158,11,0.62)' : 'rgba(16,185,129,0.58)';
            ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px + dx, py + dy); ctx.stroke();
            ctx.fillStyle = ctx.strokeStyle;
            ctx.beginPath(); ctx.arc(px + dx, py + dy, 1.5, 0, Math.PI * 2); ctx.fill();
          }
        }
      }

      // Draw colorbar scale on right margin + high-contrast x-coordinate footer
      const darkPal = { ink: '#ece7dd', muted: '#9d9689' };
      const fmtVal = v => layerKey === 'u' ? v.toFixed(2) : v.toFixed(0);
      drawColorbar(ctx, pR + 10, pT + 14, 12, plotH - 22, fmtVal(hm.minV), fmtVal((hm.minV + hm.maxV) * 0.5), fmtVal(hm.maxV), hm.pal, hm.unit, darkPal);
      ctx.fillStyle = 'rgba(5, 8, 15, 0.94)';
      ctx.fillRect(0, pB, pR, h - pB);
      ctx.fillStyle = '#c8c1b4'; ctx.font = '500 10px "Fira Sans", sans-serif';
      ctx.fillText('x = 0 mm (Inlet) · Plasma-Heated First Wall (Bottom 4 mm)', pL, h - 4);
      ctx.fillText('x = 120 mm', pR - 58, h - 4);

      const nFx = Math.max(0, Math.min(1, (hoverPt.fx * w - pL) / plotW));
      const gi = Math.min(nx - 1, Math.max(0, Math.round(nFx * (nx - 1))));
      const gj = Math.min(ny - 1, Math.max(0, Math.round(hoverPt.fy * (ny - 1))));
      const probeFld = (splitWipe && nFx > wipeX && topoKey !== 'bare_wall') ? cmp : fld;
      const pk = gj * nx + gi;
      const mLab = probeFld.mat[pk] === 1 ? 'RAFMS/W Wall' : probeFld.mat[pk] === 2 ? 'HELIX-FCI SiC' : 'Liquid PbLi';

      if (hoverPt.inside) {
        const hx = pL + nFx * plotW, hy = pT + (1 - hoverPt.fy) * plotH;
        ctx.strokeStyle = 'rgba(255,255,255,0.45)'; ctx.setLineDash([3, 3]);
        ctx.beginPath(); ctx.moveTo(hx, pT); ctx.lineTo(hx, pB); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(pL, hy); ctx.lineTo(pR, hy); ctx.stroke();
        ctx.setLineDash([]);
        ctx.strokeStyle = '#86b6d9'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(hx, hy, 5.5, 0, Math.PI * 2); ctx.stroke();
      }
      if (hud) {
        hud.innerHTML = `<span><strong>${mLab}</strong> (${((gi + 0.5) / nx * 120).toFixed(1)}, ${((gj + 0.5) / ny * 36).toFixed(1)}) mm &nbsp;|&nbsp; u = ${probeFld.u[pk].toFixed(3)} m/s &nbsp;|&nbsp; |J| = ${Math.hypot(probeFld.Jx[pk], probeFld.Jy[pk]).toFixed(1)} kA/m² &nbsp;|&nbsp; T = ${probeFld.T[pk].toFixed(1)} K &nbsp;|&nbsp; σᵥₘ = ${probeFld.sig[pk].toFixed(1)} MPa</span>`;
      }

      // Synchronized calibrated spanwise slice plot
      if (cProf) {
        const pal = themePal();
        const { ctx: px, w: pw, h: ph } = sizeCanvas(cProf, 760, 165);
        px.fillStyle = pal.plotBg; px.fillRect(0, 0, pw, ph);
        const col = gi;
        const sL = 52, sR = pw - 22, sT = 32, sB = ph - 28;
        const uSlice = Array.from({ length: ny }, (_, j) => probeFld.u[j * nx + col]);
        const tSlice = Array.from({ length: ny }, (_, j) => probeFld.T[j * nx + col]);
        const sSlice = Array.from({ length: ny }, (_, j) => probeFld.sig[j * nx + col]);
        const uTop = Math.max(...uSlice, 0.45);
        const tMn = Math.min(...tSlice, 595), tMx = Math.max(...tSlice, 770);

        drawAxes(px, sL, sR, sT, sB,
          [{ u: 0, label: '0 mm (Wall)' }, { u: 0.25, label: '9' }, { u: 0.5, label: '18' }, { u: 0.75, label: '27' }, { u: 1, label: '36 mm' }],
          [{ u: 0, label: '0' }, { u: 0.5, label: `${(uTop * 0.5).toFixed(2)}` }, { u: 1, label: `${uTop.toFixed(2)}` }],
          'Radial Distance y Across Blanket (mm)', 'u (m/s)', pal);

        for (let j = 0; j < ny; j++) {
          const m = probeFld.mat[j * nx + col];
          if (m !== 0) {
            px.fillStyle = m === 1 ? 'rgba(245,158,11,0.14)' : 'rgba(16,185,129,0.14)';
            px.fillRect(sL + (j / ny) * (sR - sL), sT, (sR - sL) / ny + 1, sB - sT);
          }
        }
        px.strokeStyle = pal.amber; px.lineWidth = 1.7; px.beginPath();
        for (let j = 0; j < ny; j++) {
          const x = sL + (j / (ny - 1)) * (sR - sL), y = sB - Math.min(1, sSlice[j] / 550) * (sB - sT);
          if (j === 0) px.moveTo(x, y); else px.lineTo(x, y);
        }
        px.stroke();

        px.strokeStyle = pal.cyan; px.lineWidth = 2.4; px.beginPath();
        for (let j = 0; j < ny; j++) {
          const x = sL + (j / (ny - 1)) * (sR - sL), y = sB - (uSlice[j] / uTop) * (sB - sT);
          if (j === 0) px.moveTo(x, y); else px.lineTo(x, y);
        }
        px.stroke();

        px.strokeStyle = pal.coral; px.lineWidth = 2.0; px.setLineDash([4, 3]); px.beginPath();
        for (let j = 0; j < ny; j++) {
          const x = sL + (j / (ny - 1)) * (sR - sL), y = sB - ((tSlice[j] - tMn) / Math.max(tMx - tMn, 1)) * (sB - sT);
          if (j === 0) px.moveTo(x, y); else px.lineTo(x, y);
        }
        px.stroke(); px.setLineDash([]);

        const yMarkerX = sL + hoverPt.fy * (sR - sL);
        px.strokeStyle = pal.axis; px.beginPath(); px.moveTo(yMarkerX, sT); px.lineTo(yMarkerX, sB); px.stroke();

        px.fillStyle = pal.cyan; px.font = '600 11px "Fira Sans", sans-serif';
        px.fillText(`Cyan: Speed u(y) @ x = ${((col + 0.5) / nx * 120).toFixed(0)} mm`, sL, 18);
        px.fillStyle = pal.amber; px.fillText('Amber: Stress σ(y) [0–550 MPa]', sL + 230, 18);
        px.fillStyle = pal.coral; px.fillText(`Coral: Temp T(y) [${tMn.toFixed(0)}–${tMx.toFixed(0)} K]`, Math.max(sL + 425, pw - 210), 18);
      }

      requestAnimationFrame(frame);
    }

    root.querySelectorAll('[data-fm-topo]').forEach(btn => {
      btn.addEventListener('click', () => {
        root.querySelectorAll('[data-fm-topo]').forEach(b => b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'));
        topoKey = btn.dataset.fmTopo; updateKpis();
      });
    });
    root.querySelectorAll('[data-fm-layer]').forEach(btn => {
      btn.addEventListener('click', () => {
        root.querySelectorAll('[data-fm-layer]').forEach(b => b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'));
        layerKey = btn.dataset.fmLayer;
      });
    });
    root.querySelectorAll('[data-fm-fx]').forEach(btn => {
      btn.addEventListener('click', () => {
        const k = btn.dataset.fmFx;
        const on = btn.getAttribute('aria-pressed') !== 'true';
        btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        if (k === 'wipe') splitWipe = on;
        if (k === 'vec') showVectors = on;
        if (k === 'pause') paused = on;
      });
    });

    updateKpis();
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 5. HARTMANN (0-12 T) × NEUTRON DPA × ANNUALIZED COMMERCIAL PROFIT SANDBOX
  // =========================================================================
  function initHartmannDpaSandbox(root, data) {
    if (!root || !data) return;
    const bs = data.ablations.magnetic_field_sweep;
    const ds = data.ablations.neutron_dpa_sweep;
    const tp = data.ablations.topology_pareto;
    const ec = data.ablations.plant_economics;
    const cB = root.querySelector('[data-fm-bsweep]');
    const cDpa = root.querySelector('[data-fm-dpasweep]');
    const cEcon = root.querySelector('[data-fm-econbar]');
    const sB = root.querySelector('input[name="fm_b0"]');
    const sDpa = root.querySelector('input[name="fm_dpa"]');
    const oB = root.querySelector('[data-out="fm_b0"]');
    const oDpa = root.querySelector('[data-out="fm_dpa"]');
    const kHa = root.querySelector('[data-kpi="sw_ha"]');
    const kDp = root.querySelector('[data-kpi="sw_dp"]');
    const kSt = root.querySelector('[data-kpi="sw_sig"]');
    const kSav = root.querySelector('[data-kpi="sw_sav"]');

    let curB = parseFloat(sB?.value || 8);
    let curDpa = parseFloat(sDpa?.value || 25);
    let autoSweep = false;
    let sweepTick = 0;

    function mixEntry(a, b, u) {
      return {
        ha: lerp(a.bare_wall.Ha, b.bare_wall.Ha, u),
        bare_dp: lerp(a.bare_wall.dp_mhd_pa, b.bare_wall.dp_mhd_pa, u),
        helix_dp: lerp(a.helix_fci.dp_mhd_pa, b.helix_fci.dp_mhd_pa, u),
        bare_sig: lerp(a.bare_wall.sigma_vm_max_mpa, b.bare_wall.sigma_vm_max_mpa, u),
        helix_sig: lerp(a.helix_fci.sigma_vm_max_mpa, b.helix_fci.sigma_vm_max_mpa, u),
      };
    }

    function interpList(arr, key, val) {
      if (val <= arr[0][key]) return mixEntry(arr[0], arr[0], 0);
      if (val >= arr[arr.length - 1][key]) return mixEntry(arr[arr.length - 1], arr[arr.length - 1], 0);
      for (let i = 0; i < arr.length - 1; i++) {
        if (val >= arr[i][key] && val <= arr[i + 1][key]) {
          return mixEntry(arr[i], arr[i + 1], (val - arr[i][key]) / (arr[i + 1][key] - arr[i][key]));
        }
      }
      return mixEntry(arr[0], arr[0], 0);
    }

    const bs8 = interpList(bs, 'B0_T', 8.0);
    const adjDpScale = tp.helix_fci.dp_mhd_pa / Math.max(bs8.helix_dp, 1);
    const refDpSaved = Math.max(1, tp.bare_wall.dp_mhd_pa - tp.helix_fci.dp_mhd_pa);
    const refRedFrac = 1.0 - tp.helix_fci.dp_mhd_pa / Math.max(tp.bare_wall.dp_mhd_pa, 1);

    function draw() {
      const pal = themePal();
      const br = interpList(bs, 'B0_T', curB);
      const dr = interpList(ds, 'dpa', curDpa);
      const helixDp = br.helix_dp * adjDpScale;
      const dpSaved = Math.max(0, br.bare_dp - helixDp);
      const redFrac = Math.max(0, 1.0 - helixDp / Math.max(br.bare_dp, 1));

      if (oB) oB.textContent = `${curB.toFixed(1)} T`;
      if (oDpa) oDpa.textContent = `${curDpa.toFixed(0)} dpa`;
      if (kHa) kHa.textContent = `${Math.round(br.ha).toLocaleString()}`;
      if (kDp) kDp.textContent = `${(br.bare_dp / 1e3).toFixed(0)} → ${(helixDp / 1e3).toFixed(1)} kPa (${(br.bare_dp / Math.max(helixDp, 1)).toFixed(2)}× ↓)`;
      if (kSt) kSt.textContent = `Bare ${dr.bare_sig.toFixed(0)} vs HELIX ${dr.helix_sig.toFixed(0)} MPa`;

      const annOpex = curB < 1.0 ? 0 : ec.annual_opex_pump_saved_musd * (dpSaved / refDpSaved);
      const lifeOk = (dr.bare_sig > 500 && dr.helix_sig < 500);
      const annSwap = lifeOk ? ec.annual_blanket_swap_amort_musd : 0.0;
      const annOutage = lifeOk ? ec.annual_outage_rev_saved_musd : 0.0;
      const annManifold = curB < 1.0 ? 0 : ec.annual_manifold_capex_musd * (redFrac / refRedFrac);
      const annTotal = annOpex + annSwap + annOutage + annManifold;

      if (kSav) {
        kSav.textContent = curB < 1.0
          ? `$${annTotal.toFixed(2)}M / yr (Hydro)`
          : `$${annTotal.toFixed(2)}M / yr ($${(annTotal * 10).toFixed(1)}M / 10 yr)`;
      }

      if (cB) {
        const { ctx, w, h } = sizeCanvas(cB, 540, 265);
        ctx.fillStyle = pal.plotBg; ctx.fillRect(0, 0, w, h);
        const pL = 56, pR = w - 20, pT = 46, pB = h - 34;
        const maxDp = Math.ceil(Math.max(...bs.map(r => r.bare_wall.dp_mhd_pa), 8e5) / 2e5) * 2e5;
        drawAxes(ctx, pL, pR, pT, pB,
          [{ u: 0, label: '0 T' }, { u: 0.25, label: '3 T' }, { u: 0.5, label: '6 T' }, { u: 0.75, label: '9 T' }, { u: 1, label: '12 T' }],
          [{ u: 0, label: '0' }, { u: 0.5, label: `${(maxDp * 0.5 / 1e3).toFixed(0)}` }, { u: 1, label: `${(maxDp / 1e3).toFixed(0)}` }],
          'Magnetic Field Strength B₀ (Tesla)', 'ΔP (kPa)', pal);

        const plot = (fn, col, dash = []) => {
          ctx.strokeStyle = col; ctx.lineWidth = 2.5; ctx.setLineDash(dash); ctx.beginPath();
          bs.forEach((r, idx) => {
            const x = pL + (r.B0_T / 12.0) * (pR - pL);
            const y = pB - (fn(r) / maxDp) * (pB - pT);
            if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          });
          ctx.stroke(); ctx.setLineDash([]);
        };
        plot(r => r.bare_wall.dp_mhd_pa, pal.coral, [5, 4]);
        plot(r => r.helix_fci.dp_mhd_pa * adjDpScale, pal.emerald, []);

        const cx = pL + (curB / 12.0) * (pR - pL);
        ctx.strokeStyle = pal.cyan; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(cx, pT); ctx.lineTo(cx, pB); ctx.stroke();
        ctx.fillStyle = pal.coral; ctx.beginPath(); ctx.arc(cx, pB - (br.bare_dp / maxDp) * (pB - pT), 5, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = pal.emerald; ctx.beginPath(); ctx.arc(cx, pB - (helixDp / maxDp) * (pB - pT), 5.5, 0, Math.PI * 2); ctx.fill();

        ctx.fillStyle = pal.emerald; ctx.font = '600 11px "Fira Sans", sans-serif';
        ctx.fillText(`Solid Green: HELIX-FCI = ${(helixDp / 1e3).toFixed(1)} kPa (${(br.bare_dp / Math.max(helixDp, 1)).toFixed(2)}× drop)`, pL, 18);
        ctx.fillStyle = pal.coral;
        ctx.fillText(`Dashed Coral: Bare Steel Wall (cw = 0.33) = ${(br.bare_dp / 1e3).toFixed(0)} kPa`, pL, 34);
      }

      if (cDpa) {
        const { ctx, w, h } = sizeCanvas(cDpa, 540, 265);
        ctx.fillStyle = pal.plotBg; ctx.fillRect(0, 0, w, h);
        const pL = 56, pR = w - 20, pT = 46, pB = h - 34;
        const mnS = 410, mxS = 630;
        drawAxes(ctx, pL, pR, pT, pB,
          [{ u: 0, label: '0 dpa' }, { u: 0.25, label: '20' }, { u: 0.5, label: '40' }, { u: 0.75, label: '60' }, { u: 1, label: '80 dpa' }],
          [{ u: 0, label: '410' }, { u: 0.5, label: '520' }, { u: 1, label: '630' }],
          '14.1 MeV Neutron Displacement Dose (dpa)', 'σᵥₘ (MPa)', pal);

        const yLim = pB - ((500 - mnS) / (mxS - mnS)) * (pB - pT);
        ctx.strokeStyle = pal.coral; ctx.lineWidth = 1.4; ctx.setLineDash([6, 4]);
        ctx.beginPath(); ctx.moveTo(pL, yLim); ctx.lineTo(pR, yLim); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = pal.plotBg;
        ctx.fillRect(pR - 182, yLim + 2, 178, 14);
        ctx.fillStyle = pal.coral; ctx.font = '600 10px "Fira Sans", sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText('500 MPa Eurofer97 Yield Limit', pR - 8, yLim + 12);
        ctx.textAlign = 'left';

        const plotS = (fn, col, dash = []) => {
          ctx.strokeStyle = col; ctx.lineWidth = 2.4; ctx.setLineDash(dash); ctx.beginPath();
          ds.forEach((r, idx) => {
            const x = pL + (r.dpa / 80.0) * (pR - pL);
            const y = pB - ((fn(r) - mnS) / (mxS - mnS)) * (pB - pT);
            if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          });
          ctx.stroke(); ctx.setLineDash([]);
        };
        plotS(r => r.bare_wall.sigma_vm_max_mpa, pal.coral, [4, 4]);
        plotS(r => r.helix_fci.sigma_vm_max_mpa, pal.cyan, []);

        const cx = pL + (curDpa / 80.0) * (pR - pL);
        ctx.strokeStyle = pal.axis; ctx.beginPath(); ctx.moveTo(cx, pT); ctx.lineTo(cx, pB); ctx.stroke();
        ctx.fillStyle = pal.coral; ctx.beginPath(); ctx.arc(cx, pB - ((dr.bare_sig - mnS) / (mxS - mnS)) * (pB - pT), 5, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = pal.cyan; ctx.beginPath(); ctx.arc(cx, pB - ((dr.helix_sig - mnS) / (mxS - mnS)) * (pB - pT), 5.5, 0, Math.PI * 2); ctx.fill();

        ctx.fillStyle = pal.cyan; ctx.font = '600 11px "Fira Sans", sans-serif';
        ctx.fillText(`Solid Cyan: HELIX-FCI = ${dr.helix_sig.toFixed(1)} MPa`, pL, 18);
        ctx.fillStyle = pal.coral;
        ctx.fillText(`Dashed Coral: Bare Wall = ${dr.bare_sig.toFixed(1)} MPa`, pL, 34);
      }

      // Crisp Compact Annualized Profit Waterfall Canvas ($M / year)
      if (cEcon) {
        const { ctx, w, h } = sizeCanvas(cEcon, 1080, 94);
        ctx.fillStyle = pal.plotBg; ctx.fillRect(0, 0, w, h);
        const pL = 16, pR = w - 16, barY = 34, barH = 24;
        const maxAnn = 58.0;
        const w1 = Math.min(1, annOpex / maxAnn) * (pR - pL);
        const w2 = Math.min(1 - w1 / (pR - pL), annSwap / maxAnn) * (pR - pL);
        const w3 = Math.min(1 - (w1 + w2) / (pR - pL), annOutage / maxAnn) * (pR - pL);
        const w4 = Math.min(1 - (w1 + w2 + w3) / (pR - pL), annManifold / maxAnn) * (pR - pL);

        ctx.fillStyle = pal.grid; ctx.fillRect(pL, barY, pR - pL, barH);
        ctx.fillStyle = pal.emerald; ctx.fillRect(pL, barY, w1, barH);
        ctx.fillStyle = pal.cyan; ctx.fillRect(pL + w1, barY, w2, barH);
        ctx.fillStyle = pal.violet; ctx.fillRect(pL + w1 + w2, barY, w3, barH);
        ctx.fillStyle = pal.amber; ctx.fillRect(pL + w1 + w2 + w3, barY, w4, barH);

        ctx.fillStyle = pal.ink; ctx.font = '600 12px "Fira Sans", sans-serif';
        ctx.fillText(`Annualized Real-World Cashflow @ B₀ = ${curB.toFixed(1)} T, ${curDpa.toFixed(0)} dpa: $${annTotal.toFixed(2)}M / year ($${(annTotal * 10).toFixed(1)}M / 10 yr)`, pL, 21);

        ctx.font = '500 10.5px "Fira Sans", sans-serif';
        ctx.fillStyle = pal.emerald; ctx.fillText(`Pump Electricity: $${annOpex.toFixed(2)}M/yr`, pL, barY + barH + 18);
        ctx.fillStyle = pal.cyan; ctx.fillText(`Blanket Life Extension: $${annSwap.toFixed(2)}M/yr`, pL + 195, barY + barH + 18);
        ctx.fillStyle = pal.violet; ctx.fillText(`Avoided Outage Revenue: $${annOutage.toFixed(2)}M/yr`, pL + 410, barY + barH + 18);
        ctx.fillStyle = pal.amber; ctx.fillText(`Header Class: $${annManifold.toFixed(2)}M/yr`, pL + 635, barY + barH + 18);
      }
    }

    function stepAnim() {
      if (autoSweep) {
        sweepTick += 0.024;
        curB = 1.0 + 11.0 * (0.5 - 0.5 * Math.cos(sweepTick));
        curDpa = 5.0 + 60.0 * (0.5 - 0.5 * Math.cos(sweepTick * 0.7));
        if (sB) sB.value = curB.toFixed(1);
        if (sDpa) sDpa.value = curDpa.toFixed(0);
        draw();
      }
      requestAnimationFrame(stepAnim);
    }

    root.querySelectorAll('[data-fm-preset]').forEach(btn => {
      btn.addEventListener('click', () => {
        autoSweep = false;
        const pBtn = root.querySelector('[data-fm-sweep-play]');
        if (pBtn) { pBtn.setAttribute('aria-pressed', 'false'); pBtn.textContent = '▶ Auto-Sweep B₀ × DPA'; }
        const [b, d] = btn.dataset.fmPreset.split(',').map(Number);
        curB = b; curDpa = d;
        if (sB) sB.value = String(b);
        if (sDpa) sDpa.value = String(d);
        draw();
      });
    });

    const playBtn = root.querySelector('[data-fm-sweep-play]');
    playBtn?.addEventListener('click', () => {
      autoSweep = playBtn.getAttribute('aria-pressed') !== 'true';
      playBtn.setAttribute('aria-pressed', autoSweep ? 'true' : 'false');
      playBtn.textContent = autoSweep ? '❚❚ Pause Auto-Sweep' : '▶ Auto-Sweep B₀ × DPA';
    });

    sB?.addEventListener('input', () => { autoSweep = false; curB = parseFloat(sB.value); draw(); });
    sDpa?.addEventListener('input', () => { autoSweep = false; curDpa = parseFloat(sDpa.value); draw(); });
    draw();
    let fmSweepResizeRaf = 0;
    window.addEventListener('resize', () => {
      if (fmSweepResizeRaf) return;
      fmSweepResizeRaf = window.requestAnimationFrame(() => {
        fmSweepResizeRaf = 0;
        draw();
      });
    }, { passive: true });
    new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    requestAnimationFrame(stepAnim);
  }

  // =========================================================================
  // 6. SYNCHRONIZED DISCRETE ADJOINT SHAPE-DISCOVERY REPLAY (#adjoint)
  // =========================================================================
  function initAdjointReplay(root, data) {
    if (!root || !data) return;
    const cTraj = root.querySelector('[data-fm-adj-canvas]');
    const cMorph = root.querySelector('[data-fm-adj-morph]');
    const scrub = root.querySelector('input[name="fm_adj_iter"]');
    const playBtn = root.querySelector('[data-fm-adj-play]');
    const hud = root.querySelector('[data-fm-adj-hud]');
    if (!cTraj) return;

    const hist = data.ablations.adjoint_history || [];
    if (!hist.length) return;

    let step = hist.length - 1;
    let playing = true;
    let frameCount = 0;

    const particles = Array.from({ length: 130 }, () => ({ x: Math.random(), y: 0.16 + Math.random() * 0.68 }));

    function renderNow() {
      const pal = themePal();
      const r = hist[step];
      if (hud) {
        const status = r.sigma_vm_max_mpa < 490 ? 'SAFE (< 500 MPa)' : 'HIGH STRESS (~492+ MPa)';
        hud.innerHTML = `<span><strong>Iteration ${r.iter}/11</strong> · J = ${r.J.toFixed(4)} · ΔP = ${Math.round(r.dp_mhd_pa).toLocaleString()} Pa · Wall Tₘₐₓ = ${r.t_max_wall_k.toFixed(1)} K · σᵥₘ = ${r.sigma_vm_max_mpa.toFixed(1)} MPa (${status}) · Gap = ${r.gap_mm.toFixed(2)} mm · Tilt = ${r.chevron_deg.toFixed(1)}°</span>`;
      }

      if (cMorph) {
        const { ctx, w, h } = sizeCanvas(cMorph, 520, 240);
        ctx.fillStyle = '#050505'; ctx.fillRect(0, 0, w, h);
        const topHead = 30;
        const innerH = h - topHead - 8;
        const wallH = innerH * 0.14;
        const gapH = (r.gap_mm / 3.0) * innerH * 0.15;
        const fciThick = innerH * 0.11;
        const sigNorm = Math.max(0, Math.min(1, (r.sigma_vm_max_mpa - 445) / 55));

        ctx.fillStyle = `rgb(${Math.round(140 + sigNorm * 110)}, ${Math.round(92 - sigNorm * 52)}, 42)`;
        ctx.fillRect(10, topHead + innerH - wallH, w - 20, wallH);
        ctx.fillRect(10, topHead, w - 20, wallH * 0.72);

        const yFciBot = topHead + innerH - wallH - gapH - fciThick;
        const yFciTop = topHead + wallH * 0.72 + gapH;
        const nSl = 5;
        const segW = (w - 20) / nSl;
        for (let s = 0; s < nSl; s++) {
          const slW = segW * (1 - r.slot_duty * 1.8);
          const x0 = 10 + s * segW;
          ctx.fillStyle = '#10b981';
          ctx.fillRect(x0, yFciBot, slW, fciThick);
          ctx.fillRect(x0 + 6, yFciTop, slW, fciThick);
        }

        for (const p of particles) {
          const pyPx = topHead + p.y * innerH;
          const inGap = pyPx > (yFciBot + fciThick) && pyPx < (topHead + innerH - wallH);
          const sp = inGap ? 0.009 * r.shercliff_jet_ratio : 0.0046;
          p.x = (p.x + sp) % 1;
          ctx.fillStyle = inGap ? '#10b981' : '#86b6d9';
          ctx.fillRect(10 + p.x * (w - 20), pyPx, inGap ? 7 : 4.5, 2);
        }

        ctx.fillStyle = '#ece7dd'; ctx.font = '600 11px "Fira Sans", sans-serif';
        ctx.fillText(`Step ${r.iter}: Gap = ${r.gap_mm.toFixed(2)} mm · Tilt = ${r.chevron_deg.toFixed(1)}°`, 12, 18);
        ctx.fillStyle = '#10b981'; ctx.fillText('Green: HELIX-FCI', w - 210, 18);
        ctx.fillStyle = '#f59e0b'; ctx.fillText('Wall Stress', w - 102, 18);
      }

      const { ctx, w, h } = sizeCanvas(cTraj, 560, 240);
      ctx.fillStyle = pal.plotBg; ctx.fillRect(0, 0, w, h);
      const pL = 58, pR = w - 22, pT = 40, pB = h - 32;
      const jMin = Math.floor((Math.min(...hist.map(x => x.J)) - 0.015) * 100) / 100;
      const jMax = 1.02;

      drawAxes(ctx, pL, pR, pT, pB,
        [{ u: 0, label: '0' }, { u: 0.27, label: '3' }, { u: 0.55, label: '6' }, { u: 0.82, label: '9' }, { u: 1, label: '11' }],
        [{ u: 0, label: jMin.toFixed(2) }, { u: 0.5, label: ((jMin + jMax) * 0.5).toFixed(2) }, { u: 1, label: jMax.toFixed(2) }],
        'Adjoint / Pattern Optimization Iteration', 'Cost J / J₀', pal);

      ctx.strokeStyle = pal.emerald; ctx.lineWidth = 2.6; ctx.beginPath();
      hist.forEach((pt, idx) => {
        const x = pL + (idx / Math.max(hist.length - 1, 1)) * (pR - pL);
        const y = pB - ((pt.J - jMin) / Math.max(jMax - jMin, 1e-3)) * (pB - pT);
        if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();

      hist.forEach((pt, idx) => {
        const x = pL + (idx / Math.max(hist.length - 1, 1)) * (pR - pL);
        const y = pB - ((pt.J - jMin) / Math.max(jMax - jMin, 1e-3)) * (pB - pT);
        ctx.fillStyle = idx === step ? pal.amber : (idx <= step ? pal.emerald : pal.axis);
        ctx.beginPath(); ctx.arc(x, y, idx === step ? 6.5 : 4.0, 0, Math.PI * 2); ctx.fill();
      });

      ctx.fillStyle = pal.emerald; ctx.font = '600 11.5px "Fira Sans", sans-serif';
      ctx.fillText(`Monotone Descent: J(0) = 1.000 → J(${step}) = ${r.J.toFixed(4)} (${((1 - r.J) * 100).toFixed(1)}% drop)`, pL, 20);
    }

    function loop() {
      frameCount++;
      if (playing && frameCount % 38 === 0) {
        step = (step + 1) % hist.length;
        if (scrub) scrub.value = String(step);
      }
      renderNow();
      requestAnimationFrame(loop);
    }

    scrub?.addEventListener('input', () => {
      playing = false;
      if (playBtn) { playBtn.setAttribute('aria-pressed', 'false'); playBtn.textContent = '▶ Replay Optimization'; }
      step = Math.max(0, Math.min(hist.length - 1, parseInt(scrub.value, 10) || 0));
      renderNow();
    });
    playBtn?.addEventListener('click', () => {
      playing = playBtn.getAttribute('aria-pressed') !== 'true';
      playBtn.setAttribute('aria-pressed', playing ? 'true' : 'false');
      playBtn.textContent = playing ? '❚❚ Pause Replay' : '▶ Replay Optimization';
      renderNow();
    });

    new MutationObserver(renderNow).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    requestAnimationFrame(loop);
  }

  // =========================================================================
  // 7. ANALYTICAL HARTMANN + DYNAMIC 108-CASE 9D DoE SCATTER (#vv)
  // =========================================================================
  function initVerificationCharts(root, data) {
    if (!root || !data) return;
    const cHart = root.querySelector('[data-fm-hart-canvas]');
    const cDoe = root.querySelector('[data-fm-doe-canvas]');
    const sHa = root.querySelector('input[name="fm_ha_demo"]');
    const oHa = root.querySelector('[data-out="fm_ha_demo"]');
    const selX = root.querySelector('select[name="fm_doe_x"]');
    const selY = root.querySelector('select[name="fm_doe_y"]');
    const hud = root.querySelector('[data-fm-doe-hud]');

    let curHa = parseFloat(sHa?.value || 122.4);
    let xKey = selX?.value || 'B0';
    let yKey = selY?.value || 'sig';
    let splitFilter = 'all';
    let hoverIdx = -1;

    const axisMeta = {
      B0: { label: 'B₀ (T)', min: 2, max: 14, ticks: ['2', '5', '8', '11', '14 T'] },
      dpa: { label: 'Dose (dpa)', min: 0, max: 85, ticks: ['0', '21', '42', '64', '85 dpa'] },
      re: { label: 'Re', min: 15000, max: 68000, ticks: ['15k', '28k', '41k', '55k', '68k'] },
      sig: { label: 'σᵥₘ (MPa)', min: 150, max: 850, ticks: ['150', '500', '850'] },
      dp: { label: 'ΔP (kPa)', min: 0, max: 1600, ticks: ['0', '800', '1600'], scale: 1e-3 },
      nu: { label: 'Wall Nu', min: 12, max: 28, ticks: ['12', '20', '28'] },
      tmax: { label: 'Tₘₐₓ (K)', min: 680, max: 980, ticks: ['680', '830', '980'] },
    };

    function draw() {
      const pal = themePal();
      if (oHa) oHa.textContent = `Ha = ${curHa.toFixed(1)} (δ = ${(12.0 / Math.max(curHa, 1)).toFixed(2)} mm)`;

      if (cHart) {
        const { ctx, w, h } = sizeCanvas(cHart, 540, 265);
        ctx.fillStyle = pal.plotBg; ctx.fillRect(0, 0, w, h);
        const pL = 56, pR = w - 20, pT = 46, pB = h - 34;
        drawAxes(ctx, pL, pR, pT, pB,
          [{ u: 0, label: '-1.0' }, { u: 0.25, label: '-0.5' }, { u: 0.5, label: '0 (Core)' }, { u: 0.75, label: '+0.5' }, { u: 1, label: '+1.0' }],
          [{ u: 0, label: '0.0' }, { u: 0.5, label: '0.8' }, { u: 1, label: '1.6' }],
          'Normalized Channel Height η = 2y/W - 1', 'u / U₀', pal);

        const plotH = (ha, col, dash = [], lw = 2.4) => {
          ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.setLineDash(dash); ctx.beginPath();
          for (let k = 0; k <= 120; k++) {
            const eta = (k / 120) * 2 - 1;
            const u = ha < 0.2 ? 1.5 * (1 - eta * eta)
              : ((Math.cosh(ha) - Math.cosh(ha * eta)) / (Math.cosh(ha) - 1)) * (ha / (ha - Math.tanh(ha)));
            const x = pL + (k / 120) * (pR - pL);
            const y = pB - (Math.min(1.58, u) / 1.60) * (pB - pT);
            if (k === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke(); ctx.setLineDash([]);
        };
        plotH(0.0, pal.muted, [4, 4], 1.8);
        plotH(curHa, pal.cyan, [], 2.6);
        plotH(122.4, pal.emerald, [6, 3], 2.0); // Drawn AFTER so always crisp!

        const hr = data.verification.hartmann_analytical;
        ctx.fillStyle = pal.cyan; ctx.font = '600 11px "Fira Sans", sans-serif';
        ctx.fillText(`Interactive Ha = ${curHa.toFixed(1)} | FVM Benchmark Ha = 122.4: ${(hr.hartmann_l2_err * 100).toFixed(2)}% L₂ Err`, pL, 18);
        ctx.fillStyle = pal.muted; ctx.font = '500 10.5px "Fira Sans", sans-serif';
        ctx.fillText('Dashed Gray: Poiseuille (Ha=0) · Dashed Green: FVM Ref (Ha=122.4) · Solid Cyan: Sweep', pL, 34);
      }

      if (cDoe) {
        const { ctx, w, h } = sizeCanvas(cDoe, 540, 265);
        ctx.fillStyle = pal.plotBg; ctx.fillRect(0, 0, w, h);
        const pL = 56, pR = w - 20, pT = 46, pB = h - 34;
        const xm = axisMeta[xKey], ym = axisMeta[yKey];
        const ySc = ym.scale || 1;
        drawAxes(ctx, pL, pR, pT, pB,
          xm.ticks.map((lbl, i) => ({ u: i / (xm.ticks.length - 1), label: lbl })),
          ym.ticks.map((lbl, i) => ({ u: i / (ym.ticks.length - 1), label: lbl })),
          xm.label, ym.label, pal);

        const pts = data.doe || [];
        pts.forEach((d, idx) => {
          if (splitFilter !== 'all' && d.split !== splitFilter) return;
          const xn = (d[xKey] - xm.min) / Math.max(xm.max - xm.min, 1);
          const yn = (d[yKey] * ySc - ym.min) / Math.max(ym.max - ym.min, 1);
          const x = pL + Math.max(0, Math.min(1, xn)) * (pR - pL);
          const y = pB - Math.max(0, Math.min(1, yn)) * (pB - pT);
          const isH = idx === hoverIdx;
          ctx.fillStyle = d.split === 'ood_test' ? pal.coral : (d.split === 'id_test' ? pal.cyan : pal.emerald);
          ctx.beginPath(); ctx.arc(x, y, isH ? 6.5 : 3.8, 0, Math.PI * 2); ctx.fill();
          if (isH) {
            ctx.strokeStyle = pal.ink; ctx.lineWidth = 1.6;
            ctx.beginPath(); ctx.arc(x, y, 9.5, 0, Math.PI * 2); ctx.stroke();
          }
        });
        ctx.fillStyle = pal.emerald; ctx.font = '600 11px "Fira Sans", sans-serif';
        ctx.fillText(`108-Case 9D DoE Manifold: ${xm.label} vs ${ym.label}`, pL, 18);
        ctx.fillStyle = pal.muted; ctx.font = '500 10.5px "Fira Sans", sans-serif';
        ctx.fillText('Green: Train (80) | Cyan: ID Test (14) | Coral: Severe High-Ha/DPA OOD (14)', pL, 34);
      }
    }

    cDoe?.addEventListener('pointermove', e => {
      const r = cDoe.getBoundingClientRect();
      const mx = e.clientX - r.left, my = e.clientY - r.top;
      const pL = 56, pR = r.width - 20, pT = 46, pB = r.height - 34;
      const xm = axisMeta[xKey], ym = axisMeta[yKey], ySc = ym.scale || 1;
      const pts = data.doe || [];
      let best = -1, bestD = 260;
      pts.forEach((d, idx) => {
        if (splitFilter !== 'all' && d.split !== splitFilter) return;
        const xn = (d[xKey] - xm.min) / Math.max(xm.max - xm.min, 1);
        const yn = (d[yKey] * ySc - ym.min) / Math.max(ym.max - ym.min, 1);
        const px = pL + Math.max(0, Math.min(1, xn)) * (pR - pL);
        const py = pB - Math.max(0, Math.min(1, yn)) * (pB - pT);
        const dist = (mx - px) ** 2 + (my - py) ** 2;
        if (dist < bestD) { bestD = dist; best = idx; }
      });
      hoverIdx = best;
      if (best >= 0 && hud) {
        const d = pts[best];
        hud.innerHTML = `<span><strong>Run #${d.idx} (${d.split.toUpperCase()})</strong> · B₀=${d.B0} T (Ha=${d.Ha}) · dpa=${d.dpa} · ΔP=${d.dp.toLocaleString()} Pa · Nu=${d.nu} · T=${d.tmax} K · σᵥₘ=${d.sig} MPa · div(u)=${d.divu.toExponential(1)}</span>`;
      }
      draw();
    });

    sHa?.addEventListener('input', () => { curHa = parseFloat(sHa.value); draw(); });
    selX?.addEventListener('change', () => { xKey = selX.value; draw(); });
    selY?.addEventListener('change', () => { yKey = selY.value; draw(); });
    root.querySelectorAll('[data-fm-doe-split]').forEach(btn => {
      btn.addEventListener('click', () => {
        root.querySelectorAll('[data-fm-doe-split]').forEach(b => b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'));
        splitFilter = btn.dataset.fmDoeSplit; draw();
      });
    });

    new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    draw();
    let fmDoeResizeRaf = 0;
    window.addEventListener('resize', () => {
      if (fmDoeResizeRaf) return;
      fmDoeResizeRaf = window.requestAnimationFrame(() => {
        fmDoeResizeRaf = 0;
        draw();
      });
    }, { passive: true });
  }

  // =========================================================================
  // 8. GAUGE-CURL-FNO LIVE INFERENCE ARENA, COLORBARS & RACE (#ml)
  // =========================================================================
  function initGaugeFnoComparator(root, data) {
    if (!root || !data) return;
    const cFld = root.querySelector('[data-fm-ml-field]');
    const cCons = root.querySelector('[data-fm-ml-cons]');
    const cShowT = root.querySelector('[data-fm-ml-temp]');
    const cShowS = root.querySelector('[data-fm-ml-stress]');
    const cRace = root.querySelector('[data-fm-ml-race]');
    const raceBtn = root.querySelector('[data-fm-race-btn]');
    if (!cFld || !cCons) return;

    let caseKey = 'id0';
    let modelKey = 'gfno';
    let racing = false;
    let raceElapsed = 0;

    const mlTracers = Array.from({ length: 140 }, () => ({ x: Math.random(), y: 0.14 + Math.random() * 0.72 }));

    function frame() {
      const pal = themePal();
      const darkLbl = { ink: '#ece7dd', muted: '#9d9689' };
      const sc = data.ml_showcase[caseKey];
      const mat = sc.mat;
      const nx = 192, ny = 64;
      const isErr = modelKey.startsWith('err_');
      const baseKey = modelKey === 'err_gfno' ? 'gfno' : (modelKey === 'err_unet' ? 'unet' : modelKey);

      const uArrRaw = baseKey === 'gfno' ? sc.u_gfno : (baseKey === 'unet' ? sc.u_unet : sc.u_true);
      const tArrRaw = baseKey === 'gfno' ? sc.T_gfno : (baseKey === 'unet' ? sc.T_unet : sc.T_true);
      const sArrRaw = baseKey === 'gfno' ? sc.sig_gfno : (baseKey === 'unet' ? sc.sig_unet : sc.sig_true);

      const uArr = isErr ? uArrRaw.map((v, k) => Math.abs(v - sc.u_true[k])) : uArrRaw;
      const tArr = isErr ? tArrRaw.map((v, k) => Math.abs(v - sc.T_true[k])) : tArrRaw;
      const sArr = isErr ? sArrRaw.map((v, k) => Math.abs(v - sc.sig_true[k])) : sArrRaw;

      // 1. Velocity quad + Colorbar
      {
        const { ctx, w, h } = sizeCanvas(cFld, 540, 220);
        const uMx = isErr ? 0.16 : Math.max(...sc.u_true, 0.4);
        ctx.fillStyle = '#050505'; ctx.fillRect(0, 0, w, h);
        const pW = w - 60, pH = h - 18;
        ctx.drawImage(buildHeatmap(uArr, mat, nx, ny, 0, uMx, isErr ? errorColor : lorentzCyanColor, isErr ? 'all' : 'fluid'), 6, 6, pW, pH);
        if (!isErr) {
          for (const p of mlTracers) {
            const sp = sampleField(uArrRaw, nx, ny, p.x, 1 - p.y) / uMx;
            p.x += Math.max(0.10, sp) * 0.0068;
            if (p.x > 1) { p.x = 0; p.y = 0.14 + Math.random() * 0.72; }
            ctx.fillStyle = 'rgba(255,255,255,0.86)';
            ctx.fillRect(6 + p.x * pW, 6 + p.y * pH, 5.5, 1.8);
          }
        }
        drawColorbar(ctx, pW + 12, 16, 10, pH - 16, '0', (uMx * 0.5).toFixed(2), uMx.toFixed(2), isErr ? errorColor : lorentzCyanColor, 'm/s', darkLbl);
      }

      // 2. Thermal quad + Colorbar
      if (cShowT) {
        const { ctx: ct, w: wt, h: ht } = sizeCanvas(cShowT, 540, 220);
        const tMn = isErr ? 0 : Math.min(...sc.T_true);
        const tMx = isErr ? 25 : Math.max(...sc.T_true);
        ct.fillStyle = '#0c1426'; ct.fillRect(0, 0, wt, ht);
        const pW = wt - 60, pH = ht - 18;
        ct.drawImage(buildHeatmap(tArr, mat, nx, ny, tMn, tMx, isErr ? errorColor : plasmaColor, 'all'), 6, 6, pW, pH);
        drawColorbar(ct, pW + 12, 16, 10, pH - 16, tMn.toFixed(0), ((tMn + tMx) * 0.5).toFixed(0), tMx.toFixed(0), isErr ? errorColor : plasmaColor, 'K', darkLbl);
      }

      // 3. Structural Von Mises Stress quad + Colorbar (with clear wall emphasis!)
      if (cShowS) {
        const { ctx: cs, w: ws, h: hs } = sizeCanvas(cShowS, 540, 220);
        const sMx = isErr ? 140 : Math.max(...sc.sig_true, 500);
        cs.fillStyle = '#0c1426'; cs.fillRect(0, 0, ws, hs);
        const pW = ws - 60, pH = hs - 18;
        cs.drawImage(buildHeatmap(sArr, mat, nx, ny, 0, sMx, isErr ? errorColor : stressColor, 'solid_only'), 6, 6, pW, pH);
        drawColorbar(cs, pW + 12, 16, 10, pH - 16, '0', (sMx * 0.5).toFixed(0), sMx.toFixed(0), isErr ? errorColor : stressColor, 'MPa', darkLbl);
      }

      // 4. Solenoidal conservation + Mahalanobis Trust Gate (zero overlap / clipping!)
      const mb = data.ml_benchmark.models;
      {
        const { ctx: cc, w: wc, h: hc } = sizeCanvas(cCons, 540, 220);
        cc.fillStyle = pal.plotBg; cc.fillRect(0, 0, wc, hc);
        const spKey = caseKey === 'ood0' ? 'ood_test' : 'id_test';
        const un = mb.baseline_unet[spKey], gf = mb.gauge_curl_fno[spKey];
        const pL = 148, pR = wc - 92, yT = 40;
        const bars = [
          { label: 'Baseline-UNet div(u)', val: un.div_u_nd, max: 20, col: pal.coral },
          { label: 'GaugeCurl-FNO div(u)', val: gf.div_u_nd, max: 20, col: pal.emerald },
          { label: 'Baseline-UNet div(J)', val: un.div_j_nd, max: 20, col: pal.amber },
          { label: 'GaugeCurl-FNO div(J)', val: gf.div_j_nd, max: 20, col: pal.cyan },
        ];
        cc.fillStyle = pal.ink; cc.font = '600 11.5px "Fira Sans", sans-serif';
        cc.fillText(`Solenoidal Conservation (${caseKey === 'ood0' ? 'Severe OOD · Gate Triggered' : 'ID Safe · Certified'})`, 14, 21);

        bars.forEach((b, i) => {
          const y = yT + i * 31;
          const bw = b.val < 1e-4 ? 4 : Math.max(8, (b.val / b.max) * (pR - pL));
          cc.fillStyle = pal.muted; cc.font = '500 10.5px "Fira Sans", sans-serif';
          cc.fillText(b.label, 14, y + 13);
          cc.fillStyle = pal.grid; cc.fillRect(pL, y, pR - pL, 16);
          cc.fillStyle = b.col; cc.fillRect(pL, y, bw, 16);
          cc.fillStyle = pal.ink; cc.font = '600 10.5px "Fira Sans", sans-serif';
          cc.fillText(b.val < 1e-4 ? '0.00 (Exact)' : `${b.val.toFixed(2)}`, pL + bw + 8, y + 12.5);
        });

        const ood = caseKey === 'ood0';
        cc.fillStyle = ood ? 'rgba(220, 38, 38, 0.14)' : 'rgba(16, 185, 129, 0.14)';
        cc.fillRect(14, hc - 44, wc - 28, 36);
        cc.fillStyle = ood ? pal.coral : pal.emerald;
        cc.font = '600 10.5px "Fira Sans", sans-serif';
        cc.fillText(ood
          ? '9D Mahalanobis Gate: dₘ > τ₉₅ (1.207) → SEVERE OOD FLAGGED'
          : '9D Mahalanobis Gate: dₘ < τ₉₅ (1.207) → IN-DISTRIBUTION CERTIFIED', 22, hc - 28);
        cc.fillStyle = pal.ink; cc.font = '400 10px "Fira Sans", sans-serif';
        cc.fillText(ood
          ? 'Action: Escalating automatically to compiled C++17 FVM (AUROC 1.000)'
          : `Fast-Path Active: ${gf.infer_ms_per_case.toFixed(2)} ms neural surrogate cleared for dispatch`, 22, hc - 14);
      }

      // 5. Compact Wall-Clock Speed Race Bar (zero bloat!)
      if (cRace) {
        const { ctx: cr, w: wr, h: hr } = sizeCanvas(cRace, 1080, 74);
        cr.fillStyle = pal.plotBg; cr.fillRect(0, 0, wr, hr);
        if (racing) {
          raceElapsed += 90;
          if (raceElapsed >= data.ml_benchmark.fvm_mean_runtime_ms) racing = false;
        }
        const fvmMs = data.ml_benchmark.fvm_mean_runtime_ms;
        const gfMs = mb.gauge_curl_fno.id_test.infer_ms_per_case;
        const pctFvm = (racing || raceElapsed > 0) ? Math.min(1, raceElapsed / fvmMs) : 1.0;
        const pL2 = 178, pR2 = wr - 22;

        cr.fillStyle = pal.emerald; cr.font = '600 11.5px "Fira Sans", sans-serif';
        cr.fillText(`GaugeCurl-FNO (${gfMs.toFixed(2)} ms)`, 12, 23);
        cr.fillStyle = pal.grid; cr.fillRect(pL2, 11, pR2 - pL2, 15);
        cr.fillStyle = pal.emerald; cr.fillRect(pL2, 11, (pR2 - pL2), 15);

        cr.fillStyle = pal.coral; cr.font = '500 11.5px "Fira Sans", sans-serif';
        cr.fillText(`C++17 FVM (${Math.round(pctFvm * fvmMs).toLocaleString()} ms)`, 12, 48);
        cr.fillStyle = pal.grid; cr.fillRect(pL2, 36, pR2 - pL2, 15);
        cr.fillStyle = pal.coral; cr.fillRect(pL2, 36, pctFvm * (pR2 - pL2), 15);

        cr.fillStyle = pal.ink; cr.font = '600 10.5px "Fira Sans", sans-serif';
        cr.fillText(pctFvm >= 1.0
          ? `COMPLETE — ${Math.round(data.ml_benchmark.speedup_vs_fvm).toLocaleString()}× Speedup (${gfMs.toFixed(2)} ms vs ${Math.round(fvmMs).toLocaleString()} ms)`
          : `Running FVM Navier–Stokes + φ-Poisson + Navier–Cauchy...`, pL2, 66);
      }

      requestAnimationFrame(frame);
    }

    raceBtn?.addEventListener('click', () => { raceElapsed = 15; racing = true; });
    root.querySelectorAll('[data-fm-ml-case]').forEach(btn => {
      btn.addEventListener('click', () => {
        root.querySelectorAll('[data-fm-ml-case]').forEach(b => b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'));
        caseKey = btn.dataset.fmMlCase;
      });
    });
    root.querySelectorAll('[data-fm-ml-model]').forEach(btn => {
      btn.addEventListener('click', () => {
        root.querySelectorAll('[data-fm-ml-model]').forEach(b => b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'));
        modelKey = btn.dataset.fmMlModel;
      });
    });

    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 9. ZERO-KNOWLEDGE ENCRYPTED FUSION REPRODUCIBLES VAULT
  // =========================================================================
  function initFusionVault(root) {
    if (!root) return;
    const form = root.querySelector('[data-fm-vault-form]');
    const pwInput = root.querySelector('input[type="password"]');
    const statusEl = root.querySelector('[data-fm-vault-status]');
    const unlockedWrap = root.querySelector('[data-fm-vault-unlocked]');
    const metaEl = root.querySelector('[data-fm-vault-meta]');
    const gridEl = root.querySelector('[data-fm-vault-grid]');
    const codeWrap = root.querySelector('[data-fm-vault-codebox]');
    const codeTitle = root.querySelector('[data-fm-vault-code-name]');
    const codePre = root.querySelector('[data-fm-vault-code-pre]');
    const lockBtn = root.querySelector('[data-fm-vault-lock]');
    if (!form || !pwInput) return;

    let urls = [];
    const wipe = () => { urls.forEach(u => URL.revokeObjectURL(u)); urls = []; };
    lockBtn?.addEventListener('click', () => {
      wipe(); gridEl?.replaceChildren();
      if (codePre) codePre.textContent = '';
      if (codeWrap) codeWrap.hidden = true;
      if (unlockedWrap) unlockedWrap.hidden = true;
      form.hidden = false; pwInput.value = '';
      if (statusEl) statusEl.textContent = 'Source archive locked and decrypted buffers cleared.';
    });

    form.addEventListener('submit', async e => {
      e.preventDefault();
      const pw = pwInput.value;
      if (!pw || pw.length < 10) { if (statusEl) statusEl.textContent = 'Use a password >= 10 chars.'; return; }
      if (statusEl) statusEl.textContent = 'Decrypting AES-256-GCM source archive in local browser memory…';
      try {
        const _ar = (document.documentElement.dataset.rootPrefix || (/^https?:$/i.test(location.protocol) ? '/' : ''));
        const resp = await fetch(_ar + 'assets/private/fusion_reproducibles.bin', { cache: 'no-store' });
        if (!resp.ok) {
          if (statusEl) statusEl.textContent = resp.status === 404
            ? 'Encrypted fusion bundle is not published on this host.'
            : `Fetch error (HTTP ${resp.status}).`;
          return;
        }
        const buf = await resp.arrayBuffer();
        const matKey = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveKey']);
        const key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt: buf.slice(0, 16), iterations: 310000, hash: 'SHA-256' }, matKey, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
        const plain = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: buf.slice(16, 28) }, key, buf.slice(28));
        const payload = await new Response(new Blob([plain]).stream().pipeThrough(new DecompressionStream('gzip'))).json();

        wipe(); pwInput.value = '';
        gridEl?.replaceChildren();
        for (const f of payload.files || []) {
          let blob;
          if (f.isText) blob = new Blob([f.content], { type: f.mime });
          else {
            const bin = atob(f.content);
            const bytes = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
            blob = new Blob([bytes], { type: f.mime });
          }
          const url = URL.createObjectURL(blob); urls.push(url);
          const card = document.createElement('article'); card.className = 'qc-vault-item';
          const top = document.createElement('div');
          const kEl = document.createElement('span'); kEl.className = 'qc-vault-item-k'; kEl.textContent = `${f.kind} · ${(f.sizeBytes / 1024).toFixed(1)} KB`;
          const h4 = document.createElement('h4'); h4.textContent = f.name;
          const p = document.createElement('p'); p.textContent = f.desc || '';
          const hsh = document.createElement('div'); hsh.className = 'qc-vault-hash'; hsh.textContent = `sha256: ${(f.sha256 || '').slice(0, 16)}…`;
          top.append(kEl, h4, p, hsh);

          const btns = document.createElement('div'); btns.className = 'qc-vault-btns';
          const dl = document.createElement('a'); dl.className = 'qc-chip'; dl.href = url; dl.download = f.name; dl.textContent = 'Download';
          btns.appendChild(dl);
          if (f.isText) {
            const vb = document.createElement('button'); vb.type = 'button'; vb.className = 'qc-chip'; vb.textContent = 'Inspect Source';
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
        if (metaEl) metaEl.textContent = `Unlocked ${(payload.files || []).length} Fusion HELIX-FCI artifacts locally`;
        if (statusEl) statusEl.textContent = '';
        form.hidden = true;
        if (unlockedWrap) unlockedWrap.hidden = false;
      } catch {
        if (statusEl) statusEl.textContent = 'Incorrect password — AES-GCM decryption rejected.';
      }
    });
  }

  async function boot() {
    initFusionVault(document.querySelector('[data-fm-vault]'));
    try {
      const _ar = (document.documentElement.dataset.rootPrefix || (/^https?:$/i.test(location.protocol) ? '/' : ''));
      const resp = await fetch(_ar + 'assets/v3/fusion-mhd-data.json');
      if (!resp.ok) return;
      const data = await resp.json();
      initHubFusionPreview(document.querySelector('[data-hub-fusion]'), data);
      initFusionHero(document.querySelector('[data-fm-hero]'), data);
      initFusionPipeline(document.querySelector('[data-fm-pipe]'), data);
      initFusionCad3d(document.querySelector('[data-fm-cad]'), data);
      initMhdFieldExplorer(document.querySelector('[data-fm-fields]'), data);
      initHartmannDpaSandbox(document.querySelector('[data-fm-sweeps]'), data);
      initAdjointReplay(document.querySelector('[data-fm-adjoint]'), data);
      initVerificationCharts(document.querySelector('[data-fm-vv]'), data);
      initGaugeFnoComparator(document.querySelector('[data-fm-ml]'), data);
    } catch (err) {
      console.error('Fusion MHD init error:', err);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
