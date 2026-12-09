/* Circular Observatory Eyepiece — 61 Orders of Magnitude (10^26 m -> 10^-35 m)
   Rotatable engraved brass/tungsten bezel with live Planck Blackbody physics scenes inside the lens.
*/
(() => {
  'use strict';

  const root = document.querySelector('[data-eyepiece]');
  if (!root) return;

  const canvas = root.querySelector('[data-eyepiece-canvas]');
  const elScale = root.querySelector('[data-ep-scale]');
  const elSub = root.querySelector('[data-ep-sub]');
  const elTitle = root.querySelector('[data-ep-title]');
  const elDesc = root.querySelector('[data-ep-desc]');
  const elEq = root.querySelector('[data-ep-eq]');
  const elLink = root.querySelector('[data-ep-link]');
  const stopsWrap = root.querySelector('[data-ep-stops]');
  const playBtn = root.querySelector('[data-ep-play]');
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const REGIMES = [
    {
      exp: 26, short: '10²⁶ m', scale: 'L ≈ 10²⁶ m', sub: 'Observable Hubble Horizon · Cosmology',
      title: 'Cosmological Recollapse & Dark-Energy Decay',
      desc: 'Joint DESI DR2, ACT DR6, and 3,714-supernova Bayesian MCMC constraints on future deceleration and phantom crossing.',
      eq: 'H²(z)/H₀² = Ω_m(1+z)³ + Ω_DE exp[ 3 ∫ (1 + w(z′)) d ln(1+z′) ]',
      href: 'projects/recollapse.html', cta: 'Open Recollapse Study →', kind: 'cosmos',
    },
    {
      exp: 14, short: '10¹⁴ m', scale: 'L ≈ 10¹⁴ m', sub: 'High-Redshift JWST Compact Nuclei',
      title: 'Rise & Fall of Little Red Dots',
      desc: 'Completeness-corrected demographic inversion of compact JWST nuclei peaking near z ≈ 5.5 across deep extragalactic fields.',
      eq: 'Φ(L, z) = Φ* [ (L/L*)^α + (L/L*)^β ]⁻¹ · C_sel(z, m)',
      href: 'projects/little-red-dots.html', cta: 'Open JWST Study →', kind: 'bh',
    },
    {
      exp: 0, short: '10⁰ m', scale: 'L ≈ 10⁰ m', sub: '10 T Tokamak Liquid-Metal Blanket',
      title: 'HELIX-FCI Fusion MHD & GaugeCurl-FNO',
      desc: 'Curl-based neural operators enforcing exact discrete ∇·u = 0 and ∇·J = 0 across Hartmann layers with 5.80× drag reduction.',
      eq: 'ρ(u·∇)u = −∇p + ν∇²u + J × B ,   ∇·u = 0 ,   ∇·J = 0',
      href: 'fusion-mhd-ml.html', cta: 'Open Fusion MHD Lab →', kind: 'mhd',
    },
    {
      exp: -2, short: '10⁻² m', scale: 'L ≈ 10⁻² m', sub: '32-Hi HBM & GPU Cold-Plate Hardware',
      title: 'DiffCool-3D & Conserved Thermal Twins',
      desc: 'C++17 FVM conjugate heat transfer paired with 0.05 ms POD surrogates cutting 32-Hi HBM junctions from 222.7 °C to 71.8 °C.',
      eq: '∮_∂Ω (ρ c_p T u − k ∇T)·n dS = Q_die   (ε_energy ≤ 0.057%)',
      href: 'gpu-datacenter-physics.html', cta: 'Open GPU Thermal Lab →', kind: 'gpu',
    },
    {
      exp: -4, short: '10⁻⁴ m', scale: 'L ≈ 10⁻⁴ m', sub: 'Cryogenic Gyroid Heat Exchangers (20 K)',
      title: 'Cryo-TPMS Microchannel Lattices',
      desc: 'Triply periodic minimal surface conduits in gaseous helium achieving 3.1× Nusselt enhancement under quantum property variation.',
      eq: 'sin(x)cos(y) + sin(y)cos(z) + sin(z)cos(x) = t_iso',
      href: 'quantum-cfd-ml.html', cta: 'Open Cryo-TPMS Lab →', kind: 'tpms',
    },
    {
      exp: -8, short: '10⁻⁸ m', scale: 'L ≈ 10⁻⁸ m', sub: 'Solid-Helium Phonon Boundary Layer',
      title: 'Kapitza Thermal Jump & Debye Freeze-Out',
      desc: 'Acoustic mismatch phonon reflection drives sharp ΔT_K discontinuities and 4.3× faster cryogenic transient cooldown below 30 K.',
      eq: 'q″ = (T_s − T_f) / R_K(T) ,   R_K ∝ T⁻³ ,   C_v ∝ (T/Θ_D)³',
      href: 'quantum-lab.html', cta: 'Open Multiphysics Lab →', kind: 'kapitza',
    },
    {
      exp: -19, short: '10⁻¹⁹ m', scale: 'L ≈ 10⁻¹⁹ m', sub: 'Quantum Field Theory & Renormalization',
      title: 'Quantum Worlds: QM to Quantum Gravity',
      desc: 'Crank–Nicolson wavepackets, 1-loop RG flow toward UV fixed points, and black-hole Page-curve entanglement islands.',
      eq: 'k ∂_k Γ_k = ½ Tr [ (Γ_k⁽²⁾ + R_k)⁻¹ k ∂_k R_k ]',
      href: 'quantum-worlds.html', cta: 'Open Quantum Worlds →', kind: 'rg',
    },
    {
      exp: -35, short: '10⁻³⁵ m', scale: 'L ≈ 10⁻³⁵ m', sub: 'Planck Scale · String Compactification',
      title: 'The Kähler Stability Wall',
      desc: 'Exact saddle-node catastrophe U_σ = U_σσ = 0 governing where anti-D3 brane uplift destabilizes Calabi-Yau vacua.',
      eq: 'V(x) = x³/3 − a x   ⇒   ΔV ∝ a^(3/2) ,   m² ∝ a^(1/2)',
      href: 'research/kahler-stability-wall/', cta: 'Open 3D Stability Atlas →', kind: 'planck',
    },
  ];

  // Build stop buttons
  const stopBtns = [];
  if (stopsWrap) {
    stopsWrap.innerHTML = '';
    REGIMES.forEach((r, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'eyepiece-stop';
      btn.textContent = r.short;
      btn.setAttribute('aria-pressed', idx === 0 ? 'true' : 'false');
      btn.addEventListener('click', () => {
        playing = false;
        updatePlayLabel();
        targetPos = idx;
      });
      stopsWrap.appendChild(btn);
      stopBtns.push(btn);
    });
  }

  let pos = 0;         // continuous regime index 0 .. REGIMES.length - 1
  let targetPos = 0;
  let activeIdx = -1;
  let playing = false;
  let dragging = false;
  let visible = true;
  let t = 0;
  let lastAngle = 0;
  let warpVel = 0;

  function updatePlayLabel() {
    if (!playBtn) return;
    playBtn.textContent = playing ? '❚❚ Pause Descent' : '▶ Descend 61 Decades';
  }

  playBtn?.addEventListener('click', () => {
    playing = !playing;
    if (playing && pos >= REGIMES.length - 1.05) {
      pos = 0;
      targetPos = 0;
    }
    updatePlayLabel();
  });

  function syncReadout(idx) {
    if (idx === activeIdx) return;
    activeIdx = idx;
    const r = REGIMES[idx];
    if (elScale) elScale.firstChild.nodeValue = r.scale;
    if (elSub) elSub.textContent = r.sub;
    if (elTitle) elTitle.textContent = r.title;
    if (elDesc) elDesc.textContent = r.desc;
    if (elEq) elEq.textContent = r.eq;
    if (elLink) {
      elLink.href = r.href;
      elLink.textContent = r.cta;
    }
    stopBtns.forEach((b, i) => b.setAttribute('aria-pressed', i === idx ? 'true' : 'false'));
  }

  // Dial pointer rotation (maps angle around circle from -135 deg to +135 deg -> 0..7)
  const ARC_START = -Math.PI * 0.78;
  const ARC_SPAN = Math.PI * 1.56;

  function pointerToPos(ev) {
    const r = canvas.getBoundingClientRect();
    const x = ev.clientX - (r.left + r.width * 0.5);
    const y = ev.clientY - (r.top + r.height * 0.5);
    let ang = Math.atan2(y, x) + Math.PI * 0.5; // 0 at top (12 o'clock)
    if (ang > Math.PI) ang -= Math.PI * 2;
    if (ang < -Math.PI) ang += Math.PI * 2;
    const clamped = Math.max(ARC_START, Math.min(ARC_START + ARC_SPAN, ang));
    const frac = (clamped - ARC_START) / ARC_SPAN;
    return frac * (REGIMES.length - 1);
  }

  canvas.addEventListener('pointerdown', (ev) => {
    dragging = true;
    playing = false;
    updatePlayLabel();
    canvas.setPointerCapture?.(ev.pointerId);
    targetPos = pointerToPos(ev);
  });
  canvas.addEventListener('pointermove', (ev) => {
    if (!dragging) return;
    targetPos = pointerToPos(ev);
  });
  const endDrag = () => { dragging = false; };
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);

  function drawScene(c, kind, R, time) {
    // Deep obsidian aperture background
    const bg = c.createRadialGradient(0, 0, R * 0.05, 0, 0, R);
    bg.addColorStop(0, '#140c06');
    bg.addColorStop(0.62, '#070503');
    bg.addColorStop(1, '#020201');
    c.fillStyle = bg;
    c.fillRect(-R, -R, R * 2, R * 2);

    if (kind === 'cosmos') {
      // Cosmic filament web + recollapse horizon rings
      for (let ring = 1; ring <= 4; ring++) {
        c.strokeStyle = `rgba(242, 185, 104, ${0.14 + ring * 0.04})`;
        c.lineWidth = 1;
        c.beginPath();
        c.arc(0, 0, R * (0.21 * ring + 0.03 * Math.sin(time + ring)), 0, Math.PI * 2);
        c.stroke();
      }
      const pts = [];
      for (let i = 0; i < 28; i++) {
        const a = i * 2.39996 + time * 0.08;
        const rad = R * (0.14 + 0.74 * Math.sqrt((i + 0.5) / 28));
        pts.push([Math.cos(a) * rad, Math.sin(a) * rad]);
      }
      c.strokeStyle = 'rgba(200, 100, 32, 0.34)';
      c.lineWidth = 1;
      for (let i = 0; i < pts.length; i++) {
        for (let j = i + 1; j < pts.length; j++) {
          const d = Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]);
          if (d < R * 0.42) {
            c.beginPath(); c.moveTo(pts[i][0], pts[i][1]); c.lineTo(pts[j][0], pts[j][1]); c.stroke();
          }
        }
      }
      pts.forEach(([px, py], i) => {
        c.fillStyle = i % 4 === 0 ? '#fff6e5' : '#f2b968';
        c.beginPath(); c.arc(px, py, i % 4 === 0 ? 2.4 : 1.5, 0, Math.PI * 2); c.fill();
      });
    } else if (kind === 'bh') {
      // Glowing lensed photon ring & compact red-dot accretion corona
      const glow = c.createRadialGradient(0, 0, R * 0.24, 0, 0, R * 0.78);
      glow.addColorStop(0, 'rgba(255, 246, 229, 0.85)');
      glow.addColorStop(0.22, 'rgba(242, 185, 104, 0.55)');
      glow.addColorStop(0.55, 'rgba(212, 77, 39, 0.24)');
      glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
      c.fillStyle = glow;
      c.beginPath(); c.arc(0, 0, R * 0.78, 0, Math.PI * 2); c.fill();

      // Tilted incandescent disk bands
      for (let k = 0; k < 5; k++) {
        c.save();
        c.rotate(-0.22);
        c.strokeStyle = k === 0 ? 'rgba(255,246,229,0.75)' : `rgba(242, 185, 104, ${0.42 - k * 0.06})`;
        c.lineWidth = 2.2 - k * 0.25;
        c.beginPath();
        c.ellipse(0, 0, R * (0.42 + k * 0.09), R * (0.11 + k * 0.025), 0, 0, Math.PI * 2);
        c.stroke();
        c.restore();
      }
      // Event horizon shadow
      c.fillStyle = '#000';
      c.beginPath(); c.arc(0, 0, R * 0.25, 0, Math.PI * 2); c.fill();
      c.strokeStyle = '#fff6e5';
      c.lineWidth = 1.6;
      c.beginPath(); c.arc(0, 0, R * 0.265, 0, Math.PI * 2); c.stroke();
    } else if (kind === 'mhd') {
      // Tokamak poloidal magnetic flux surfaces + Hartmann current loops
      for (let i = 1; i <= 7; i++) {
        const rx = R * (0.12 + i * 0.105);
        const ry = R * (0.16 + i * 0.108);
        c.strokeStyle = i % 2 === 0 ? 'rgba(242, 185, 104, 0.65)' : 'rgba(212, 77, 39, 0.45)';
        c.lineWidth = i === 4 ? 2 : 1.2;
        c.beginPath();
        for (let a = 0; a <= Math.PI * 2 + 0.05; a += 0.1) {
          const x = rx * Math.cos(a + 0.35 * Math.sin(a));
          const y = ry * Math.sin(a);
          if (a === 0) c.moveTo(x, y); else c.lineTo(x, y);
        }
        c.stroke();
      }
      // Rotating plasma current nodes
      for (let k = 0; k < 6; k++) {
        const a = time * 0.9 + (k * Math.PI) / 3;
        c.fillStyle = '#fff6e5';
        c.beginPath(); c.arc(Math.cos(a) * R * 0.52, Math.sin(a) * R * 0.54, 2.5, 0, Math.PI * 2); c.fill();
      }
    } else if (kind === 'gpu') {
      // Stacked 32-Hi HBM die thermal isotherms + DiffCool-3D vias
      for (let row = -3; row <= 3; row++) {
        const y = row * (R * 0.19);
        const w = R * 1.18;
        c.fillStyle = `rgba(212, 77, 39, ${0.14 + (3 - Math.abs(row)) * 0.08})`;
        c.fillRect(-w * 0.5, y - 6, w, 12);
        c.strokeStyle = 'rgba(242, 185, 104, 0.55)';
        c.lineWidth = 1;
        c.strokeRect(-w * 0.5, y - 6, w, 12);
      }
      for (let col = -4; col <= 4; col++) {
        const x = col * (R * 0.13);
        c.strokeStyle = 'rgba(255, 246, 229, 0.35)';
        c.lineWidth = 1.3;
        c.beginPath(); c.moveTo(x, -R * 0.65); c.lineTo(x, R * 0.65); c.stroke();
      }
    } else if (kind === 'tpms') {
      // Gyroid sinusoidal minimal surface contour weave
      for (let k = -6; k <= 6; k++) {
        const off = k * (R * 0.14);
        c.strokeStyle = k % 2 === 0 ? 'rgba(242, 185, 104, 0.62)' : 'rgba(200, 100, 32, 0.45)';
        c.lineWidth = 1.4;
        c.beginPath();
        for (let x = -R; x <= R; x += 6) {
          const y = off + Math.sin(x * 0.045 + time * 1.2 + k * 0.7) * (R * 0.12);
          if (x === -R) c.moveTo(x, y); else c.lineTo(x, y);
        }
        c.stroke();
      }
    } else if (kind === 'kapitza') {
      // Solid-fluid interface at x = 0 with reflecting & transmitting phonon wavepackets
      c.strokeStyle = 'rgba(242, 185, 104, 0.55)';
      c.setLineDash([4, 4]);
      c.beginPath(); c.moveTo(0, -R); c.lineTo(0, R); c.stroke();
      c.setLineDash([]);
      // Discontinuous temperature profile
      c.strokeStyle = '#d44d27';
      c.lineWidth = 2.4;
      c.beginPath(); c.moveTo(-R * 0.8, -R * 0.42); c.lineTo(-2, -R * 0.14); c.stroke();
      c.strokeStyle = '#fff6e5';
      c.beginPath(); c.moveTo(0, -R * 0.14); c.lineTo(0, R * 0.24); c.stroke();
      c.strokeStyle = '#f2b968';
      c.beginPath(); c.moveTo(2, R * 0.24); c.quadraticCurveTo(R * 0.35, R * 0.44, R * 0.8, R * 0.48); c.stroke();
      // Incident phonons
      for (let i = 0; i < 6; i++) {
        const ph = (time * 0.45 + i * 0.18) % 1;
        const px = -R * 0.85 + ph * R * 0.85;
        const py = -R * 0.45 + i * R * 0.18;
        c.fillStyle = '#fff6e5';
        c.beginPath(); c.arc(px, py + Math.sin(px * 0.12) * 4, 2.4, 0, Math.PI * 2); c.fill();
      }
    } else if (kind === 'rg') {
      // UV Fixed-Point RG spiral trajectories
      for (let arm = 0; arm < 8; arm++) {
        const baseA = (arm * Math.PI) / 4 + time * 0.28;
        c.strokeStyle = arm % 2 === 0 ? 'rgba(242, 185, 104, 0.65)' : 'rgba(212, 77, 39, 0.48)';
        c.lineWidth = 1.4;
        c.beginPath();
        for (let s = 0; s < 52; s++) {
          const rad = R * 0.88 * Math.exp(-s * 0.055);
          const ang = baseA + s * 0.16;
          const x = Math.cos(ang) * rad;
          const y = Math.sin(ang) * rad;
          if (s === 0) c.moveTo(x, y); else c.lineTo(x, y);
        }
        c.stroke();
      }
      c.fillStyle = '#fff6e5';
      c.beginPath(); c.arc(0, 0, 4, 0, Math.PI * 2); c.fill();
    } else {
      // Planck-scale Kahler stability wall cubic catastrophe V = x^3/3 - a x
      const aVals = [0.65, 0.35, 0.12, 0.0, -0.22];
      aVals.forEach((a, idx) => {
        c.strokeStyle = idx === 3 ? '#fff6e5' : (idx < 3 ? 'rgba(242, 185, 104, 0.55)' : 'rgba(212, 77, 39, 0.68)');
        c.lineWidth = idx === 3 ? 2.2 : 1.3;
        c.beginPath();
        for (let i = -40; i <= 40; i++) {
          const x = i / 28;
          const v = (x * x * x) / 3 - (a + 0.05 * Math.sin(time)) * x;
          const px = x * R * 0.58;
          const py = -v * R * 0.72;
          if (i === -40) c.moveTo(px, py); else c.lineTo(px, py);
        }
        c.stroke();
      });
      // Saddle-node fold inflection point
      c.fillStyle = '#d44d27';
      c.beginPath(); c.arc(0, 0, 4.5, 0, Math.PI * 2); c.fill();
      c.strokeStyle = '#fff6e5';
      c.lineWidth = 1.4;
      c.beginPath(); c.arc(0, 0, 8 + 2 * Math.sin(time * 2.5), 0, Math.PI * 2); c.stroke();
    }
  }

  function render() {
    requestAnimationFrame(render);
    if (!visible) return;

    if (!reduced) t += 0.016;
    if (playing) {
      targetPos += 0.0085;
      if (targetPos >= REGIMES.length - 1) {
        targetPos = REGIMES.length - 1;
        playing = false;
        updatePlayLabel();
      }
    }

    const prevPos = pos;
    pos += (targetPos - pos) * (dragging ? 0.32 : 0.14);
    warpVel = Math.min(1, warpVel * 0.88 + Math.abs(pos - prevPos) * 5.5);

    const nearest = Math.max(0, Math.min(REGIMES.length - 1, Math.round(pos)));
    syncReadout(nearest);

    const rect = canvas.getBoundingClientRect();
    const size = Math.max(260, Math.round(rect.width || 460));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(size * dpr) || canvas.height !== Math.round(size * dpr)) {
      canvas.width = Math.round(size * dpr);
      canvas.height = Math.round(size * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, size, size);

    const cx = size * 0.5;
    const cy = size * 0.5;
    const outerR = size * 0.455;
    const lensR = size * 0.338;
    const isLight = document.documentElement.dataset.theme === 'light';

    // Outer engraved bezel ring
    ctx.save();
    ctx.translate(cx, cy);

    ctx.strokeStyle = isLight ? 'rgba(10, 10, 10, 0.16)' : 'rgba(247, 244, 238, 0.16)';
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(0, 0, outerR, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 0, lensR + 8, 0, Math.PI * 2); ctx.stroke();

    // 61 logarithmic decade ticks around the dial arc
    const totalTicks = 61;
    for (let i = 0; i <= totalTicks; i++) {
      const f = i / totalTicks;
      const a = ARC_START + f * ARC_SPAN - Math.PI * 0.5;
      const major = i % 10 === 0;
      const r0 = outerR - (major ? 14 : 7);
      const r1 = outerR;
      ctx.strokeStyle = major
        ? (isLight ? 'rgba(184, 82, 20, 0.72)' : 'rgba(242, 185, 104, 0.72)')
        : (isLight ? 'rgba(10, 10, 10, 0.22)' : 'rgba(247, 244, 238, 0.22)');
      ctx.lineWidth = major ? 1.4 : 0.9;
      ctx.beginPath();
      ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
      ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
      ctx.stroke();
    }

    // Active progress arc along bezel
    const curFrac = pos / (REGIMES.length - 1);
    const curAngle = ARC_START + curFrac * ARC_SPAN - Math.PI * 0.5;
    ctx.strokeStyle = isLight ? '#b85214' : '#f2b968';
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.arc(0, 0, outerR, ARC_START - Math.PI * 0.5, curAngle);
    ctx.stroke();

    // 8 Regime markers on outer dial
    REGIMES.forEach((reg, idx) => {
      const f = idx / (REGIMES.length - 1);
      const a = ARC_START + f * ARC_SPAN - Math.PI * 0.5;
      const isAct = idx === nearest;
      const rx = Math.cos(a) * (outerR - 20);
      const ry = Math.sin(a) * (outerR - 20);
      ctx.fillStyle = isAct
        ? (isLight ? '#b85214' : '#fff6e5')
        : (isLight ? 'rgba(10, 10, 10, 0.32)' : 'rgba(247, 244, 238, 0.32)');
      ctx.beginPath();
      ctx.arc(rx, ry, isAct ? 4 : 2.2, 0, Math.PI * 2);
      ctx.fill();
    });

    // Vernier dial thumb knob
    const kx = Math.cos(curAngle) * outerR;
    const ky = Math.sin(curAngle) * outerR;
    ctx.fillStyle = isLight ? '#ffffff' : '#000000';
    ctx.strokeStyle = isLight ? '#b85214' : '#f2b968';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(kx, ky, 7.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    // Circular clipped optical aperture
    ctx.save();
    ctx.beginPath();
    ctx.arc(0, 0, lensR, 0, Math.PI * 2);
    ctx.clip();

    drawScene(ctx, REGIMES[nearest].kind, lensR, t);

    // Subtle warp speed streaks during scale rotation
    if (warpVel > 0.04) {
      ctx.strokeStyle = `rgba(242, 185, 104, ${Math.min(0.42, warpVel * 0.45)})`;
      ctx.lineWidth = 1;
      for (let i = 0; i < 18; i++) {
        const a = (i * Math.PI * 2) / 18 + t * 0.3;
        ctx.beginPath();
        ctx.moveTo(Math.cos(a) * lensR * 0.28, Math.sin(a) * lensR * 0.28);
        ctx.lineTo(Math.cos(a) * lensR * 0.96, Math.sin(a) * lensR * 0.96);
        ctx.stroke();
      }
    }

    // Hairline observatory reticle inside eyepiece
    ctx.strokeStyle = 'rgba(247, 244, 238, 0.14)';
    ctx.lineWidth = 0.8;
    ctx.beginPath();
    ctx.moveTo(-lensR, 0); ctx.lineTo(-10, 0);
    ctx.moveTo(10, 0); ctx.lineTo(lensR, 0);
    ctx.moveTo(0, -lensR); ctx.lineTo(0, -10);
    ctx.moveTo(0, 10); ctx.lineTo(0, lensR);
    ctx.stroke();
    ctx.restore();

    // Crisp rim highlight on optical lens
    ctx.strokeStyle = isLight ? '#0a0a0a' : 'rgba(242, 185, 104, 0.55)';
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(0, 0, lensR, 0, Math.PI * 2); ctx.stroke();

    // Subtle bottom dial instruction
    ctx.fillStyle = isLight ? '#78746e' : 'rgba(247, 244, 238, 0.52)';
    ctx.font = '400 10px "Fira Sans", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.fillText('DRAG BEZEL TO ROTATE · 61 DECADES', 0, outerR + 18);

    ctx.restore();
    lastAngle = curAngle;
  }

  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries) => {
      visible = entries[0]?.isIntersecting ?? true;
    }, { threshold: 0.05 }).observe(root);
  }

  syncReadout(0);
  requestAnimationFrame(render);
})();
