/* Draggable Split-Curtain Thermal & OOD Reveal
   Full-width 60fps thermal simulation in strict Planck Blackbody palette.
   Left side: unconstrained failure mode (Black-Box MLP OOD drift or uniform cold plate runaway).
   Right side: physics-conserved solution (FVM+POD fail-closed or DiffCool-3D graded stack).
*/
(() => {
  'use strict';

  const root = document.querySelector('[data-split-curtain]');
  if (!root) return;

  const stage = root.querySelector('[data-curtain-stage]');
  const canvas = root.querySelector('[data-curtain-canvas]');
  const divider = root.querySelector('[data-curtain-divider]');
  const tagL = root.querySelector('[data-curtain-tag-l]');
  const tagR = root.querySelector('[data-curtain-tag-r]');
  const footNote = root.querySelector('[data-curtain-note]');
  const footLink = root.querySelector('[data-curtain-link]');
  const modeBtns = [...root.querySelectorAll('[data-curtain-mode]')];
  if (!stage || !canvas) return;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const MODES = {
    ood: {
      leftTitle: 'BLACK-BOX MLP · 2.85 kW OOD',
      leftSub: '11.4% enthalpy leak · phantom hot-spots',
      rightTitle: 'CONSERVED FVM+POD · FAIL-CLOSED',
      rightSub: '0.057% balance · MD = 5.58 → FVM lock',
      note: '<strong>57× tighter energy balance.</strong> Drag the divider across the 2.85 kW out-of-distribution thermal shock to compare unconstrained neural ringing against exact discrete flux conservation.',
      href: 'projects/thermal-digital-twin.html',
      linkLabel: 'Inspect thermal twin →',
    },
    hbm: {
      leftTitle: 'UNIFORM COLD PLATE · 32-Hi HBM',
      leftSub: '222.7 °C runaway · severe TSV bottleneck',
      rightTitle: 'DIFFCOOL-3D · GRADED POROSITY',
      rightSub: '71.8 °C cleared · −150.9 °C junction drop',
      note: '<strong>150.9 °C peak reduction.</strong> Differentiable topology co-design grades porous TPMS density and copper TSV conduits to extinguish 3D-stacked HBM thermal runaway.',
      href: 'gpu-datacenter-physics.html',
      linkLabel: 'Open DiffCool-3D lab →',
    },
  };

  let mode = 'ood';
  let split = 0.5;
  let dragging = false;
  let visible = true;
  let t = 0;

  // Pure Planck Blackbody LUT: Vacuum #040302 -> Deep Ember -> Copper -> Tungsten -> Starlight Ivory
  const LUT = new Uint8Array(256 * 3);
  (function buildLUT() {
    const stops = [
      [0.00, 5, 4, 3],
      [0.24, 58, 17, 9],
      [0.48, 152, 52, 22],
      [0.72, 214, 118, 42],
      [0.89, 242, 185, 104],
      [1.00, 255, 246, 229],
    ];
    for (let i = 0; i < 256; i++) {
      const u = i / 255;
      let a = stops[0], b = stops[stops.length - 1];
      for (let s = 0; s < stops.length - 1; s++) {
        if (u >= stops[s][0] && u <= stops[s + 1][0]) {
          a = stops[s];
          b = stops[s + 1];
          break;
        }
      }
      const f = (u - a[0]) / Math.max(1e-6, b[0] - a[0]);
      LUT[i * 3] = Math.round(a[1] + (b[1] - a[1]) * f);
      LUT[i * 3 + 1] = Math.round(a[2] + (b[2] - a[2]) * f);
      LUT[i * 3 + 2] = Math.round(a[3] + (b[3] - a[3]) * f);
    }
  })();

  // Offscreen thermal buffer for crisp 60fps field evaluation
  const GW = 160, GH = 82;
  const off = document.createElement('canvas');
  off.width = GW;
  off.height = GH;
  const octx = off.getContext('2d');
  const img = octx.createImageData(GW, GH);

  function setMode(next) {
    if (!MODES[next]) return;
    mode = next;
    const m = MODES[mode];
    modeBtns.forEach((b) => {
      const active = b.dataset.curtainMode === mode;
      b.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    if (tagL) tagL.innerHTML = `${m.leftTitle}<small>${m.leftSub}</small>`;
    if (tagR) tagR.innerHTML = `${m.rightTitle}<small>${m.rightSub}</small>`;
    if (footNote) footNote.innerHTML = m.note;
    if (footLink) {
      footLink.href = m.href;
      footLink.textContent = m.linkLabel;
    }
  }

  modeBtns.forEach((b) => {
    b.addEventListener('click', () => setMode(b.dataset.curtainMode));
  });

  function setSplit(frac) {
    split = Math.max(0.06, Math.min(0.94, frac));
    if (divider) divider.style.left = `${(split * 100).toFixed(2)}%`;
    stage.setAttribute('aria-valuenow', String(Math.round(split * 100)));
  }

  function updateFromPointer(clientX) {
    const r = stage.getBoundingClientRect();
    if (!r.width) return;
    setSplit((clientX - r.left) / r.width);
  }

  stage.addEventListener('pointerdown', (ev) => {
    dragging = true;
    stage.setPointerCapture?.(ev.pointerId);
    updateFromPointer(ev.clientX);
  });
  stage.addEventListener('pointermove', (ev) => {
    if (!dragging) return;
    updateFromPointer(ev.clientX);
  });
  const endDrag = () => { dragging = false; };
  stage.addEventListener('pointerup', endDrag);
  stage.addEventListener('pointercancel', endDrag);
  stage.addEventListener('keydown', (ev) => {
    if (ev.key === 'ArrowLeft') { ev.preventDefault(); setSplit(split - 0.04); }
    if (ev.key === 'ArrowRight') { ev.preventDefault(); setSplit(split + 0.04); }
  });

  function evalField(nx, ny, isRight, time) {
    if (mode === 'ood') {
      // Conjugate GPU cold-plate plume advecting left -> right
      const cx1 = 0.28, cy1 = 0.48;
      const cx2 = 0.62, cy2 = 0.46;
      const d1 = ((nx - cx1) * (nx - cx1)) / 0.036 + ((ny - cy1) * (ny - cy1)) / 0.062;
      const d2 = ((nx - cx2) * (nx - cx2)) / 0.048 + ((ny - cy2) * (ny - cy2)) / 0.070;
      const wake = Math.exp(-Math.pow((ny - 0.48) / 0.24, 2)) * Math.max(0, nx - 0.14) * 0.44;
      const base = 0.12 + 0.56 * Math.exp(-d1) + 0.48 * Math.exp(-d2) + wake * (0.88 + 0.08 * Math.sin(nx * 14 - time * 2.1));
      if (isRight) {
        // Conserved FVM+POD: smooth, bounded physical advection
        return Math.max(0.04, Math.min(0.84, base * 0.84));
      }
      // Unconstrained Black-Box MLP under OOD shock: spectral ringing & volcanic phantom spikes
      const ring = 0.15 * Math.sin(nx * 29 - time * 2.9) * Math.cos(ny * 21 + time * 1.4);
      const phantom = 0.34 * Math.exp(-(((nx - 0.46) ** 2) / 0.015 + ((ny - 0.32) ** 2) / 0.025));
      const spike = 0.28 * Math.exp(-(((nx - 0.78) ** 2) / 0.02 + ((ny - 0.62) ** 2) / 0.03));
      return Math.max(0.05, Math.min(1.0, base * 0.96 + ring + phantom + spike));
    } else {
      // 32-Hi HBM stacked die cross-section
      const inDie = nx > 0.12 && nx < 0.88 && ny > 0.16 && ny < 0.80;
      const layerWave = Math.sin(ny * 36) * 0.03;
      const coreDist = ((nx - 0.50) ** 2) / 0.095 + ((ny - 0.42) ** 2) / 0.085;
      if (isRight) {
        // DiffCool-3D graded porosity + copper TSV conduits
        const tsv = Math.pow(Math.abs(Math.sin(nx * 32)), 10) * 0.12;
        const cool = (0.15 + 0.36 * Math.exp(-coreDist) + (inDie ? 0.14 : 0) - tsv + layerWave * 0.4);
        return Math.max(0.05, Math.min(0.64, cool));
      }
      // Uniform cold plate: severe upper-stack thermal runaway (222.7 C)
      const hot = (0.22 + 0.78 * Math.exp(-coreDist * 0.72) + (inDie ? 0.18 : 0) + layerWave);
      const pulse = 0.05 * Math.sin(time * 2.4 + nx * 8);
      return Math.max(0.08, Math.min(1.0, hot + pulse));
    }
  }

  function render() {
    requestAnimationFrame(render);
    if (!visible) return;
    if (!reduced) t += 0.018;

    const rect = stage.getBoundingClientRect();
    const W = Math.max(300, Math.round(rect.width));
    const H = Math.max(240, Math.round(rect.height));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) {
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Fill offscreen thermal field pixel-by-pixel across split curtain
    const data = img.data;
    const splitCol = Math.round(split * GW);
    for (let j = 0; j < GH; j++) {
      const ny = j / (GH - 1);
      for (let i = 0; i < GW; i++) {
        const nx = i / (GW - 1);
        const val = evalField(nx, ny, i >= splitCol, t);
        const idx = Math.max(0, Math.min(255, Math.round(val * 255))) * 3;
        const p = (j * GW + i) * 4;
        data[p] = LUT[idx];
        data[p + 1] = LUT[idx + 1];
        data[p + 2] = LUT[idx + 2];
        data[p + 3] = 255;
      }
    }
    octx.putImageData(img, 0, 0);

    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(off, 0, 0, W, H);

    // Subtle scientific coordinate grid
    ctx.save();
    ctx.strokeStyle = 'rgba(247, 244, 238, 0.07)';
    ctx.lineWidth = 1;
    for (let k = 1; k < 8; k++) {
      const gx = (W / 8) * k;
      ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke();
    }
    for (let k = 1; k < 4; k++) {
      const gy = (H / 4) * k;
      ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
    }
    ctx.restore();

    const splitX = split * W;

    // Mode-specific geometric & streamline overlays
    if (mode === 'ood') {
      // Advecting coolant streamlines
      ctx.save();
      for (let row = 0; row < 5; row++) {
        const yBase = H * (0.24 + row * 0.13);
        ctx.beginPath();
        for (let x = 0; x <= W; x += 12) {
          const isR = x >= splitX;
          const amp = isR ? 4 : 11;
          const freq = isR ? 0.015 : 0.042;
          const y = yBase + Math.sin(x * freq - t * (isR ? 2.2 : 3.8) + row) * amp;
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.strokeStyle = 'rgba(255, 246, 229, 0.22)';
        ctx.lineWidth = 1;
        ctx.stroke();
      }
      ctx.restore();
    } else {
      // 32-Hi HBM physical stack architecture outline + TSV vias on right side
      const bx = W * 0.12, bw = W * 0.76, by = H * 0.18, bh = H * 0.56;
      ctx.save();
      ctx.strokeStyle = 'rgba(247, 244, 238, 0.22)';
      ctx.lineWidth = 1;
      for (let layer = 0; layer <= 8; layer++) {
        const ly = by + (bh / 8) * layer;
        ctx.beginPath(); ctx.moveTo(bx, ly); ctx.lineTo(bx + bw, ly); ctx.stroke();
      }
      // Copper TSV vertical conduits revealed on the right (DiffCool-3D) side
      ctx.beginPath();
      ctx.rect(splitX, 0, W - splitX, H);
      ctx.clip();
      ctx.strokeStyle = 'rgba(242, 185, 104, 0.42)';
      ctx.lineWidth = 1.5;
      for (let col = 0; col < 14; col++) {
        const vx = bx + bw * (0.06 + col * 0.068);
        ctx.beginPath(); ctx.moveTo(vx, by); ctx.lineTo(vx, by + bh); ctx.stroke();
      }
      ctx.restore();
    }

    // Centerline temperature trace along bottom band (visual proof of conservation vs drift)
    const traceY0 = H * 0.88;
    const traceH = H * 0.16;
    ctx.save();
    // Exact conserved reference dashed line across full width
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = 'rgba(242, 185, 104, 0.48)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let x = 0; x <= W; x += 6) {
      const nx = x / W;
      const refV = evalField(nx, 0.48, true, t);
      const py = traceY0 - refV * traceH;
      if (x === 0) ctx.moveTo(x, py); else ctx.lineTo(x, py);
    }
    ctx.stroke();
    ctx.setLineDash([]);

    // Active split curve: Left = volcanic ember drift, Right = starlight-locked truth
    ctx.beginPath();
    for (let x = 0; x <= splitX; x += 4) {
      const v = evalField(x / W, 0.48, false, t);
      const py = traceY0 - v * traceH;
      if (x === 0) ctx.moveTo(x, py); else ctx.lineTo(x, py);
    }
    ctx.strokeStyle = '#ff6b35';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.beginPath();
    for (let x = Math.floor(splitX); x <= W; x += 4) {
      const v = evalField(x / W, 0.48, true, t);
      const py = traceY0 - v * traceH;
      if (x === Math.floor(splitX)) ctx.moveTo(x, py); else ctx.lineTo(x, py);
    }
    ctx.strokeStyle = '#fff6e5';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Bottom Planck Blackbody scale legend
    ctx.fillStyle = 'rgba(0, 0, 0, 0.68)';
    ctx.fillRect(0, H - 24, W, 24);
    const narrow = W < 480;
    ctx.font = narrow ? '400 9.5px "Fira Sans", ui-monospace, monospace' : '400 10.5px "Fira Sans", ui-monospace, monospace';
    ctx.fillStyle = 'rgba(247, 244, 238, 0.72)';
    const legend = mode === 'ood'
      ? (narrow ? 'CENTERLINE T(x) · SOLID: MODEL · DASHED: FVM TRUTH' : 'CENTERLINE T(x)  —  SOLID: PREDICTED   DASHED: C++17 FVM TRUTH')
      : (narrow ? 'STACK T(x) · LEFT: 222.7 °C · RIGHT: 71.8 °C' : 'STACK JUNCTION PROFILE  —  LEFT: UNIFORM (222.7 °C)   RIGHT: DIFFCOOL-3D (71.8 °C)');
    ctx.fillText(legend, 10, H - 8);
    ctx.restore();
  }

  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries) => {
      visible = entries[0]?.isIntersecting ?? true;
    }, { threshold: 0.05 }).observe(root);
  }

  setMode('ood');
  setSplit(0.5);
  requestAnimationFrame(render);
})();
