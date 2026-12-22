(() => {
  'use strict';

  const SUP = { '0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹','-':'⁻','+':'⁺','.':'·' };
  const toSup = (s) => String(s).replace(/./g, (c) => SUP[c] || c);

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  let cachedPal = null;
  function readPalette() {
    const cs = getComputedStyle(document.documentElement);
    const isLight = document.documentElement.dataset.theme === 'light';
    return {
      isLight,
      bg: cs.getPropertyValue('--bg').trim() || (isLight ? '#f9f5ec' : '#000000'),
      surface: cs.getPropertyValue('--surface-solid').trim() || (isLight ? '#ffffff' : '#090806'),
      ink: cs.getPropertyValue('--ink').trim() || (isLight ? '#181410' : '#f5efe4'),
      ink2: cs.getPropertyValue('--ink-2').trim() || (isLight ? '#3d352a' : '#cdc5b7'),
      ink3: cs.getPropertyValue('--ink-3').trim() || (isLight ? '#665b4c' : '#999082'),
      rule: cs.getPropertyValue('--rule').trim() || (isLight ? '#e4d9c8' : '#353027'),
      rule2: cs.getPropertyValue('--rule-2').trim() || (isLight ? '#c9b79e' : '#574e3f'),
      disk: cs.getPropertyValue('--disk').trim() || (isLight ? '#c2550a' : '#ffb347'),
      blue: isLight ? '#2355a8' : '#6c98eb',
      teal: isLight ? '#14775d' : '#57bfa1',
      coral: isLight ? '#b43d25' : '#e06d53',
      violet: isLight ? '#6b42a6' : '#a786df',
      gridAlpha: isLight ? 'rgba(29,26,22,0.08)' : 'rgba(236,231,221,0.08)',
      amberSoft: isLight ? 'rgba(166,90,26,0.16)' : 'rgba(227,167,100,0.18)',
      blueSoft: isLight ? 'rgba(35,85,168,0.13)' : 'rgba(108,152,235,0.17)',
      tealSoft: isLight ? 'rgba(20,119,93,0.14)' : 'rgba(87,191,161,0.18)',
      coralSoft: isLight ? 'rgba(180,61,37,0.14)' : 'rgba(224,109,83,0.16)',
      badgeBg: isLight ? 'rgba(255,250,243,0.92)' : 'rgba(8,8,8,0.88)',
    };
  }
  function palette() {
    if (!cachedPal) cachedPal = readPalette();
    return cachedPal;
  }

  function sizeCanvas(canvas, aspectFallback = 0.56) {
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(280, Math.round(rect.width || canvas.parentElement.clientWidth || 640));
    const attrH = Number(canvas.getAttribute('height')) || Math.round(w * aspectFallback);
    const attrW = Number(canvas.getAttribute('width')) || w;
    const h = rect.height > 40 ? Math.round(rect.height) : Math.round(w * (attrH / attrW));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h };
  }

  function hslPhase(phi, alpha = 1) {
    const deg = ((phi * 180 / Math.PI) % 360 + 360) % 360;
    return `hsla(${deg.toFixed(0)}, 74%, 62%, ${alpha})`;
  }

  function drawBadge(ctx, text, x, y, bgCol, strokeCol, textCol, align = 'center') {
    ctx.save();
    ctx.font = '500 11px "Fira Sans", system-ui, sans-serif';
    const tw = ctx.measureText(text).width;
    const pw = tw + 12;
    const ph = 20;
    const bx = align === 'left' ? x : align === 'right' ? x - pw : x - pw * 0.5;
    const by = y - ph * 0.5;
    ctx.fillStyle = bgCol;
    ctx.strokeStyle = strokeCol;
    ctx.lineWidth = 1;
    ctx.beginPath();
    if (typeof ctx.roundRect === 'function') ctx.roundRect(bx, by, pw, ph, 2);
    else ctx.rect(bx, by, pw, ph);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = textCol;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, bx + pw * 0.5, y + 0.5);
    ctx.restore();
  }

  function drawLegendStrip(ctx, items, xStart, yCenter, pal) {
    ctx.save();
    ctx.font = '400 11px "Fira Sans", system-ui, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    let x = xStart;
    items.forEach((it) => {
      ctx.fillStyle = it.color;
      if (it.dashed) {
        ctx.strokeStyle = it.color;
        ctx.lineWidth = 1.6;
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(x, yCenter);
        ctx.lineTo(x + 12, yCenter);
        ctx.stroke();
        ctx.setLineDash([]);
      } else {
        ctx.fillRect(x, yCenter - 2.5, 10, 5);
      }
      ctx.fillStyle = pal.ink2;
      ctx.fillText(it.label, x + 16, yCenter + 0.5);
      x += 26 + ctx.measureText(it.label).width;
    });
    ctx.restore();
  }

  function drawAxes(ctx, pad, w, h, xLabel, yLabel, pal) {
    ctx.save();
    ctx.strokeStyle = pal.rule2;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, pad.t);
    ctx.lineTo(pad.l, h - pad.b);
    ctx.lineTo(w - pad.r, h - pad.b);
    ctx.stroke();

    ctx.fillStyle = pal.ink3;
    ctx.font = '11px "Fira Sans", system-ui, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText(xLabel, w - pad.r, h - 8);
    if (yLabel) {
      ctx.textAlign = 'left';
      ctx.fillText(yLabel, pad.l + 4, pad.t - 6);
    }
    ctx.restore();
  }

  /* ------------------------------------------------------------------------
     0. Hero Feynman Interference & Spacetime Metric Field
     ------------------------------------------------------------------------ */
  function initHero() {
    const canvas = document.querySelector('[data-qw-hero]');
    if (!canvas) return () => {};
    const pointer = { x: 0.72, y: 0.44 };
    let t = 0;

    canvas.parentElement.addEventListener('pointermove', (ev) => {
      const r = canvas.getBoundingClientRect();
      pointer.x = (ev.clientX - r.left) / Math.max(1, r.width);
      pointer.y = (ev.clientY - r.top) / Math.max(1, r.height);
    });

    function render(dt) {
      t += dt * (reducedMotion.matches ? 0.35 : 0.85);
      const { ctx, w, h } = sizeCanvas(canvas, 0.55);
      ctx.clearRect(0, 0, w, h);

      const cx = w * pointer.x;
      const cy = h * pointer.y;

      // Deep spacetime potential well glow
      const halo = ctx.createRadialGradient(cx, cy, 8, cx, cy, Math.max(w, h) * 0.65);
      halo.addColorStop(0, 'rgba(227, 167, 100, 0.32)');
      halo.addColorStop(0.32, 'rgba(87, 191, 161, 0.14)');
      halo.addColorStop(0.62, 'rgba(108, 152, 235, 0.10)');
      halo.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = halo;
      ctx.fillRect(0, 0, w, h);

      // Subtle gravitationally warped coordinate grid near focal probe
      ctx.strokeStyle = 'rgba(236, 231, 221, 0.08)';
      ctx.lineWidth = 1;
      for (let gx = 0.08; gx < 1; gx += 0.09) {
        ctx.beginPath();
        for (let i = 0; i <= 32; i++) {
          const gy = i / 32;
          const dx = gx - pointer.x;
          const dy = gy - pointer.y;
          const r2 = dx * dx + dy * dy + 0.018;
          const warp = 0.016 / r2;
          const px = (gx - dx * Math.min(0.45, warp)) * w;
          const py = (gy - dy * Math.min(0.45, warp)) * h;
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.stroke();
      }

      // Interfering path-integral wavefront filaments
      const nLines = 28;
      for (let j = 0; j < nLines; j++) {
        const frac = j / (nLines - 1);
        const y0 = h * (0.1 + 0.8 * frac);
        const distCenter = Math.abs(frac - pointer.y);
        const weight = Math.exp(-distCenter * distCenter * 7.5);
        const phaseShift = j * 0.36 - t * (0.85 + 0.14 * Math.sin(j * 0.7));

        ctx.beginPath();
        const steps = 110;
        for (let i = 0; i <= steps; i++) {
          const u = i / steps;
          const x = u * w;
          const dx = (u - pointer.x) * 3.0;
          const env = Math.exp(-dx * dx * 1.25);
          const wave =
            20 * Math.sin(u * 10.5 + phaseShift) * (0.32 + 0.88 * weight) +
            12 * Math.cos(u * 19.0 - t * 1.35 + j * 0.55) * env;
          const y = y0 + wave + (pointer.y - 0.5) * 38 * env * (frac - 0.5);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        const alpha = 0.14 + 0.42 * weight;
        ctx.strokeStyle = j % 4 === 0
          ? `rgba(108, 152, 235, ${alpha.toFixed(3)})`
          : j % 5 === 0
            ? `rgba(87, 191, 161, ${alpha.toFixed(3)})`
            : `rgba(227, 167, 100, ${alpha.toFixed(3)})`;
        ctx.lineWidth = weight > 0.72 ? 1.85 : 1.05;
        ctx.stroke();
      }

      // Stationary-phase classical extremal arc + riding probability quanta
      ctx.beginPath();
      for (let i = 0; i <= 100; i++) {
        const u = i / 100;
        const x = u * w;
        const y = h * (0.5 + (pointer.y - 0.5) * 0.32 * Math.sin(u * Math.PI) - 0.11 * Math.sin(u * Math.PI));
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = 'rgba(243, 196, 139, 0.78)';
      ctx.lineWidth = 1.65;
      ctx.setLineDash([5, 5]);
      ctx.stroke();
      ctx.setLineDash([]);

      for (let q = 0; q < 5; q++) {
        const u = ((t * 0.2 + q * 0.2) % 1);
        const qx = u * w;
        const qy = h * (0.5 + (pointer.y - 0.5) * 0.32 * Math.sin(u * Math.PI) - 0.11 * Math.sin(u * Math.PI));
        ctx.beginPath();
        ctx.arc(qx, qy, 8, 0, Math.PI * 2);
        ctx.fillStyle = q % 2 === 0 ? 'rgba(247, 214, 168, 0.22)' : 'rgba(87, 191, 161, 0.22)';
        ctx.fill();
        ctx.beginPath();
        ctx.arc(qx, qy, 3.6, 0, Math.PI * 2);
        ctx.fillStyle = q % 2 === 0 ? 'rgba(247, 214, 168, 0.96)' : 'rgba(87, 191, 161, 0.94)';
        ctx.fill();
      }
    }

    render(0);
    return render;
  }

  /* ------------------------------------------------------------------------
     0b. Interactive 3D Draggable Bronstein Cube of Physical Constants
     ------------------------------------------------------------------------ */
  function initCube() {
    const root = document.querySelector('[data-qw-cube]');
    if (!root) return () => {};
    const canvas = root.querySelector('canvas');
    const titleEl = root.querySelector('[data-cube-title]');
    const descEl = root.querySelector('[data-cube-desc]');
    const eqEl = root.querySelector('[data-cube-eq]');
    const scaleEl = root.querySelector('[data-cube-scale]');
    const buttons = [...root.querySelectorAll('[data-const]')];

    const state = { c: true, h: true, g: false };
    let yaw = 0.58;
    let pitch = 0.42;
    let drag = null;

    const VERTICES = {
      '000': { title: 'Classical Mechanics', eq: 'F = m d²x/dt²,   {x, p} = 1', scale: 'v ≪ c,  S ≫ ħ,  Φ ≪ c²', desc: 'Deterministic trajectories over absolute time; relativistic cone, quantum discreteness, and spacetime curvature vanish.' },
      '100': { title: 'Special Relativity', eq: 'ds² = −c²dt² + dx²,   E² = p²c² + m²c⁴', scale: 'v → c', desc: 'Invariant light cones couple space and time via c over a flat, non-dynamical Minkowski metric.' },
      '010': { title: 'Quantum Mechanics', eq: '[x̂, p̂] = iħ,   iħ ∂ₜ ψ = Ĥ ψ', scale: 'Δx Δp ≥ ħ/2', desc: 'Linear unitary Hilbert-space amplitudes and tunneling over fixed Newtonian time.' },
      '001': { title: 'Newtonian Gravitation', eq: '∇²Φ = 4π Gₙ ρ', scale: 'rₛ ≪ r,  S ≫ ħ', desc: 'Instantaneous inverse-square gravitational field without horizons or zero-point noise.' },
      '110': { title: 'Relativistic Quantum Field Theory', eq: 'Z = ∫ Dφ exp(i S[φ]/ħ),   μ dg/dμ = β(g)', scale: 'λᴄ = ħ / (mc)', desc: 'Excitations of operator fields over Minkowski spacetime; couplings run logarithmically with energy.' },
      '101': { title: 'General Relativity', eq: 'G_μν + Λ g_μν = (8π Gₙ / c⁴) T_μν', scale: 'rₛ = 2 Gₙ M / c²', desc: 'Dynamic spacetime curvature produces horizons and singularities without quantum coherence.' },
      '011': { title: 'Low-Energy Quantum Gravity', eq: 'iħ ∂ₜ ψ = −(ħ²/2m)∇²ψ + m Φ̂ₙ ψ', scale: 'E_G ~ Gₙ m² / R', desc: 'Weak-field interface tested by matter-wave interferometry and gravitationally induced entanglement probes.' },
      '111': { title: 'Quantum Gravity (Planck Regime)', eq: 'ℓₚ = √(ħ Gₙ / c³) ≈ 1.616 × 10⁻³⁵ m', scale: 'Mₚ = √(ħ c / Gₙ) ≈ 1.22 × 10¹⁹ GeV', desc: 'Compton wavelength intersects Schwarzschild radius; probing smaller distances traps energy inside black holes.' },
    };

    const currentKey = () => `${state.c ? 1 : 0}${state.h ? 1 : 0}${state.g ? 1 : 0}`;

    function syncText() {
      const v = VERTICES[currentKey()];
      titleEl.textContent = v.title;
      eqEl.textContent = v.eq;
      scaleEl.textContent = v.scale;
      descEl.textContent = v.desc;
      buttons.forEach((b) => b.setAttribute('aria-pressed', state[b.dataset.const] ? 'true' : 'false'));
    }

    buttons.forEach((b) => {
      b.addEventListener('click', () => {
        state[b.dataset.const] = !state[b.dataset.const];
        syncText();
        draw(0);
      });
    });

    canvas.addEventListener('pointerdown', (ev) => {
      drag = { x: ev.clientX, y: ev.clientY, yaw, pitch };
      canvas.setPointerCapture(ev.pointerId);
    });
    canvas.addEventListener('pointermove', (ev) => {
      if (!drag) return;
      yaw = drag.yaw + (ev.clientX - drag.x) * 0.008;
      pitch = Math.max(-1.0, Math.min(1.0, drag.pitch + (ev.clientY - drag.y) * 0.008));
      draw(0);
    });
    canvas.addEventListener('pointerup', () => { drag = null; });
    canvas.addEventListener('pointercancel', () => { drag = null; });

    function project(x, y, z, w, h) {
      const cx = x - 0.5;
      const cy = y - 0.5;
      const cz = z - 0.5;
      const ct = Math.cos(yaw), st = Math.sin(yaw);
      const rx = cx * ct - cz * st;
      const rz = cx * st + cz * ct;
      const cp = Math.cos(pitch), sp = Math.sin(pitch);
      const ry = cy * cp - rz * sp;
      const depth = cy * sp + rz * cp;
      const sc = Math.min(w, h) * 0.44 * (1 + depth * 0.16);
      return { sx: w * 0.52 + rx * sc, sy: h * 0.52 - ry * sc, depth };
    }

    function draw(dt) {
      if (!drag) yaw += dt * 0.22;
      const pal = palette();
      const { ctx, w, h } = sizeCanvas(canvas, 0.68);
      ctx.clearRect(0, 0, w, h);

      drawLegendStrip(ctx, [
        { color: pal.blue, label: '1/c' },
        { color: pal.teal, label: 'ħ' },
        { color: pal.coral, label: 'Gₙ' },
      ], 14, 16, pal);

      const pts = {};
      for (let c = 0; c <= 1; c++) {
        for (let hq = 0; hq <= 1; hq++) {
          for (let g = 0; g <= 1; g++) pts[`${c}${hq}${g}`] = project(c, hq, g, w, h);
        }
      }

      const active = currentKey();
      const keys = Object.keys(pts);

      // Edges
      for (let i = 0; i < keys.length; i++) {
        for (let j = i + 1; j < keys.length; j++) {
          const a = keys[i], b = keys[j];
          if ((a[0] !== b[0]) + (a[1] !== b[1]) + (a[2] !== b[2]) !== 1) continue;
          const p1 = pts[a], p2 = pts[b];
          const hot = a === active || b === active;
          ctx.beginPath();
          ctx.moveTo(p1.sx, p1.sy);
          ctx.lineTo(p2.sx, p2.sy);
          ctx.strokeStyle = hot ? pal.disk : pal.rule2;
          ctx.lineWidth = hot ? 1.8 : 1.05;
          ctx.globalAlpha = hot ? 0.9 : 0.65;
          ctx.stroke();
        }
      }
      ctx.globalAlpha = 1;

      // Coordinate axis highlights from origin
      [
        { to: '100', col: pal.blue },
        { to: '010', col: pal.teal },
        { to: '001', col: pal.coral },
      ].forEach((ax) => {
        ctx.beginPath();
        ctx.moveTo(pts['000'].sx, pts['000'].sy);
        ctx.lineTo(pts[ax.to].sx, pts[ax.to].sy);
        ctx.strokeStyle = ax.col;
        ctx.lineWidth = 2.4;
        ctx.stroke();
      });

      const shortName = { '000': 'CM', '100': 'SR', '010': 'QM', '001': 'NG', '110': 'QFT', '101': 'GR', '011': 'QG (low-E)', '111': 'QG' };
      const center = { x: w * 0.52, y: h * 0.52 };
      const sorted = keys.slice().sort((a, b) => pts[a].depth - pts[b].depth);

      sorted.forEach((k) => {
        const p = pts[k];
        const isSel = k === active;
        if (isSel) {
          ctx.beginPath();
          ctx.arc(p.sx, p.sy, 17, 0, Math.PI * 2);
          ctx.fillStyle = pal.amberSoft;
          ctx.fill();
        }
        ctx.beginPath();
        ctx.arc(p.sx, p.sy, isSel ? 6.5 : 4.2, 0, Math.PI * 2);
        ctx.fillStyle = isSel ? pal.disk : pal.surface;
        ctx.fill();
        ctx.lineWidth = isSel ? 2 : 1.3;
        ctx.strokeStyle = isSel ? pal.ink : pal.ink3;
        ctx.stroke();

        // Offset labels radially away from center so zero vertex overlap occurs
        const dx = p.sx - center.x;
        const dy = p.sy - center.y;
        const len = Math.max(1, Math.hypot(dx, dy));
        const lx = p.sx + (dx / len) * 20;
        const ly = p.sy + (dy / len) * 14;
        drawBadge(
          ctx,
          shortName[k],
          lx,
          ly,
          isSel ? pal.disk : pal.badgeBg,
          isSel ? pal.disk : pal.rule2,
          isSel ? pal.bg : pal.ink2,
          'center'
        );
      });

      ctx.fillStyle = pal.ink3;
      ctx.font = '10.5px "Fira Sans", system-ui, sans-serif';
      ctx.textAlign = 'right';
      ctx.fillText('Drag to rotate cube', w - 12, h - 10);
    }

    syncText();
    draw(0);
    return draw;
  }

  /* ------------------------------------------------------------------------
     1. Exact Unitary Crank-Nicolson 1D Schrodinger Wavepacket Solver
     ------------------------------------------------------------------------ */
  function initQM() {
    const root = document.querySelector('[data-qw-qm]');
    if (!root) return () => {};
    const mainCanvas = root.querySelector('[data-qm-wave]');
    const specCanvas = root.querySelector('[data-qm-spec]');
    const tabBtns = [...root.querySelectorAll('[data-qm-preset]')];
    const playBtn = root.querySelector('[data-qm-play]');
    const resetBtn = root.querySelector('[data-qm-reset]');
    const sliders = {
      v0: root.querySelector('input[name="v0"]'),
      k0: root.querySelector('input[name="k0"]'),
      hbar: root.querySelector('input[name="hbar"]'),
      sig: root.querySelector('input[name="sig"]'),
    };
    const outs = {
      v0: root.querySelector('output[data-out="v0"]'),
      k0: root.querySelector('output[data-out="k0"]'),
      hbar: root.querySelector('output[data-out="hbar"]'),
      sig: root.querySelector('output[data-out="sig"]'),
    };
    const kpis = {
      norm: root.querySelector('[data-kpi="norm"]'),
      trans: root.querySelector('[data-kpi="trans"]'),
      uncert: root.querySelector('[data-kpi="uncert"]'),
      ehren: root.querySelector('[data-kpi="ehren"]'),
    };

    const N = 220;
    const xmin = -12, xmax = 12;
    const dx = (xmax - xmin) / (N + 1);
    const dt = 0.015;
    const xGrid = new Float64Array(N);
    const V = new Float64Array(N);
    const psiRe = new Float64Array(N);
    const psiIm = new Float64Array(N);
    for (let i = 0; i < N; i++) xGrid[i] = xmin + (i + 1) * dx;

    const cPrimeRe = new Float64Array(N);
    const cPrimeIm = new Float64Array(N);
    const rhsRe = new Float64Array(N);
    const rhsIm = new Float64Array(N);
    const trail = [];

    let preset = 'barrier';
    let running = true;
    let simTime = 0;
    let launchX = -5.4;
    let hoverWave = null;

    const params = () => ({
      v0: Number(sliders.v0.value),
      k0: Number(sliders.k0.value),
      hbar: Number(sliders.hbar.value),
      sig: Number(sliders.sig.value),
    });

    function buildPotential() {
      const { v0 } = params();
      for (let i = 0; i < N; i++) {
        const x = xGrid[i];
        if (preset === 'barrier') V[i] = v0 * Math.exp(-((x - 1.2) ** 2) / 0.42);
        else if (preset === 'doublewell') V[i] = Math.min(28, 0.55 * v0 * (((x / 3.2) ** 2 - 1) ** 2));
        else if (preset === 'doublebar') V[i] = v0 * (Math.exp(-((x + 0.6) ** 2) / 0.24) + Math.exp(-((x - 2.8) ** 2) / 0.24));
        else V[i] = Math.min(30, 0.045 * v0 * x * x);
      }
      const { hbar } = params();
      const alpha = (hbar * dt) / (4 * dx * dx);
      let dRe = 1, dIm = 2 * alpha + (dt / (2 * hbar)) * V[0];
      let d2 = dRe * dRe + dIm * dIm;
      cPrimeRe[0] = ((-alpha) * dIm) / d2;
      cPrimeIm[0] = ((-alpha) * dRe) / d2;
      for (let i = 1; i < N; i++) {
        dRe = 1 - alpha * cPrimeIm[i - 1];
        dIm = (2 * alpha + (dt / (2 * hbar)) * V[i]) + alpha * cPrimeRe[i - 1];
        d2 = dRe * dRe + dIm * dIm;
        if (i < N - 1) {
          cPrimeRe[i] = ((-alpha) * dIm) / d2;
          cPrimeIm[i] = ((-alpha) * dRe) / d2;
        }
      }
    }

    function initPacket(x0 = launchX) {
      launchX = Math.max(xmin + 1.5, Math.min(xmax - 1.5, x0));
      const { k0, sig, hbar } = params();
      const kWave = k0 / hbar;
      let normSq = 0;
      for (let i = 0; i < N; i++) {
        const x = xGrid[i];
        const env = Math.exp(-((x - launchX) ** 2) / (4 * sig * sig));
        psiRe[i] = env * Math.cos(kWave * x);
        psiIm[i] = env * Math.sin(kWave * x);
        normSq += (psiRe[i] ** 2 + psiIm[i] ** 2) * dx;
      }
      const inv = 1 / Math.sqrt(normSq);
      for (let i = 0; i < N; i++) { psiRe[i] *= inv; psiIm[i] *= inv; }
      trail.length = 0;
      simTime = 0;
    }

    function stepCN() {
      const { hbar } = params();
      const alpha = (hbar * dt) / (4 * dx * dx);
      for (let i = 0; i < N; i++) {
        const bj = 2 * alpha + (dt / (2 * hbar)) * V[i];
        const lRe = i > 0 ? psiRe[i - 1] : 0, lIm = i > 0 ? psiIm[i - 1] : 0;
        const rRe = i < N - 1 ? psiRe[i + 1] : 0, rIm = i < N - 1 ? psiIm[i + 1] : 0;
        rhsRe[i] = psiRe[i] + bj * psiIm[i] - alpha * (lIm + rIm);
        rhsIm[i] = psiIm[i] - bj * psiRe[i] + alpha * (lRe + rRe);
      }
      const dPrimeRe = new Float64Array(N), dPrimeIm = new Float64Array(N);
      const b0Im = 2 * alpha + (dt / (2 * hbar)) * V[0], d0 = 1 + b0Im * b0Im;
      dPrimeRe[0] = (rhsRe[0] + rhsIm[0] * b0Im) / d0;
      dPrimeIm[0] = (rhsIm[0] - rhsRe[0] * b0Im) / d0;
      for (let i = 1; i < N; i++) {
        const biIm = 2 * alpha + (dt / (2 * hbar)) * V[i];
        const prRe = 1 - alpha * cPrimeIm[i - 1];
        const prIm = biIm + alpha * cPrimeRe[i - 1];
        const numRe = rhsRe[i] - alpha * dPrimeIm[i - 1];
        const numIm = rhsIm[i] + alpha * dPrimeRe[i - 1];
        const den = prRe * prRe + prIm * prIm;
        dPrimeRe[i] = (numRe * prRe + numIm * prIm) / den;
        dPrimeIm[i] = (numIm * prRe - numRe * prIm) / den;
      }
      psiRe[N - 1] = dPrimeRe[N - 1];
      psiIm[N - 1] = dPrimeIm[N - 1];
      for (let i = N - 2; i >= 0; i--) {
        psiRe[i] = dPrimeRe[i] - (cPrimeRe[i] * psiRe[i + 1] - cPrimeIm[i] * psiIm[i + 1]);
        psiIm[i] = dPrimeIm[i] - (cPrimeRe[i] * psiIm[i + 1] + cPrimeIm[i] * psiRe[i + 1]);
      }
    }

    function measure() {
      const { hbar } = params();
      let norm = 0, trans = 0, xMean = 0, x2Mean = 0, pMean = 0, p2Mean = 0;
      const splitX = preset === 'doublebar' ? 3.2 : 1.8;
      for (let i = 0; i < N; i++) {
        const rho = psiRe[i] ** 2 + psiIm[i] ** 2;
        const x = xGrid[i];
        norm += rho * dx;
        if (x > splitX) trans += rho * dx;
        xMean += x * rho * dx;
        x2Mean += x * x * rho * dx;
        if (i > 0 && i < N - 1) {
          const dRe = (psiRe[i + 1] - psiRe[i - 1]) / (2 * dx);
          const dIm = (psiIm[i + 1] - psiIm[i - 1]) / (2 * dx);
          pMean += hbar * (psiRe[i] * dIm - psiIm[i] * dRe) * dx;
          p2Mean += hbar * hbar * (dRe * dRe + dIm * dIm) * dx;
        }
      }
      const dxStd = Math.sqrt(Math.max(1e-12, x2Mean - xMean * xMean));
      const dpStd = Math.sqrt(Math.max(1e-12, p2Mean - pMean * pMean));
      return { norm, trans, xMean, ratio: (dxStd * dpStd) / (0.5 * hbar) };
    }

    function syncOutputs() {
      const p = params();
      outs.v0.textContent = p.v0.toFixed(1);
      outs.k0.textContent = p.k0.toFixed(1);
      outs.hbar.textContent = p.hbar.toFixed(2);
      outs.sig.textContent = p.sig.toFixed(2);
    }

    function draw(dtFrame = 0) {
      if (running && dtFrame > 0) {
        for (let s = 0; s < 2; s++) stepCN();
        simTime += dt * 2;
        if ((preset === 'barrier' || preset === 'doublebar') && simTime > 6.4) {
          initPacket(launchX);
        }
      }
      const pal = palette();
      const m = measure();
      if (trail.length === 0 || Math.abs(trail[trail.length - 1] - m.xMean) > 0.02) {
        trail.push(m.xMean);
        if (trail.length > 48) trail.shift();
      }

      kpis.norm.textContent = m.norm.toFixed(12);
      kpis.trans.textContent = `${(m.trans * 100).toFixed(1)}%`;
      kpis.uncert.textContent = `${m.ratio.toFixed(3)} · (ħ/2)`;
      kpis.ehren.textContent = `${m.xMean.toFixed(2)} a₀`;

      // Spatial wavefunction canvas
      {
        const { ctx, w, h } = sizeCanvas(mainCanvas, 0.52);
        ctx.clearRect(0, 0, w, h);
        const pad = { l: 48, r: 20, t: 40, b: 36 };
        const pw = w - pad.l - pad.r;
        const ph = h - pad.t - pad.b;
        const xToPx = (x) => pad.l + ((x - xmin) / (xmax - xmin)) * pw;
        const baseZero = pad.t + ph * 0.88;

        drawLegendStrip(ctx, [
          { color: pal.disk, label: '|ψ|² (phase colored)' },
          { color: pal.blue, label: 'Potential V(x)' },
          { color: pal.teal, dashed: true, label: 'Kinetic energy E₀' },
          { color: pal.ink, dashed: true, label: '⟨x̂⟩' },
        ], pad.l, 16, pal);

        ctx.strokeStyle = pal.gridAlpha;
        ctx.fillStyle = pal.ink3;
        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        [-10, -5, 0, 5, 10].forEach((gx) => {
          const px = xToPx(gx);
          ctx.beginPath();
          ctx.moveTo(px, pad.t);
          ctx.lineTo(px, h - pad.b);
          ctx.stroke();
          ctx.textAlign = 'center';
          ctx.fillText(String(gx), px, h - pad.b + 14);
        });

        let maxRho = 0.35;
        for (let i = 0; i < N; i++) {
          const rho = psiRe[i] ** 2 + psiIm[i] ** 2;
          if (rho > maxRho) maxRho = rho;
        }
        const { k0 } = params();
        const eKin = 0.5 * k0 * k0;
        const maxV = Math.max(8, eKin * 1.2, ...Array.from(V));
        const scaleRho = (ph * 0.72) / maxRho;
        const scaleV = (ph * 0.68) / maxV;

        // Incident kinetic energy line E0 = p0^2 / 2m
        const eY = baseZero - eKin * scaleV;
        ctx.strokeStyle = pal.teal;
        ctx.setLineDash([4, 4]);
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        ctx.moveTo(pad.l, eY);
        ctx.lineTo(pad.l + pw, eY);
        ctx.stroke();
        ctx.setLineDash([]);

        // V(x) contour
        ctx.beginPath();
        ctx.moveTo(xToPx(xGrid[0]), baseZero);
        for (let i = 0; i < N; i++) ctx.lineTo(xToPx(xGrid[i]), baseZero - V[i] * scaleV);
        ctx.lineTo(xToPx(xGrid[N - 1]), baseZero);
        ctx.closePath();
        ctx.fillStyle = pal.blueSoft;
        ctx.fill();
        ctx.strokeStyle = pal.blue;
        ctx.lineWidth = 1.6;
        ctx.stroke();

        // Phase colored probability carpet
        const barW = pw / N + 0.75;
        for (let i = 0; i < N; i++) {
          const rho = psiRe[i] ** 2 + psiIm[i] ** 2;
          if (rho < 1e-4) continue;
          const barH = rho * scaleRho;
          const phi = Math.atan2(psiIm[i], psiRe[i]);
          ctx.fillStyle = hslPhase(phi, 0.62);
          ctx.fillRect(xToPx(xGrid[i]) - barW * 0.5, baseZero - barH, barW, barH);
        }

        // Crisp probability outline
        ctx.beginPath();
        for (let i = 0; i < N; i++) {
          const px = xToPx(xGrid[i]);
          const py = baseZero - (psiRe[i] ** 2 + psiIm[i] ** 2) * scaleRho;
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.ink;
        ctx.lineWidth = 1.8;
        ctx.stroke();

        // Ehrenfest ghost trail + active centroid bead
        trail.forEach((tx, idx) => {
          ctx.fillStyle = pal.disk;
          ctx.globalAlpha = 0.08 + 0.55 * (idx / trail.length);
          ctx.beginPath();
          ctx.arc(xToPx(tx), baseZero + 8, 2.2, 0, Math.PI * 2);
          ctx.fill();
        });
        ctx.globalAlpha = 1;

        const ex = xToPx(m.xMean);
        ctx.strokeStyle = pal.ink;
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(ex, pad.t);
        ctx.lineTo(ex, baseZero + 8);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = pal.disk;
        ctx.beginPath();
        ctx.arc(ex, baseZero + 8, 4.5, 0, Math.PI * 2);
        ctx.fill();

        if (hoverWave !== null && hoverWave >= pad.l && hoverWave <= pad.l + pw) {
          const frac = (hoverWave - pad.l) / pw;
          const idx = Math.max(0, Math.min(N - 1, Math.round(frac * (N - 1))));
          const rho = psiRe[idx] ** 2 + psiIm[idx] ** 2;
          ctx.strokeStyle = pal.rule2;
          ctx.beginPath();
          ctx.moveTo(hoverWave, pad.t);
          ctx.lineTo(hoverWave, baseZero);
          ctx.stroke();
          drawBadge(ctx, `x=${xGrid[idx].toFixed(1)} |ψ|²=${rho.toFixed(2)} V=${V[idx].toFixed(1)}`,
            Math.min(w - 110, Math.max(110, hoverWave)), pad.t + 12, pal.badgeBg, pal.rule2, pal.ink);
        }

        drawAxes(ctx, pad, w, h, 'position  x / a₀', '', pal);
      }

      // Momentum spectrum canvas
      {
        const sp = sizeCanvas(specCanvas, 0.34);
        const sctx = sp.ctx;
        sctx.clearRect(0, 0, sp.w, sp.h);
        const spad = { l: 48, r: 20, t: 36, b: 34 };
        const sw = sp.w - spad.l - spad.r;
        const sh = sp.h - spad.t - spad.b;
        const nBins = 96;
        const pMin = -9, pMax = 9;
        const { hbar, k0 } = params();
        const spec = new Float64Array(nBins);
        let maxSpec = 0.05;

        for (let b = 0; b < nBins; b++) {
          const pVal = pMin + (b / (nBins - 1)) * (pMax - pMin);
          const kVal = pVal / hbar;
          let re = 0, im = 0;
          for (let i = 0; i < N; i += 2) {
            const ang = -kVal * xGrid[i];
            const c = Math.cos(ang), s = Math.sin(ang);
            re += (psiRe[i] * c - psiIm[i] * s) * dx * 2;
            im += (psiRe[i] * s + psiIm[i] * c) * dx * 2;
          }
          spec[b] = (re * re + im * im) / (2 * Math.PI * hbar);
          if (spec[b] > maxSpec) maxSpec = spec[b];
        }

        drawLegendStrip(sctx, [
          { color: pal.coral, label: 'Reflected (p < 0)' },
          { color: pal.teal, label: 'Transmitted (p > 0)' },
          { color: pal.disk, dashed: true, label: 'Initial p₀' },
        ], spad.l, 16, pal);

        const pToX = (p) => spad.l + ((p - pMin) / (pMax - pMin)) * sw;
        sctx.strokeStyle = pal.gridAlpha;
        sctx.fillStyle = pal.ink3;
        sctx.font = '11px "Fira Sans", system-ui, sans-serif';
        [-8, -4, 0, 4, 8].forEach((pg) => {
          const px = pToX(pg);
          sctx.beginPath();
          sctx.moveTo(px, spad.t);
          sctx.lineTo(px, spad.t + sh);
          sctx.stroke();
          sctx.textAlign = 'center';
          sctx.fillText(String(pg), px, spad.t + sh + 14);
        });

        // Left half p < 0 (reflected coral), right half p >= 0 (transmitted teal)
        const midIdx = Math.floor(nBins / 2);
        const fillHalf = (from, to, fillCol, strokeCol) => {
          sctx.beginPath();
          sctx.moveTo(spad.l + (from / (nBins - 1)) * sw, spad.t + sh);
          for (let b = from; b <= to; b++) {
            sctx.lineTo(spad.l + (b / (nBins - 1)) * sw, spad.t + sh - (spec[b] / maxSpec) * (sh * 0.88));
          }
          sctx.lineTo(spad.l + (to / (nBins - 1)) * sw, spad.t + sh);
          sctx.closePath();
          sctx.fillStyle = fillCol;
          sctx.fill();
          sctx.beginPath();
          for (let b = from; b <= to; b++) {
            const px = spad.l + (b / (nBins - 1)) * sw;
            const py = spad.t + sh - (spec[b] / maxSpec) * (sh * 0.88);
            if (b === from) sctx.moveTo(px, py);
            else sctx.lineTo(px, py);
          }
          sctx.strokeStyle = strokeCol;
          sctx.lineWidth = 1.9;
          sctx.stroke();
        };
        fillHalf(0, midIdx, pal.coralSoft, pal.coral);
        fillHalf(midIdx, nBins - 1, pal.tealSoft, pal.teal);

        const pInitX = pToX(k0);
        sctx.strokeStyle = pal.disk;
        sctx.setLineDash([4, 4]);
        sctx.beginPath();
        sctx.moveTo(pInitX, spad.t);
        sctx.lineTo(pInitX, spad.t + sh);
        sctx.stroke();
        sctx.setLineDash([]);

        drawAxes(sctx, spad, sp.w, sp.h, 'momentum  p', '', pal);
      }
    }

    tabBtns.forEach((b) => {
      b.addEventListener('click', () => {
        preset = b.dataset.qmPreset;
        tabBtns.forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        sliders.k0.value = (preset === 'doublewell' || preset === 'harmonic') ? '0.8' : '4.4';
        syncOutputs();
        buildPotential();
        initPacket(preset === 'harmonic' ? -3.4 : -5.4);
      });
    });

    Object.values(sliders).forEach((s) => {
      s.addEventListener('input', () => {
        syncOutputs();
        buildPotential();
        if (s === sliders.k0 || s === sliders.sig) initPacket(launchX);
      });
    });

    playBtn.addEventListener('click', () => {
      running = !running;
      playBtn.textContent = running ? 'Pause' : 'Resume';
    });
    resetBtn.addEventListener('click', () => {
      initPacket(launchX);
      running = true;
      playBtn.textContent = 'Pause';
    });

    mainCanvas.addEventListener('pointermove', (ev) => {
      hoverWave = ev.clientX - mainCanvas.getBoundingClientRect().left;
    });
    mainCanvas.addEventListener('pointerleave', () => { hoverWave = null; });
    mainCanvas.addEventListener('pointerdown', (ev) => {
      const r = mainCanvas.getBoundingClientRect();
      const frac = ((ev.clientX - r.left) - 48) / Math.max(1, r.width - 68);
      initPacket(xmin + frac * (xmax - xmin));
    });

    syncOutputs();
    buildPotential();
    initPacket();
    draw();
    return draw;
  }

  /* ------------------------------------------------------------------------
     2. Renormalization Group Flow & Vacuum Energy Engine
     ------------------------------------------------------------------------ */
  function initRG() {
    const root = document.querySelector('[data-qw-rg]');
    if (!root) return () => {};
    const canvas = root.querySelector('[data-rg-canvas]');
    const tabBtns = [...root.querySelectorAll('[data-rg-mode]')];
    const sliders = {
      msusy: root.querySelector('input[name="msusy"]'),
      hcd: root.querySelector('input[name="hcd"]'),
      cutoff: root.querySelector('input[name="cutoff"]'),
      ytop: root.querySelector('input[name="ytop"]'),
    };
    const outs = {
      msusy: root.querySelector('output[data-out="msusy"]'),
      hcd: root.querySelector('output[data-out="hcd"]'),
      cutoff: root.querySelector('output[data-out="cutoff"]'),
      ytop: root.querySelector('output[data-out="ytop"]'),
    };
    const kpis = {
      mgut: root.querySelector('[data-kpi="mgut"]'),
      miss: root.querySelector('[data-kpi="miss"]'),
      a3gut: root.querySelector('[data-kpi="a3gut"]'),
      vac: root.querySelector('[data-kpi="vac"]'),
    };

    let mode = 'unification';
    let hoverMu = null;
    let pulse = 0;

    const SM_B1 = [41 / 10, -19 / 6, -7];
    const SM_B2 = [[199 / 50, 27 / 10, 44 / 5], [9 / 10, 35 / 6, 12], [11 / 10, 9 / 2, -26]];
    const SUSY_B1 = [33 / 5, 1, -3];
    const SUSY_B2 = [[199 / 25, 27 / 5, 88 / 5], [9 / 5, 25, 24], [11 / 5, 9, 14]];

    function integrateGauge(mSusyGeV, hcdShift, useSusy = true) {
      const tMax = Math.log(1.22e19 / 91.1876);
      const tSusy = Math.log(mSusyGeV / 91.1876);
      const steps = 220;
      const h = tMax / steps;
      let y = [59.01, 29.57, 8.47];
      const trace = [{ t: 0, logMu: Math.log10(91.1876), y: y.slice() }];

      function rhs(t, st) {
        const susyOn = useSusy && t >= tSusy;
        const b1 = susyOn ? SUSY_B1 : SM_B1;
        const b2 = susyOn ? SUSY_B2 : SM_B2;
        const dy = [0, 0, 0];
        for (let i = 0; i < 3; i++) {
          let sum2 = 0;
          for (let j = 0; j < 3; j++) sum2 += b2[i][j] / Math.max(0.5, st[j]);
          const c3 = susyOn ? hcdShift * (i === 2 ? -18.5 : i === 1 ? -6.2 : 1.4) / Math.max(1, st[i] * st[i]) : 0;
          dy[i] = -b1[i] / (2 * Math.PI) - sum2 / (8 * Math.PI * Math.PI) - c3 / (32 * Math.PI ** 3);
        }
        return dy;
      }

      for (let s = 0; s < steps; s++) {
        const t = s * h;
        const k1 = rhs(t, y);
        const k2 = rhs(t + 0.5 * h, y.map((v, i) => v + 0.5 * h * k1[i]));
        const k3 = rhs(t + 0.5 * h, y.map((v, i) => v + 0.5 * h * k2[i]));
        const k4 = rhs(t + h, y.map((v, i) => v + h * k3[i]));
        y = y.map((v, i) => Math.max(0.4, v + (h / 6) * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])));
        trace.push({ t: t + h, logMu: Math.log10(91.1876 * Math.exp(t + h)), y: y.slice() });
      }
      return trace;
    }

    function syncDimming() {
      sliders.ytop.closest('.qw-slider').setAttribute('data-slider-dim', mode === 'unification' ? 'true' : 'false');
      sliders.msusy.closest('.qw-slider').setAttribute('data-slider-dim', mode === 'phases' ? 'true' : 'false');
      sliders.hcd.closest('.qw-slider').setAttribute('data-slider-dim', mode === 'phases' ? 'true' : 'false');
    }

    function syncOutputs() {
      const mSusy = Math.pow(10, Number(sliders.msusy.value));
      outs.msusy.textContent = mSusy >= 1000 ? `${(mSusy / 1000).toFixed(1)} TeV` : `${mSusy.toFixed(0)} GeV`;
      outs.hcd.textContent = Number(sliders.hcd.value).toFixed(2);
      outs.cutoff.textContent = `10${toSup(Number(sliders.cutoff.value).toFixed(1))} GeV`;
      outs.ytop.textContent = Number(sliders.ytop.value).toFixed(2);
    }

    function draw(dt = 0) {
      pulse = (pulse + dt * 0.28) % 1;
      const pal = palette();
      const { ctx, w, h } = sizeCanvas(canvas, 0.56);
      ctx.clearRect(0, 0, w, h);

      const mSusy = Math.pow(10, Number(sliders.msusy.value));
      const hcd = Number(sliders.hcd.value);
      const cutLog = Number(sliders.cutoff.value);
      const yTop = Number(sliders.ytop.value);

      const susyTrace = integrateGauge(mSusy, hcd, true);
      const smTrace = integrateGauge(mSusy, 0, false);

      let best = susyTrace[0], minSpread = Infinity;
      for (const pt of susyTrace) {
        if (pt.logMu < 10) continue;
        const spread = Math.max(...pt.y) - Math.min(...pt.y);
        if (spread < minSpread) { minSpread = spread; best = pt; }
      }
      const logVacRatio = 4 * (cutLog + 11.64);
      kpis.mgut.textContent = `10${toSup(best.logMu.toFixed(2))} GeV`;
      kpis.miss.textContent = `Δα⁻¹ = ${minSpread.toFixed(2)}`;
      kpis.a3gut.textContent = `α(GUT)⁻¹ = ${((best.y[0] + best.y[1] + best.y[2]) / 3).toFixed(2)}`;
      kpis.vac.textContent = `10${toSup(logVacRatio.toFixed(1))} × ρ(Λ)`;

      const pad = { l: 54, r: 24, t: 44, b: 36 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;

      if (mode === 'unification') {
        const xMin = 2, xMax = 19.2, yMin = 0, yMax = 66;
        const toX = (lm) => pad.l + ((lm - xMin) / (xMax - xMin)) * pw;
        const toY = (val) => pad.t + ph - ((val - yMin) / (yMax - yMin)) * ph;

        drawLegendStrip(ctx, [
          { color: pal.blue, label: 'α₁⁻¹ U(1)ᵧ' },
          { color: pal.teal, label: 'α₂⁻¹ SU(2)ₗ' },
          { color: pal.disk, label: 'α₃⁻¹ SU(3)c' },
          { color: pal.ink3, dashed: true, label: 'Non-SUSY SM' },
        ], pad.l, 16, pal);

        ctx.strokeStyle = pal.gridAlpha;
        ctx.fillStyle = pal.ink3;
        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        [3, 6, 9, 12, 15, 18].forEach((lm) => {
          const px = toX(lm);
          ctx.beginPath(); ctx.moveTo(px, pad.t); ctx.lineTo(px, pad.t + ph); ctx.stroke();
          ctx.textAlign = 'center'; ctx.fillText(`10${toSup(lm)}`, px, pad.t + ph + 15);
        });
        [10, 20, 30, 40, 50, 60].forEach((yv) => {
          const py = toY(yv);
          ctx.beginPath(); ctx.moveTo(pad.l, py); ctx.lineTo(pad.l + pw, py); ctx.stroke();
          ctx.textAlign = 'right'; ctx.fillText(String(yv), pad.l - 8, py + 4);
        });

        const xSusy = toX(Number(sliders.msusy.value));
        ctx.strokeStyle = pal.rule2;
        ctx.setLineDash([4, 4]);
        ctx.beginPath(); ctx.moveTo(xSusy, pad.t); ctx.lineTo(xSusy, pad.t + ph); ctx.stroke();
        ctx.setLineDash([]);
        drawBadge(ctx, 'M(SUSY)', xSusy, pad.t + ph - 16, pal.badgeBg, pal.rule2, pal.ink2);

        const colors = [pal.blue, pal.teal, pal.disk];
        for (let k = 0; k < 3; k++) {
          ctx.beginPath();
          smTrace.forEach((pt, idx) => {
            const px = toX(pt.logMu), py = toY(pt.y[k]);
            if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
          });
          ctx.strokeStyle = colors[k];
          ctx.globalAlpha = 0.25;
          ctx.lineWidth = 1.2;
          ctx.setLineDash([3, 4]);
          ctx.stroke();
          ctx.setLineDash([]);
          ctx.globalAlpha = 1;

          // Soft halo + solid curve
          ctx.beginPath();
          susyTrace.forEach((pt, idx) => {
            const px = toX(pt.logMu), py = toY(pt.y[k]);
            if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
          });
          ctx.strokeStyle = colors[k];
          ctx.globalAlpha = 0.22;
          ctx.lineWidth = 6;
          ctx.stroke();
          ctx.globalAlpha = 1;
          ctx.lineWidth = 2.1;
          ctx.stroke();

          // Traveling pulse packet
          const pidx = Math.min(susyTrace.length - 1, Math.floor(pulse * (susyTrace.length - 1)));
          const pPt = susyTrace[pidx];
          ctx.beginPath();
          ctx.arc(toX(pPt.logMu), toY(pPt.y[k]), 3.3, 0, Math.PI * 2);
          ctx.fillStyle = colors[k];
          ctx.fill();
        }

        const ux = toX(best.logMu);
        const uy = toY((best.y[0] + best.y[1] + best.y[2]) / 3);
        ctx.beginPath();
        ctx.arc(ux, uy, 9, 0, Math.PI * 2);
        ctx.strokeStyle = pal.ink;
        ctx.lineWidth = 1.6;
        ctx.stroke();
        drawBadge(ctx, `M(GUT) ≈ 10${toSup(best.logMu.toFixed(1))}`, Math.min(w - 75, ux), Math.max(pad.t + 16, uy - 22), pal.badgeBg, pal.disk, pal.ink);

        if (hoverMu !== null && hoverMu >= xMin && hoverMu <= xMax) {
          const hx = toX(hoverMu);
          const pt = susyTrace.reduce((a, b) => (Math.abs(b.logMu - hoverMu) < Math.abs(a.logMu - hoverMu) ? b : a));
          ctx.strokeStyle = pal.ink3;
          ctx.beginPath(); ctx.moveTo(hx, pad.t); ctx.lineTo(hx, pad.t + ph); ctx.stroke();
          drawBadge(ctx, `logμ=${pt.logMu.toFixed(1)} · α⁻¹=(${pt.y[0].toFixed(1)}, ${pt.y[1].toFixed(1)}, ${pt.y[2].toFixed(1)})`,
            Math.min(w - 135, Math.max(135, hx)), pad.t + 14, pal.badgeBg, pal.rule2, pal.ink);
        }

        drawAxes(ctx, pad, w, h, 'energy scale  log₁₀(μ / GeV)', '', pal);
      } else {
        const xMin = 0.1, xMax = 19.2, yMin = -0.08, yMax = 0.56;
        const toX = (lm) => pad.l + ((lm - xMin) / (xMax - xMin)) * pw;
        const toY = (a) => pad.t + ph - ((a - yMin) / (yMax - yMin)) * ph;

        drawLegendStrip(ctx, [
          { color: pal.disk, label: 'αₛ(μ) Asymptotic freedom' },
          { color: pal.teal, label: 'λ(μ) Quartic Higgs flow' },
          { color: pal.blue, label: '10·α(EM)(μ) QED rising flow' },
        ], pad.l, 16, pal);

        ctx.strokeStyle = pal.gridAlpha;
        ctx.fillStyle = pal.ink3;
        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        [0, 3, 6, 9, 12, 15, 18].forEach((lm) => {
          const px = toX(lm);
          ctx.beginPath(); ctx.moveTo(px, pad.t); ctx.lineTo(px, pad.t + ph); ctx.stroke();
          ctx.textAlign = 'center'; ctx.fillText(`10${toSup(lm)}`, px, pad.t + ph + 15);
        });
        [0, 0.2, 0.4].forEach((yv) => {
          const py = toY(yv);
          ctx.beginPath(); ctx.moveTo(pad.l, py); ctx.lineTo(pad.l + pw, py); ctx.stroke();
          ctx.textAlign = 'right'; ctx.fillText(yv.toFixed(1), pad.l - 8, py + 4);
        });

        const zeroY = toY(0);
        ctx.fillStyle = pal.coralSoft;
        ctx.fillRect(pad.l, zeroY, pw, pad.t + ph - zeroY);
        ctx.strokeStyle = pal.coral;
        ctx.setLineDash([4, 4]);
        ctx.beginPath(); ctx.moveTo(pad.l, zeroY); ctx.lineTo(pad.l + pw, zeroY); ctx.stroke();
        ctx.setLineDash([]);
        drawBadge(ctx, 'Instability λ < 0', pad.l + 68, zeroY + 14, pal.badgeBg, pal.coral, pal.coral);

        ctx.beginPath();
        const qcdPts = [];
        for (let i = 0; i <= 180; i++) {
          const lm = 0.25 + (i / 180) * 18.9;
          const mu = Math.pow(10, lm);
          const nf = mu > 173 ? 6 : mu > 4.2 ? 5 : mu > 1.3 ? 4 : 3;
          const b0 = (33 - 2 * nf) / (12 * Math.PI);
          const aS = 0.118 / (1 + b0 * 0.118 * Math.log(mu / 91.1876) * 4 * Math.PI);
          if (aS <= 0 || aS > 1.2) continue;
          const px = toX(lm), py = toY(Math.min(yMax, aS));
          qcdPts.push([px, py]);
          if (qcdPts.length === 1) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.disk; ctx.lineWidth = 2.2; ctx.stroke();

        ctx.beginPath();
        const lamPts = [];
        let lam = 0.129;
        for (let i = 0; i <= 170; i++) {
          const lm = 2 + i * 0.1;
          const px = toX(lm), py = toY(Math.max(yMin, Math.min(yMax, lam)));
          lamPts.push([px, py]);
          if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
          const bLam = (24 * lam * lam + 12 * lam * yTop * yTop - 6 * (yTop ** 4)) / (16 * Math.PI * Math.PI);
          lam += bLam * 0.1 * Math.LN10;
        }
        ctx.strokeStyle = pal.teal; ctx.lineWidth = 2.1; ctx.stroke();

        ctx.beginPath();
        const emPts = [];
        for (let i = 0; i <= 180; i++) {
          const lm = 0.1 + (i / 180) * 19.1;
          const mu = Math.pow(10, lm);
          const aem = (1 / 137.036) / Math.max(0.05, 1 - (2 / (3 * Math.PI)) * (1 / 137.036) * Math.log(Math.max(0.001, mu / 0.000511)));
          const px = toX(lm), py = toY(Math.min(yMax, aem * 10));
          emPts.push([px, py]);
          if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.blue; ctx.lineWidth = 1.9; ctx.stroke();

        // Streaming RG trajectory tracers from IR to UV
        [
          { pts: qcdPts, col: pal.disk },
          { pts: lamPts, col: pal.teal },
          { pts: emPts, col: pal.blue },
        ].forEach((tr) => {
          if (!tr.pts.length) return;
          const idx = Math.min(tr.pts.length - 1, Math.floor(pulse * (tr.pts.length - 1)));
          const [bx, by] = tr.pts[idx];
          ctx.beginPath(); ctx.arc(bx, by, 7, 0, Math.PI * 2); ctx.fillStyle = tr.col; ctx.globalAlpha = 0.24; ctx.fill();
          ctx.beginPath(); ctx.arc(bx, by, 3.6, 0, Math.PI * 2); ctx.globalAlpha = 1; ctx.fill();
        });

        const cx = toX(cutLog);
        ctx.strokeStyle = pal.ink; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(cx, pad.t); ctx.lineTo(cx, pad.t + ph); ctx.stroke();
        drawBadge(ctx, `Λ(UV) = 10${toSup(cutLog.toFixed(1))}`, Math.min(w - 65, Math.max(pad.l + 65, cx)), pad.t + 16, pal.badgeBg, pal.disk, pal.ink);

        drawAxes(ctx, pad, w, h, 'energy scale  log₁₀(μ / GeV)', '', pal);
      }
    }

    canvas.addEventListener('pointermove', (ev) => {
      const r = canvas.getBoundingClientRect();
      const frac = ((ev.clientX - r.left) - 54) / Math.max(1, r.width - 78);
      hoverMu = 2 + frac * 17.2;
      if (reducedMotion.matches) draw(0);
    });
    canvas.addEventListener('pointerleave', () => { hoverMu = null; });

    tabBtns.forEach((b) => {
      b.addEventListener('click', () => {
        mode = b.dataset.rgMode;
        tabBtns.forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        syncDimming();
        draw(0);
      });
    });

    Object.values(sliders).forEach((s) => s.addEventListener('input', () => { syncOutputs(); draw(0); }));
    syncDimming();
    syncOutputs();
    draw(0);
    return draw;
  }

  /* ------------------------------------------------------------------------
     3. Curved Spacetime Kruskal Horizon, Page Curve & Greybody Spectrum
     ------------------------------------------------------------------------ */
  function initHorizon() {
    const root = document.querySelector('[data-qw-horizon]');
    if (!root) return () => {};
    const kruskalCanvas = root.querySelector('[data-bh-kruskal]');
    const pageCanvas = root.querySelector('[data-bh-page]');
    const specCanvas = root.querySelector('[data-bh-spec]');
    const sliders = {
      logm: root.querySelector('input[name="logm"]'),
      evap: root.querySelector('input[name="evap"]'),
      ell: root.querySelector('input[name="ell"]'),
      scram: root.querySelector('input[name="scram"]'),
    };
    const outs = {
      logm: root.querySelector('output[data-out="logm"]'),
      evap: root.querySelector('output[data-out="evap"]'),
      ell: root.querySelector('output[data-out="ell"]'),
      scram: root.querySelector('output[data-out="scram"]'),
    };
    const kpis = {
      rs: root.querySelector('[data-kpi="rs"]'),
      th: root.querySelector('[data-kpi="th"]'),
      sbh: root.querySelector('[data-kpi="sbh"]'),
      tscr: root.querySelector('[data-kpi="tscr"]'),
    };

    let pairPhase = 0;

    function formatSci(val, unit = '') {
      if (val === 0) return `0${unit}`;
      const exp = Math.floor(Math.log10(Math.abs(val)));
      const mant = val / Math.pow(10, exp);
      if (exp >= -2 && exp <= 3) return `${val.toPrecision(3)} ${unit}`.trim();
      return `${mant.toFixed(2)}×10${toSup(exp)} ${unit}`.trim();
    }

    function bhQuantities() {
      const logMSun = Number(sliders.logm.value);
      const fracEvap = Number(sliders.evap.value);
      const ell = Number(sliders.ell.value);
      const scram = Number(sliders.scram.value);
      const mNowKg = Math.pow(10, logMSun) * 1.98847e30 * Math.pow(Math.max(0.01, 1 - fracEvap), 1 / 3);
      const rs = (2 * 6.6743e-11 * mNowKg) / (2.99792458e8 ** 2);
      const th = (1.0545718e-34 * (2.99792458e8 ** 3)) / (8 * Math.PI * 6.6743e-11 * mNowKg * 1.380649e-23);
      const area = 4 * Math.PI * rs * rs;
      const lP2 = (1.0545718e-34 * 6.6743e-11) / (2.99792458e8 ** 3);
      const sBH = area / (4 * lP2);
      const tScr = (1.0545718e-34 / (2 * Math.PI * 1.380649e-23 * th)) * Math.log(Math.max(2, sBH));
      return { logMSun, fracEvap, ell, scram, rs, th, sBH, tScr };
    }

    function syncOutputs() {
      const q = bhQuantities();
      outs.logm.textContent = q.logMSun < -5 ? `10${toSup(q.logMSun.toFixed(1))} M☉ (PBH)` : `${Math.pow(10, q.logMSun).toPrecision(2)} M☉`;
      outs.evap.textContent = `${(q.fracEvap * 100).toFixed(0)}%`;
      outs.ell.textContent = `ℓ = ${q.ell}`;
      outs.scram.textContent = q.scram.toFixed(2);
      kpis.rs.textContent = formatSci(q.rs, 'm');
      kpis.th.textContent = formatSci(q.th, 'K');
      kpis.sbh.textContent = `${formatSci(q.sBH)} kᵦ`;
      kpis.tscr.textContent = formatSci(q.tScr, 's');
    }

    function draw(dt) {
      pairPhase = (pairPhase + dt * 0.42) % 1;
      const pal = palette();
      const q = bhQuantities();

      // 1. Wide Kruskal-Szekeres Causal Diagram
      {
        const { ctx, w, h } = sizeCanvas(kruskalCanvas, 0.50);
        ctx.clearRect(0, 0, w, h);

        drawLegendStrip(ctx, [
          { color: pal.disk, label: 'Event horizon r = rₛ' },
          { color: pal.coral, label: 'Singularity r = 0' },
          { color: pal.teal, label: 'Hawking mode (ω > 0)' },
        ], 18, 16, pal);

        const cx = w * 0.5;
        const cy = h * 0.56;
        const sc = Math.min(w * 0.22, h * 0.21);
        const toPx = (X, T) => [cx + X * sc, cy - T * sc];

        // Future trapped Region II shading
        ctx.beginPath();
        for (let i = 0; i <= 70; i++) {
          const X = -1.55 + (3.1 * i) / 70;
          const [px, py] = toPx(X, Math.sqrt(X * X + 1));
          if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.lineTo(...toPx(0, 0));
        ctx.closePath();
        ctx.fillStyle = pal.coralSoft;
        ctx.fill();

        // Constant r > rs hyperbolas in exterior regions I & III
        ctx.strokeStyle = pal.gridAlpha;
        ctx.lineWidth = 1;
        [0.45, 0.9, 1.35, 1.8].forEach((c) => {
          [1, -1].forEach((sgn) => {
            ctx.beginPath();
            for (let i = 0; i <= 48; i++) {
              const T = -1.35 + (2.7 * i) / 48;
              const X = sgn * Math.sqrt(T * T + c * c);
              const [px, py] = toPx(X, T);
              if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
            }
            ctx.stroke();
          });
        });

        // Collapsing star boundary falling left-upward at 45 deg across r = r_s
        ctx.beginPath();
        ctx.moveTo(...toPx(1.5, -1.2));
        ctx.lineTo(...toPx(0.05, 0.25));
        ctx.lineTo(...toPx(-0.45, 1.09));
        ctx.strokeStyle = pal.blue;
        ctx.lineWidth = 2.0;
        ctx.stroke();

        // Horizons T = +- X
        ctx.strokeStyle = pal.disk;
        ctx.lineWidth = 1.8;
        ctx.beginPath();
        ctx.moveTo(...toPx(-1.75, -1.75)); ctx.lineTo(...toPx(1.75, 1.75));
        ctx.moveTo(...toPx(-1.75, 1.75)); ctx.lineTo(...toPx(1.75, -1.75));
        ctx.stroke();

        // Future & Past r = 0 curvature singularities
        const drawSing = (sgn) => {
          ctx.beginPath();
          for (let i = 0; i <= 90; i++) {
            const X = -1.55 + (3.1 * i) / 90;
            const T = sgn * Math.sqrt(X * X + 1) + 0.022 * Math.sin(i * 1.9);
            const [px, py] = toPx(X, T);
            if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
          }
          ctx.strokeStyle = pal.coral;
          ctx.lineWidth = 2.2;
          ctx.stroke();
        };
        drawSing(1);
        drawSing(-1);

        // Staggered animated Bogoliubov pairs emerging along T = X
        for (let k = 0; k < 4; k++) {
          const ph = (pairPhase + k / 4) % 1;
          const uBase = 0.36 + k * 0.24;
          const [ox, oy] = toPx(uBase, uBase);
          const outDist = 0.06 + ph * 1.05;
          const [hx, hy] = toPx(uBase + outDist, uBase - 0.08 + outDist);
          const inX = uBase - 0.1 - outDist * 0.32;
          const inT = Math.min(Math.sqrt(inX * inX + 1) - 0.06, uBase + 0.14 + outDist * 0.42);
          const [ix, iy] = toPx(inX, inT);

          ctx.strokeStyle = pal.teal; ctx.setLineDash([3, 3]);
          ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(hx, hy); ctx.stroke();
          ctx.strokeStyle = pal.coral;
          ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(ix, iy); ctx.stroke();
          ctx.setLineDash([]);

          ctx.fillStyle = pal.tealSoft; ctx.beginPath(); ctx.arc(hx, hy, 8.5, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = pal.teal; ctx.beginPath(); ctx.arc(hx, hy, 4.2, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = pal.coralSoft; ctx.beginPath(); ctx.arc(ix, iy, 7.5, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = pal.coral; ctx.beginPath(); ctx.arc(ix, iy, 3.6, 0, Math.PI * 2); ctx.fill();
        }

        // Well-separated non-overlapping pill badges
        drawBadge(ctx, 'Singularity r = 0', cx, toPx(0, 1.0)[1] + 22, pal.badgeBg, pal.coral, pal.coral);
        drawBadge(ctx, 'Region II · Interior', cx - sc * 0.65, cy - sc * 0.35, pal.badgeBg, pal.rule2, pal.ink2);
        drawBadge(ctx, 'Region I · Exterior', cx + sc * 1.48, cy + 4, pal.badgeBg, pal.rule2, pal.ink);
        drawBadge(ctx, 'Star collapse', toPx(1.15, -0.75)[0], toPx(1.15, -0.75)[1] + 18, pal.badgeBg, pal.blue, pal.blue);
      }

      // 2. Unitary Page Curve
      {
        const { ctx, w, h } = sizeCanvas(pageCanvas, 0.62);
        ctx.clearRect(0, 0, w, h);
        const pad = { l: 46, r: 16, t: 42, b: 32 };
        const pw = w - pad.l - pad.r;
        const ph = h - pad.t - pad.b;

        drawLegendStrip(ctx, [
          { color: pal.disk, label: 'Unitary Page' },
          { color: pal.coral, dashed: true, label: 'Naive Hawking' },
          { color: pal.blue, label: 'S(BH)(t)' },
        ], pad.l, 16, pal);

        const toX = (u) => pad.l + u * pw;
        const yMax = 1.48;
        const toY = (s) => pad.t + ph - (s / yMax) * ph;

        ctx.strokeStyle = pal.gridAlpha;
        [0.5, 1.0].forEach((yv) => {
          ctx.beginPath(); ctx.moveTo(pad.l, toY(yv)); ctx.lineTo(pad.l + pw, toY(yv)); ctx.stroke();
        });

        const hawk = (u) => 1.42 * (1 - Math.pow(Math.max(0, 1 - u), 2 / 3));
        const sbh = (u) => Math.pow(Math.max(0, 1 - u), 2 / 3);
        const island = (u) => {
          const a = hawk(u), b = sbh(u);
          const eps = 0.025 + 0.06 * q.scram;
          return Math.max(0, 0.5 * (a + b - Math.sqrt((a - b) ** 2 + eps * eps)));
        };

        // Area fill under Page curve
        ctx.beginPath();
        ctx.moveTo(toX(0), toY(0));
        for (let i = 0; i <= 120; i++) ctx.lineTo(toX(i / 120), toY(island(i / 120)));
        ctx.lineTo(toX(1), toY(0));
        ctx.closePath();
        ctx.fillStyle = pal.amberSoft;
        ctx.fill();

        const trace = (fn, col, lw, dash = false) => {
          ctx.beginPath();
          for (let i = 0; i <= 120; i++) {
            const u = i / 120;
            if (i === 0) ctx.moveTo(toX(u), toY(fn(u)));
            else ctx.lineTo(toX(u), toY(fn(u)));
          }
          ctx.strokeStyle = col;
          ctx.lineWidth = lw;
          if (dash) ctx.setLineDash([5, 4]);
          ctx.stroke();
          ctx.setLineDash([]);
        };
        trace(hawk, pal.coral, 1.5, true);
        trace(sbh, pal.blue, 1.5);
        trace(island, pal.disk, 2.3);

        const curU = q.fracEvap;
        const curY = island(curU);
        ctx.strokeStyle = pal.ink3;
        ctx.beginPath(); ctx.moveTo(toX(curU), pad.t); ctx.lineTo(toX(curU), pad.t + ph); ctx.stroke();
        ctx.fillStyle = pal.ink;
        ctx.beginPath(); ctx.arc(toX(curU), toY(curY), 4.8, 0, Math.PI * 2); ctx.fill();

        drawAxes(ctx, pad, w, h, 't / t(evap)', '', pal);
      }

      // 3. Greybody Hawking Flux
      {
        const { ctx, w, h } = sizeCanvas(specCanvas, 0.62);
        ctx.clearRect(0, 0, w, h);
        const pad = { l: 46, r: 16, t: 42, b: 32 };
        const pw = w - pad.l - pad.r;
        const ph = h - pad.t - pad.b;

        drawLegendStrip(ctx, [
          { color: pal.ink3, dashed: true, label: 'Planckian' },
          { color: pal.teal, label: `Greybody Γ${toSup(q.ell)}(ω)` },
        ], pad.l, 16, pal);

        const xMax = 10;
        const bb = [], gb = [];
        let maxVal = 0.01;
        for (let i = 0; i <= 120; i++) {
          const x = 0.08 + (i / 120) * (xMax - 0.08);
          const planck = (x * x * x) / (Math.exp(x) - 1);
          const thr = 1.6 + q.ell * 2.05;
          const mod = planck / (1 + Math.exp(-(x - thr) * 1.45));
          bb.push({ x, v: planck });
          gb.push({ x, v: mod });
          if (planck > maxVal) maxVal = planck;
        }
        const toX = (x) => pad.l + (x / xMax) * pw;
        const toY = (v) => pad.t + ph - (v / (maxVal * 1.12)) * ph;

        ctx.beginPath();
        bb.forEach((p, idx) => (idx === 0 ? ctx.moveTo(toX(p.x), toY(p.v)) : ctx.lineTo(toX(p.x), toY(p.v))));
        ctx.strokeStyle = pal.ink3; ctx.lineWidth = 1.3; ctx.setLineDash([4, 4]); ctx.stroke(); ctx.setLineDash([]);

        ctx.beginPath();
        ctx.moveTo(toX(gb[0].x), toY(0));
        gb.forEach((p) => ctx.lineTo(toX(p.x), toY(p.v)));
        ctx.lineTo(toX(gb[gb.length - 1].x), toY(0));
        ctx.closePath();
        ctx.fillStyle = pal.tealSoft;
        ctx.fill();
        ctx.strokeStyle = pal.teal;
        ctx.lineWidth = 2.1;
        ctx.stroke();

        ctx.fillStyle = pal.ink3;
        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        [2, 5, 8].forEach((xg) => {
          ctx.textAlign = 'center';
          ctx.fillText(String(xg), toX(xg), pad.t + ph + 14);
        });

        drawAxes(ctx, pad, w, h, 'ħω / (kᵦ Tₕ)', '', pal);
      }
    }

    Object.values(sliders).forEach((s) => s.addEventListener('input', () => { syncOutputs(); draw(0); }));
    syncOutputs();
    draw(0);
    return draw;
  }

  /* ------------------------------------------------------------------------
     4. Quantum Gravity Frontier: GUP, Interactive Holography, Solitons
     ------------------------------------------------------------------------ */
  function initQG() {
    const root = document.querySelector('[data-qw-qg]');
    if (!root) return () => {};
    const canvas = root.querySelector('[data-qg-canvas]');
    const tabBtns = [...root.querySelectorAll('[data-qg-mode]')];
    const sliders = {
      beta: root.querySelector('input[name="beta"]'),
      theta: root.querySelector('input[name="theta"]'),
      rblob: root.querySelector('input[name="rblob"]'),
      uplift: root.querySelector('input[name="uplift"]'),
    };
    const outs = {
      beta: root.querySelector('output[data-out="beta"]'),
      theta: root.querySelector('output[data-out="theta"]'),
      rblob: root.querySelector('output[data-out="rblob"]'),
      uplift: root.querySelector('output[data-out="uplift"]'),
    };
    const kpis = {
      k1L: root.querySelector('[data-qg-k1-l]'), k1V: root.querySelector('[data-qg-k1-v]'),
      k2L: root.querySelector('[data-qg-k2-l]'), k2V: root.querySelector('[data-qg-k2-v]'),
      k3L: root.querySelector('[data-qg-k3-l]'), k3V: root.querySelector('[data-qg-k3-v]'),
      k4L: root.querySelector('[data-qg-k4-l]'), k4V: root.querySelector('[data-qg-k4-v]'),
    };
    const captionEl = root.querySelector('[data-qg-caption]');

    let mode = 'gup';
    let animT = 0;

    function syncDimming() {
      sliders.beta.closest('.qw-slider').setAttribute('data-slider-dim', mode === 'gup' ? 'false' : 'true');
      sliders.theta.closest('.qw-slider').setAttribute('data-slider-dim', mode === 'holography' ? 'false' : 'true');
      sliders.rblob.closest('.qw-slider').setAttribute('data-slider-dim', mode === 'moduli' ? 'false' : 'true');
      sliders.uplift.closest('.qw-slider').setAttribute('data-slider-dim', mode === 'moduli' ? 'false' : 'true');
    }

    function syncOutputs() {
      outs.beta.textContent = Number(sliders.beta.value).toFixed(2);
      outs.theta.textContent = `${sliders.theta.value}°`;
      outs.rblob.textContent = Number(sliders.rblob.value).toFixed(2);
      outs.uplift.textContent = Number(sliders.uplift.value).toFixed(2);
    }

    // Direct boundary dragging on the Poincare disk in Holography mode
    let dragHolo = false;
    function updateThetaFromPointer(ev) {
      if (mode !== 'holography') return;
      const r = canvas.getBoundingClientRect();
      const cx = r.width * 0.29;
      const cy = r.height * 0.53;
      const dx = (ev.clientX - r.left) - cx;
      const dy = (ev.clientY - r.top) - cy;
      const ang = Math.atan2(dy, dx);
      // Center of boundary arc is at top (-PI/2)
      let diff = Math.abs(ang + Math.PI * 0.5);
      if (diff > Math.PI) diff = Math.PI * 2 - diff;
      const deg = Math.round(Math.max(20, Math.min(320, (diff * 2 * 180) / Math.PI)) / 4) * 4;
      sliders.theta.value = String(deg);
      syncOutputs();
      draw(0);
    }
    canvas.addEventListener('pointerdown', (ev) => { if (mode === 'holography') { dragHolo = true; updateThetaFromPointer(ev); } });
    canvas.addEventListener('pointermove', (ev) => { if (dragHolo) updateThetaFromPointer(ev); });
    window.addEventListener('pointerup', () => { dragHolo = false; });

    function draw(dt) {
      animT += dt * 1.05;
      const pal = palette();
      const { ctx, w, h } = sizeCanvas(canvas, 0.54);
      ctx.clearRect(0, 0, w, h);

      const beta = Number(sliders.beta.value);
      const thetaDeg = Number(sliders.theta.value);
      const rB = Number(sliders.rblob.value);
      const uplift = Number(sliders.uplift.value);

      if (mode === 'gup') {
        const xmin = Math.sqrt(Math.max(1e-6, beta));
        const csMin = 1 / (1 + beta * 1.8);
        kpis.k1L.textContent = 'Minimal length Δx(min)';
        kpis.k1V.textContent = beta > 0 ? `${xmin.toFixed(2)} ħ/p₀` : '0 (canonical)';
        kpis.k2L.textContent = 'Deformation parameter β';
        kpis.k2V.textContent = `${beta.toFixed(2)} p₀⁻²`;
        kpis.k3L.textContent = 'Peak acoustic speed cₛ';
        kpis.k3V.textContent = `${csMin.toFixed(3)} c`;
        kpis.k4L.textContent = 'Symplectic bracket {x,p}';
        kpis.k4V.textContent = `1 + ${beta.toFixed(2)} p²`;
        captionEl.innerHTML = '<strong>Covariant GUP Phase Space &amp; Sound Cone:</strong> Nonzero β bounds spatial localization below Δx<sub>min</sub> = ħ√β and bends relativistic phase trajectories.';

        drawLegendStrip(ctx, [
          { color: pal.disk, label: 'GUP: (ħ/2Δp)(1+βΔp²)' },
          { color: pal.ink3, dashed: true, label: 'Canonical ħ/(2Δp)' },
          { color: pal.coral, label: 'Excluded Δx < ħ√β' },
          { color: pal.teal, label: 'Deformed phase orbit' },
        ], 48, 16, pal);

        const splitX = w * 0.52;
        const padL = { l: 48, r: splitX - 18, t: 42, b: 34 };
        const pw1 = padL.r - padL.l;
        const ph1 = h - padL.t - padL.b;
        const pMax = 3.2, xMax = 3.2;

        if (beta > 0) {
          const minY = padL.t + ph1 - (xmin / xMax) * ph1;
          ctx.fillStyle = pal.coralSoft;
          ctx.fillRect(padL.l, minY, pw1, padL.t + ph1 - minY);
          ctx.strokeStyle = pal.coral; ctx.setLineDash([4, 4]);
          ctx.beginPath(); ctx.moveTo(padL.l, minY); ctx.lineTo(padL.r, minY); ctx.stroke();
          ctx.setLineDash([]);
        }

        ctx.beginPath();
        for (let i = 1; i <= 100; i++) {
          const dp = 0.16 + (i / 100) * (pMax - 0.16);
          const py = padL.t + ph1 - (Math.min(xMax, 0.5 / dp) / xMax) * ph1;
          const px = padL.l + (dp / pMax) * pw1;
          if (i === 1) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.ink3; ctx.lineWidth = 1.3; ctx.setLineDash([4, 4]); ctx.stroke(); ctx.setLineDash([]);

        ctx.beginPath();
        for (let i = 1; i <= 120; i++) {
          const dp = 0.16 + (i / 120) * (pMax - 0.16);
          const dxVal = Math.min(xMax, (0.5 / dp) * (1 + beta * dp * dp));
          const px = padL.l + (dp / pMax) * pw1;
          const py = padL.t + ph1 - (dxVal / xMax) * ph1;
          if (i === 1) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.disk; ctx.lineWidth = 2.3; ctx.stroke();

        ctx.strokeStyle = pal.rule2;
        ctx.beginPath(); ctx.moveTo(padL.l, padL.t); ctx.lineTo(padL.l, padL.t + ph1); ctx.lineTo(padL.r, padL.t + ph1); ctx.stroke();
        ctx.fillStyle = pal.ink3; ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.textAlign = 'right'; ctx.fillText('Δp / p₀', padL.r, h - 10);
        ctx.textAlign = 'left'; ctx.fillText('Δx', padL.l + 6, padL.t + 12);

        // Right: Phase-space deformed tori & sound cone
        const cx2 = splitX + (w - splitX) * 0.5;
        const cy2 = padL.t + ph1 * 0.5;
        const rad = Math.min(w - splitX, ph1) * 0.42;

        ctx.strokeStyle = pal.gridAlpha;
        ctx.beginPath();
        ctx.moveTo(cx2 - rad * 1.1, cy2); ctx.lineTo(cx2 + rad * 1.1, cy2);
        ctx.moveTo(cx2, cy2 - rad * 1.1); ctx.lineTo(cx2, cy2 + rad * 1.1);
        ctx.stroke();

        const coneAng = Math.atan(csMin);
        ctx.fillStyle = pal.blueSoft;
        ctx.beginPath();
        ctx.moveTo(cx2, cy2);
        ctx.lineTo(cx2 - Math.sin(coneAng) * rad * 1.1, cy2 - Math.cos(coneAng) * rad * 1.1);
        ctx.lineTo(cx2 + Math.sin(coneAng) * rad * 1.1, cy2 - Math.cos(coneAng) * rad * 1.1);
        ctx.closePath();
        ctx.fill();

        [0.45, 0.78, 1.05].forEach((amp, idx) => {
          ctx.beginPath();
          for (let a = 0; a <= 120; a++) {
            const ph = (a / 120) * Math.PI * 2;
            const p = amp * Math.sin(ph);
            const x = amp * Math.cos(ph) / (1 + 0.35 * beta * p * p);
            const px = cx2 + x * rad * 0.88, py = cy2 - p * rad * 0.88;
            if (a === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
          }
          ctx.strokeStyle = idx === 2 ? pal.teal : pal.rule2;
          ctx.lineWidth = idx === 2 ? 2.0 : 1.0;
          ctx.stroke();
        });

        const trP = 1.05 * Math.sin(animT * (1 + 0.35 * beta));
        const trX = 1.05 * Math.cos(animT * (1 + 0.35 * beta)) / (1 + 0.35 * beta * trP * trP);
        ctx.fillStyle = pal.disk;
        ctx.beginPath();
        ctx.arc(cx2 + trX * rad * 0.88, cy2 - trP * rad * 0.88, 4.8, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = pal.ink3; ctx.textAlign = 'center';
        ctx.fillText('Deformed phase space (x, p) & acoustic cone', cx2, h - 10);
      } else if (mode === 'holography') {
        const thetaRad = (thetaDeg * Math.PI) / 180;
        const epsUV = 0.04, cCent = 12;
        const entVal = (cCent / 3) * Math.log(Math.max(1.05, Math.sin(thetaRad * 0.5) / epsUV));

        kpis.k1L.textContent = 'Boundary subsystem θₐ';
        kpis.k1V.textContent = `${thetaDeg}°`;
        kpis.k2L.textContent = 'RT entropy S(A)';
        kpis.k2V.textContent = `${entVal.toFixed(2)} (c/3)·log`;
        kpis.k3L.textContent = 'Geodesic turning point r*';
        kpis.k3V.textContent = `${Math.cos(thetaRad * 0.5).toFixed(3)} R(AdS)`;
        kpis.k4L.textContent = 'Bulk tensor cuts';
        kpis.k4V.textContent = thetaDeg > 180 ? 'Complementary phase' : 'Connected wedge';
        captionEl.innerHTML = '<strong>Holographic Entanglement Wedge (Ryu–Takayanagi):</strong> Click or drag around the Poincaré AdS₂ boundary to resize A; minimal surface γ<sub>A</sub> encloses the bulk wedge.';

        drawLegendStrip(ctx, [
          { color: pal.disk, label: 'Boundary subregion A' },
          { color: pal.teal, label: 'RT geodesic γ_A & S(A)' },
        ], 46, 16, pal);

        const cx = w * 0.29;
        const cy = h * 0.53;
        const R = Math.min(w * 0.21, (h - 86) * 0.44);

        ctx.beginPath();
        ctx.arc(cx, cy, R, 0, Math.PI * 2);
        ctx.fillStyle = pal.surface;
        ctx.fill();
        ctx.strokeStyle = pal.rule2; ctx.lineWidth = 1.5; ctx.stroke();

        const phi0 = -Math.PI * 0.5;
        const half = Math.min(Math.PI * 0.94, Math.max(0.14, thetaRad * 0.5));
        const a1 = phi0 - half, a2 = phi0 + half;
        const p1 = { x: cx + R * Math.cos(a1), y: cy + R * Math.sin(a1) };
        const p2 = { x: cx + R * Math.cos(a2), y: cy + R * Math.sin(a2) };

        let geoCenter = null, geoRadius = 0;
        if (Math.abs(Math.cos(half)) > 0.04) {
          const d = R / Math.cos(half);
          geoCenter = { x: cx + d * Math.cos(phi0), y: cy + d * Math.sin(phi0) };
          geoRadius = R * Math.tan(half);
        }
        const inWedge = (x, y) => {
          if (!geoCenter) return y <= cy;
          const dist = Math.hypot(x - geoCenter.x, y - geoCenter.y);
          return half < Math.PI * 0.5 ? dist <= geoRadius : dist >= geoRadius;
        };

        ctx.save();
        ctx.beginPath(); ctx.arc(cx, cy, R - 0.5, 0, Math.PI * 2); ctx.clip();
        if (geoCenter && half < Math.PI * 0.5) {
          ctx.beginPath(); ctx.arc(geoCenter.x, geoCenter.y, geoRadius, 0, Math.PI * 2);
          ctx.fillStyle = pal.amberSoft; ctx.fill();
        } else {
          ctx.fillStyle = pal.amberSoft; ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
          if (geoCenter) {
            ctx.beginPath(); ctx.arc(geoCenter.x, geoCenter.y, geoRadius, 0, Math.PI * 2);
            ctx.fillStyle = pal.surface; ctx.fill();
          }
        }
        ctx.restore();

        const rings = [0.24, 0.48, 0.72, 0.88];
        const counts = [5, 10, 16, 24];
        const nodes = [{ x: cx, y: cy }];
        rings.forEach((rf, ri) => {
          for (let k = 0; k < counts[ri]; k++) {
            const ang = (k / counts[ri]) * Math.PI * 2 - Math.PI * 0.5;
            nodes.push({ x: cx + R * rf * Math.cos(ang), y: cy + R * rf * Math.sin(ang) });
          }
        });

        for (let i = 0; i < nodes.length; i++) {
          for (let j = i + 1; j < nodes.length; j++) {
            const dist = Math.hypot(nodes[i].x - nodes[j].x, nodes[i].y - nodes[j].y);
            if (dist < R * 0.34) {
              const inside = inWedge(nodes[i].x, nodes[i].y) && inWedge(nodes[j].x, nodes[j].y);
              const pulseWedge = inside ? 0.36 + 0.45 * (0.5 + 0.5 * Math.sin(animT * 3.0 - (nodes[i].x + nodes[i].y) * 0.03)) : 0.72;
              ctx.beginPath(); ctx.moveTo(nodes[i].x, nodes[i].y); ctx.lineTo(nodes[j].x, nodes[j].y);
              ctx.strokeStyle = inside ? pal.disk : pal.gridAlpha;
              ctx.globalAlpha = pulseWedge;
              ctx.lineWidth = inside ? 1.35 : 0.8;
              ctx.stroke();
            }
          }
        }
        ctx.globalAlpha = 1;
        nodes.forEach((nd) => {
          const inside = inWedge(nd.x, nd.y);
          const radGlow = inside ? 3.2 + 0.9 * Math.sin(animT * 3.2 - Math.hypot(nd.x - cx, nd.y - cy) * 0.06) : 2.0;
          ctx.beginPath(); ctx.arc(nd.x, nd.y, radGlow, 0, Math.PI * 2);
          ctx.fillStyle = inside ? pal.disk : pal.ink3; ctx.fill();
        });

        ctx.save();
        ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.clip();
        ctx.beginPath();
        if (geoCenter) ctx.arc(geoCenter.x, geoCenter.y, geoRadius, 0, Math.PI * 2);
        else { ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); }
        ctx.strokeStyle = pal.teal; ctx.globalAlpha = 0.28; ctx.lineWidth = 7; ctx.stroke();
        ctx.globalAlpha = 1; ctx.lineWidth = 2.6; ctx.stroke();
        ctx.restore();

        ctx.beginPath(); ctx.arc(cx, cy, R, a1, a2);
        ctx.strokeStyle = pal.disk; ctx.lineWidth = 4.2; ctx.stroke();
        [p1, p2].forEach((pt) => { ctx.beginPath(); ctx.arc(pt.x, pt.y, 4.8, 0, Math.PI * 2); ctx.fillStyle = pal.ink; ctx.fill(); });

        drawBadge(ctx, 'Drag boundary A', cx, h - 14, pal.badgeBg, pal.rule2, pal.ink2);

        // Right: Exact Calabrese-Cardy / RT entropy curve
        const padR = { l: w * 0.58, r: w - 22, t: 44, b: 36 };
        const pwR = padR.r - padR.l, phR = h - padR.t - padR.b;
        const sMax = (cCent / 3) * Math.log(1 / epsUV) * 1.1;

        ctx.beginPath();
        for (let i = 1; i <= 100; i++) {
          const deg = 8 + (i / 100) * 344;
          const s = (cCent / 3) * Math.log(Math.max(1.05, Math.sin((deg * Math.PI) / 360) / epsUV));
          const px = padR.l + (deg / 360) * pwR, py = padR.t + phR - (s / sMax) * phR;
          if (i === 1) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.teal; ctx.lineWidth = 2.2; ctx.stroke();

        const curX = padR.l + (thetaDeg / 360) * pwR;
        const curY = padR.t + phR - (entVal / sMax) * phR;
        ctx.beginPath(); ctx.arc(curX, curY, 5.2, 0, Math.PI * 2); ctx.fillStyle = pal.disk; ctx.fill();

        ctx.strokeStyle = pal.rule2;
        ctx.beginPath(); ctx.moveTo(padR.l, padR.t); ctx.lineTo(padR.l, padR.t + phR); ctx.lineTo(padR.r, padR.t + phR); ctx.stroke();
        ctx.fillStyle = pal.ink3; ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.textAlign = 'right'; ctx.fillText('subsystem angle  θₐ', padR.r, h - 10);
        ctx.textAlign = 'left'; ctx.fillText('S(A) = Area(γₐ)/4Gₙ', padR.l + 6, padR.t + 12);
      } else {
        const isSmooth = rB >= 1.0;
        const uAt = (sig, d) => -4.2 * Math.exp(-0.55 * sig) / sig + 0.14 * d / (sig * sig) + 0.28 / (sig * sig * sig);
        let critMin = Infinity, minSig = 2.4, barrierMax = -Infinity;
        for (let i = 0; i <= 140; i++) {
          const s = 1.6 + (i / 140) * 6.4;
          const v = uAt(s, uplift);
          if (s < 3.6 && v < critMin) { critMin = v; minSig = s; }
          if (s > 3.2 && v > barrierMax) barrierMax = v;
        }
        const barrierHeight = Math.max(0, barrierMax - critMin);

        kpis.k1L.textContent = 'Soliton topology';
        kpis.k1V.textContent = isSmooth ? 'Smooth cigar cap' : 'Horizon-cloaked';
        kpis.k2L.textContent = 'Compact radius rᵦ / rₛ';
        kpis.k2V.textContent = rB.toFixed(2);
        kpis.k3L.textContent = 'Uplift ratio D / D(crit)';
        kpis.k3V.textContent = uplift.toFixed(2);
        kpis.k4L.textContent = 'Kähler barrier ΔU';
        kpis.k4V.textContent = uplift > 1.24 ? '0 (decompactified)' : barrierHeight.toFixed(3);
        captionEl.innerHTML = '<strong>Extra-Dimensional Caps &amp; Moduli Wall:</strong> Left: KK circle S¹<sub>y</sub> pinches off smoothly outside r<sub>S</sub> when r<sub>B</sub> &gt; r<sub>S</sub>. Right: Kähler modulus fold loses its metastable minimum above D<sub>crit</sub>.';

        drawLegendStrip(ctx, [
          { color: isSmooth ? pal.disk : pal.coral, label: isSmooth ? '5D smooth topological star' : 'Trapped Schwarzschild horizon' },
          { color: uplift > 1.24 ? pal.coral : pal.teal, label: 'Volume modulus potential U(σ)' },
        ], 46, 16, pal);

        const lxCenter = w * 0.27;
        const lyCenter = h * 0.52;
        const maxLen = w * 0.18;
        const maxRad = Math.min(w * 0.14, h * 0.19);
        const capX = lxCenter - maxLen * (isSmooth ? 0.52 : 0.9);

        ctx.beginPath();
        for (let i = 0; i <= 80; i++) {
          const u = i / 80, x = capX + u * (lxCenter + maxLen - capX);
          const rad = maxRad * Math.sqrt(Math.max(0, u)) * (0.65 + 0.35 * u);
          if (i === 0) ctx.moveTo(x, lyCenter); else ctx.lineTo(x, lyCenter - rad);
        }
        for (let i = 80; i >= 0; i--) {
          const u = i / 80, x = capX + u * (lxCenter + maxLen - capX);
          const rad = maxRad * Math.sqrt(Math.max(0, u)) * (0.65 + 0.35 * u);
          ctx.lineTo(x, lyCenter + rad);
        }
        ctx.closePath();
        ctx.fillStyle = isSmooth ? pal.amberSoft : pal.coralSoft;
        ctx.fill();
        ctx.strokeStyle = isSmooth ? pal.disk : pal.coral; ctx.lineWidth = 2; ctx.stroke();

        [0.2, 0.52, 0.85].forEach((u) => {
          const x = capX + u * (lxCenter + maxLen - capX);
          const rad = maxRad * Math.sqrt(u) * (0.65 + 0.35 * u);
          ctx.beginPath(); ctx.ellipse(x, lyCenter, Math.max(4, rad * 0.24), rad, 0, 0, Math.PI * 2);
          ctx.strokeStyle = pal.rule2; ctx.lineWidth = 1.1; ctx.stroke();
        });
        drawBadge(ctx, isSmooth ? 'Smooth cap (r_B > r_S)' : 'Horizon forms (r_B < r_S)', lxCenter, h - 14, pal.badgeBg, pal.rule2, pal.ink2);

        const pad = { l: w * 0.55, r: w - 22, t: 44, b: 36 };
        const pw = pad.r - pad.l, ph = h - pad.t - pad.b;
        const uMin = -0.35, uMax = 0.25;
        const zeroY = pad.t + ph - ((0 - uMin) / (uMax - uMin)) * ph;

        ctx.strokeStyle = pal.gridAlpha;
        ctx.beginPath(); ctx.moveTo(pad.l, zeroY); ctx.lineTo(pad.r, zeroY); ctx.stroke();

        ctx.beginPath();
        for (let i = 0; i <= 140; i++) {
          const s = 1.65 + (i / 140) * 6.5;
          const v = Math.max(uMin, Math.min(uMax, uAt(s, uplift)));
          const px = pad.l + (i / 140) * pw, py = pad.t + ph - ((v - uMin) / (uMax - uMin)) * ph;
          if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = uplift > 1.24 ? pal.coral : pal.teal;
        ctx.lineWidth = 2.3;
        ctx.stroke();

        // Test field ball showing stable confinement vs runaway decompactification
        const ballSig = uplift > 1.24
          ? 2.2 + ((animT * 0.9) % 5.6)
          : minSig + 0.24 * Math.sin(animT * 2.4);
        const ballV = Math.max(uMin, Math.min(uMax, uAt(ballSig, uplift)));
        const bx = pad.l + ((ballSig - 1.65) / 6.5) * pw;
        const by = pad.t + ph - ((ballV - uMin) / (uMax - uMin)) * ph;
        ctx.beginPath(); ctx.arc(bx, by, 5, 0, Math.PI * 2);
        ctx.fillStyle = pal.disk; ctx.fill();

        ctx.strokeStyle = pal.rule2;
        ctx.beginPath(); ctx.moveTo(pad.l, pad.t); ctx.lineTo(pad.l, pad.t + ph); ctx.lineTo(pad.r, pad.t + ph); ctx.stroke();
        ctx.fillStyle = pal.ink3; ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.textAlign = 'right'; ctx.fillText('Kähler modulus σ', pad.r, h - 10);
      }
    }

    tabBtns.forEach((b) => {
      b.addEventListener('click', () => {
        mode = b.dataset.qgMode;
        tabBtns.forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        syncDimming();
        draw(0);
      });
    });

    Object.values(sliders).forEach((s) => s.addEventListener('input', () => { syncOutputs(); draw(0); }));
    syncDimming();
    syncOutputs();
    draw(0);
    return draw;
  }

  /* ------------------------------------------------------------------------
     5. Interactive Research-to-Engineering Workflows Explorer
     ------------------------------------------------------------------------ */
  function initWorkflows() {
    const root = document.querySelector('[data-qw-wf]');
    if (!root) return;
    const trackBtns = [...root.querySelectorAll('[data-wf-track]')];
    const stageBtns = [...root.querySelectorAll('[data-wf-step]')];
    const outTitle = root.querySelector('[data-wf-title]');
    const outBody = root.querySelector('[data-wf-body]');
    const outInv = root.querySelector('[data-wf-inv]');
    const outTools = root.querySelector('[data-wf-tools]');
    const outLink = root.querySelector('[data-wf-link]');

    const TRACKS = {
      twin: [
        { k: 'Stage 01 · Governing PDEs', h: 'Navier–Stokes & conjugate conduction', d: 'Enforce local conservation of mass, momentum, and enthalpy across fluid microchannels and solid silicon heat spreaders.', inv: '∇·u = 0,  ∇·q = Q_src', tools: 'OpenFOAM, C++20 FVM', link: ['Thermal Digital Twin', 'projects/thermal-digital-twin.html'] },
        { k: 'Stage 02 · Exact Solver', h: 'Verified multi-grid reference truth', d: 'Solve 96×96 coupled FVM benchmarks and check O(h²) spatial error decay against closed-form analytical solutions.', inv: 'Energy residual < 10⁻¹¹', tools: 'C++ FVM, Python verification', link: ['Heat Solver Lab', 'lab.html#heat'] },
        { k: 'Stage 03 · Physics Surrogate', h: 'Conservation-constrained ensemble', d: 'Train neural surrogates with global flux-balance projections so zero unphysical energy leakage occurs even out-of-distribution.', inv: 'MAE 2.16×10⁻⁴ · >10⁵× speedup', tools: 'PyTorch, JAX, SciML', link: ['Services overview', 'services.html'] },
        { k: 'Stage 04 · Bayesian Decision', h: 'Posterior calibration & guardrails', d: 'Ingest sparse thermocouple telemetry via MCMC to quantify fouling uncertainty and hot-spot failure probability live.', inv: '95% credible coverage', tools: 'PyMC, HMC, MCMC', link: ['MCMC Inference Lab', 'lab.html#bayes'] },
      ],
      quantum: [
        { k: 'Stage 01 · Hamiltonian & Symmetry', h: 'Unitary operator & symplectic form', d: 'Write exact Hermitian Hamiltonian H = T + V(x) or deformed commutator {x, p} = 1 + βp² for waveguiding and sensing hardware.', inv: '[x̂, p̂] = iħ or GUP deformed', tools: 'Exact operator algebra', link: ['QM Solver above', '#regime-1'] },
        { k: 'Stage 02 · Symplectic Integrator', h: 'Cayley Crank–Nicolson propagation', d: 'Advance complex wavefunction amplitudes via unitary tridiagonal factorization with zero cumulative probability drift.', inv: '|‖ψ‖² − 1| < 10⁻¹³', tools: 'Thomas O(N) / Split-Step FFT', link: ['Wave Dark Matter', 'projects/wave-dark-matter.html'] },
        { k: 'Stage 03 · Observable Extraction', h: 'Tunneling, phase & dispersion shifts', d: 'Transform real-space fields into momentum bands, transmission spectra Γ(E), and modified acoustic dispersion bounds.', inv: 'Δx·Δp ≥ ½ħ(1 + βΔp²)', tools: 'Spectral FFT & Fisher matrices', link: ['Deformed Phase Space', 'projects/quantum-phase-space.html'] },
        { k: 'Stage 04 · Hardware Spec', h: 'Cold-atom / qubit tolerance margins', d: 'Convert interferometric decoherence and phase-noise bounds directly into barrier thickness, Q-factor, and readout specifications.', inv: 'Shot-noise SNR thresholds', tools: 'Sensitivity & tolerance maps', link: ['Contact for R&D', 'contact.html'] },
      ],
      cosmo: [
        { k: 'Stage 01 · UV Lagrangian', h: 'Supergravity & higher-derivative action', d: 'Construct Jordan/Einstein-frame scalar potentials and higher covariant derivative gauge regulators free of unphysical anomalies.', inv: 'Gauge & Ward invariance', tools: 'SymPy, Cadabra, HCD rules', link: ['3-Loop SUSY β', 'https://arxiv.org/abs/2509.06799'] },
        { k: 'Stage 02 · RG & Moduli Stability', h: 'Critical fold & Schur-complement tests', d: 'Locate the saddle-node wall U_σ = U_σσ = 0 analytically and reject flux configurations whose light modes destabilize single-field EFT.', inv: 'Exact barrier height ~ a^(3/2)', tools: 'Analytic folds + integer screening', link: ['Kähler Stability Wall', 'lab.html#kahler'] },
        { k: 'Stage 03 · Cosmological Boltzmann', h: 'Slow-roll spectra & perturbation transfers', d: 'Evolve background + tensor-to-scalar perturbations to compute primordial n_s, r, running α_s, and induced gravitational waves.', inv: 'Horizon-exit attractor tracking', tools: 'RK4 ODEs + CLASS / CAMB', link: ['Inflation ACT & DESI', 'projects/inflation-act-desi.html'] },
        { k: 'Stage 04 · Joint Survey Likelihood', h: 'ACT DR6 + DESI DR2 + Pantheon+ MCMC', d: 'Sample parameter posteriors over full covariance matrices to carve out surviving parameter regions with reproducible notebooks.', inv: 'R̂ < 1.01 convergence', tools: 'Cobaya, PyMC, nested sampling', link: ['Hubble Tomography', 'projects/running-hubble.html'] },
      ],
    };

    let activeTrack = 'twin';
    let activeStage = 0;

    function render() {
      const stages = TRACKS[activeTrack];
      trackBtns.forEach((b) => b.setAttribute('aria-pressed', b.dataset.wfTrack === activeTrack ? 'true' : 'false'));
      stageBtns.forEach((btn, idx) => {
        const s = stages[idx];
        btn.setAttribute('aria-pressed', idx === activeStage ? 'true' : 'false');
        btn.querySelector('.qw-wf-num').textContent = s.k;
        btn.querySelector('h3').textContent = s.h;
        btn.querySelector('p').textContent = s.inv;
      });
      const sel = stages[activeStage];
      outTitle.textContent = `${sel.k}: ${sel.h}`;
      outBody.textContent = sel.d;
      outInv.textContent = sel.inv;
      outTools.textContent = sel.tools;
      outLink.textContent = sel.link[0];
      const rawLink = sel.link[1];
      outLink.href = window.location.protocol === 'file:' || rawLink.startsWith('/') ? rawLink : '/' + rawLink.replace(/\.html(?=[#?]|$)/i, '');
    }

    trackBtns.forEach((b) => {
      b.addEventListener('click', () => {
        activeTrack = b.dataset.wfTrack;
        activeStage = 0;
        render();
      });
    });
    stageBtns.forEach((b, idx) => {
      b.addEventListener('click', () => {
        activeStage = idx;
        render();
      });
    });

    render();
  }

  /* ------------------------------------------------------------------------
     6. Atlas Filter, Applications Horizon Filter & Sticky Scale Pill
     ------------------------------------------------------------------------ */
  function initFiltersAndRail() {
    document.querySelectorAll('[data-filter-group]').forEach((group) => {
      const chips = [...group.querySelectorAll('[data-filter-val]')];
      const cards = [...group.querySelectorAll('[data-filter-item]')];
      chips.forEach((c) => {
        c.addEventListener('click', () => {
          const val = c.dataset.filterVal;
          chips.forEach((x) => x.setAttribute('aria-pressed', x === c ? 'true' : 'false'));
          cards.forEach((card) => { card.hidden = val !== 'all' && card.dataset.filterItem !== val; });
        });
      });
    });

    const railLinks = [...document.querySelectorAll('.qw-rail-links a')];
    const scaleOut = document.querySelector('[data-qw-scale]');
    if (!railLinks.length) return;

    const sectionScales = {
      cube: 'Constants cube (1/c, ħ, G)',
      'regime-1': 'Scale: ~10⁻¹⁰ m · ħ',
      'regime-2': 'Scale: 10⁻¹⁸ – 10⁻³¹ m · ħ, c',
      'regime-3': 'Scale: r_s = 2GM/c² · ħ, c, G_bg',
      'regime-4': 'Scale: ℓ_P ~ 1.6×10⁻³⁵ m · QG',
      atlas: 'Open Problems',
      workflows: 'Solver Workflows',
      applications: 'Industry & Future Tech',
    };

    const obs = new IntersectionObserver((entries) => {
      for (const ent of entries) {
        if (ent.isIntersecting) {
          const id = ent.target.id;
          railLinks.forEach((a) => a.setAttribute('aria-current', a.getAttribute('href') === `#${id}` ? 'true' : 'false'));
          if (scaleOut && sectionScales[id]) scaleOut.textContent = sectionScales[id];
        }
      }
    }, { rootMargin: '-32% 0px -56% 0px' });

    railLinks.forEach((a) => {
      const target = document.querySelector(a.getAttribute('href'));
      if (target) obs.observe(target);
    });
  }

  /* ------------------------------------------------------------------------
     Boot loop, Viewport Gating & Theme Observer
     ------------------------------------------------------------------------ */
  const engines = [
    { el: document.querySelector('[data-qw-hero]'), fn: initHero() },
    { el: document.querySelector('[data-qw-cube]'), fn: initCube() },
    { el: document.querySelector('[data-qw-qm]'), fn: initQM() },
    { el: document.querySelector('[data-qw-rg]'), fn: initRG() },
    { el: document.querySelector('[data-qw-horizon]'), fn: initHorizon() },
    { el: document.querySelector('[data-qw-qg]'), fn: initQG() },
  ].filter((e) => e.el && e.fn);

  const visible = new Set(engines.map((e) => e.el));
  const engineByEl = new Map(engines.map((e) => [e.el, e.fn]));
  if ('IntersectionObserver' in window) {
    const visObs = new IntersectionObserver((entries) => {
      for (const en of entries) {
        if (en.isIntersecting) {
          visible.add(en.target);
          const fn = engineByEl.get(en.target);
          if (fn) fn(0);
        } else {
          visible.delete(en.target);
        }
      }
    }, { rootMargin: '260px 0px', threshold: 0 });
    engines.forEach((e) => visObs.observe(e.el));
  }

  initWorkflows();
  initFiltersAndRail();

  let last = performance.now();
  function frame(now) {
    const dt = Math.min(0.05, Math.max(0.004, (now - last) / 1000));
    last = now;
    if (!document.hidden) {
      engines.forEach((e) => {
        if (visible.has(e.el)) e.fn(dt);
      });
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  let resizeRaf = 0;
  window.addEventListener('resize', () => {
    if (!resizeRaf) {
      resizeRaf = requestAnimationFrame(() => {
        resizeRaf = 0;
        engines.forEach((e) => e.fn(0));
      });
    }
  }, { passive: true });
  new MutationObserver(() => {
    cachedPal = readPalette();
    engines.forEach((e) => e.fn(0));
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
})();
