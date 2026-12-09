/* 61-Order-of-Magnitude "Powers of Ten" Cosmic-to-Planck Interactive Explorer.
   Continuous logarithmic scale zoom (10^26 m -> 10^-35 m) linking every physical
   regime directly to Swapnil Kumar Singh's published papers & browser simulators. */
(() => {
  'use strict';

  const root = document.querySelector('[data-powers-of-ten]');
  if (!root) return;

  const prefix = document.documentElement.dataset.rootPrefix || '';
  const canvas = root.querySelector('[data-pot-canvas]');
  const slider = root.querySelector('[data-pot-slider]');
  const scaleOut = root.querySelector('[data-pot-scale]');
  const scaleSub = root.querySelector('[data-pot-scale-sub]');
  const kickerEl = root.querySelector('[data-pot-kicker]');
  const titleEl = root.querySelector('[data-pot-title]');
  const descEl = root.querySelector('[data-pot-desc]');
  const eqEl = root.querySelector('[data-pot-eq]');
  const invEl = root.querySelector('[data-pot-inv]');
  const metricEl = root.querySelector('[data-pot-metric]');
  const linkEl = root.querySelector('[data-pot-link]');
  const hudLeft = root.querySelector('[data-pot-hud-l]');
  const hudRight = root.querySelector('[data-pot-hud-r]');
  const stopsWrap = root.querySelector('[data-pot-stops]');
  const playBtn = root.querySelector('[data-pot-play]');

  const REGIMES = [
    {
      exp: 26, short: '10²⁶ m · Horizon', kicker: 'Cosmology & Late-Time Expansion · 10²⁶ m',
      title: 'Cosmological Horizon, DESI BAO & Recollapse',
      desc: 'Joint DESI DR2, ACT DR6, and 3,714-supernova MCMC bounds on dark-energy decay and JWST compact sources.',
      eq: 'H²(z) / H₀² = Ω_m(1+z)³ + Ω_DE exp[3 ∫ (1 + w(z′)) d ln(1+z′)]',
      inv: 'Bianchi identity ∇_μ G^μν = 0 · R-hat ≤ 1.002',
      metric: '3,714 SNe · 0.984 JWST AUC',
      href: 'projects/recollapse.html', cta: 'Open Recollapse Study →',
      col: '#cfa05a', mode: 'cosmos'
    },
    {
      exp: 10, short: '10¹⁰ m · Horizons', kicker: 'Strong Gravity & Gravitational Lensing · 10¹⁰ m',
      title: 'Black-Hole Horizons, Geodesics & FRB Lensing',
      desc: 'Schwarzschild null geodesics, Page-curve quantum extremal islands, and millilensed fast radio bursts.',
      eq: 'ds² = −(1 − r_s/r)c²dt² + (1 − r_s/r)⁻¹dr² + r²dΩ²',
      inv: 'S_gen(R) = Area(∂I)/4G_N + S_bulk(R ∪ I)',
      metric: '8 Quantum-to-QG Regimes',
      href: 'quantum-worlds.html#regime-3', cta: 'Enter Horizon Lab →',
      col: '#d4563e', mode: 'bh'
    },
    {
      exp: 0.1, short: '1.2 m · Fusion MHD', kicker: 'Fusion Energy · 800 K / 10 T Liquid Metal · 10⁰ m',
      title: 'HELIX-FCI Braided Tokamak Blanket MHD',
      desc: 'Braided SiC inserts cut 10 T Hartmann pumping drag 5.80× while keeping Eurofer97 stress below 500 MPa.',
      eq: 'J = σ(−∇φ + u × B),   ∇·u = 0,   ∇·J = 0  (GaugeCurl-FNO)',
      inv: 'Exact curl-streamfunction ∇·(u, J) ≡ 0',
      metric: '5.80× ΔP Drop · $14.76M/yr',
      href: 'fusion-mhd-ml.html', cta: 'Inspect Fusion MHD →',
      col: '#749c7e', mode: 'mhd'
    },
    {
      exp: -1.4, short: '40 mm · 32-Hi GPU', kicker: 'AI Hardware · Differentiable Electro-Thermal · 10⁻² m',
      title: 'DiffCool-3D & Conservation-Exact Thermal Twin',
      desc: 'IFT adjoints co-design graded cold plates and TSV bridges to arrest 32-Hi HBM thermal runaway.',
      eq: '−∇·(k ∇T) + ρc_p u·∇T = q‴(T),   |Q_in − Q_out|/Q_in < 10⁻⁸',
      inv: '0.057% Energy Balance · 100% OOD Recall',
      metric: '156.2 °C → 71.8 °C (32-Hi)',
      href: 'gpu-datacenter-physics.html', cta: 'Launch 3D GPU Stack →',
      col: '#cfa05a', mode: 'gpu'
    },
    {
      exp: -3.6, short: '240 μm · Cryo TPMS', kicker: 'Sub-Continuum Phonon Transport · 10⁻⁴ m',
      title: 'Helical Gyroid–Tesla Cryo-CFD & Casimir MFP',
      desc: 'At 18–35 K, Casimir phonon scattering and Debye T³ freeze-out accelerate cooldown 6.28×.',
      eq: 'k_s(T,L) = k_bulk / [1 + ((1−p)/(1+p))(Λ_ph / L_wall)]',
      inv: 'Poiseuille div RMS 5.59×10⁻¹² · 156 FVM Runs',
      metric: '6.28× Cooldown · 509× PC-UFNO',
      href: 'quantum-cfd-ml.html', cta: 'Explore Cryo-CFD × ML →',
      col: '#749c7e', mode: 'tpms'
    },
    {
      exp: -9, short: '10⁻⁹ m · Kapitza', kicker: 'Quantum Interface Impedance · 10⁻⁹ m',
      title: '18 K Solid–Helium Kapitza Phonon Seam',
      desc: 'Acoustic mismatch across solid–helium seams drives a discrete +2.72 K jump missed by Fourier CFD.',
      eq: 'q″ = (T_s − T_f) / R_K,   R_K = R_K0 · T_Γ⁻³',
      inv: 'Harmonic Interfacial Flux Continuity (< 10⁻⁸)',
      metric: '+2.72 K Discrete Boundary Jump',
      href: 'quantum-lab.html#bridge', cta: 'Open 18 K Phonon Bridge →',
      col: '#b87a4b', mode: 'kapitza'
    },
    {
      exp: -15, short: '10⁻¹⁵ m · QFT RG', kicker: 'Quantum Field Theory & Renormalization · 10⁻¹⁵ m',
      title: 'Running Couplings, 3-Loop RG & Phase Space',
      desc: 'Three-loop RG beta functions, Padé resummation, and covariant phase space verified to 50 digits.',
      eq: 'k ∂_k Γ_k = ½ Tr[(Γ_k⁽²⁾ + R_k)⁻¹ ∂_k R_k]',
      inv: 'Ward Identities & Symplectic Volume Form',
      metric: '50-Digit Symbolic Verification',
      href: 'quantum-worlds.html#regime-2', cta: 'Explore RG & QFT →',
      col: '#cfa05a', mode: 'rg'
    },
    {
      exp: -35, short: '10⁻³⁵ m · Planck', kicker: 'String Compactification & UV Completion · 10⁻³⁵ m',
      title: 'The Kähler Stability Wall & Planck Fold',
      desc: 'Anti-D3 uplift collapses the Kähler minimum at an exact saddle-node fold with Schur breakdown.',
      eq: 'U(σ, a) = a σ⁻² + α σ⁻⁴ − β σ⁻⁹ᐟ² (ln σ − L),   U_σ = U_σσ = 0',
      inv: 'Exact Uniformization θ(y) · 6,400 Flux Scan',
      metric: 'arXiv:2611.08491 · 3D Atlas',
      href: 'research/kahler-stability-wall/', cta: 'Open 3D Kähler Atlas →',
      col: '#d4563e', mode: 'planck'
    }
  ];

  let curExp = 26;
  let prevExp = 26;
  let zoomVel = 0;
  let activeRegime = REGIMES[0];
  let playing = false;
  let t = 0;
  let ptr = { x: 0.5, y: 0.5, active: false };
  const stars = Array.from({ length: 56 }, (_, i) => ({
    ang: (i * 2.399963) % (Math.PI * 2),
    r: 0.1 + ((i * 37) % 90) / 100
  }));

  canvas?.addEventListener('pointermove', e => {
    const r = canvas.getBoundingClientRect();
    ptr = { x: (e.clientX - r.left) / Math.max(1, r.width), y: (e.clientY - r.top) / Math.max(1, r.height), active: true };
  }, { passive: true });
  canvas?.addEventListener('pointerleave', () => { ptr.active = false; }, { passive: true });

  function nearestRegime(exp) {
    let best = REGIMES[0], bd = 1e9;
    for (const r of REGIMES) {
      const d = Math.abs(exp - r.exp);
      if (d < bd) { bd = d; best = r; }
    }
    return best;
  }

  function formatScale(exp) {
    const rounded = Math.round(exp * 10) / 10;
    const whole = Math.round(exp);
    const sup = String(whole).replace('-', '−').split('').map(c => ({
      '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '−': '⁻'
    }[c] || c)).join('');
    let human = '';
    if (rounded >= 22) human = 'Observable Hubble horizon';
    else if (rounded >= 14) human = 'Galactic & cluster filaments';
    else if (rounded >= 7) human = 'Compact stellar & black-hole horizon';
    else if (rounded >= -0.5) human = 'Macroscopic fusion reactor & turbine';
    else if (rounded >= -2.5) human = 'AI GPU package & 32-Hi HBM stack';
    else if (rounded >= -5.5) human = 'Micro-lattice TPMS & phonon mean free path';
    else if (rounded >= -11) human = 'Nanoscale solid–helium Kapitza boundary';
    else if (rounded >= -22) human = 'Subatomic QFT & renormalization group';
    else human = 'Planck length & string compactification';
    return { main: `L ≈ 10${sup} m`, sub: human };
  }

  function syncUI(exp) {
    curExp = Math.max(-35, Math.min(26, exp));
    activeRegime = nearestRegime(curExp);
    const f = formatScale(curExp);
    if (scaleOut) scaleOut.firstChild.textContent = f.main;
    if (scaleSub) scaleSub.textContent = f.sub;
    if (kickerEl) kickerEl.textContent = activeRegime.kicker;
    if (titleEl) titleEl.textContent = activeRegime.title;
    if (descEl) descEl.textContent = activeRegime.desc;
    if (eqEl) eqEl.textContent = activeRegime.eq;
    if (invEl) invEl.textContent = activeRegime.inv;
    if (metricEl) metricEl.textContent = activeRegime.metric;
    if (linkEl) {
      linkEl.href = prefix + activeRegime.href;
      linkEl.textContent = activeRegime.cta;
    }
    if (hudLeft) hudLeft.textContent = `log₁₀(L / m) = ${curExp.toFixed(1)}`;
    if (hudRight) hudRight.textContent = `Span: 61 orders of magnitude`;
    if (stopsWrap) {
      stopsWrap.querySelectorAll('.chip').forEach((b, i) => {
        b.setAttribute('aria-pressed', String(REGIMES[i] === activeRegime));
      });
    }
  }

  // Build quick stop chips
  if (stopsWrap) {
    REGIMES.forEach(r => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip';
      b.textContent = r.short;
      b.setAttribute('aria-pressed', String(r === activeRegime));
      b.addEventListener('click', () => {
        playing = false;
        if (playBtn) playBtn.textContent = '▶ Guided 61-decade zoom';
        if (slider) slider.value = String(26 - r.exp);
        syncUI(r.exp);
      });
      stopsWrap.appendChild(b);
    });
  }

  // Slider maps 0 (10^26) -> 61 (10^-35) so dragging right zooms IN from cosmos to Planck
  if (slider) {
    slider.min = '0';
    slider.max = '61';
    slider.step = '0.2';
    slider.value = '0';
    slider.addEventListener('input', () => {
      playing = false;
      if (playBtn) playBtn.textContent = '▶ Guided 61-decade zoom';
      syncUI(26 - parseFloat(slider.value));
    });
  }

  if (playBtn) {
    playBtn.addEventListener('click', () => {
      playing = !playing;
      if (playing && curExp <= -34.5) {
        curExp = 26;
        if (slider) slider.value = '0';
      }
      playBtn.textContent = playing ? '❚❚ Pause zoom' : '▶ Guided 61-decade zoom';
    });
  }

  // Procedural 60fps canvas morphing cleanly across all 8 physical regimes
  function drawScene() {
    if (!canvas) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(300, Math.round(rect.width || 560));
    const h = Math.max(260, Math.round(rect.height || 340));
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    if (playing) {
      curExp -= 0.14;
      if (curExp <= -35) {
        curExp = -35;
        playing = false;
        if (playBtn) playBtn.textContent = '↺ Replay 61-decade zoom';
      }
      if (slider) slider.value = String((26 - curExp).toFixed(1));
      syncUI(curExp);
    }

    t += 0.022;
    zoomVel = zoomVel * 0.86 + Math.min(2.5, Math.abs(curExp - prevExp) * 3.2) * 0.14;
    prevExp = curExp;
    const cx = w * 0.5 + (ptr.active ? (ptr.x - 0.5) * 18 : 0);
    const cy = h * 0.5 + (ptr.active ? (ptr.y - 0.5) * 14 : 0);
    const R = Math.min(w, h) * 0.36;

    // Warm lampblack plate with subtle copperplate ochre/olive aura (zero AI blue)
    ctx.fillStyle = '#12100e';
    ctx.fillRect(0, 0, w, h);
    const oliveRegime = activeRegime.mode === 'tpms' || activeRegime.mode === 'kapitza' || activeRegime.mode === 'mhd';
    const neb = ctx.createRadialGradient(cx, cy, R * 0.08, cx, cy, Math.max(w, h) * 0.62);
    neb.addColorStop(0, oliveRegime ? 'rgba(116, 156, 126, 0.14)' : 'rgba(207, 160, 90, 0.14)');
    neb.addColorStop(0.5, oliveRegime ? 'rgba(116, 156, 126, 0.04)' : 'rgba(212, 86, 62, 0.05)');
    neb.addColorStop(1, 'rgba(18, 16, 14, 0)');
    ctx.fillStyle = neb;
    ctx.fillRect(0, 0, w, h);

    // Subtle logarithmic concentric scale grid + radial Powers-of-Ten warp streaks
    ctx.strokeStyle = 'rgba(212, 155, 84, 0.10)';
    ctx.lineWidth = 1;
    const zoomPhase = ((26 - curExp) % 1);
    for (let k = 0; k < 5; k++) {
      const rr = ((k + zoomPhase) / 5) * Math.max(w, h) * 0.65;
      ctx.beginPath();
      ctx.arc(cx, cy, rr, 0, Math.PI * 2);
      ctx.stroke();
    }
    const streakLen = 5 + zoomVel * 26;
    ctx.strokeStyle = `rgba(236, 231, 221, ${(0.14 + Math.min(0.32, zoomVel * 0.16)).toFixed(2)})`;
    ctx.lineWidth = 1.1;
    for (const s of stars) {
      const rr = ((s.r + zoomPhase * 0.65) % 1) * Math.max(w, h) * 0.58;
      const x1 = cx + Math.cos(s.ang) * rr;
      const y1 = cy + Math.sin(s.ang) * rr;
      const x2 = cx + Math.cos(s.ang) * (rr + streakLen);
      const y2 = cy + Math.sin(s.ang) * (rr + streakLen);
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    }

    const mode = activeRegime.mode;
    const col = activeRegime.col;

    if (mode === 'cosmos') {
      // Cosmic web nodes + BAO acoustic ring
      const pts = [];
      for (let i = 0; i < 42; i++) {
        const ang = i * 2.39996 + t * 0.05;
        const rad = R * (0.2 + 0.95 * Math.sqrt((i + 1) / 42));
        pts.push([cx + Math.cos(ang) * rad * 1.25, cy + Math.sin(ang) * rad * 0.88]);
      }
      ctx.strokeStyle = 'rgba(227, 167, 100, 0.18)';
      for (let i = 0; i < pts.length; i++) {
        for (let j = i + 1; j < pts.length; j++) {
          const dx = pts[i][0] - pts[j][0], dy = pts[i][1] - pts[j][1];
          if (dx * dx + dy * dy < 3800) {
            ctx.beginPath(); ctx.moveTo(pts[i][0], pts[i][1]); ctx.lineTo(pts[j][0], pts[j][1]); ctx.stroke();
          }
        }
      }
      pts.forEach(([px, py], i) => {
        ctx.fillStyle = i % 6 === 0 ? '#e3a764' : 'rgba(236,231,221,0.72)';
        ctx.beginPath(); ctx.arc(px, py, i % 6 === 0 ? 3 : 1.6, 0, Math.PI * 2); ctx.fill();
      });
      ctx.strokeStyle = 'rgba(227, 167, 100, 0.65)';
      ctx.setLineDash([5, 5]);
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.arc(cx, cy, R * (0.72 + 0.04 * Math.sin(t * 2)), 0, Math.PI * 2); ctx.stroke();
      ctx.setLineDash([]);
    } else if (mode === 'bh') {
      // Gravitational lensing + accretion disk
      for (let k = 0; k < 12; k++) {
        const y0 = cy + (k - 5.5) * 18;
        ctx.strokeStyle = 'rgba(236, 231, 221, 0.22)';
        ctx.beginPath();
        for (let i = 0; i <= 60; i++) {
          const x = (i / 60) * w;
          const dx = x - cx, dy = y0 - cy;
          const dist = Math.max(24, Math.hypot(dx, dy));
          const bend = (1500 / (dist * dist)) * (dy >= 0 ? 1 : -1) * 14;
          const py = y0 + bend;
          if (i === 0) ctx.moveTo(x, py); else ctx.lineTo(x, py);
        }
        ctx.stroke();
      }
      const g = ctx.createRadialGradient(cx, cy, R * 0.34, cx, cy, R * 1.15);
      g.addColorStop(0, '#000');
      g.addColorStop(0.36, '#000');
      g.addColorStop(0.45, 'rgba(227,167,100,0.85)');
      g.addColorStop(0.75, 'rgba(212,110,42,0.18)');
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(cx, cy, R * 1.15, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#e3a764';
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.ellipse(cx, cy, R * 1.1, R * 0.25, -0.18, 0, Math.PI * 2); ctx.stroke();
    } else if (mode === 'mhd') {
      // Tokamak MHD Hartmann Shercliff jets + toroidal B field lines
      for (let r = 0; r < 9; r++) {
        const y = cy + (r - 4) * 24;
        ctx.strokeStyle = 'rgba(76, 174, 130, 0.25)';
        ctx.beginPath(); ctx.moveTo(w * 0.1, y); ctx.lineTo(w * 0.9, y); ctx.stroke();
      }
      ctx.strokeStyle = '#4cae82';
      ctx.lineWidth = 2.2;
      for (let s = 0; s < 5; s++) {
        ctx.beginPath();
        for (let i = 0; i <= 70; i++) {
          const u = i / 70;
          const x = w * 0.1 + u * w * 0.8;
          const y = cy + Math.sin(u * Math.PI * 4 - t * 2.4 + s * 1.2) * (24 + s * 10);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    } else if (mode === 'gpu') {
      // 3D isometric stacked HBM tiers + hot-spot isotherms (Ochre -> Vermilion)
      const tiers = 7;
      for (let k = 0; k < tiers; k++) {
        const y = cy + 65 - k * 19;
        const heat = k / (tiers - 1);
        ctx.fillStyle = `rgba(${Math.round(115 + 110 * heat)}, ${Math.round(145 - 65 * heat)}, ${Math.round(112 - 58 * heat)}, 0.28)`;
        ctx.strokeStyle = heat > 0.55 ? '#d4563e' : '#749c7e';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.moveTo(cx, y - 24);
        ctx.lineTo(cx + 105, y);
        ctx.lineTo(cx, y + 24);
        ctx.lineTo(cx - 105, y);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
      // Copper TSV vertical heat pipes
      ctx.strokeStyle = 'rgba(227, 167, 100, 0.85)';
      ctx.lineWidth = 2;
      [-48, -16, 16, 48].forEach(ox => {
        ctx.beginPath(); ctx.moveTo(cx + ox, cy + 68); ctx.lineTo(cx + ox, cy - 55); ctx.stroke();
      });
    } else if (mode === 'tpms') {
      // Gyroid minimal surface contour lines (Botanical Olive Verdigris)
      ctx.strokeStyle = 'rgba(116, 156, 126, 0.62)';
      ctx.lineWidth = 1.4;
      for (let j = -5; j <= 5; j++) {
        ctx.beginPath();
        for (let i = 0; i <= 80; i++) {
          const u = i / 80;
          const x = w * 0.08 + u * w * 0.84;
          const y = cy + j * 22 + Math.sin(u * Math.PI * 5 + j * 0.7 + t) * 11;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    } else if (mode === 'kapitza') {
      // Solid-Helium Kapitza discontinuous step & phonon reflection (Ochre / Olive Verdigris)
      ctx.fillStyle = 'rgba(207, 160, 90, 0.12)';
      ctx.fillRect(0, 0, cx, h);
      ctx.fillStyle = 'rgba(116, 156, 126, 0.12)';
      ctx.fillRect(cx, 0, w - cx, h);
      ctx.strokeStyle = '#749c7e';
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(cx, 25); ctx.lineTo(cx, h - 35); ctx.stroke();
      ctx.setLineDash([]);
      // Discontinuous temperature jump profile
      ctx.strokeStyle = '#e3a764';
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(w * 0.1, cy - 55);
      ctx.lineTo(cx, cy - 35);
      ctx.lineTo(cx, cy + 32);
      ctx.lineTo(w * 0.9, cy + 52);
      ctx.stroke();
      // Phonon packets
      for (let k = 0; k < 5; k++) {
        const ph = (t * 0.5 + k * 0.2) % 1;
        const px = ph * cx;
        ctx.fillStyle = '#e3a764';
        ctx.beginPath(); ctx.arc(px, cy - 45 + k * 24, 3.2, 0, Math.PI * 2); ctx.fill();
      }
    } else if (mode === 'rg') {
      // RG flow streamlines converging toward UV fixed point (Ochre & Vermilion)
      ctx.strokeStyle = 'rgba(207, 160, 90, 0.65)';
      ctx.lineWidth = 1.5;
      for (let k = 0; k < 12; k++) {
        const ang0 = (k / 12) * Math.PI * 2 + t * 0.25;
        ctx.beginPath();
        for (let i = 0; i <= 40; i++) {
          const u = i / 40;
          const rr = R * 1.15 * (1 - u * 0.88);
          const ang = ang0 + u * 1.6;
          const x = cx + Math.cos(ang) * rr;
          const y = cy + Math.sin(ang) * rr * 0.72;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      ctx.fillStyle = '#d4563e';
      ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.fill();
    } else {
      // Planck / Kähler stability wall saddle-node fold surface
      const a = 0.5 + 0.45 * Math.sin(t * 0.8);
      ctx.strokeStyle = col;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      for (let i = 0; i <= 90; i++) {
        const u = -1.7 + (i / 90) * 3.4;
        const v = (u * u * u) / 3 - a * u;
        const px = cx + u * (R * 0.78);
        const py = cy - v * (R * 0.62);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
      const rt = Math.sqrt(Math.max(0.01, a));
      ctx.fillStyle = '#e3a764';
      ctx.beginPath(); ctx.arc(cx + rt * R * 0.78, cy - ((rt ** 3) / 3 - a * rt) * R * 0.62, 6, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#eae6de';
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(cx - rt * R * 0.78, cy - (-(rt ** 3) / 3 + a * rt) * R * 0.62, 5.5, 0, Math.PI * 2); ctx.stroke();
    }

    // Live top-left regime telemetry pill + interactive probe ring
    ctx.font = '500 11px ui-monospace, "SF Mono", Menlo, monospace';
    ctx.fillStyle = col;
    ctx.fillText(`● ${activeRegime.short.toUpperCase()}`, 14, 22);
    if (ptr.active) {
      const mx = ptr.x * w, my = ptr.y * h;
      ctx.strokeStyle = 'rgba(227, 167, 100, 0.55)';
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(mx, my, 16, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(mx - 22, my); ctx.lineTo(mx + 22, my); ctx.moveTo(mx, my - 22); ctx.lineTo(mx, my + 22); ctx.stroke();
    }

    requestAnimationFrame(drawScene);
  }

  syncUI(26);
  requestAnimationFrame(drawScene);
})();
