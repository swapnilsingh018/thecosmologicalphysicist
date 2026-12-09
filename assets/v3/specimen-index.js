/* Monumental Hover-Specimen Work Index
   Hovering or focusing any project row illuminates a live procedural blackbody physics specimen beside the list.
*/
(() => {
  'use strict';

  const root = document.querySelector('[data-specimen-index]');
  if (!root) return;

  const canvas = root.querySelector('[data-specimen-canvas]');
  const cap = root.querySelector('[data-specimen-cap]');
  const rows = [...root.querySelectorAll('[data-specimen]')];
  if (!canvas || !rows.length) return;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let activeKind = rows[0].dataset.specimen || 'thermal';
  let visible = true;
  let t = 0;

  function activate(row) {
    rows.forEach((r) => r.setAttribute('data-active', r === row ? 'true' : 'false'));
    activeKind = row.dataset.specimen || 'thermal';
    if (cap) {
      const k = row.dataset.specKicker || 'SPECIMEN';
      const note = row.dataset.specNote || '';
      cap.innerHTML = `<strong>${k}</strong>${note}`;
    }
  }

  rows.forEach((row) => {
    row.addEventListener('mouseenter', () => activate(row));
    row.addEventListener('focus', () => activate(row));
  });

  function render() {
    requestAnimationFrame(render);
    if (!visible) return;
    if (!reduced) t += 0.018;

    const rect = canvas.getBoundingClientRect();
    const W = Math.max(240, Math.round(rect.width || 420));
    const H = Math.max(200, Math.round(rect.height || 340));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) {
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Obsidian specimen chamber
    ctx.fillStyle = '#040302';
    ctx.fillRect(0, 0, W, H);

    // Subtle measurement frame
    ctx.strokeStyle = 'rgba(247, 244, 238, 0.08)';
    ctx.lineWidth = 1;
    for (let i = 1; i < 6; i++) {
      ctx.beginPath(); ctx.moveTo((W / 6) * i, 0); ctx.lineTo((W / 6) * i, H); ctx.stroke();
    }
    for (let j = 1; j < 5; j++) {
      ctx.beginPath(); ctx.moveTo(0, (H / 5) * j); ctx.lineTo(W, (H / 5) * j); ctx.stroke();
    }

    const cx = W * 0.5, cy = H * 0.5;

    if (activeKind === 'thermal') {
      // Conserved thermal plume + POD modal iso-contours
      const g = ctx.createRadialGradient(W * 0.36, cy, 8, W * 0.48, cy, W * 0.48);
      g.addColorStop(0, 'rgba(255, 246, 229, 0.72)');
      g.addColorStop(0.28, 'rgba(242, 185, 104, 0.50)');
      g.addColorStop(0.62, 'rgba(212, 77, 39, 0.26)');
      g.addColorStop(1, 'rgba(4, 3, 2, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);

      for (let k = 0; k < 7; k++) {
        const y0 = H * (0.18 + k * 0.105);
        ctx.strokeStyle = k === 3 ? '#fff6e5' : 'rgba(242, 185, 104, 0.45)';
        ctx.lineWidth = k === 3 ? 1.8 : 1;
        ctx.beginPath();
        for (let x = 16; x < W - 16; x += 8) {
          const y = y0 + Math.sin(x * 0.024 - t * 2.1 + k * 0.6) * 8;
          if (x === 16) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    } else if (activeKind === 'diffcool') {
      // 32-Hi HBM stacked silicon layers with vertical copper TSV heat pipes
      const bx = W * 0.16, bw = W * 0.68, by = H * 0.20, bh = H * 0.60;
      const g = ctx.createRadialGradient(cx, cy, 6, cx, cy, bw * 0.55);
      g.addColorStop(0, 'rgba(242, 185, 104, 0.45)');
      g.addColorStop(0.6, 'rgba(212, 77, 39, 0.22)');
      g.addColorStop(1, 'rgba(4, 3, 2, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);

      for (let i = 0; i < 8; i++) {
        const y = by + (bh / 8) * i;
        ctx.strokeStyle = 'rgba(242, 185, 104, 0.52)';
        ctx.lineWidth = 1;
        ctx.strokeRect(bx, y + 2, bw, bh / 8 - 5);
      }
      for (let c = 0; c < 9; c++) {
        const x = bx + bw * (0.08 + c * 0.105);
        const phase = (t * 0.8 + c * 0.2) % 1;
        ctx.strokeStyle = 'rgba(255, 246, 229, 0.38)';
        ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(x, by); ctx.lineTo(x, by + bh); ctx.stroke();
        ctx.fillStyle = '#fff6e5';
        ctx.beginPath(); ctx.arc(x, by + bh * (1 - phase), 2.3, 0, Math.PI * 2); ctx.fill();
      }
    } else if (activeKind === 'fusion') {
      // 10 T Tokamak D-shaped flux surfaces
      ctx.save();
      ctx.translate(cx, cy);
      for (let i = 1; i <= 7; i++) {
        const rx = W * (0.04 + i * 0.046);
        const ry = H * (0.05 + i * 0.054);
        ctx.strokeStyle = i === 4 ? '#fff6e5' : (i % 2 === 0 ? 'rgba(242, 185, 104, 0.65)' : 'rgba(212, 77, 39, 0.45)');
        ctx.lineWidth = i === 4 ? 1.8 : 1.1;
        ctx.beginPath();
        for (let a = 0; a <= Math.PI * 2 + 0.1; a += 0.12) {
          const x = rx * Math.cos(a + 0.38 * Math.sin(a));
          const y = ry * Math.sin(a);
          if (a === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      ctx.restore();
    } else if (activeKind === 'cryo') {
      // Gyroid TPMS sinusoidal lattice + Kapitza phonon pulses
      for (let row = -4; row <= 4; row++) {
        const y0 = cy + row * (H * 0.085);
        ctx.strokeStyle = row % 2 === 0 ? 'rgba(242, 185, 104, 0.65)' : 'rgba(200, 100, 32, 0.45)';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        for (let x = 20; x <= W - 20; x += 6) {
          const y = y0 + Math.sin(x * 0.036 + t * 1.4 + row * 0.8) * 14;
          if (x === 20) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    } else if (activeKind === 'kahler') {
      // Saddle-node fold catastrophe family V = x^3/3 - a x
      ctx.save();
      ctx.translate(cx, cy);
      [0.6, 0.3, 0.0, -0.25].forEach((a, idx) => {
        ctx.strokeStyle = idx === 2 ? '#fff6e5' : (idx < 2 ? 'rgba(242, 185, 104, 0.58)' : 'rgba(212, 77, 39, 0.72)');
        ctx.lineWidth = idx === 2 ? 2.2 : 1.3;
        ctx.beginPath();
        for (let i = -42; i <= 42; i++) {
          const x = i / 26;
          const v = (x * x * x) / 3 - (a + 0.05 * Math.sin(t * 1.4)) * x;
          const px = x * W * 0.26;
          const py = -v * H * 0.36;
          if (i === -42) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.stroke();
      });
      ctx.fillStyle = '#d44d27';
      ctx.beginPath(); ctx.arc(0, 0, 4.5, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    } else {
      // Cosmological scale-factor trajectories a(t) recollapsing vs expanding
      const pad = 28;
      ctx.strokeStyle = 'rgba(247, 244, 238, 0.22)';
      ctx.beginPath(); ctx.moveTo(pad, H - pad); ctx.lineTo(W - pad, H - pad); ctx.stroke();
      [0.85, 1.0, 1.22].forEach((om, idx) => {
        ctx.strokeStyle = idx === 1 ? '#fff6e5' : (idx === 0 ? 'rgba(242, 185, 104, 0.55)' : '#d44d27');
        ctx.lineWidth = idx === 1 ? 2 : 1.4;
        ctx.beginPath();
        for (let i = 0; i <= 60; i++) {
          const u = i / 60;
          const x = pad + u * (W - pad * 2);
          const peak = idx === 2 ? Math.sin(u * Math.PI) * 0.72 : (idx === 1 ? Math.pow(u, 0.68) * (1 - 0.16 * u * u) : Math.pow(u, 0.62) * 0.92);
          const y = (H - pad) - Math.max(0, peak) * (H - pad * 2.2);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      });
      const sweepX = pad + ((t * 0.12) % 1) * (W - pad * 2);
      ctx.strokeStyle = 'rgba(242, 185, 104, 0.35)';
      ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(sweepX, pad); ctx.lineTo(sweepX, H - pad); ctx.stroke();
      ctx.setLineDash([]);
    }
  }

  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries) => {
      visible = entries[0]?.isIntersecting ?? true;
    }, { threshold: 0.05 }).observe(root);
  }

  activate(rows[0]);
  requestAnimationFrame(render);
})();
