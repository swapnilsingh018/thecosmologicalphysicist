(() => {
  'use strict';

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  function palette() {
    const cs = getComputedStyle(document.documentElement);
    const isLight = document.documentElement.dataset.theme === 'light';
    return {
      isLight,
      bg: cs.getPropertyValue('--bg').trim() || (isLight ? '#f7f3ec' : '#000000'),
      surface: cs.getPropertyValue('--surface').trim() || (isLight ? '#fffaf3' : '#050505'),
      ink: cs.getPropertyValue('--ink').trim() || (isLight ? '#1d1a16' : '#ece7dd'),
      ink2: cs.getPropertyValue('--ink-2').trim() || (isLight ? '#463f35' : '#bdb7ab'),
      ink3: cs.getPropertyValue('--ink-3').trim() || (isLight ? '#6b6458' : '#8b857a'),
      rule: cs.getPropertyValue('--rule').trim() || (isLight ? '#e2dacd' : '#2b2924'),
      rule2: cs.getPropertyValue('--rule-2').trim() || (isLight ? '#c6bba9' : '#46423a'),
      disk: cs.getPropertyValue('--disk').trim() || (isLight ? '#a65a1a' : '#e3a764'),
      blue: isLight ? '#2355a8' : '#6c98eb',
      teal: isLight ? '#16785e' : '#57bfa1',
      coral: isLight ? '#b43d25' : '#e06d53',
      violet: isLight ? '#6b42a6' : '#a786df',
      gridAlpha: isLight ? 'rgba(29,26,22,0.08)' : 'rgba(236,231,221,0.09)',
      amberSoft: isLight ? 'rgba(166,90,26,0.16)' : 'rgba(227,167,100,0.18)',
      blueSoft: isLight ? 'rgba(35,85,168,0.14)' : 'rgba(108,152,235,0.18)',
    };
  }

  function sizeCanvas(canvas, aspectFallback = 0.56) {
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(300, Math.round(rect.width || canvas.parentElement.clientWidth || 640));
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
    return `hsla(${deg.toFixed(0)}, 72%, 62%, ${alpha})`;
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
    ctx.textAlign = 'left';
    ctx.fillText(yLabel, pad.l + 4, pad.t + 11);
    ctx.restore();
  }

  /* ------------------------------------------------------------------------
     0. Hero Feynman phase-interference canvas
     ------------------------------------------------------------------------ */
  function initHero() {
    const canvas = document.querySelector('[data-qw-hero]');
    if (!canvas) return () => {};
    let pointer = { x: 0.68, y: 0.42, active: false };
    let t = 0;

    canvas.parentElement.addEventListener('pointermove', (ev) => {
      const r = canvas.getBoundingClientRect();
      pointer.x = (ev.clientX - r.left) / Math.max(1, r.width);
      pointer.y = (ev.clientY - r.top) / Math.max(1, r.height);
      pointer.active = true;
    });

    function render(dt) {
      if (!reducedMotion.matches) t += dt * 0.65;
      const { ctx, w, h } = sizeCanvas(canvas, 0.55);
      ctx.clearRect(0, 0, w, h);

      const cx = w * pointer.x;
      const cy = h * pointer.y;

      const grad = ctx.createRadialGradient(cx, cy, 10, cx, cy, Math.max(w, h) * 0.72);
      grad.addColorStop(0, 'rgba(227, 167, 100, 0.16)');
      grad.addColorStop(0.42, 'rgba(108, 152, 235, 0.08)');
      grad.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, w, h);

      const nLines = 22;
      for (let j = 0; j < nLines; j++) {
        const frac = j / (nLines - 1);
        const y0 = h * (0.14 + 0.72 * frac);
        const phaseShift = j * 0.34 - t * (0.9 + 0.12 * Math.sin(j));
        const distCenter = Math.abs(frac - pointer.y);
        const weight = Math.exp(-distCenter * distCenter * 8);

        ctx.beginPath();
        const steps = 90;
        for (let i = 0; i <= steps; i++) {
          const u = i / steps;
          const x = u * w;
          const dx = (u - pointer.x) * 3.1;
          const env = Math.exp(-dx * dx * 1.4);
          const action =
            16 * Math.sin(u * 9.5 + phaseShift) * (0.35 + 0.85 * weight) +
            10 * Math.cos(u * 17.0 - t * 1.2 + j * 0.7) * env;
          const y = y0 + action + (pointer.y - 0.5) * 40 * env * (frac - 0.5);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        const alpha = 0.08 + 0.24 * weight;
        ctx.strokeStyle = j % 3 === 0
          ? `rgba(108, 152, 235, ${(alpha * 0.95).toFixed(3)})`
          : `rgba(227, 167, 100, ${alpha.toFixed(3)})`;
        ctx.lineWidth = j === Math.round(nLines * pointer.y) ? 1.5 : 1;
        ctx.stroke();
      }

      // Stationary-phase classical ray passing through source & sink
      ctx.beginPath();
      for (let i = 0; i <= 100; i++) {
        const u = i / 100;
        const x = u * w;
        const y = h * (0.52 - 0.14 * Math.sin(u * Math.PI) + (pointer.y - 0.5) * 0.22 * Math.sin(u * Math.PI));
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = 'rgba(243, 196, 139, 0.55)';
      ctx.lineWidth = 1.4;
      ctx.setLineDash([4, 5]);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    render(0);
    return render;
  }

  /* ------------------------------------------------------------------------
     0b. Bronstein Cube of Physical Constants (1/c, hbar, G)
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
    let angle = 0.45;

    const VERTICES = {
      '000': {
        title: 'Classical Mechanics',
        eq: 'F = m d²x/dt²,   {x, p} = 1',
        scale: 'v ≪ c,  S ≫ ħ,  Φ ≪ c²',
        desc: 'Deterministic trajectories in flat Galilean space and absolute time; both fluctuations and curvature vanish.',
      },
      '100': {
        title: 'Special Relativity',
        eq: 'ds² = −c²dt² + dx²,   E² = p²c² + m²c⁴',
        scale: 'v → c',
        desc: 'A universal causal light cone links space and time through c, but matter remains sharp and spacetime stays flat.',
      },
      '010': {
        title: 'Quantum Mechanics',
        eq: '[x̂, p̂] = iħ,   iħ ∂_t ψ = Ĥ ψ',
        scale: 'Δx Δp ≥ ħ/2',
        desc: 'Linear unitary evolution in Hilbert space, interference, and discrete spectra over a fixed Newtonian time.',
      },
      '001': {
        title: 'Newtonian Gravitation',
        eq: '∇²Φ = 4π G_N ρ',
        scale: 'r_s ≪ r,  S ≫ ħ',
        desc: 'Universal inverse-square attraction generated by mass density without relativistic horizons or zero-point noise.',
      },
      '110': {
        title: 'Relativistic Quantum Field Theory',
        eq: 'Z = ∫ Dφ exp(i S[φ]/ħ),   μ dg/dμ = β(g)',
        scale: 'λ_C = ħ / (mc)',
        desc: 'Particles arise as local operator excitations of relativistic fields; couplings run logarithmically with probe energy.',
      },
      '101': {
        title: 'General Relativity',
        eq: 'G_μν + Λ g_μν = (8π G_N / c⁴) T_μν',
        scale: 'r_s = 2 G_N M / c²',
        desc: 'Spacetime geometry bends dynamically with stress-energy, generating causal horizons and geodesic singularities.',
      },
      '011': {
        title: 'Non-Relativistic Quantum Gravity',
        eq: 'iħ ∂_t ψ = −(ħ²/2m)∇²ψ + m Φ̂_N ψ',
        scale: 'E_G ~ G_N m² / R',
        desc: 'Low-energy frontier tested in table-top matter-wave interferometry and Diósi–Penrose gravitational decoherence bounds.',
      },
      '111': {
        title: 'Quantum Gravity (Planck Regime)',
        eq: 'ℓ_P = √(ħ G_N / c³) ≈ 1.616 × 10⁻³⁵ m',
        scale: 'M_P = √(ħ c / G_N) ≈ 1.22 × 10¹⁹ GeV',
        desc: 'Compton wavelength meets Schwarzschild radius: localization itself creates a trapped surface, forcing spacetime beyond classical manifolds.',
      },
    };

    function currentKey() {
      return `${state.c ? 1 : 0}${state.h ? 1 : 0}${state.g ? 1 : 0}`;
    }

    function syncText() {
      const v = VERTICES[currentKey()];
      titleEl.textContent = v.title;
      eqEl.textContent = v.eq;
      scaleEl.textContent = v.scale;
      descEl.textContent = v.desc;
      buttons.forEach((b) => {
        const k = b.dataset.const;
        b.setAttribute('aria-pressed', state[k] ? 'true' : 'false');
      });
    }

    buttons.forEach((b) => {
      b.addEventListener('click', () => {
        const k = b.dataset.const;
        state[k] = !state[k];
        syncText();
        draw(0);
      });
    });

    function project(x, y, z, w, h, theta) {
      // Normalize cube coords in [-0.5, 0.5]
      const cx = x - 0.5;
      const cy = y - 0.5;
      const cz = z - 0.5;
      const ct = Math.cos(theta);
      const st = Math.sin(theta);
      const rx = cx * ct - cz * st;
      const rz = cx * st + cz * ct;
      const pitch = 0.42;
      const cp = Math.cos(pitch);
      const sp = Math.sin(pitch);
      const ry = cy * cp - rz * sp;
      const depth = cy * sp + rz * cp;
      const scale = Math.min(w, h) * 0.48 * (1 + depth * 0.14);
      return {
        sx: w * 0.5 + rx * scale,
        sy: h * 0.53 - ry * scale,
        depth,
      };
    }

    function draw(dt) {
      if (!reducedMotion.matches) angle += dt * 0.22;
      const pal = palette();
      const { ctx, w, h } = sizeCanvas(canvas, 0.68);
      ctx.clearRect(0, 0, w, h);

      const pts = {};
      for (let c = 0; c <= 1; c++) {
        for (let hq = 0; hq <= 1; hq++) {
          for (let g = 0; g <= 1; g++) {
            const key = `${c}${hq}${g}`;
            pts[key] = project(c, hq, g, w, h, angle);
          }
        }
      }

      const active = currentKey();
      const keys = Object.keys(pts);

      // Draw cube edges
      ctx.lineWidth = 1.1;
      for (let i = 0; i < keys.length; i++) {
        for (let j = i + 1; j < keys.length; j++) {
          const a = keys[i];
          const b = keys[j];
          const diff = (a[0] !== b[0]) + (a[1] !== b[1]) + (a[2] !== b[2]);
          if (diff !== 1) continue;
          const p1 = pts[a];
          const p2 = pts[b];
          const touchesActive = a === active || b === active;
          ctx.beginPath();
          ctx.moveTo(p1.sx, p1.sy);
          ctx.lineTo(p2.sx, p2.sy);
          ctx.strokeStyle = touchesActive ? pal.disk : pal.rule2;
          ctx.globalAlpha = touchesActive ? 0.72 : 0.65;
          ctx.stroke();
        }
      }
      ctx.globalAlpha = 1;

      // Axis rays from origin 000
      const axisLabels = [
        { to: '100', lbl: '1/c (Relativity)', col: pal.blue },
        { to: '010', lbl: 'ħ (Quantum)', col: pal.teal },
        { to: '001', lbl: 'G_N (Gravity)', col: pal.coral },
      ];
      axisLabels.forEach((ax) => {
        const o = pts['000'];
        const p = pts[ax.to];
        ctx.beginPath();
        ctx.moveTo(o.sx, o.sy);
        ctx.lineTo(p.sx, p.sy);
        ctx.strokeStyle = ax.col;
        ctx.lineWidth = 2;
        ctx.stroke();
      });

      // Vertices sorted by depth
      const shortName = {
        '000': 'CM', '100': 'SR', '010': 'QM', '001': 'NG',
        '110': 'QFT', '101': 'GR', '011': 'QG (low-E)', '111': 'Quantum Gravity',
      };
      const sorted = keys.slice().sort((a, b) => pts[a].depth - pts[b].depth);
      sorted.forEach((k) => {
        const p = pts[k];
        const isSel = k === active;
        if (isSel) {
          ctx.beginPath();
          ctx.arc(p.sx, p.sy, 15, 0, Math.PI * 2);
          ctx.fillStyle = pal.amberSoft;
          ctx.fill();
        }
        ctx.beginPath();
        ctx.arc(p.sx, p.sy, isSel ? 6.5 : 4, 0, Math.PI * 2);
        ctx.fillStyle = isSel ? pal.disk : pal.surface;
        ctx.fill();
        ctx.lineWidth = isSel ? 2 : 1.25;
        ctx.strokeStyle = isSel ? pal.ink : pal.ink3;
        ctx.stroke();

        ctx.font = `${isSel ? '600 12px' : '400 11px'} "Fira Sans", system-ui, sans-serif`;
        ctx.fillStyle = isSel ? pal.ink : pal.ink3;
        ctx.textAlign = p.sx >= w * 0.5 ? 'left' : 'right';
        const ox = p.sx >= w * 0.5 ? 10 : -10;
        ctx.fillText(shortName[k], p.sx + ox, p.sy + 4);
      });

      // Compact axis legend bottom-left
      ctx.font = '11px "Fira Sans", system-ui, sans-serif';
      ctx.textAlign = 'left';
      axisLabels.forEach((ax, idx) => {
        ctx.fillStyle = ax.col;
        ctx.fillText(`— ${ax.lbl}`, 14, h - 42 + idx * 14);
      });
    }

    syncText();
    draw(0);
    return draw;
  }

  /* ------------------------------------------------------------------------
     1. Unitary 1D Crank–Nicolson Schrödinger Wavepacket Solver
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
    const xmin = -12;
    const xmax = 12;
    const dx = (xmax - xmin) / (N + 1);
    const dt = 0.028;
    const xGrid = new Float64Array(N);
    const V = new Float64Array(N);
    let psiRe = new Float64Array(N);
    let psiIm = new Float64Array(N);

    for (let i = 0; i < N; i++) xGrid[i] = xmin + (i + 1) * dx;

    // Thomas pre-factorization arrays for (I + i dt/(2 hbar) H)
    const cPrimeRe = new Float64Array(N);
    const cPrimeIm = new Float64Array(N);
    const diagRe = new Float64Array(N);
    const diagIm = new Float64Array(N);
    const invDen = new Float64Array(N);
    const rhsRe = new Float64Array(N);
    const rhsIm = new Float64Array(N);

    let preset = 'barrier';
    let running = !reducedMotion.matches;
    let simTime = 0;
    let launchX = -5.4;

    function params() {
      return {
        v0: Number(sliders.v0.value),
        k0: Number(sliders.k0.value),
        hbar: Number(sliders.hbar.value),
        sig: Number(sliders.sig.value),
      };
    }

    function buildPotential() {
      const { v0 } = params();
      for (let i = 0; i < N; i++) {
        const x = xGrid[i];
        if (preset === 'barrier') {
          V[i] = v0 * Math.exp(-((x - 1.2) ** 2) / 0.42);
        } else if (preset === 'doublewell') {
          const w = ((x / 3.2) ** 2 - 1);
          V[i] = Math.min(28, 0.55 * v0 * (w * w));
        } else if (preset === 'doublebar') {
          V[i] = v0 * (Math.exp(-((x + 0.6) ** 2) / 0.24) + Math.exp(-((x - 2.8) ** 2) / 0.24));
        } else {
          V[i] = Math.min(30, 0.045 * v0 * x * x);
        }
      }
      factorCrankNicolson();
    }

    function factorCrankNicolson() {
      const { hbar } = params();
      const alpha = (hbar * dt) / (4 * dx * dx); // off-diagonal imaginary part is -alpha
      // Diagonal of (I + i dt/(2 hbar) H): 1 + i (2 alpha + dt/(2 hbar) V_j)
      for (let i = 0; i < N; i++) {
        diagRe[i] = 1;
        diagIm[i] = 2 * alpha + (dt / (2 * hbar)) * V[i];
      }
      // Forward sweep of complex tridiagonal Thomas algorithm:
      // sub = off = -i * alpha
      let denomRe = diagRe[0];
      let denomIm = diagIm[0];
      let d2 = denomRe * denomRe + denomIm * denomIm;
      invDen[0] = d2;
      cPrimeRe[0] = (0 * denomRe + (-alpha) * denomIm) / d2;
      cPrimeIm[0] = ((-alpha) * denomRe - 0 * denomIm) / d2;

      for (let i = 1; i < N; i++) {
        // w = a_i = -i * alpha; new_diag = diag[i] - (-i alpha) * cPrime[i-1]
        // (-i alpha) * (cr + i ci) = alpha * ci - i alpha * cr
        const prRe = diagRe[i] - alpha * cPrimeIm[i - 1];
        const prIm = diagIm[i] + alpha * cPrimeRe[i - 1];
        denomRe = prRe;
        denomIm = prIm;
        d2 = denomRe * denomRe + denomIm * denomIm;
        invDen[i] = d2;
        if (i < N - 1) {
          cPrimeRe[i] = ((-alpha) * denomIm) / d2;
          cPrimeIm[i] = ((-alpha) * denomRe) / d2;
        }
      }
    }

    function initPacket(x0 = launchX) {
      launchX = Math.max(xmin + 1.5, Math.min(xmax - 1.5, x0));
      const { k0, sig, hbar } = params();
      const p0 = k0; // k = p / hbar inside e^{i (p/hbar) x}
      const kWave = p0 / hbar;
      let normSq = 0;
      for (let i = 0; i < N; i++) {
        const x = xGrid[i];
        const env = Math.exp(-((x - launchX) ** 2) / (4 * sig * sig));
        const phase = kWave * x;
        psiRe[i] = env * Math.cos(phase);
        psiIm[i] = env * Math.sin(phase);
        normSq += (psiRe[i] ** 2 + psiIm[i] ** 2) * dx;
      }
      const inv = 1 / Math.sqrt(normSq);
      for (let i = 0; i < N; i++) {
        psiRe[i] *= inv;
        psiIm[i] *= inv;
      }
      simTime = 0;
    }

    function stepCN() {
      const { hbar } = params();
      const alpha = (hbar * dt) / (4 * dx * dx);
      // RHS = (I - i dt/(2 hbar) H) psi
      // diagonal: (1 - i b_j), off-diag: +i alpha
      for (let i = 0; i < N; i++) {
        const bj = 2 * alpha + (dt / (2 * hbar)) * V[i];
        let rRe = psiRe[i] + bj * psiIm[i];
        let rIm = psiIm[i] - bj * psiRe[i];
        const leftRe = i > 0 ? psiRe[i - 1] : 0;
        const leftIm = i > 0 ? psiIm[i - 1] : 0;
        const rightRe = i < N - 1 ? psiRe[i + 1] : 0;
        const rightIm = i < N - 1 ? psiIm[i + 1] : 0;
        // + i alpha (left + right) = -alpha(leftIm + rightIm) + i alpha(leftRe + rightRe)
        rRe += -alpha * (leftIm + rightIm);
        rIm += alpha * (leftRe + rightRe);
        rhsRe[i] = rRe;
        rhsIm[i] = rIm;
      }

      // Forward solve using pre-stored cPrime & complex diagonal modification
      const dPrimeRe = new Float64Array(N);
      const dPrimeIm = new Float64Array(N);
      {
        const b0Re = 1;
        const b0Im = 2 * alpha + (dt / (2 * hbar)) * V[0];
        const d0 = b0Re * b0Re + b0Im * b0Im;
        dPrimeRe[0] = (rhsRe[0] * b0Re + rhsIm[0] * b0Im) / d0;
        dPrimeIm[0] = (rhsIm[0] * b0Re - rhsRe[0] * b0Im) / d0;
      }
      for (let i = 1; i < N; i++) {
        const biIm = 2 * alpha + (dt / (2 * hbar)) * V[i];
        const prRe = 1 - alpha * cPrimeIm[i - 1];
        const prIm = biIm + alpha * cPrimeRe[i - 1];
        // rhs[i] - (-i alpha) * dPrime[i-1] = rhs[i] - alpha*dPrimeIm + i alpha*dPrimeRe
        const numRe = rhsRe[i] - alpha * dPrimeIm[i - 1];
        const numIm = rhsIm[i] + alpha * dPrimeRe[i - 1];
        const d2 = prRe * prRe + prIm * prIm;
        dPrimeRe[i] = (numRe * prRe + numIm * prIm) / d2;
        dPrimeIm[i] = (numIm * prRe - numRe * prIm) / d2;
      }

      // Back substitution
      psiRe[N - 1] = dPrimeRe[N - 1];
      psiIm[N - 1] = dPrimeIm[N - 1];
      for (let i = N - 2; i >= 0; i--) {
        psiRe[i] = dPrimeRe[i] - (cPrimeRe[i] * psiRe[i + 1] - cPrimeIm[i] * psiIm[i + 1]);
        psiIm[i] = dPrimeIm[i] - (cPrimeRe[i] * psiIm[i + 1] + cPrimeIm[i] * psiRe[i + 1]);
      }
      simTime += dt;
    }

    function measure() {
      const { hbar } = params();
      let norm = 0;
      let trans = 0;
      let xMean = 0;
      let x2Mean = 0;
      let pMean = 0;
      let p2Mean = 0;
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
          // <psi | (-i hbar d/dx) | psi> = hbar * Im(psi* dpsi)
          pMean += hbar * (psiRe[i] * dIm - psiIm[i] * dRe) * dx;
          // <psi | (-hbar^2 d2/dx2) | psi> = hbar^2 |dpsi|^2
          p2Mean += hbar * hbar * (dRe * dRe + dIm * dIm) * dx;
        }
      }
      const dxStd = Math.sqrt(Math.max(1e-12, x2Mean - xMean * xMean));
      const dpStd = Math.sqrt(Math.max(1e-12, p2Mean - pMean * pMean));
      const ratio = (dxStd * dpStd) / (0.5 * hbar);
      return { norm, trans, xMean, ratio };
    }

    function syncOutputs() {
      const p = params();
      outs.v0.textContent = p.v0.toFixed(1);
      outs.k0.textContent = p.k0.toFixed(1);
      outs.hbar.textContent = p.hbar.toFixed(2);
      outs.sig.textContent = p.sig.toFixed(2);
    }

    function draw(dtFrame) {
      if (running && !reducedMotion.matches) {
        const substeps = 2;
        for (let s = 0; s < substeps; s++) stepCN();
      }
      const pal = palette();
      const m = measure();

      kpis.norm.textContent = m.norm.toFixed(12);
      kpis.trans.textContent = `${(m.trans * 100).toFixed(1)}%`;
      kpis.uncert.textContent = `${m.ratio.toFixed(3)} · (ħ/2)`;
      kpis.ehren.textContent = `${m.xMean.toFixed(2)} a₀`;

      // Main spatial wavefunction canvas
      const { ctx, w, h } = sizeCanvas(mainCanvas, 0.52);
      ctx.clearRect(0, 0, w, h);
      const pad = { l: 42, r: 16, t: 18, b: 30 };
      const plotW = w - pad.l - pad.r;
      const plotH = h - pad.t - pad.b;

      const xToPx = (x) => pad.l + ((x - xmin) / (xmax - xmin)) * plotW;
      const baseZero = pad.t + plotH * 0.88;

      // Subtle grid
      ctx.strokeStyle = pal.gridAlpha;
      ctx.lineWidth = 1;
      for (let gx = -10; gx <= 10; gx += 5) {
        const px = xToPx(gx);
        ctx.beginPath();
        ctx.moveTo(px, pad.t);
        ctx.lineTo(px, h - pad.b);
        ctx.stroke();
      }

      // Compute peak rho for pleasant scaling
      let maxRho = 0.35;
      for (let i = 0; i < N; i++) {
        const rho = psiRe[i] ** 2 + psiIm[i] ** 2;
        if (rho > maxRho) maxRho = rho;
      }
      const maxV = Math.max(4, ...Array.from(V));
      const scaleRho = (plotH * 0.72) / maxRho;
      const scaleV = (plotH * 0.62) / maxV;

      // Potential V(x) shaded silhouette
      ctx.beginPath();
      ctx.moveTo(xToPx(xGrid[0]), baseZero);
      for (let i = 0; i < N; i++) {
        ctx.lineTo(xToPx(xGrid[i]), baseZero - V[i] * scaleV);
      }
      ctx.lineTo(xToPx(xGrid[N - 1]), baseZero);
      ctx.closePath();
      ctx.fillStyle = pal.blueSoft;
      ctx.fill();
      ctx.strokeStyle = pal.blue;
      ctx.lineWidth = 1.4;
      ctx.stroke();

      // Phase-colored probability density bars / ribbons
      const barW = plotW / N + 0.6;
      for (let i = 0; i < N; i++) {
        const rho = psiRe[i] ** 2 + psiIm[i] ** 2;
        if (rho < 1e-4) continue;
        const barH = rho * scaleRho;
        const phi = Math.atan2(psiIm[i], psiRe[i]);
        ctx.fillStyle = hslPhase(phi, 0.56);
        ctx.fillRect(xToPx(xGrid[i]) - barW * 0.5, baseZero - barH, barW, barH);
      }

      // Probability density envelope
      ctx.beginPath();
      for (let i = 0; i < N; i++) {
        const px = xToPx(xGrid[i]);
        const py = baseZero - (psiRe[i] ** 2 + psiIm[i] ** 2) * scaleRho;
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.strokeStyle = pal.ink;
      ctx.lineWidth = 1.65;
      ctx.stroke();

      // Re(psi) delicate trace
      ctx.beginPath();
      const ampScale = plotH * 0.24 / Math.sqrt(maxRho);
      for (let i = 0; i < N; i++) {
        const px = xToPx(xGrid[i]);
        const py = baseZero - Math.abs(psiRe[i]) * 0 - psiRe[i] * ampScale * 0.45 - plotH * 0.14;
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.strokeStyle = pal.disk;
      ctx.lineWidth = 1;
      ctx.globalAlpha = 0.6;
      ctx.stroke();
      ctx.globalAlpha = 1;

      // Ehrenfest centroid <x>(t)
      const ex = xToPx(m.xMean);
      ctx.beginPath();
      ctx.moveTo(ex, pad.t + 6);
      ctx.lineTo(ex, baseZero + 4);
      ctx.strokeStyle = pal.disk;
      ctx.setLineDash([3, 3]);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = pal.disk;
      ctx.beginPath();
      ctx.arc(ex, baseZero, 4, 0, Math.PI * 2);
      ctx.fill();

      drawAxes(ctx, pad, w, h, 'position  x / a₀', '|ψ(x, t)|²  &  V(x)  [color = arg ψ]', pal);

      // Momentum spectrum companion plot
      const sp = sizeCanvas(specCanvas, 0.34);
      const sctx = sp.ctx;
      sctx.clearRect(0, 0, sp.w, sp.h);
      const spad = { l: 42, r: 16, t: 14, b: 26 };
      const sw = sp.w - spad.l - spad.r;
      const sh = sp.h - spad.t - spad.b;
      const nBins = 90;
      const pMin = -9;
      const pMax = 9;
      const { hbar, k0 } = params();
      const spec = new Float64Array(nBins);
      let maxSpec = 0.05;
      for (let b = 0; b < nBins; b++) {
        const pVal = pMin + (b / (nBins - 1)) * (pMax - pMin);
        const kVal = pVal / hbar;
        let re = 0;
        let im = 0;
        for (let i = 0; i < N; i += 2) {
          const ang = -kVal * xGrid[i];
          const c = Math.cos(ang);
          const s = Math.sin(ang);
          re += (psiRe[i] * c - psiIm[i] * s) * dx * 2;
          im += (psiRe[i] * s + psiIm[i] * c) * dx * 2;
        }
        const pw = (re * re + im * im) / (2 * Math.PI * hbar);
        spec[b] = pw;
        if (pw > maxSpec) maxSpec = pw;
      }

      // Draw momentum spectrum area
      sctx.beginPath();
      sctx.moveTo(spad.l, spad.t + sh);
      for (let b = 0; b < nBins; b++) {
        const px = spad.l + (b / (nBins - 1)) * sw;
        const py = spad.t + sh - (spec[b] / maxSpec) * (sh * 0.84);
        sctx.lineTo(px, py);
      }
      sctx.lineTo(spad.l + sw, spad.t + sh);
      sctx.closePath();
      sctx.fillStyle = pal.amberSoft;
      sctx.fill();
      sctx.strokeStyle = pal.disk;
      sctx.lineWidth = 1.6;
      sctx.stroke();

      // Zero and initial momentum reference lines
      const pZeroX = spad.l + ((0 - pMin) / (pMax - pMin)) * sw;
      const pInitX = spad.l + ((k0 - pMin) / (pMax - pMin)) * sw;
      sctx.strokeStyle = pal.rule2;
      sctx.beginPath();
      sctx.moveTo(pZeroX, spad.t);
      sctx.lineTo(pZeroX, spad.t + sh);
      sctx.stroke();
      sctx.strokeStyle = pal.teal;
      sctx.setLineDash([4, 4]);
      sctx.beginPath();
      sctx.moveTo(pInitX, spad.t);
      sctx.lineTo(pInitX, spad.t + sh);
      sctx.stroke();
      sctx.setLineDash([]);

      drawAxes(sctx, spad, sp.w, sp.h, 'momentum  p', '|φ(p, t)|²', pal);
      return dtFrame;
    }

    tabBtns.forEach((b) => {
      b.addEventListener('click', () => {
        preset = b.dataset.qmPreset;
        tabBtns.forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        if (preset === 'doublewell' || preset === 'harmonic') sliders.k0.value = '0.8';
        else sliders.k0.value = '4.4';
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

    mainCanvas.addEventListener('pointerdown', (ev) => {
      const r = mainCanvas.getBoundingClientRect();
      const padL = 42;
      const padR = 16;
      const frac = ((ev.clientX - r.left) - padL) / Math.max(1, r.width - padL - padR);
      const clickX = xmin + frac * (xmax - xmin);
      initPacket(clickX);
    });

    syncOutputs();
    buildPotential();
    initPacket();
    draw(0);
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

    // 1-loop & 2-loop gauge beta coefficients (SM and MSSM with SU(5) normalization)
    const SM_B1 = [41 / 10, -19 / 6, -7];
    const SM_B2 = [
      [199 / 50, 27 / 10, 44 / 5],
      [9 / 10, 35 / 6, 12],
      [11 / 10, 9 / 2, -26],
    ];
    const SUSY_B1 = [33 / 5, 1, -3];
    const SUSY_B2 = [
      [199 / 25, 27 / 5, 88 / 5],
      [9 / 5, 25, 24],
      [11 / 5, 9, 14],
    ];

    function integrateGauge(mSusyGeV, hcdShift, useSusy = true) {
      // y = [alpha_1^{-1}, alpha_2^{-1}, alpha_3^{-1}] at MZ = 91.1876 GeV
      const tMax = Math.log(1.22e19 / 91.1876); // Planck scale ~39.43
      const tSusy = Math.log(mSusyGeV / 91.1876);
      const steps = 260;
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
          for (let j = 0; j < 3; j++) {
            sum2 += b2[i][j] / Math.max(0.5, st[j]);
          }
          // Exact 3-loop HCD scheme offset parameterizing higher-derivative regulator threshold
          const c3 = susyOn ? hcdShift * (i === 2 ? -18.5 : i === 1 ? -6.2 : 1.4) / Math.max(1, st[i] * st[i]) : 0;
          dy[i] = -b1[i] / (2 * Math.PI) - sum2 / (8 * Math.PI * Math.PI) - c3 / (32 * Math.PI ** 3);
        }
        return dy;
      }

      for (let s = 0; s < steps; s++) {
        const t = s * h;
        const k1 = rhs(t, y);
        const y2 = y.map((v, i) => v + 0.5 * h * k1[i]);
        const k2 = rhs(t + 0.5 * h, y2);
        const y3 = y.map((v, i) => v + 0.5 * h * k2[i]);
        const k3 = rhs(t + 0.5 * h, y3);
        const y4 = y.map((v, i) => v + h * k3[i]);
        const k4 = rhs(t + h, y4);
        y = y.map((v, i) => Math.max(0.4, v + (h / 6) * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])));
        trace.push({ t: t + h, logMu: Math.log10(91.1876 * Math.exp(t + h)), y: y.slice() });
      }
      return trace;
    }

    function syncOutputs() {
      const mSusyLog = Number(sliders.msusy.value);
      const mSusy = Math.pow(10, mSusyLog);
      outs.msusy.textContent = mSusy >= 1000 ? `${(mSusy / 1000).toFixed(1)} TeV` : `${mSusy.toFixed(0)} GeV`;
      outs.hcd.textContent = Number(sliders.hcd.value).toFixed(2);
      const cutLog = Number(sliders.cutoff.value);
      outs.cutoff.textContent = `10^${cutLog.toFixed(1)} GeV`;
      outs.ytop.textContent = Number(sliders.ytop.value).toFixed(2);
    }

    function draw() {
      const pal = palette();
      const { ctx, w, h } = sizeCanvas(canvas, 0.56);
      ctx.clearRect(0, 0, w, h);

      const mSusy = Math.pow(10, Number(sliders.msusy.value));
      const hcd = Number(sliders.hcd.value);
      const cutLog = Number(sliders.cutoff.value);
      const yTop = Number(sliders.ytop.value);

      const susyTrace = integrateGauge(mSusy, hcd, true);
      const smTrace = integrateGauge(mSusy, 0, false);

      // Find minimum spread between alpha_1^-1, alpha_2^-1, alpha_3^-1 in SUSY trace
      let best = susyTrace[0];
      let minSpread = Infinity;
      for (const pt of susyTrace) {
        if (pt.logMu < 10) continue;
        const spread = Math.max(...pt.y) - Math.min(...pt.y);
        if (spread < minSpread) {
          minSpread = spread;
          best = pt;
        }
      }

      // Vacuum catastrophe ratio: rho_vac / rho_obs ~ (Lambda_UV / 2.3e-12 GeV)^4
      const logVacRatio = 4 * (cutLog - (-11.64));

      kpis.mgut.textContent = `10^${best.logMu.toFixed(2)} GeV`;
      kpis.miss.textContent = `Δα⁻¹ = ${minSpread.toFixed(2)}`;
      kpis.a3gut.textContent = `α_GUT⁻¹ = ${((best.y[0] + best.y[1] + best.y[2]) / 3).toFixed(2)}`;
      kpis.vac.textContent = `10^${logVacRatio.toFixed(1)} × ρ_Λ`;

      const pad = { l: 54, r: 22, t: 22, b: 38 };
      const plotW = w - pad.l - pad.r;
      const plotH = h - pad.t - pad.b;

      if (mode === 'unification') {
        const xMin = 2; // log10(MZ) ~ 1.96
        const xMax = 19.2;
        const yMin = 0;
        const yMax = 66;
        const toX = (lm) => pad.l + ((lm - xMin) / (xMax - xMin)) * plotW;
        const toY = (val) => pad.t + plotH - ((val - yMin) / (yMax - yMin)) * plotH;

        // Grid & ticks
        ctx.strokeStyle = pal.gridAlpha;
        ctx.fillStyle = pal.ink3;
        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        [3, 6, 9, 12, 15, 18].forEach((lm) => {
          const px = toX(lm);
          ctx.beginPath();
          ctx.moveTo(px, pad.t);
          ctx.lineTo(px, pad.t + plotH);
          ctx.stroke();
          ctx.textAlign = 'center';
          ctx.fillText(`10^${lm}`, px, pad.t + plotH + 15);
        });
        [10, 20, 30, 40, 50, 60].forEach((yv) => {
          const py = toY(yv);
          ctx.beginPath();
          ctx.moveTo(pad.l, py);
          ctx.lineTo(pad.l + plotW, py);
          ctx.stroke();
          ctx.textAlign = 'right';
          ctx.fillText(String(yv), pad.l - 7, py + 4);
        });

        // M_SUSY vertical threshold
        const xSusy = toX(Number(sliders.msusy.value));
        ctx.strokeStyle = pal.rule2;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.moveTo(xSusy, pad.t);
        ctx.lineTo(xSusy, pad.t + plotH);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = pal.ink3;
        ctx.textAlign = 'left';
        ctx.fillText('M_SUSY', xSusy + 5, pad.t + 14);

        const colors = [pal.blue, pal.teal, pal.disk];
        const names = ['α₁⁻¹ (U(1)_Y)', 'α₂⁻¹ (SU(2)_L)', 'α₃⁻¹ (SU(3)_c)'];

        // Faint dashed SM curves for comparison
        for (let k = 0; k < 3; k++) {
          ctx.beginPath();
          smTrace.forEach((pt, idx) => {
            const px = toX(pt.logMu);
            const py = toY(pt.y[k]);
            if (idx === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
          });
          ctx.strokeStyle = colors[k];
          ctx.globalAlpha = 0.25;
          ctx.lineWidth = 1.1;
          ctx.setLineDash([3, 4]);
          ctx.stroke();
          ctx.setLineDash([]);
          ctx.globalAlpha = 1;
        }

        // Solid SUSY + 3-loop curves
        for (let k = 0; k < 3; k++) {
          ctx.beginPath();
          susyTrace.forEach((pt, idx) => {
            const px = toX(pt.logMu);
            const py = toY(pt.y[k]);
            if (idx === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
          });
          ctx.strokeStyle = colors[k];
          ctx.lineWidth = 2.1;
          ctx.stroke();

          ctx.fillStyle = colors[k];
          ctx.textAlign = 'left';
          ctx.fillText(names[k], pad.l + 10, pad.t + 26 + k * 16);
        }

        // Unification cluster ring
        const ux = toX(best.logMu);
        const uy = toY((best.y[0] + best.y[1] + best.y[2]) / 3);
        ctx.beginPath();
        ctx.arc(ux, uy, 8, 0, Math.PI * 2);
        ctx.strokeStyle = pal.ink;
        ctx.lineWidth = 1.5;
        ctx.stroke();
        ctx.fillStyle = pal.ink;
        ctx.font = '500 11px "Fira Sans", system-ui, sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText(`M_GUT ≈ 10^${best.logMu.toFixed(1)} GeV`, ux - 12, uy - 8);

        drawAxes(ctx, pad, w, h, 'energy scale log₁₀(μ / GeV)', 'inverse gauge couplings αᵢ⁻¹(μ)', pal);
      } else {
        // Phase portrait of couplings: Asymptotic Freedom (QCD), QED Landau Pole, and Quartic stability
        const xMin = -0.3;
        const xMax = 19.2;
        const yMin = -0.08;
        const yMax = 0.55;
        const toX = (lm) => pad.l + ((lm - xMin) / (xMax - xMin)) * plotW;
        const toY = (a) => pad.t + plotH - ((a - yMin) / (yMax - yMin)) * plotH;

        ctx.strokeStyle = pal.gridAlpha;
        ctx.fillStyle = pal.ink3;
        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        [0, 3, 6, 9, 12, 15, 18].forEach((lm) => {
          const px = toX(lm);
          ctx.beginPath();
          ctx.moveTo(px, pad.t);
          ctx.lineTo(px, pad.t + plotH);
          ctx.stroke();
          ctx.textAlign = 'center';
          ctx.fillText(`10^${lm}`, px, pad.t + plotH + 15);
        });

        const zeroY = toY(0);
        ctx.strokeStyle = pal.coral;
        ctx.lineWidth = 1;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.moveTo(pad.l, zeroY);
        ctx.lineTo(pad.l + plotW, zeroY);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = pal.coral;
        ctx.textAlign = 'left';
        ctx.fillText('Vacuum instability boundary  λ(μ) < 0', pad.l + 8, zeroY - 6);

        // Plot alpha_s(mu) showing IR confinement wall around 0.25 GeV (log10 ~ -0.6) & UV freedom
        ctx.beginPath();
        let started = false;
        for (let i = 0; i <= 180; i++) {
          const lm = 0.15 + (i / 180) * 19.0;
          const mu = Math.pow(10, lm);
          // 1-loop QCD with nf threshold approximation
          const nf = mu > 173 ? 6 : mu > 4.2 ? 5 : mu > 1.3 ? 4 : 3;
          const b0 = (33 - 2 * nf) / (12 * Math.PI);
          const aS = 0.118 / (1 + b0 * 0.118 * Math.log(mu / 91.1876) * 4 * Math.PI);
          if (aS <= 0 || aS > 1.2) continue;
          const px = toX(lm);
          const py = toY(Math.min(yMax, aS));
          if (!started) { ctx.moveTo(px, py); started = true; }
          else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.disk;
        ctx.lineWidth = 2.2;
        ctx.stroke();

        // Scalar quartic coupling lambda(mu) driven negative by top Yukawa y_t
        ctx.beginPath();
        let lam = 0.129;
        const dl = 0.1;
        for (let i = 0; i <= 170; i++) {
          const lm = 2 + i * dl;
          const px = toX(lm);
          const py = toY(Math.max(yMin, Math.min(yMax, lam)));
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
          const betaLam = (24 * lam * lam + 12 * lam * yTop * yTop - 6 * Math.pow(yTop, 4)) / (16 * Math.PI * Math.PI);
          lam += betaLam * dl * Math.LN10;
        }
        ctx.strokeStyle = pal.teal;
        ctx.lineWidth = 2;
        ctx.stroke();

        // QED 1-loop (rising monotonically toward distant UV Landau pole) scaled 10x for visibility
        ctx.beginPath();
        for (let i = 0; i <= 180; i++) {
          const lm = (i / 180) * 19.2;
          const mu = Math.pow(10, lm);
          const aem = (1 / 137.036) / Math.max(0.05, 1 - (2 / (3 * Math.PI)) * (1 / 137.036) * Math.log(Math.max(0.001, mu / 0.000511)));
          const px = toX(lm);
          const py = toY(Math.min(yMax, aem * 10));
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.blue;
        ctx.lineWidth = 1.8;
        ctx.stroke();

        // Active UV cutoff marker
        const cx = toX(cutLog);
        ctx.strokeStyle = pal.ink;
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(cx, pad.t);
        ctx.lineTo(cx, pad.t + plotH);
        ctx.stroke();
        ctx.fillStyle = pal.ink;
        ctx.textAlign = cutLog > 14 ? 'right' : 'left';
        ctx.fillText(`Λ_UV = 10^${cutLog.toFixed(1)} GeV`, cx + (cutLog > 14 ? -6 : 6), pad.t + 16);

        ctx.fillStyle = pal.disk;
        ctx.textAlign = 'left';
        ctx.fillText('α_s(μ)  Asymptotic freedom', pad.l + 12, pad.t + 30);
        ctx.fillStyle = pal.teal;
        ctx.fillText('λ(μ)  Electroweak quartic (y_t sensitive)', pad.l + 12, pad.t + 46);
        ctx.fillStyle = pal.blue;
        ctx.fillText('10·α_EM(μ)  UV rising flow', pad.l + 12, pad.t + 62);

        drawAxes(ctx, pad, w, h, 'log₁₀(μ / GeV)', 'running couplings', pal);
      }
    }

    tabBtns.forEach((b) => {
      b.addEventListener('click', () => {
        mode = b.dataset.rgMode;
        tabBtns.forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        draw();
      });
    });

    Object.values(sliders).forEach((s) => {
      s.addEventListener('input', () => {
        syncOutputs();
        draw();
      });
    });

    syncOutputs();
    draw();
    return draw;
  }

  /* ------------------------------------------------------------------------
     3. Curved Spacetime Horizon, Kruskal Diagram & Unitary Page Curve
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
      return `${mant.toFixed(2)}×10^${exp} ${unit}`.trim();
    }

    function bhQuantities() {
      // M_sun = 1.98847e30 kg, G = 6.6743e-11, c = 2.99792e8, hbar = 1.05457e-34, kB = 1.38065e-23
      const logMSun = Number(sliders.logm.value);
      const fracEvap = Number(sliders.evap.value);
      const ell = Number(sliders.ell.value);
      const scram = Number(sliders.scram.value);

      const mInitialKg = Math.pow(10, logMSun) * 1.98847e30;
      const mNowKg = mInitialKg * Math.pow(Math.max(0.01, 1 - fracEvap), 1 / 3);
      const rs = (2 * 6.6743e-11 * mNowKg) / (2.99792458e8 ** 2);
      const th = (1.0545718e-34 * (2.99792458e8 ** 3)) / (8 * Math.PI * 6.6743e-11 * mNowKg * 1.380649e-23);
      const area = 4 * Math.PI * rs * rs;
      const lP2 = (1.0545718e-34 * 6.6743e-11) / (2.99792458e8 ** 3);
      const sBH = area / (4 * lP2); // dimensionless S_BH / k_B
      const tScr = (1.0545718e-34 / (2 * Math.PI * 1.380649e-23 * th)) * Math.log(Math.max(2, sBH));
      return { logMSun, fracEvap, ell, scram, mNowKg, rs, th, sBH, tScr };
    }

    function syncOutputs() {
      const q = bhQuantities();
      outs.logm.textContent = q.logMSun < -5 ? `10^${q.logMSun.toFixed(1)} M☉ (PBH)` : `${Math.pow(10, q.logMSun).toPrecision(2)} M☉`;
      outs.evap.textContent = `${(q.fracEvap * 100).toFixed(0)}%`;
      outs.ell.textContent = `ℓ = ${q.ell}`;
      outs.scram.textContent = q.scram.toFixed(2);

      kpis.rs.textContent = formatSci(q.rs, 'm');
      kpis.th.textContent = formatSci(q.th, 'K');
      kpis.sbh.textContent = `${formatSci(q.sBH)} k_B`;
      kpis.tscr.textContent = formatSci(q.tScr, 's');
    }

    function draw(dt) {
      if (!reducedMotion.matches) pairPhase = (pairPhase + dt * 0.45) % 1;
      const pal = palette();
      const q = bhQuantities();

      // 1. Kruskal–Szekeres Causal Diagram
      {
        const { ctx, w, h } = sizeCanvas(kruskalCanvas, 0.82);
        ctx.clearRect(0, 0, w, h);
        const cx = w * 0.5;
        const cy = h * 0.52;
        const sc = Math.min(w, h) * 0.23;
        const xMax = 2.05;

        const toPx = (X, T) => [cx + X * sc, cy - T * sc];

        // Shade Future & Past Interior regions (Region II & IV)
        ctx.beginPath();
        for (let i = 0; i <= 60; i++) {
          const X = -1.6 + (3.2 * i) / 60;
          const T = Math.sqrt(X * X + 1);
          const [px, py] = toPx(X, T);
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.lineTo(...toPx(0, 0));
        ctx.closePath();
        ctx.fillStyle = 'rgba(224, 109, 83, 0.14)';
        ctx.fill();

        // Future & Past horizons T = +- X
        ctx.strokeStyle = pal.disk;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(...toPx(-1.85, -1.85));
        ctx.lineTo(...toPx(1.85, 1.85));
        ctx.moveTo(...toPx(-1.85, 1.85));
        ctx.lineTo(...toPx(1.85, -1.85));
        ctx.stroke();

        // Constant r > rs hyperbolas in Region I (X^2 - T^2 = c^2)
        ctx.strokeStyle = pal.rule2;
        ctx.lineWidth = 1;
        [0.45, 0.9, 1.35].forEach((c) => {
          ctx.beginPath();
          for (let i = 0; i <= 50; i++) {
            const T = -1.35 + (2.7 * i) / 50;
            const X = Math.sqrt(T * T + c * c);
            const [px, py] = toPx(X, T);
            if (i === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
          }
          ctx.stroke();
        });

        // Constant t slices (radial lines through origin)
        ctx.strokeStyle = pal.gridAlpha;
        [-0.55, 0, 0.55].forEach((slope) => {
          ctx.beginPath();
          ctx.moveTo(...toPx(-1.8, -1.8 * slope));
          ctx.lineTo(...toPx(1.8, 1.8 * slope));
          ctx.stroke();
        });

        // Curvature singularities T = +- sqrt(X^2 + 1)
        const drawSingularity = (sign) => {
          ctx.beginPath();
          for (let i = 0; i <= 80; i++) {
            const X = -1.6 + (3.2 * i) / 80;
            const T = sign * Math.sqrt(X * X + 1) + 0.025 * Math.sin(i * 1.9);
            const [px, py] = toPx(X, T);
            if (i === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
          }
          ctx.strokeStyle = pal.coral;
          ctx.lineWidth = 2;
          ctx.stroke();
        };
        drawSingularity(1);
        drawSingularity(-1);

        // Animated Bogoliubov Hawking pair straddling the future event horizon T = X
        const baseU = 0.65;
        const outSep = 0.08 + pairPhase * 1.15;
        // Outgoing Hawking quantum in Region I: (baseU + outSep, baseU - 0.12 + outSep)
        const [hx, hy] = toPx(baseU + outSep, baseU - 0.1 + outSep);
        // Infalling partner inside Region II: (baseU - 0.12 - outSep*0.45, baseU + 0.18 + outSep*0.45)
        const ixCoord = baseU - 0.14 - outSep * 0.42;
        const itCoord = Math.min(Math.sqrt(ixCoord * ixCoord + 1) - 0.05, baseU + 0.18 + outSep * 0.48);
        const [ix, iy] = toPx(ixCoord, itCoord);

        // Pair origin right at horizon
        const [ox, oy] = toPx(baseU, baseU);
        ctx.strokeStyle = pal.teal;
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(ox, oy);
        ctx.lineTo(hx, hy);
        ctx.stroke();
        ctx.strokeStyle = pal.coral;
        ctx.beginPath();
        ctx.moveTo(ox, oy);
        ctx.lineTo(ix, iy);
        ctx.stroke();
        ctx.setLineDash([]);

        ctx.fillStyle = pal.teal;
        ctx.beginPath();
        ctx.arc(hx, hy, 4.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = pal.coral;
        ctx.beginPath();
        ctx.arc(ix, iy, 3.8, 0, Math.PI * 2);
        ctx.fill();

        // Region & feature labels
        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.fillStyle = pal.coral;
        ctx.textAlign = 'center';
        ctx.fillText('r = 0 singularity', cx, toPx(0, 1.0)[1] - 10);
        ctx.fillStyle = pal.ink2;
        ctx.fillText('Region II (interior)', cx, cy - sc * 0.56);
        ctx.textAlign = 'right';
        ctx.fillText('Region I (exterior)', w - 14, cy + 4);
        ctx.textAlign = 'left';
        ctx.fillStyle = pal.disk;
        ctx.fillText('horizon r = r_s', cx + sc * 0.9, cy - sc * 0.72);
        ctx.fillStyle = pal.teal;
        ctx.fillText('Hawking mode ω > 0', 14, h - 12);
      }

      // 2. Unitary Page Curve plot
      {
        const { ctx, w, h } = sizeCanvas(pageCanvas, 0.44);
        ctx.clearRect(0, 0, w, h);
        const pad = { l: 44, r: 16, t: 18, b: 30 };
        const pw = w - pad.l - pad.r;
        const ph = h - pad.t - pad.b;

        const Npts = 140;
        const toX = (u) => pad.l + u * pw;
        const yMax = 1.48;
        const toY = (s) => pad.t + ph - (s / yMax) * ph;

        // Semiclassical Hawking monotonic radiation entropy: rises roughly as 1.4*(1 - (1-u)^{2/3})
        const hawk = (u) => 1.42 * (1 - Math.pow(Math.max(0, 1 - u), 2 / 3));
        // Coarse-grained Bekenstein-Hawking horizon entropy: decays as (1-u)^{2/3}
        const sbh = (u) => Math.pow(Math.max(0, 1 - u), 2 / 3);
        // Smooth unitary QES / Island curve with scrambling parameter rounding
        const island = (u) => {
          const a = hawk(u);
          const b = sbh(u);
          const eps = 0.025 + 0.06 * q.scram;
          return 0.5 * (a + b - Math.sqrt((a - b) ** 2 + eps * eps));
        };

        // Shading beneath Page curve
        ctx.beginPath();
        ctx.moveTo(toX(0), toY(0));
        for (let i = 0; i <= Npts; i++) {
          const u = i / Npts;
          ctx.lineTo(toX(u), toY(Math.max(0, island(u))));
        }
        ctx.lineTo(toX(1), toY(0));
        ctx.closePath();
        ctx.fillStyle = pal.amberSoft;
        ctx.fill();

        // Hawking naive curve (dashed coral)
        ctx.beginPath();
        for (let i = 0; i <= Npts; i++) {
          const u = i / Npts;
          if (i === 0) ctx.moveTo(toX(u), toY(hawk(u)));
          else ctx.lineTo(toX(u), toY(hawk(u)));
        }
        ctx.strokeStyle = pal.coral;
        ctx.lineWidth = 1.5;
        ctx.setLineDash([5, 4]);
        ctx.stroke();
        ctx.setLineDash([]);

        // Bekenstein-Hawking bound (blue)
        ctx.beginPath();
        for (let i = 0; i <= Npts; i++) {
          const u = i / Npts;
          if (i === 0) ctx.moveTo(toX(u), toY(sbh(u)));
          else ctx.lineTo(toX(u), toY(sbh(u)));
        }
        ctx.strokeStyle = pal.blue;
        ctx.lineWidth = 1.4;
        ctx.stroke();

        // Unitary Page curve (amber-disk)
        ctx.beginPath();
        for (let i = 0; i <= Npts; i++) {
          const u = i / Npts;
          if (i === 0) ctx.moveTo(toX(u), toY(Math.max(0, island(u))));
          else ctx.lineTo(toX(u), toY(Math.max(0, island(u))));
        }
        ctx.strokeStyle = pal.disk;
        ctx.lineWidth = 2.3;
        ctx.stroke();

        // Active evaporation fraction marker
        const curU = q.fracEvap;
        const curY = Math.max(0, island(curU));
        ctx.strokeStyle = pal.ink3;
        ctx.beginPath();
        ctx.moveTo(toX(curU), pad.t);
        ctx.lineTo(toX(curU), pad.t + ph);
        ctx.stroke();
        ctx.fillStyle = pal.ink;
        ctx.beginPath();
        ctx.arc(toX(curU), toY(curY), 4.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.textAlign = 'left';
        ctx.fillStyle = pal.disk;
        ctx.fillText('Unitary Page curve (QES)', pad.l + 10, pad.t + 16);
        ctx.fillStyle = pal.coral;
        ctx.fillText('Naive Hawking S_rad (information loss)', pad.l + 10, pad.t + 31);
        ctx.fillStyle = pal.blue;
        ctx.fillText('S_BH(t)', w - 58, pad.t + 16);

        drawAxes(ctx, pad, w, h, 'evaporation time  t / t_evap', 'S / S_BH(0)', pal);
      }

      // 3. Greybody-modulated Hawking Spectrum
      {
        const { ctx, w, h } = sizeCanvas(specCanvas, 0.36);
        ctx.clearRect(0, 0, w, h);
        const pad = { l: 44, r: 16, t: 16, b: 28 };
        const pw = w - pad.l - pad.r;
        const ph = h - pad.t - pad.b;

        // Dimensionless x = hbar * omega / (kB * T_H), peak around 2.8 - 6
        const xMax = 10;
        const bb = [];
        const gb = [];
        let maxVal = 0.01;
        for (let i = 0; i <= 120; i++) {
          const x = 0.08 + (i / 120) * (xMax - 0.08);
          const planck = (x * x * x) / (Math.exp(x) - 1);
          // Effective Regge-Wheeler angular momentum centrifugal barrier transmission
          const thr = 1.6 + q.ell * 2.05;
          const grey = 1 / (1 + Math.exp(-(x - thr) * 1.45));
          const mod = planck * grey;
          bb.push({ x, v: planck });
          gb.push({ x, v: mod });
          if (planck > maxVal) maxVal = planck;
        }

        const toX = (x) => pad.l + (x / xMax) * pw;
        const toY = (v) => pad.t + ph - (v / (maxVal * 1.12)) * ph;

        // Pure Planckian reference
        ctx.beginPath();
        bb.forEach((p, idx) => {
          if (idx === 0) ctx.moveTo(toX(p.x), toY(p.v));
          else ctx.lineTo(toX(p.x), toY(p.v));
        });
        ctx.strokeStyle = pal.ink3;
        ctx.setLineDash([4, 4]);
        ctx.lineWidth = 1.25;
        ctx.stroke();
        ctx.setLineDash([]);

        // Greybody modulated emission
        ctx.beginPath();
        ctx.moveTo(toX(gb[0].x), toY(0));
        gb.forEach((p) => ctx.lineTo(toX(p.x), toY(p.v)));
        ctx.lineTo(toX(gb[gb.length - 1].x), toY(0));
        ctx.closePath();
        ctx.fillStyle = pal.blueSoft;
        ctx.fill();
        ctx.strokeStyle = pal.teal;
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.textAlign = 'right';
        ctx.fillStyle = pal.ink3;
        ctx.fillText('Pure Planckian blackbody', w - pad.r - 6, pad.t + 14);
        ctx.fillStyle = pal.teal;
        ctx.fillText(`Greybody flux Γ_${q.ell}(ω)`, w - pad.r - 6, pad.t + 29);

        drawAxes(ctx, pad, w, h, 'frequency  ħω / (k_B T_H)', 'power spectrum dE / dω dt', pal);
      }
    }

    Object.values(sliders).forEach((s) => {
      s.addEventListener('input', () => {
        syncOutputs();
        draw(0);
      });
    });

    syncOutputs();
    draw(0);
    return draw;
  }

  /* ------------------------------------------------------------------------
     4. Quantum Gravity Frontier: GUP Phase Space, AdS Holography, Solitons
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
    let orbitT = 0;

    function syncOutputs() {
      outs.beta.textContent = Number(sliders.beta.value).toFixed(2);
      outs.theta.textContent = `${sliders.theta.value}°`;
      outs.rblob.textContent = Number(sliders.rblob.value).toFixed(2);
      outs.uplift.textContent = Number(sliders.uplift.value).toFixed(2);
    }

    function draw(dt) {
      if (!reducedMotion.matches) orbitT += dt * 0.9;
      const pal = palette();
      const { ctx, w, h } = sizeCanvas(canvas, 0.56);
      ctx.clearRect(0, 0, w, h);

      const beta = Number(sliders.beta.value);
      const thetaDeg = Number(sliders.theta.value);
      const rB = Number(sliders.rblob.value);
      const uplift = Number(sliders.uplift.value);

      if (mode === 'gup') {
        const xmin = Math.sqrt(Math.max(1e-6, beta));
        const csMin = 1 / (1 + beta * 1.8);
        kpis.k1L.textContent = 'Minimal length Δx_min';
        kpis.k1V.textContent = beta > 0 ? `${xmin.toFixed(2)} ħ/p₀` : '0 (canonical)';
        kpis.k2L.textContent = 'Deformation parameter β';
        kpis.k2V.textContent = `${beta.toFixed(2)} p₀⁻²`;
        kpis.k3L.textContent = 'Peak acoustic speed c_s';
        kpis.k3V.textContent = `${csMin.toFixed(3)} c`;
        kpis.k4L.textContent = 'Symplectic bracket {x,p}';
        kpis.k4V.textContent = `1 + ${beta.toFixed(2)} p²`;
        captionEl.innerHTML = '<strong>Covariant GUP Phase Space & Sound Cone:</strong> Increasing β raises a minimum spatial resolution Δx_min = ħ√β and bends high-momentum phase orbits.';

        // Left half: Uncertainty relation Delta x vs Delta p
        const splitX = w * 0.52;
        const padL = { l: 46, r: splitX - 18, t: 22, b: 34 };
        const pw1 = padL.r - padL.l;
        const ph1 = h - padL.t - padL.b;
        const pMax = 3.2;
        const xMax = 3.2;

        // Minimal length forbidden strip
        if (beta > 0) {
          const minY = padL.t + ph1 - (xmin / xMax) * ph1;
          ctx.fillStyle = 'rgba(224, 109, 83, 0.14)';
          ctx.fillRect(padL.l, minY, pw1, padL.t + ph1 - minY);
          ctx.strokeStyle = pal.coral;
          ctx.setLineDash([4, 4]);
          ctx.beginPath();
          ctx.moveTo(padL.l, minY);
          ctx.lineTo(padL.r, minY);
          ctx.stroke();
          ctx.setLineDash([]);
        }

        // Standard Heisenberg hyperbola
        ctx.beginPath();
        for (let i = 1; i <= 100; i++) {
          const dp = 0.14 + (i / 100) * (pMax - 0.14);
          const dxVal = Math.min(xMax, 0.5 / dp);
          const px = padL.l + (dp / pMax) * pw1;
          const py = padL.t + ph1 - (dxVal / xMax) * ph1;
          if (i === 1) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.ink3;
        ctx.lineWidth = 1.3;
        ctx.setLineDash([4, 4]);
        ctx.stroke();
        ctx.setLineDash([]);

        // GUP curve dx = (0.5 / dp) * (1 + beta * dp^2)
        ctx.beginPath();
        for (let i = 1; i <= 120; i++) {
          const dp = 0.14 + (i / 120) * (pMax - 0.14);
          const dxVal = Math.min(xMax, (0.5 / dp) * (1 + beta * dp * dp));
          const px = padL.l + (dp / pMax) * pw1;
          const py = padL.t + ph1 - (dxVal / xMax) * ph1;
          if (i === 1) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.disk;
        ctx.lineWidth = 2.2;
        ctx.stroke();

        ctx.strokeStyle = pal.rule2;
        ctx.beginPath();
        ctx.moveTo(padL.l, padL.t);
        ctx.lineTo(padL.l, padL.t + ph1);
        ctx.lineTo(padL.r, padL.t + ph1);
        ctx.stroke();

        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.fillStyle = pal.disk;
        ctx.textAlign = 'left';
        ctx.fillText('GUP: Δx ≥ (ħ/2Δp)(1 + βΔp²)', padL.l + 10, padL.t + 16);
        ctx.fillStyle = pal.ink3;
        ctx.fillText('Canonical Δx·Δp = ħ/2', padL.l + 10, padL.t + 31);
        ctx.fillText('Δp', padL.r - 16, h - 10);
        ctx.fillText('Δx', padL.l + 6, padL.t + ph1 - 6);

        // Right half: Deformed Phase-Space Orbits & Sound-Cone Geometry
        const cx2 = splitX + (w - splitX) * 0.5;
        const cy2 = h * 0.5;
        const rad = Math.min(w - splitX, h) * 0.34;

        ctx.strokeStyle = pal.gridAlpha;
        ctx.beginPath();
        ctx.moveTo(cx2 - rad * 1.15, cy2);
        ctx.lineTo(cx2 + rad * 1.15, cy2);
        ctx.moveTo(cx2, cy2 - rad * 1.15);
        ctx.lineTo(cx2, cy2 + rad * 1.15);
        ctx.stroke();

        // Sound cone boundary narrowed by Hessian deformation
        const coneAng = Math.atan(csMin);
        ctx.fillStyle = pal.blueSoft;
        ctx.beginPath();
        ctx.moveTo(cx2, cy2);
        ctx.lineTo(cx2 - Math.sin(coneAng) * rad * 1.1, cy2 - Math.cos(coneAng) * rad * 1.1);
        ctx.lineTo(cx2 + Math.sin(coneAng) * rad * 1.1, cy2 - Math.cos(coneAng) * rad * 1.1);
        ctx.closePath();
        ctx.fill();

        // Draw nested invariant phase tori with canonical vs GUP distortion
        [0.45, 0.78, 1.05].forEach((amp, idx) => {
          ctx.beginPath();
          for (let a = 0; a <= 120; a++) {
            const ph = (a / 120) * Math.PI * 2;
            const p = amp * Math.sin(ph);
            const squeeze = 1 / (1 + 0.35 * beta * p * p);
            const x = amp * Math.cos(ph) * squeeze;
            const px = cx2 + x * rad * 0.88;
            const py = cy2 - p * rad * 0.88;
            if (a === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
          }
          ctx.strokeStyle = idx === 2 ? pal.teal : pal.rule2;
          ctx.lineWidth = idx === 2 ? 1.8 : 1;
          ctx.stroke();
        });

        // Moving phase-space tracer
        const trP = 1.05 * Math.sin(orbitT * (1 + 0.35 * beta));
        const trX = 1.05 * Math.cos(orbitT * (1 + 0.35 * beta)) / (1 + 0.35 * beta * trP * trP);
        ctx.fillStyle = pal.disk;
        ctx.beginPath();
        ctx.arc(cx2 + trX * rad * 0.88, cy2 - trP * rad * 0.88, 4.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = pal.ink3;
        ctx.textAlign = 'center';
        ctx.fillText('Phase space (x, p) & acoustic cone', cx2, h - 10);
      } else if (mode === 'holography') {
        const thetaRad = (thetaDeg * Math.PI) / 180;
        const epsUV = 0.04;
        const cCent = 12;
        const entVal = (cCent / 3) * Math.log(Math.max(1.05, Math.sin(thetaRad * 0.5) / epsUV));

        kpis.k1L.textContent = 'Boundary subsystem θ_A';
        kpis.k1V.textContent = `${thetaDeg}°`;
        kpis.k2L.textContent = 'RT entropy S(A)';
        kpis.k2V.textContent = `${entVal.toFixed(2)} (c/3)·log`;
        kpis.k3L.textContent = 'Geodesic turning point r_*';
        kpis.k3V.textContent = `${Math.cos(thetaRad * 0.5).toFixed(3)} R_AdS`;
        kpis.k4L.textContent = 'Complementary threshold';
        kpis.k4V.textContent = thetaDeg > 180 ? 'Entanglement transition' : 'Connected bulk wedge';
        captionEl.innerHTML = '<strong>Holographic Entanglement Wedge (Ryu–Takayanagi):</strong> Boundary interval A on ∂AdS defines a minimal bulk hyperbolic geodesic γ_A; bulk tensor nodes inside the shaded wedge reconstruct from A.';

        // Left: Poincare AdS2 disk with MERA-like radial tensor lattice & exact orthogonal geodesic arc
        const cx = w * 0.31;
        const cy = h * 0.5;
        const R = Math.min(w * 0.44, h * 0.82) * 0.5;

        ctx.beginPath();
        ctx.arc(cx, cy, R, 0, Math.PI * 2);
        ctx.fillStyle = pal.surface;
        ctx.fill();
        ctx.strokeStyle = pal.rule2;
        ctx.lineWidth = 1.5;
        ctx.stroke();

        // Exact orthogonal circle for angles centered at top (-PI/2)
        const phi0 = -Math.PI * 0.5;
        const half = Math.min(Math.PI * 0.94, Math.max(0.14, thetaRad * 0.5));
        const a1 = phi0 - half;
        const a2 = phi0 + half;
        const p1 = { x: cx + R * Math.cos(a1), y: cy + R * Math.sin(a1) };
        const p2 = { x: cx + R * Math.cos(a2), y: cy + R * Math.sin(a2) };

        // Draw hyperbolic tensor lattice rings & radial links
        const rings = [0.22, 0.44, 0.66, 0.84];
        const counts = [5, 10, 18, 28];
        const nodes = [{ x: cx, y: cy, r: 0, a: 0 }];
        rings.forEach((rf, ri) => {
          const n = counts[ri];
          for (let k = 0; k < n; k++) {
            const ang = (k / n) * Math.PI * 2 - Math.PI * 0.5;
            nodes.push({ x: cx + R * rf * Math.cos(ang), y: cy + R * rf * Math.sin(ang), r: rf, a: ang });
          }
        });

        // Compute geodesic orthogonal circle center & radius
        let geoCenter = null;
        let geoRadius = 0;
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

        // Shade Entanglement Wedge inside disk
        ctx.save();
        ctx.beginPath();
        ctx.arc(cx, cy, R - 0.5, 0, Math.PI * 2);
        ctx.clip();
        if (geoCenter && half < Math.PI * 0.5) {
          ctx.beginPath();
          ctx.arc(geoCenter.x, geoCenter.y, geoRadius, 0, Math.PI * 2);
          ctx.fillStyle = pal.amberSoft;
          ctx.fill();
        } else {
          ctx.fillStyle = pal.amberSoft;
          ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
          if (geoCenter) {
            ctx.beginPath();
            ctx.arc(geoCenter.x, geoCenter.y, geoRadius, 0, Math.PI * 2);
            ctx.fillStyle = pal.surface;
            ctx.fill();
          }
        }
        ctx.restore();

        // Draw tensor links
        ctx.lineWidth = 0.9;
        for (let i = 0; i < nodes.length; i++) {
          for (let j = i + 1; j < nodes.length; j++) {
            const dist = Math.hypot(nodes[i].x - nodes[j].x, nodes[i].y - nodes[j].y);
            if (dist < R * 0.31) {
              const inside = inWedge(nodes[i].x, nodes[i].y) && inWedge(nodes[j].x, nodes[j].y);
              ctx.beginPath();
              ctx.moveTo(nodes[i].x, nodes[i].y);
              ctx.lineTo(nodes[j].x, nodes[j].y);
              ctx.strokeStyle = inside ? pal.disk : pal.gridAlpha;
              ctx.globalAlpha = inside ? 0.45 : 0.7;
              ctx.stroke();
            }
          }
        }
        ctx.globalAlpha = 1;

        // Draw tensor nodes
        nodes.forEach((nd) => {
          const inside = inWedge(nd.x, nd.y);
          ctx.beginPath();
          ctx.arc(nd.x, nd.y, inside ? 3 : 2.1, 0, Math.PI * 2);
          ctx.fillStyle = inside ? pal.disk : pal.ink3;
          ctx.fill();
        });

        // Minimal geodesic curve clipped to disk
        ctx.save();
        ctx.beginPath();
        ctx.arc(cx, cy, R, 0, Math.PI * 2);
        ctx.clip();
        ctx.beginPath();
        if (geoCenter) {
          ctx.arc(geoCenter.x, geoCenter.y, geoRadius, 0, Math.PI * 2);
        } else {
          ctx.moveTo(p1.x, p1.y);
          ctx.lineTo(p2.x, p2.y);
        }
        ctx.strokeStyle = pal.teal;
        ctx.lineWidth = 2.6;
        ctx.stroke();
        ctx.restore();

        // Highlight boundary subregion A arc
        ctx.beginPath();
        ctx.arc(cx, cy, R, a1, a2);
        ctx.strokeStyle = pal.disk;
        ctx.lineWidth = 4;
        ctx.stroke();

        // Endpoints
        [p1, p2].forEach((pt) => {
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, 4.5, 0, Math.PI * 2);
          ctx.fillStyle = pal.ink;
          ctx.fill();
        });

        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.fillStyle = pal.disk;
        ctx.textAlign = 'center';
        ctx.fillText('Boundary region A ⊂ ∂AdS', cx, cy - R - 10);
        ctx.fillStyle = pal.teal;
        ctx.fillText('RT minimal surface γ_A', cx, cy + R + 16);

        // Right: Exact S(A) Calabrese–Cardy / Ryu–Takayanagi curve vs angular width
        const padR = { l: w * 0.60, r: w - 20, t: 28, b: 36 };
        const pwR = padR.r - padR.l;
        const phR = h - padR.t - padR.b;
        const sMax = (cCent / 3) * Math.log(1 / epsUV) * 1.08;

        ctx.beginPath();
        for (let i = 1; i <= 100; i++) {
          const deg = 8 + (i / 100) * 344;
          const th = (deg * Math.PI) / 180;
          const s = (cCent / 3) * Math.log(Math.max(1.05, Math.sin(th * 0.5) / epsUV));
          const px = padR.l + (deg / 360) * pwR;
          const py = padR.t + phR - (s / sMax) * phR;
          if (i === 1) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = pal.teal;
        ctx.lineWidth = 2;
        ctx.stroke();

        const curX = padR.l + (thetaDeg / 360) * pwR;
        const curY = padR.t + phR - (entVal / sMax) * phR;
        ctx.beginPath();
        ctx.arc(curX, curY, 5, 0, Math.PI * 2);
        ctx.fillStyle = pal.disk;
        ctx.fill();

        ctx.strokeStyle = pal.rule2;
        ctx.beginPath();
        ctx.moveTo(padR.l, padR.t);
        ctx.lineTo(padR.l, padR.t + phR);
        ctx.lineTo(padR.r, padR.t + phR);
        ctx.stroke();
        ctx.fillStyle = pal.ink3;
        ctx.textAlign = 'right';
        ctx.fillText('angular width θ_A', padR.r, h - 10);
        ctx.textAlign = 'left';
        ctx.fillText('S(A) = Area(γ_A)/4G_N', padR.l + 8, padR.t + 14);
      } else {
        // Topological Stars & Kähler Stability Wall
        const rs = 1.0;
        const isSmooth = rB >= rs;
        // Toy Kähler fold potential U(sig) matching critical transition uplift ~ 1.0
        const uAt = (sig, d) => -4.2 * Math.exp(-0.55 * sig) / sig + 0.14 * d / (sig * sig) + 0.28 / (sig * sig * sig);
        let critMin = Infinity;
        let barrierMax = -Infinity;
        for (let i = 0; i <= 140; i++) {
          const s = 1.6 + (i / 140) * 6.4;
          const v = uAt(s, uplift);
          if (s < 3.6 && v < critMin) critMin = v;
          if (s > 3.2 && v > barrierMax) barrierMax = v;
        }
        const barrierHeight = Math.max(0, barrierMax - critMin);

        kpis.k1L.textContent = 'Soliton topology';
        kpis.k1V.textContent = isSmooth ? 'Smooth cigar cap (no horizon)' : 'Singularity-cloaked horizon';
        kpis.k2L.textContent = 'Compact radius r_B / r_S';
        kpis.k2V.textContent = rB.toFixed(2);
        kpis.k3L.textContent = 'Uplift ratio D / D_crit';
        kpis.k3V.textContent = uplift.toFixed(2);
        kpis.k4L.textContent = 'Kähler barrier height ΔU';
        kpis.k4V.textContent = uplift > 1.24 ? '0 (decompactified)' : barrierHeight.toFixed(3);
        captionEl.innerHTML = '<strong>Extra-Dimensional Caps & Moduli Stability:</strong> Left: KK circle S¹_y pinches off smoothly before r_S when r_B > r_S (topological star). Right: volume modulus fold U(σ) loses its barrier past D_crit.';

        // Left: 5D Topological Star cigar geometry pinching off at r_B
        const lxCenter = w * 0.27;
        const lyCenter = h * 0.5;
        const maxLen = w * 0.2;
        const capX = lxCenter - maxLen * (isSmooth ? 0.52 : 0.9);
        ctx.beginPath();
        for (let i = 0; i <= 80; i++) {
          const u = i / 80;
          const x = capX + u * (lxCenter + maxLen - capX);
          const rad = 52 * Math.sqrt(Math.max(0, u)) * (0.65 + 0.35 * u);
          if (i === 0) ctx.moveTo(x, lyCenter);
          else ctx.lineTo(x, lyCenter - rad);
        }
        for (let i = 80; i >= 0; i--) {
          const u = i / 80;
          const x = capX + u * (lxCenter + maxLen - capX);
          const rad = 52 * Math.sqrt(Math.max(0, u)) * (0.65 + 0.35 * u);
          ctx.lineTo(x, lyCenter + rad);
        }
        ctx.closePath();
        ctx.fillStyle = isSmooth ? pal.amberSoft : 'rgba(224,109,83,0.18)';
        ctx.fill();
        ctx.strokeStyle = isSmooth ? pal.disk : pal.coral;
        ctx.lineWidth = 2;
        ctx.stroke();

        // Compactified S^1_y cross-section ellipses
        [0.2, 0.5, 0.85].forEach((u) => {
          const x = capX + u * (lxCenter + maxLen - capX);
          const rad = 52 * Math.sqrt(u) * (0.65 + 0.35 * u);
          ctx.beginPath();
          ctx.ellipse(x, lyCenter, Math.max(4, rad * 0.25), rad, 0, 0, Math.PI * 2);
          ctx.strokeStyle = pal.rule2;
          ctx.lineWidth = 1;
          ctx.stroke();
        });

        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.fillStyle = isSmooth ? pal.disk : pal.coral;
        ctx.textAlign = 'center';
        ctx.fillText(isSmooth ? 'Smooth KK bubble cap (r_B > r_S)' : 'Horizon forms (r_B < r_S)', lxCenter + 10, h - 18);
        ctx.fillStyle = pal.ink3;
        ctx.fillText('Compactified S¹_y', lxCenter + 10, lyCenter + 74);

        // Right: Kahler modulus fold potential U(sigma)
        const pad = { l: w * 0.56, r: w - 20, t: 28, b: 36 };
        const pw = pad.r - pad.l;
        const ph = h - pad.t - pad.b;
        const uMin = -0.35;
        const uMax = 0.25;
        const zeroY = pad.t + ph - ((0 - uMin) / (uMax - uMin)) * ph;

        ctx.strokeStyle = pal.gridAlpha;
        ctx.beginPath();
        ctx.moveTo(pad.l, zeroY);
        ctx.lineTo(pad.r, zeroY);
        ctx.stroke();

        ctx.beginPath();
        for (let i = 0; i <= 140; i++) {
          const s = 1.65 + (i / 140) * 6.5;
          const v = Math.max(uMin, Math.min(uMax, uAt(s, uplift)));
          const px = pad.l + (i / 140) * pw;
          const py = pad.t + ph - ((v - uMin) / (uMax - uMin)) * ph;
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.strokeStyle = uplift > 1.24 ? pal.coral : pal.teal;
        ctx.lineWidth = 2.2;
        ctx.stroke();

        ctx.strokeStyle = pal.rule2;
        ctx.beginPath();
        ctx.moveTo(pad.l, pad.t);
        ctx.lineTo(pad.l, pad.t + ph);
        ctx.lineTo(pad.r, pad.t + ph);
        ctx.stroke();
        ctx.fillStyle = pal.ink3;
        ctx.textAlign = 'right';
        ctx.fillText('Kähler volume modulus  σ', pad.r, h - 10);
        ctx.textAlign = 'left';
        ctx.fillText(uplift > 1.24 ? 'Fold exceeded: runaway decompactification' : 'Metastable AdS/dS minimum', pad.l + 8, pad.t + 16);
      }
    }

    tabBtns.forEach((b) => {
      b.addEventListener('click', () => {
        mode = b.dataset.qgMode;
        tabBtns.forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        draw(0);
      });
    });

    Object.values(sliders).forEach((s) => {
      s.addEventListener('input', () => {
        syncOutputs();
        draw(0);
      });
    });

    syncOutputs();
    draw(0);
    return draw;
  }

  /* ------------------------------------------------------------------------
     5. Open Questions Atlas filter + Scroll-linked Scale Pill
     ------------------------------------------------------------------------ */
  function initAtlasAndRail() {
    const filterRoot = document.querySelector('[data-qw-atlas]');
    if (filterRoot) {
      const chips = [...filterRoot.querySelectorAll('[data-atlas-filter]')];
      const items = [...filterRoot.querySelectorAll('.qw-problem')];
      chips.forEach((c) => {
        c.addEventListener('click', () => {
          const val = c.dataset.atlasFilter;
          chips.forEach((x) => x.setAttribute('aria-pressed', x === c ? 'true' : 'false'));
          items.forEach((item) => {
            item.hidden = val !== 'all' && item.dataset.regime !== val;
          });
        });
      });
    }

    const railLinks = [...document.querySelectorAll('.qw-rail-links a')];
    const scaleOut = document.querySelector('[data-qw-scale]');
    if (!railLinks.length) return;

    const sectionScales = {
      'cube': 'Constants cube  (1/c, ħ, G)',
      'regime-1': 'Scale: ~10⁻¹⁰ m  ·  ħ',
      'regime-2': 'Scale: 10⁻¹⁸ – 10⁻³¹ m  ·  ħ, c',
      'regime-3': 'Scale: r_s = 2GM/c²  ·  ħ, c, G_bg',
      'regime-4': 'Scale: ℓ_P ~ 1.6×10⁻³⁵ m  ·  QG',
      'atlas': 'Frontier Problems',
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
     Boot loop & Theme Observer
     ------------------------------------------------------------------------ */
  const updaters = [initHero(), initCube(), initQM(), initRG(), initHorizon(), initQG()].filter(Boolean);
  initAtlasAndRail();

  let last = performance.now();
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    if (!document.hidden && !reducedMotion.matches) {
      updaters.forEach((fn) => fn(dt));
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  window.addEventListener('resize', () => {
    updaters.forEach((fn) => fn(0));
  });

  const themeObs = new MutationObserver(() => {
    updaters.forEach((fn) => fn(0));
  });
  themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
})();
