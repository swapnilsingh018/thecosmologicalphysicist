/* The Invariant Lab — Live 60fps Planck Blackbody Instrument Viewports
   Drives the observatory hero vector field and the 4 Continuum Solver darkroom plates.
   Strict Planck Blackbody palette (#000000 -> #5E1D0E -> #C86420 -> #F2B968 -> #FFF6E5). Zero blue/purple.
*/
(() => {
  'use strict';

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dpr = () => Math.min(window.devicePixelRatio || 1, 2);

  function sizeCanvas(cv, fbW, fbH) {
    const r = cv.getBoundingClientRect();
    const w = Math.max(220, Math.round(r.width || fbW));
    const h = Math.max(140, Math.round(r.height || fbH));
    const s = dpr();
    if (cv.width !== Math.round(w * s) || cv.height !== Math.round(h * s)) {
      cv.width = Math.round(w * s);
      cv.height = Math.round(h * s);
    }
    const ctx = cv.getContext('2d');
    ctx.setTransform(s, 0, 0, s, 0, 0);
    return { ctx, w, h };
  }

  // 1. Subtle Observatory Hero Phase-Space Field (Right side of .inv-hero)
  const heroCv = document.querySelector('[data-inv-hero-canvas]');
  if (heroCv) {
    let heroVis = true;
    let ht = 0;
    if ('IntersectionObserver' in window) {
      new IntersectionObserver((es) => { heroVis = es[0]?.isIntersecting ?? true; }, { threshold: 0.02 }).observe(heroCv);
    }
    function drawHero() {
      requestAnimationFrame(drawHero);
      if (!heroVis) return;
      if (!reduced) ht += 0.012;
      const { ctx, w, h } = sizeCanvas(heroCv, 960, 420);
      ctx.clearRect(0, 0, w, h);

      // Subtle warm thermal aura centered on right third
      const cx = w > 820 ? w * 0.76 : w * 0.5;
      const cy = h * 0.5;
      const rad = Math.min(w, h) * 0.52;
      const glow = ctx.createRadialGradient(cx, cy, rad * 0.06, cx, cy, rad * 1.15);
      glow.addColorStop(0, 'rgba(242, 185, 104, 0.16)');
      glow.addColorStop(0.42, 'rgba(200, 100, 32, 0.09)');
      glow.addColorStop(0.78, 'rgba(94, 29, 14, 0.04)');
      glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, w, h);

      // Concentric invariant contours & drifting field lines
      ctx.save();
      ctx.translate(cx, cy);
      for (let k = 1; k <= 6; k++) {
        const rx = rad * (0.18 + k * 0.145);
        const ry = rad * (0.12 + k * 0.105);
        ctx.strokeStyle = k === 3 ? 'rgba(242, 185, 104, 0.34)' : `rgba(247, 244, 238, ${0.04 + k * 0.015})`;
        ctx.lineWidth = k === 3 ? 1.3 : 0.85;
        ctx.beginPath();
        for (let a = 0; a <= Math.PI * 2 + 0.08; a += 0.08) {
          const wobble = 1 + 0.04 * Math.sin(3 * a - ht + k);
          const x = Math.cos(a + 0.18 * Math.sin(a)) * rx * wobble;
          const y = Math.sin(a) * ry * wobble;
          if (a === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      // Subtle engraved reticle
      ctx.strokeStyle = 'rgba(242, 185, 104, 0.14)';
      ctx.lineWidth = 0.8;
      ctx.setLineDash([3, 5]);
      ctx.beginPath();
      ctx.moveTo(-rad * 1.1, 0); ctx.lineTo(rad * 1.1, 0);
      ctx.moveTo(0, -rad * 0.85); ctx.lineTo(0, rad * 0.85);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
    }
    requestAnimationFrame(drawHero);
  }

  // 2. Four Live 60fps Continuum Solver Darkroom Plates
  const plateCvs = [...document.querySelectorAll('[data-plate-canvas]')];
  if (!plateCvs.length) return;

  const plateStates = plateCvs.map((cv) => ({
    cv,
    kind: cv.dataset.plateCanvas,
    vis: true,
    t: Math.random() * 6,
  }));

  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        const st = plateStates.find((x) => x.cv === en.target);
        if (st) st.vis = en.isIntersecting;
      });
    }, { threshold: 0.05 });
    plateStates.forEach((st) => io.observe(st.cv));
  }

  function drawGrid(ctx, w, h) {
    ctx.strokeStyle = 'rgba(247, 244, 238, 0.055)';
    ctx.lineWidth = 1;
    for (let i = 1; i < 8; i++) {
      ctx.beginPath(); ctx.moveTo((w / 8) * i, 0); ctx.lineTo((w / 8) * i, h); ctx.stroke();
    }
    for (let j = 1; j < 5; j++) {
      ctx.beginPath(); ctx.moveTo(0, (h / 5) * j); ctx.lineTo(w, (h / 5) * j); ctx.stroke();
    }
  }

  function drawPlate(st) {
    const { ctx, w, h } = sizeCanvas(st.cv, 560, 270);
    const t = st.t;
    ctx.fillStyle = '#040302';
    ctx.fillRect(0, 0, w, h);
    drawGrid(ctx, w, h);

    if (st.kind === 'coldplate') {
      // Split-flow dual-die copper cold plate + 6 sensor nodes
      const d1x = w * 0.30, d2x = w * 0.70, cy = h * 0.50;
      [[d1x, cy], [d2x, cy]].forEach(([gx, gy], idx) => {
        const pulse = 1 + 0.05 * Math.sin(t * 1.6 + idx);
        const g = ctx.createRadialGradient(gx, gy, 6, gx, gy, w * 0.25 * pulse);
        g.addColorStop(0, 'rgba(255, 246, 229, 0.72)');
        g.addColorStop(0.28, 'rgba(242, 185, 104, 0.45)');
        g.addColorStop(0.62, 'rgba(212, 77, 39, 0.24)');
        g.addColorStop(1, 'rgba(4, 3, 2, 0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, w, h);
      });
      // Center split manifold
      ctx.strokeStyle = 'rgba(242, 185, 104, 0.55)';
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(w * 0.5, 12); ctx.lineTo(w * 0.5, h - 12); ctx.stroke();
      ctx.setLineDash([]);
      // Outward split streamlines from center manifold
      for (let row = 0; row < 5; row++) {
        const y0 = h * (0.20 + row * 0.15);
        [-1, 1].forEach((dir) => {
          ctx.strokeStyle = 'rgba(255, 246, 229, 0.24)';
          ctx.lineWidth = 1;
          ctx.beginPath();
          for (let s = 0; s <= 24; s++) {
            const x = w * 0.5 + dir * (s / 24) * (w * 0.44);
            const y = y0 + Math.sin(s * 0.45 - t * 2.4 + row) * 3.5;
            if (s === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        });
      }
      // Dual die footprints & 6 thermistors
      ctx.strokeStyle = 'rgba(247, 244, 238, 0.48)';
      ctx.lineWidth = 1.2;
      ctx.strokeRect(w * 0.17, h * 0.24, w * 0.24, h * 0.52);
      ctx.strokeRect(w * 0.59, h * 0.24, w * 0.24, h * 0.52);
      [[0.22, 0.5], [0.35, 0.5], [0.65, 0.5], [0.78, 0.5], [0.29, 0.36], [0.71, 0.64]].forEach(([fx, fy]) => {
        ctx.fillStyle = '#000'; ctx.strokeStyle = '#f2b968'; ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.arc(w * fx, h * fy, 3.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      });
    } else if (st.kind === 'cryo') {
      // 18 K Helical Gyroid TPMS streamlines + Kapitza phonon interface
      const splitX = w * 0.66;
      const g = ctx.createLinearGradient(0, 0, splitX, 0);
      g.addColorStop(0, 'rgba(212, 77, 39, 0.24)');
      g.addColorStop(0.55, 'rgba(242, 185, 104, 0.18)');
      g.addColorStop(1, 'rgba(4, 3, 2, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, splitX, h);

      for (let k = 0; k < 7; k++) {
        const y0 = h * (0.14 + k * 0.12);
        ctx.strokeStyle = k % 2 === 0 ? 'rgba(242, 185, 104, 0.68)' : 'rgba(200, 100, 32, 0.44)';
        ctx.lineWidth = k === 3 ? 1.8 : 1.1;
        ctx.beginPath();
        for (let x = 14; x < splitX - 10; x += 6) {
          const y = y0 + Math.sin(x * 0.042 - t * 1.8 + k * 0.75) * 11;
          if (x === 14) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      // Kapitza discontinuous jump schematic on right panel
      ctx.strokeStyle = 'rgba(247, 244, 238, 0.25)';
      ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(splitX + (w - splitX) * 0.45, 22); ctx.lineTo(splitX + (w - splitX) * 0.45, h - 22); ctx.stroke();
      ctx.setLineDash([]);
      const ix = splitX + (w - splitX) * 0.45;
      ctx.strokeStyle = '#d44d27'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(splitX + 12, h * 0.24); ctx.lineTo(ix - 1, h * 0.38); ctx.stroke();
      ctx.strokeStyle = '#fff6e5'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(ix, h * 0.38); ctx.lineTo(ix, h * 0.62); ctx.stroke();
      ctx.strokeStyle = '#f2b968'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(ix + 1, h * 0.62); ctx.quadraticCurveTo(ix + 24, h * 0.74, w - 14, h * 0.78); ctx.stroke();
    } else if (st.kind === 'mhd') {
      // 10 T Poloidal Tokamak Hartmann flux surfaces + divergence-free curl loops
      const cx = w * 0.5, cy = h * 0.5;
      const g = ctx.createRadialGradient(cx, cy, 8, cx, cy, h * 0.52);
      g.addColorStop(0, 'rgba(242, 185, 104, 0.36)');
      g.addColorStop(0.55, 'rgba(212, 77, 39, 0.18)');
      g.addColorStop(1, 'rgba(4, 3, 2, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);

      ctx.save();
      ctx.translate(cx, cy);
      for (let i = 1; i <= 7; i++) {
        const rx = w * (0.04 + i * 0.044);
        const ry = h * (0.06 + i * 0.056);
        ctx.strokeStyle = i === 4 ? '#fff6e5' : (i % 2 === 0 ? 'rgba(242, 185, 104, 0.62)' : 'rgba(212, 77, 39, 0.44)');
        ctx.lineWidth = i === 4 ? 1.8 : 1.1;
        ctx.beginPath();
        for (let a = 0; a <= Math.PI * 2 + 0.1; a += 0.1) {
          const x = rx * Math.cos(a + 0.35 * Math.sin(a));
          const y = ry * Math.sin(a);
          if (a === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      // Circulating Hartmann J-field tracers
      for (let k = 0; k < 6; k++) {
        const a = t * 0.9 + (k * Math.PI) / 3;
        const x = w * 0.21 * Math.cos(a + 0.35 * Math.sin(a));
        const y = h * 0.28 * Math.sin(a);
        ctx.fillStyle = '#fff6e5';
        ctx.beginPath(); ctx.arc(x, y, 2.6, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
    } else {
      // DiffCool-3D: 32-Hi stacked HBM tiers + graded porous base + copper TSV heat pipes
      const bx = w * 0.12, bw = w * 0.76, by = h * 0.18, bh = h * 0.62;
      const g = ctx.createRadialGradient(w * 0.5, h * 0.48, 8, w * 0.5, h * 0.48, bw * 0.52);
      g.addColorStop(0, 'rgba(242, 185, 104, 0.46)');
      g.addColorStop(0.55, 'rgba(212, 77, 39, 0.24)');
      g.addColorStop(1, 'rgba(4, 3, 2, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);

      for (let row = 0; row < 8; row++) {
        const y = by + (bh / 8) * row;
        ctx.fillStyle = `rgba(242, 185, 104, ${0.05 + (row === 3 || row === 4 ? 0.08 : 0.02)})`;
        ctx.fillRect(bx, y + 2, bw, bh / 8 - 4);
        ctx.strokeStyle = 'rgba(242, 185, 104, 0.48)';
        ctx.lineWidth = 1;
        ctx.strokeRect(bx, y + 2, bw, bh / 8 - 4);
      }
      // Vertical TSV copper thermal conduits with rising heat-extraction pulses
      for (let c = 0; c < 11; c++) {
        const x = bx + bw * (0.06 + c * 0.088);
        const phase = (t * 0.65 + c * 0.17) % 1;
        ctx.strokeStyle = 'rgba(255, 246, 229, 0.32)';
        ctx.lineWidth = 1.25;
        ctx.beginPath(); ctx.moveTo(x, by); ctx.lineTo(x, by + bh); ctx.stroke();
        ctx.fillStyle = '#fff6e5';
        ctx.beginPath(); ctx.arc(x, by + bh * phase, 2.2, 0, Math.PI * 2); ctx.fill();
      }
    }
  }

  function loop() {
    requestAnimationFrame(loop);
    plateStates.forEach((st) => {
      if (!st.vis) return;
      if (!reduced) st.t += 0.018;
      drawPlate(st);
    });
  }
  requestAnimationFrame(loop);
})();
