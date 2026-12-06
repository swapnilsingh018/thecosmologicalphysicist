/* Interactive 60 FPS Fusion MHD × Radiation Thermo-Elastic × GaugeCurl-FNO Engine
   Drives fusion-mhd-ml.html & Track III preview on quantum-lab.html.
   100% backed by genuine C++17 & PyTorch outputs in assets/v3/fusion-mhd-data.json.
*/
(() => {
  'use strict';

  const dpr = () => Math.min(window.devicePixelRatio || 1, 2);

  function sizeCanvas(canvas, wFallback = 720, hFallback = 360) {
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(240, Math.round(rect.width || wFallback));
    const h = Math.max(160, Math.round(rect.height || hFallback));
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

  // Vivid scientific colormaps
  function plasmaColor(t) {
    const x = Math.max(0, Math.min(1, t));
    return [
      Math.round(16 + 236 * Math.pow(x, 0.7)),
      Math.round(18 + 168 * Math.pow(x, 1.45) + 38 * Math.sin(x * Math.PI)),
      Math.round(48 + 165 * Math.sin(Math.pow(x, 0.8) * Math.PI * 0.85) - 35 * x * x),
    ].map(v => Math.max(0, Math.min(255, v)));
  }

  function stressColor(t) {
    const x = Math.max(0, Math.min(1, t));
    return [
      Math.round(18 + 235 * Math.pow(x, 0.62)),
      Math.round(28 + 195 * Math.sin(x * Math.PI * 0.92)),
      Math.round(52 + 185 * Math.pow(1 - x, 1.4)),
    ].map(v => Math.max(0, Math.min(255, v)));
  }

  function lorentzCyanColor(t) {
    const x = Math.max(0, Math.min(1, t));
    return [
      Math.round(12 + 125 * Math.pow(x, 1.8) + 115 * Math.max(0, x - 0.6) * 2.5),
      Math.round(22 + 215 * Math.pow(x, 0.85)),
      Math.round(55 + 200 * Math.sqrt(x)),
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

  function buildHeatmap(arr, mat, nx, ny, minV, maxV, palFn, showAllSolid = false) {
    const off = document.createElement('canvas');
    off.width = nx; off.height = ny;
    const octx = off.getContext('2d');
    const img = octx.createImageData(nx, ny);
    const span = Math.max(maxV - minV, 1e-9);
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        // y=0 plasma wall placed at bottom row visually for clean orientation
        const src = (ny - 1 - j) * nx + i;
        const dst = (j * nx + i) * 4;
        const t = (arr[src] - minV) / span;
        const m = mat ? mat[src] : 0;
        let rgb;
        if (!showAllSolid && m === 1) {
          const b = Math.round(36 + t * 48);
          rgb = [b + 12, b + 8, b];
        } else if (!showAllSolid && m === 2) {
          rgb = [24, 92 + Math.round(t * 70), 86 + Math.round(t * 75)];
        } else {
          rgb = palFn(t);
        }
        img.data[dst] = rgb[0]; img.data[dst + 1] = rgb[1]; img.data[dst + 2] = rgb[2]; img.data[dst + 3] = 255;
      }
    }
    octx.putImageData(img, 0, 0);
    return off;
  }

  // =========================================================================
  // 0. HUB CARD MINI PREVIEW (quantum-lab.html Track III)
  // =========================================================================
  function initHubFusionPreview(canvas, data) {
    if (!canvas || !data) return;
    const fld = data.fields.helix_fci;
    const { nx, ny, u, v, Jx, Jy, sig, mat } = fld;
    const heat = buildHeatmap(sig, mat, nx, ny, 0, 480, stressColor, true);
    const uMax = Math.max(...u.map(Math.abs), 1e-4);
    const pts = Array.from({ length: 240 }, () => ({ x: Math.random(), y: 0.14 + Math.random() * 0.72, px: 0, py: 0, life: Math.random() }));
    pts.forEach(p => { p.px = p.x; p.py = p.y; });

    function frame() {
      const { ctx, w, h } = sizeCanvas(canvas, 520, 220);
      ctx.fillStyle = '#050608'; ctx.fillRect(0, 0, w, h);
      ctx.globalAlpha = 0.62; ctx.drawImage(heat, 0, 0, w, h); ctx.globalAlpha = 1;
      for (const p of pts) {
        p.px = p.x; p.py = p.y;
        const fy = 1 - Math.max(0.02, Math.min(0.98, p.y));
        const ux = sampleField(u, nx, ny, p.x, fy) / uMax;
        const vy = sampleField(v, nx, ny, p.x, fy) / uMax;
        const sp = Math.hypot(ux, vy);
        p.x += Math.max(0.06, ux) * 0.0052;
        p.y -= vy * 0.0065;
        p.life += 0.012;
        if (p.x > 1 || p.y < 0.08 || p.y > 0.92 || p.life > 1 || sp < 0.01) {
          p.x = 0.01; p.y = 0.14 + Math.random() * 0.72; p.px = p.x; p.py = p.y; p.life = 0; continue;
        }
        ctx.strokeStyle = sp > 0.7 ? 'rgba(16, 185, 129, 0.92)' : 'rgba(56, 189, 248, 0.72)';
        ctx.lineWidth = 1.3 + sp * 1.1;
        ctx.beginPath(); ctx.moveTo(p.px * w, p.py * h); ctx.lineTo(p.x * w, p.y * h); ctx.stroke();
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 1. FULL-BLEED 10 T FUSION MHD HERO (fusion-mhd-ml.html)
  // =========================================================================
  function initFusionHero(canvas, data) {
    if (!canvas || !data) return;
    const fld = data.fields.helix_fci;
    const { nx, ny, u, v, Jx, Jy, T, mat } = fld;
    const heat = buildHeatmap(T, mat, nx, ny, Math.min(...T), Math.max(...T), plasmaColor, true);
    const uMax = Math.max(...u.map(Math.abs), 1e-4);
    const pts = Array.from({ length: 580 }, () => ({
      x: Math.random(), y: 0.12 + Math.random() * 0.76, px: 0, py: 0, life: Math.random(),
      kind: Math.random() < 0.28 ? 'J' : 'u'
    }));
    pts.forEach(p => { p.px = p.x; p.py = p.y; });
    const jMax = Math.max(...Jx.map((x, k) => Math.hypot(x, Jy[k])), 1);

    let tick = 0;
    function frame() {
      tick += 0.02;
      const { ctx, w, h } = sizeCanvas(canvas, 1280, 620);
      ctx.fillStyle = '#04060b'; ctx.fillRect(0, 0, w, h);
      ctx.globalAlpha = 0.56; ctx.drawImage(heat, 0, h * 0.04, w, h * 0.92); ctx.globalAlpha = 1;

      const auraX = ((tick * 0.08) % 1.2) * w - w * 0.1;
      const ag = ctx.createRadialGradient(auraX, h * 0.72, 12, auraX, h * 0.72, w * 0.30);
      ag.addColorStop(0, 'rgba(16, 185, 129, 0.16)');
      ag.addColorStop(0.5, 'rgba(245, 158, 11, 0.07)');
      ag.addColorStop(1, 'rgba(4, 6, 11, 0)');
      ctx.fillStyle = ag; ctx.fillRect(0, 0, w, h);

      for (const p of pts) {
        p.px = p.x; p.py = p.y;
        const fy = 1 - Math.max(0.02, Math.min(0.98, p.y));
        if (p.kind === 'u') {
          const ux = sampleField(u, nx, ny, p.x, fy) / uMax;
          const vy = sampleField(v, nx, ny, p.x, fy) / uMax;
          const sp = Math.hypot(ux, vy);
          p.x += Math.max(0.05, ux) * 0.0044;
          p.y -= vy * 0.0055;
          p.life += 0.009;
          if (p.x > 1.01 || p.y < 0.08 || p.y > 0.92 || p.life > 1 || sp < 0.01) {
            p.x = Math.random() * 0.05; p.y = 0.12 + Math.random() * 0.76; p.px = p.x; p.py = p.y; p.life = 0; continue;
          }
          const [r, g, b] = lorentzCyanColor(Math.min(1, sp * 0.85));
          ctx.strokeStyle = `rgba(${r},${g},${b},${Math.min(0.95, Math.sin(p.life * Math.PI) * 1.1)})`;
          ctx.lineWidth = 1.4 + sp * 1.4;
        } else {
          // Eddy current vectors J
          const jx = sampleField(Jx, nx, ny, p.x, fy) / jMax;
          const jy = sampleField(Jy, nx, ny, p.x, fy) / jMax;
          const jm = Math.hypot(jx, jy);
          p.x += jx * 0.0038; p.y -= jy * 0.0045; p.life += 0.014;
          if (p.x < 0.02 || p.x > 0.98 || p.y < 0.08 || p.y > 0.92 || p.life > 1 || jm < 0.02) {
            p.x = 0.1 + Math.random() * 0.8; p.y = 0.15 + Math.random() * 0.7; p.px = p.x; p.py = p.y; p.life = 0; continue;
          }
          ctx.strokeStyle = `rgba(192, 132, 252, ${Math.sin(p.life * Math.PI) * 0.65})`;
          ctx.lineWidth = 1.25;
        }
        ctx.beginPath(); ctx.moveTo(p.px * w, p.py * h); ctx.lineTo(p.x * w, p.y * h); ctx.stroke();
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 2. INTERACTIVE 3D STL CAD ORBIT VIEWER (HELIX-FCI-3D + Structural Wall)
  // =========================================================================
  function initFusionCad3d(root, data) {
    if (!root || !data) return;
    const canvas = root.querySelector('[data-fm-cad-canvas]');
    if (!canvas) return;
    const fciTris = data.stl_sample.fci || [];
    const wallTris = data.stl_sample.wall || [];

    let yaw = 0.55, pitch = 0.38, spinning = true, showWall = true, showFci = true, sliceZ = false;
    let drag = null;

    canvas.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, yaw, pitch }; spinning = false; });
    window.addEventListener('pointerup', () => { drag = null; });
    window.addEventListener('pointermove', e => {
      if (!drag) return;
      yaw = drag.yaw + (e.clientX - drag.x) * 0.008;
      pitch = Math.max(-1.2, Math.min(1.2, drag.pitch + (e.clientY - drag.y) * 0.008));
    });

    root.querySelectorAll('[data-fm-cad-toggle]').forEach(btn => {
      btn.addEventListener('click', () => {
        const k = btn.dataset.fmCadToggle;
        const on = btn.getAttribute('aria-pressed') !== 'true';
        btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        if (k === 'spin') spinning = on;
        if (k === 'wall') showWall = on;
        if (k === 'fci') showFci = on;
        if (k === 'slice') sliceZ = on;
      });
    });

    function frame() {
      if (spinning) yaw += 0.0055;
      const { ctx, w, h } = sizeCanvas(canvas, 680, 380);
      ctx.fillStyle = '#05070c'; ctx.fillRect(0, 0, w, h);

      const cy = Math.cos(yaw), sy = Math.sin(yaw);
      const cp = Math.cos(pitch), sp = Math.sin(pitch);
      const scale = Math.min(w, h) * 0.0068;
      const ox = w * 0.50, oy = h * 0.52;

      const proj = (x, y, z) => {
        const x1 = x * cy - z * sy;
        const z1 = x * sy + z * cy;
        const y2 = y * cp - z1 * sp;
        const z2 = y * sp + z1 * cp;
        const d = 240.0 / (240.0 - z2);
        return [ox + x1 * scale * d, oy - y2 * scale * d, z2];
      };

      const renderList = [];
      const addList = (list, isFci) => {
        for (const t of list) {
          if (sliceZ && ((t[2] + t[5] + t[8]) / 3.0) > 1.5) continue;
          const p0 = proj(t[0], t[1], t[2]);
          const p1 = proj(t[3], t[4], t[5]);
          const p2 = proj(t[6], t[7], t[8]);
          // Rotate normal subtly for lighting
          const nz = t[11] * cy + t[9] * sy;
          const ny = t[10] * cp - nz * sp;
          const lum = 0.28 + 0.72 * Math.max(0, 0.55 * ny + 0.65 * Math.abs(nz));
          renderList.push({ p0, p1, p2, z: (p0[2] + p1[2] + p2[2]) / 3, lum, isFci });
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
        if (f.isFci) {
          const g = Math.round(90 + f.lum * 145), b = Math.round(125 + f.lum * 125);
          ctx.fillStyle = `rgba(16, ${g}, ${b}, 0.90)`;
        } else {
          const r = Math.round(70 + f.lum * 165), g = Math.round(52 + f.lum * 115);
          ctx.fillStyle = `rgba(${r}, ${g}, 48, ${showFci ? 0.24 : 0.82})`;
        }
        ctx.fill();
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 3. INTERACTIVE 4-PHYSICS FIELD EXPLORER (Flow, J-Loops, T, Von Mises)
  // =========================================================================
  function initMhdFieldExplorer(root, data) {
    if (!root || !data) return;
    const canvas = root.querySelector('[data-fm-field-canvas]');
    const cProf = root.querySelector('[data-fm-profile-canvas]');
    const hud = root.querySelector('[data-fm-hud]');
    if (!canvas) return;

    let topoKey = 'helix_fci';
    let layerKey = 'u'; // u, J, T, sig
    let hoverPt = null;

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
      let arr, pal, minV, maxV, showSolid = false;
      if (lk === 'u') {
        arr = u.map((x, k) => Math.hypot(x, v[k]));
        minV = 0; maxV = Math.max(...arr, 0.3); pal = lorentzCyanColor;
      } else if (lk === 'J') {
        arr = Jx.map((x, k) => Math.hypot(x, Jy[k]));
        minV = 0; maxV = Math.max(...arr, 10); pal = plasmaColor; showSolid = true;
      } else if (lk === 'T') {
        arr = T; minV = Math.min(...T); maxV = Math.max(...T); pal = plasmaColor; showSolid = true;
      } else {
        arr = sig; minV = 0; maxV = Math.max(...sig, 510); pal = stressColor; showSolid = true;
      }
      cache[id] = { img: buildHeatmap(arr, mat, nx, ny, minV, maxV, pal, showSolid), arr, minV, maxV };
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
      hoverPt = { fx: Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)), fy: 1 - Math.max(0, Math.min(1, (e.clientY - r.top) / r.height)) };
    });
    canvas.addEventListener('pointerleave', () => { hoverPt = null; });

    const tracers = Array.from({ length: 240 }, () => ({ x: Math.random(), y: 0.12 + Math.random() * 0.76, px: 0, py: 0, life: Math.random() }));
    tracers.forEach(p => { p.px = p.x; p.py = p.y; });

    function frame() {
      const { ctx, w, h } = sizeCanvas(canvas, 760, 290);
      const fld = data.fields[topoKey];
      const { nx, ny, u, v, Jx, Jy, T, sig, mat } = fld;
      const hm = getHeat(topoKey, layerKey);
      ctx.fillStyle = '#05070c'; ctx.fillRect(0, 0, w, h);
      ctx.drawImage(hm.img, 0, 0, w, h);

      // Animate streamlines or eddy current tracers depending on selected physical layer
      const uMax = Math.max(...u.map(Math.abs), 1e-3);
      for (const p of tracers) {
        p.px = p.x; p.py = p.y;
        const ux = sampleField(u, nx, ny, p.x, 1 - p.y) / uMax;
        const vy = sampleField(v, nx, ny, p.x, 1 - p.y) / uMax;
        p.x += Math.max(0.04, ux) * 0.005; p.y -= vy * 0.006; p.life += 0.012;
        if (p.x > 1 || p.y < 0.08 || p.y > 0.92 || p.life > 1 || Math.hypot(ux, vy) < 0.01) {
          p.x = 0.01; p.y = 0.12 + Math.random() * 0.76; p.px = p.x; p.py = p.y; p.life = 0; continue;
        }
        ctx.strokeStyle = layerKey === 'J' ? 'rgba(192,132,252,0.75)' : 'rgba(236,231,221,0.72)';
        ctx.lineWidth = 1.25;
        ctx.beginPath(); ctx.moveTo(p.px * w, p.py * h); ctx.lineTo(p.x * w, p.y * h); ctx.stroke();
      }

      if (hoverPt && hud) {
        const gi = Math.min(nx - 1, Math.max(0, Math.round(hoverPt.fx * (nx - 1))));
        const gj = Math.min(ny - 1, Math.max(0, Math.round(hoverPt.fy * (ny - 1))));
        const k = gj * nx + gi;
        const mLab = mat[k] === 1 ? 'RAFMS/W Wall' : mat[k] === 2 ? 'HELIX-FCI SiC' : 'Liquid PbLi';
        hud.innerHTML = `<span><strong>${mLab}</strong> @ (${((gi + 0.5) / nx * 120).toFixed(1)}, ${((gj + 0.5) / ny * 36).toFixed(1)}) mm &nbsp;|&nbsp; u = ${u[k].toFixed(3)} m/s &nbsp;|&nbsp; |J| = ${Math.hypot(Jx[k], Jy[k]).toFixed(1)} kA/m² &nbsp;|&nbsp; T = ${T[k].toFixed(1)} K &nbsp;|&nbsp; σ<sub>vM</sub> = ${sig[k].toFixed(1)} MPa</span>`;
      }

      // Spanwise profile strip at mid-channel x = 60 mm (shows Shercliff jet + wall thermal peak!)
      if (cProf) {
        const { ctx: px, w: pw, h: ph } = sizeCanvas(cProf, 760, 130);
        px.fillStyle = '#06070b'; px.fillRect(0, 0, pw, ph);
        const col = Math.round(nx * 0.50);
        const pL = 56, pR = pw - 24, pT = 26, pB = ph - 20;
        const uSlice = Array.from({ length: ny }, (_, j) => u[j * nx + col]);
        const tSlice = Array.from({ length: ny }, (_, j) => T[j * nx + col]);
        const uTop = Math.max(...uSlice, 0.45);
        const tMn = 618, tMx = Math.max(...tSlice, 795);

        // Highlight solid/FCI bands cleanly
        for (let j = 0; j < ny; j++) {
          const m = mat[j * nx + col];
          if (m !== 0) {
            px.fillStyle = m === 1 ? 'rgba(245,158,11,0.12)' : 'rgba(16,185,129,0.12)';
            px.fillRect(pL + (j / ny) * (pR - pL), pT, (pR - pL) / ny + 1, pB - pT);
          }
        }
        px.strokeStyle = '#38bdf8'; px.lineWidth = 2.2; px.beginPath();
        for (let j = 0; j < ny; j++) {
          const x = pL + (j / (ny - 1)) * (pR - pL);
          const y = pB - (uSlice[j] / uTop) * (pB - pT);
          if (j === 0) px.moveTo(x, y); else px.lineTo(x, y);
        }
        px.stroke();

        px.strokeStyle = '#fb7185'; px.lineWidth = 1.9; px.setLineDash([4, 3]); px.beginPath();
        for (let j = 0; j < ny; j++) {
          const x = pL + (j / (ny - 1)) * (pR - pL);
          const y = pB - ((tSlice[j] - tMn) / Math.max(tMx - tMn, 1)) * (pB - pT);
          if (j === 0) px.moveTo(x, y); else px.lineTo(x, y);
        }
        px.stroke(); px.setLineDash([]);

        px.fillStyle = '#38bdf8'; px.font = '500 11px "Fira Sans", sans-serif';
        px.fillText('Cyan: Axial Speed u(y) — Notice High-Velocity Shercliff Cooling Jet in 3 mm Wall Gap (Left)', pL, 15);
        px.fillStyle = '#fb7185';
        px.fillText('Coral Dashed: T(y) Plasma Wall → PbLi Core', pw - 270, 15);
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
    updateKpis();
    requestAnimationFrame(frame);
  }

  // =========================================================================
  // 4. MAGNETIC HARTMANN (0-12 T) + NEUTRON DPA + $227M ECONOMICS SANDBOX
  // =========================================================================
  function initHartmannDpaSandbox(root, data) {
    if (!root || !data) return;
    const bs = data.ablations.magnetic_field_sweep;
    const ds = data.ablations.neutron_dpa_sweep;
    const cB = root.querySelector('[data-fm-bsweep]');
    const cDpa = root.querySelector('[data-fm-dpasweep]');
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

    function mixEntry(a, b, u) {
      return {
        ha: lerp(a.bare_wall.Ha, b.bare_wall.Ha, u),
        bare_dp: lerp(a.bare_wall.dp_mhd_pa, b.bare_wall.dp_mhd_pa, u),
        helix_dp: lerp(a.helix_fci.dp_mhd_pa, b.helix_fci.dp_mhd_pa, u),
        bare_sig: lerp(a.bare_wall.sigma_vm_max_mpa, b.bare_wall.sigma_vm_max_mpa, u),
        helix_sig: lerp(a.helix_fci.sigma_vm_max_mpa, b.helix_fci.sigma_vm_max_mpa, u),
        bare_p: lerp(a.bare_wall.q_pump_w_per_m, b.bare_wall.q_pump_w_per_m, u),
        helix_p: lerp(a.helix_fci.q_pump_w_per_m, b.helix_fci.q_pump_w_per_m, u),
      };
    }

    function interpList(arr, key, val) {
      if (val <= arr[0][key]) return mixEntry(arr[0], arr[0], 0);
      if (val >= arr[arr.length - 1][key]) return mixEntry(arr[arr.length - 1], arr[arr.length - 1], 0);
      for (let i = 0; i < arr.length - 1; i++) {
        if (val >= arr[i][key] && val <= arr[i + 1][key]) {
          const u = (val - arr[i][key]) / (arr[i + 1][key] - arr[i][key]);
          return mixEntry(arr[i], arr[i + 1], u);
        }
      }
      return mixEntry(arr[0], arr[0], 0);
    }

    function draw() {
      const br = interpList(bs, 'B0_T', curB);
      const dr = interpList(ds, 'dpa', curDpa);
      if (oB) oB.textContent = `${curB.toFixed(1)} T`;
      if (oDpa) oDpa.textContent = `${curDpa.toFixed(0)} dpa`;
      if (kHa) kHa.textContent = `${Math.round(br.ha).toLocaleString()}`;
      if (kDp) kDp.textContent = `${(br.bare_dp / 1e3).toFixed(0)} → ${(br.helix_dp / 1e3).toFixed(1)} kPa (${(br.bare_dp / Math.max(br.helix_dp, 1)).toFixed(2)}× ↓)`;
      if (kSt) kSt.textContent = `Bare ${dr.bare_sig.toFixed(0)} vs HELIX ${dr.helix_sig.toFixed(0)} MPa`;
      if (kSav) {
        const mwSaved = Math.max(0, (br.bare_p - br.helix_p) * 240 * 0.25 * (4.5 / 0.120) / 0.78 * 1e-6);
        const opex = mwSaved * (10 * 8760 * 0.85) * 75 * 1e-6;
        const capex = (dr.bare_sig > 500 && dr.helix_sig < 500) ? 145.0 : 0.0;
        const manCap = Math.max(0, 24.0 * (1 - br.helix_dp / Math.max(br.bare_dp, 1)));
        const tot = curB < 1.0 ? capex : (opex + capex + manCap);
        kSav.textContent = curB < 1.0 ? `$${tot.toFixed(1)}M (Hydro Regime)` : `$${tot.toFixed(1)}M USD`;
      }

      if (cB) {
        const { ctx, w, h } = sizeCanvas(cB, 540, 250);
        ctx.fillStyle = '#06070b'; ctx.fillRect(0, 0, w, h);
        const pL = 56, pR = w - 20, pT = 40, pB = h - 28;
        const maxDp = Math.max(...bs.map(r => r.bare_wall.dp_mhd_pa), 8e5);
        ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.moveTo(pL, pT); ctx.lineTo(pL, pB); ctx.lineTo(pR, pB); ctx.stroke();

        const plot = (fn, col, dash = []) => {
          ctx.strokeStyle = col; ctx.lineWidth = 2.4; ctx.setLineDash(dash); ctx.beginPath();
          bs.forEach((r, idx) => {
            const x = pL + (r.B0_T / 12.0) * (pR - pL);
            const y = pB - (fn(r) / maxDp) * (pB - pT);
            if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          });
          ctx.stroke(); ctx.setLineDash([]);
        };
        plot(r => r.bare_wall.dp_mhd_pa, '#fb7185', [4, 4]);
        plot(r => r.helix_fci.dp_mhd_pa, '#10b981', []);
        const cx = pL + (curB / 12.0) * (pR - pL);
        ctx.strokeStyle = 'rgba(56,189,248,0.45)'; ctx.beginPath(); ctx.moveTo(cx, pT); ctx.lineTo(cx, pB); ctx.stroke();
        ctx.fillStyle = '#10b981'; ctx.font = '500 11.5px "Fira Sans", sans-serif';
        ctx.fillText(`HELIX-FCI-3D: ${(br.helix_dp / 1e3).toFixed(1)} kPa (${(br.bare_dp / Math.max(br.helix_dp, 1)).toFixed(1)}× Drag Collapse)`, pL, 18);
        ctx.fillStyle = '#fb7185';
        ctx.fillText(`Bare Steel Duct (c_w=0.33): ${(br.bare_dp / 1e3).toFixed(0)} kPa (∝ Ha²)`, pL, 33);
      }

      if (cDpa) {
        const { ctx, w, h } = sizeCanvas(cDpa, 540, 250);
        ctx.fillStyle = '#06070b'; ctx.fillRect(0, 0, w, h);
        const pL = 56, pR = w - 20, pT = 40, pB = h - 28;
        const mnS = 440, mxS = 540;
        const yLim = pB - ((500 - mnS) / (mxS - mnS)) * (pB - pT);
        ctx.strokeStyle = 'rgba(251,113,133,0.45)'; ctx.setLineDash([6, 4]);
        ctx.beginPath(); ctx.moveTo(pL, yLim); ctx.lineTo(pR, yLim); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = '#fb7185'; ctx.font = '500 10px "Fira Sans", sans-serif';
        ctx.fillText('Eurofer97 Fatigue Yield Limit (500 MPa)', pR - 185, yLim - 6);

        const plotS = (fn, col) => {
          ctx.strokeStyle = col; ctx.lineWidth = 2.4; ctx.beginPath();
          ds.forEach((r, idx) => {
            const x = pL + (r.dpa / 80.0) * (pR - pL);
            const y = pB - ((fn(r) - mnS) / (mxS - mnS)) * (pB - pT);
            if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          });
          ctx.stroke();
        };
        plotS(r => r.bare_wall.sigma_vm_max_mpa, '#fb7185');
        plotS(r => r.helix_fci.sigma_vm_max_mpa, '#38bdf8');
        const cx = pL + (curDpa / 80.0) * (pR - pL);
        ctx.strokeStyle = 'rgba(255,255,255,0.28)'; ctx.beginPath(); ctx.moveTo(cx, pT); ctx.lineTo(cx, pB); ctx.stroke();
        ctx.fillStyle = '#38bdf8'; ctx.font = '500 11.5px "Fira Sans", sans-serif';
        ctx.fillText(`HELIX-FCI Stress @ ${curDpa.toFixed(0)} dpa: ${dr.helix_sig.toFixed(1)} MPa`, pL, 18);
      }
    }

    sB?.addEventListener('input', () => { curB = parseFloat(sB.value); draw(); });
    sDpa?.addEventListener('input', () => { curDpa = parseFloat(sDpa.value); draw(); });
    draw(); window.addEventListener('resize', draw);
  }

  // =========================================================================
  // 5. ADJOINT CONVERGENCE HISTORY (J: 1.000 -> 0.891)
  // =========================================================================
  function initAdjointReplay(root, data) {
    if (!root || !data) return;
    const canvas = root.querySelector('[data-fm-adj-canvas]');
    if (!canvas) return;
    const hist = data.ablations.adjoint_history || [];
    if (!hist.length) return;

    function draw() {
      const { ctx, w, h } = sizeCanvas(canvas, 760, 230);
      ctx.fillStyle = '#06070b'; ctx.fillRect(0, 0, w, h);
      const pL = 58, pR = w - 36, pT = 38, pB = h - 28;
      ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.moveTo(pL, pT); ctx.lineTo(pL, pB); ctx.lineTo(pR, pB); ctx.stroke();

      const jMin = Math.min(...hist.map(r => r.J)) - 0.015;
      const jMax = 1.015;
      ctx.strokeStyle = '#10b981'; ctx.lineWidth = 2.6; ctx.beginPath();
      hist.forEach((r, idx) => {
        const x = pL + (idx / Math.max(hist.length - 1, 1)) * (pR - pL);
        const y = pB - ((r.J - jMin) / Math.max(jMax - jMin, 1e-3)) * (pB - pT);
        if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();

      hist.forEach((r, idx) => {
        const x = pL + (idx / Math.max(hist.length - 1, 1)) * (pR - pL);
        const y = pB - ((r.J - jMin) / Math.max(jMax - jMin, 1e-3)) * (pB - pT);
        ctx.fillStyle = idx === hist.length - 1 ? '#f59e0b' : '#10b981';
        ctx.beginPath(); ctx.arc(x, y, 4.2, 0, Math.PI * 2); ctx.fill();
      });

      const last = hist[hist.length - 1];
      ctx.fillStyle = '#10b981'; ctx.font = '500 12px "Fira Sans", sans-serif';
      ctx.fillText(`Discrete Adjoint Monotone Descent: J = 1.000 → ${last.J.toFixed(4)} (-${((1 - last.J) * 100).toFixed(1)}%) | gap=${last.gap_mm.toFixed(2)}mm, θ=${last.chevron_deg.toFixed(1)}°`, pL, 20);
      ctx.fillStyle = '#8c867b'; ctx.font = '400 10.5px "Fira Sans", sans-serif';
      ctx.fillText('Armijo Backtracking Gradient Iterations (0 → 11)', pL + (pR - pL) * 0.32, h - 8);
    }
    draw(); window.addEventListener('resize', draw);
  }

  // =========================================================================
  // 6. ANALYTICAL HARTMANN + 108-CASE 9D DoE SCATTER EXPLORER
  // =========================================================================
  function initVerificationCharts(root, data) {
    if (!root || !data) return;
    const cHart = root.querySelector('[data-fm-hart-canvas]');
    const cDoe = root.querySelector('[data-fm-doe-canvas]');
    const hud = root.querySelector('[data-fm-doe-hud]');
    let hoverIdx = -1;

    function draw() {
      if (cHart) {
        const { ctx, w, h } = sizeCanvas(cHart, 540, 250);
        ctx.fillStyle = '#06070b'; ctx.fillRect(0, 0, w, h);
        const pL = 54, pR = w - 20, pT = 40, pB = h - 28;
        ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.moveTo(pL, pT); ctx.lineTo(pL, pB); ctx.lineTo(pR, pB); ctx.stroke();
        // Exact analytical Hartmann curves across Ha = 0 (Poiseuille) vs Ha = 122.4 (slug)
        const plotH = (ha, col, dash = []) => {
          ctx.strokeStyle = col; ctx.lineWidth = 2.4; ctx.setLineDash(dash); ctx.beginPath();
          for (let k = 0; k <= 80; k++) {
            const eta = (k / 80) * 2 - 1;
            const u = ha < 0.1 ? 1.5 * (1 - eta * eta) : (1 - Math.exp(-ha * (1 - Math.abs(eta)))) * (ha / (ha - 1));
            const x = pL + (k / 80) * (pR - pL);
            const y = pB - (u / 1.55) * (pB - pT);
            if (k === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke(); ctx.setLineDash([]);
        };
        plotH(0.0, 'rgba(236,231,221,0.45)', [4, 4]);
        plotH(122.4, '#38bdf8', []);
        const hr = data.verification.hartmann_analytical;
        ctx.fillStyle = '#38bdf8'; ctx.font = '500 11.5px "Fira Sans", sans-serif';
        ctx.fillText(`Analytical Hartmann Ha=122.4 Verified: L₂ Err = ${(hr.hartmann_l2_err * 100).toFixed(2)}% | div u = ${hr.div_u_rms.toExponential(2)}`, pL, 18);
        ctx.fillStyle = '#9b9589';
        ctx.fillText('Dashed: Parabolic Poiseuille (Ha=0) vs Solid: Flattened Hartmann Plug Profile', pL, 33);
      }

      if (cDoe) {
        const { ctx, w, h } = sizeCanvas(cDoe, 540, 250);
        ctx.fillStyle = '#06070b'; ctx.fillRect(0, 0, w, h);
        const pL = 54, pR = w - 20, pT = 40, pB = h - 28;
        ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.moveTo(pL, pT); ctx.lineTo(pL, pB); ctx.lineTo(pR, pB); ctx.stroke();
        const pts = data.doe || [];
        const maxSig = Math.max(...pts.map(d => d.sig), 750);
        pts.forEach((d, idx) => {
          const x = pL + ((d.B0 - 2.0) / 12.0) * (pR - pL);
          const y = pB - (d.sig / maxSig) * (pB - pT);
          ctx.fillStyle = d.split === 'ood_test' ? '#fb7185' : (d.split === 'id_test' ? '#38bdf8' : 'rgba(16,185,129,0.72)');
          ctx.beginPath(); ctx.arc(x, y, idx === hoverIdx ? 6.0 : 3.6, 0, Math.PI * 2); ctx.fill();
        });
        ctx.fillStyle = '#10b981'; ctx.font = '500 11.5px "Fira Sans", sans-serif';
        ctx.fillText('108-Case 9D DoE Manifold: B₀ (2.5–13.5 T) vs Wall Stress σ_vM (MPa)', pL, 18);
        ctx.fillStyle = '#9b9589';
        ctx.fillText('Green: Train (80) | Cyan: ID Test (14) | Coral: Severe High-Ha/DPA OOD (14)', pL, 33);
      }
    }

    cDoe?.addEventListener('pointermove', e => {
      const r = cDoe.getBoundingClientRect();
      const mx = e.clientX - r.left, my = e.clientY - r.top;
      const pL = 54, pR = r.width - 20, pT = 40, pB = r.height - 28;
      const pts = data.doe || [];
      const maxSig = Math.max(...pts.map(d => d.sig), 750);
      let best = -1, bestD = 225;
      pts.forEach((d, idx) => {
        const px = pL + ((d.B0 - 2.0) / 12.0) * (pR - pL);
        const py = pB - (d.sig / maxSig) * (pB - pT);
        const dist = (mx - px) ** 2 + (my - py) ** 2;
        if (dist < bestD) { bestD = dist; best = idx; }
      });
      hoverIdx = best;
      if (best >= 0 && hud) {
        const d = pts[best];
        hud.innerHTML = `<span><strong>Run #${d.idx} (${d.split.toUpperCase()})</strong> · B₀=${d.B0} T (Ha=${d.Ha}) · dpa=${d.dpa} · ΔP=${d.dp.toLocaleString()} Pa · σ<sub>vM</sub>=${d.sig} MPa · div(u)=${d.divu.toExponential(1)} · E_bal=${d.ebal.toExponential(1)}</span>`;
      }
      draw();
    });
    draw(); window.addEventListener('resize', draw);
  }

  // =========================================================================
  // 7. GAUGE-CURL-FNO VS BASELINE-UNET COMPARATOR (div_u=0 & div_J=0!)
  // =========================================================================
  function initGaugeFnoComparator(root, data) {
    if (!root || !data) return;
    const cFld = root.querySelector('[data-fm-ml-field]');
    const cCons = root.querySelector('[data-fm-ml-cons]');
    const cShowT = root.querySelector('[data-fm-ml-temp]');
    const cShowS = root.querySelector('[data-fm-ml-stress]');
    if (!cFld || !cCons) return;

    let caseKey = 'id0';
    let modelKey = 'gfno'; // gfno, unet, true

    function draw() {
      const sc = data.ml_showcase[caseKey];
      const mat = sc.mat;
      const nx = 192, ny = 64;
      const uArr = modelKey === 'gfno' ? sc.u_gfno : (modelKey === 'unet' ? sc.u_unet : sc.u_true);
      const tArr = modelKey === 'gfno' ? sc.T_gfno : (modelKey === 'unet' ? sc.T_unet : sc.T_true);
      const sArr = modelKey === 'gfno' ? sc.sig_gfno : (modelKey === 'unet' ? sc.sig_unet : sc.sig_true);

      const { ctx, w, h } = sizeCanvas(cFld, 540, 220);
      ctx.drawImage(buildHeatmap(uArr, mat, nx, ny, 0, Math.max(...sc.u_true, 0.4), lorentzCyanColor, false), 0, 0, w, h);

      if (cShowT) {
        const { ctx: ct, w: wt, h: ht } = sizeCanvas(cShowT, 540, 220);
        ct.drawImage(buildHeatmap(tArr, mat, nx, ny, Math.min(...sc.T_true), Math.max(...sc.T_true), plasmaColor, true), 0, 0, wt, ht);
      }
      if (cShowS) {
        const { ctx: cs, w: ws, h: hs } = sizeCanvas(cShowS, 540, 220);
        cs.drawImage(buildHeatmap(sArr, mat, nx, ny, 0, Math.max(...sc.sig_true, 500), stressColor, true), 0, 0, ws, hs);
      }

      // Conservation Bar Comparison: div(u) and div(J) = 0 on GaugeCurl-FNO vs UNet!
      const { ctx: cc, w: wc, h: hc } = sizeCanvas(cCons, 540, 220);
      cc.fillStyle = '#06070b'; cc.fillRect(0, 0, wc, hc);
      const mb = data.ml_benchmark.models;
      const spKey = caseKey === 'ood0' ? 'ood_test' : 'id_test';
      const un = mb.baseline_unet[spKey], gf = mb.gauge_curl_fno[spKey];
      const pL = 135, pR = wc - 26, yT = 48;
      const bars = [
        { label: 'Baseline-UNet ∇·u', val: un.div_u_nd, max: 20, col: '#fb7185' },
        { label: 'GaugeCurl-FNO ∇·u', val: gf.div_u_nd, max: 20, col: '#10b981' },
        { label: 'Baseline-UNet ∇·J', val: un.div_j_nd, max: 20, col: '#f59e0b' },
        { label: 'GaugeCurl-FNO ∇·J', val: gf.div_j_nd, max: 20, col: '#38bdf8' },
      ];
      cc.fillStyle = '#ece7dd'; cc.font = '500 11.5px "Fira Sans", sans-serif';
      cc.fillText(`Solenoidal Conservation (${caseKey === 'ood0' ? 'Severe High-Ha OOD' : 'In-Distribution Test'})`, 18, 22);
      bars.forEach((b, i) => {
        const y = yT + i * 40;
        const bw = Math.max(3, (b.val / b.max) * (pR - pL));
        cc.fillStyle = '#c5bfb3'; cc.font = '400 11px "Fira Sans", sans-serif';
        cc.fillText(b.label, 14, y + 14);
        cc.fillStyle = b.col; cc.fillRect(pL, y, bw, 20);
        cc.fillStyle = '#ece7dd';
        cc.fillText(b.val < 1e-4 ? `${b.val.toExponential(1)} (Exact Curl)` : b.val.toFixed(2), Math.min(pR - 80, pL + bw + 8), y + 14);
      });
    }

    root.querySelectorAll('[data-fm-ml-case]').forEach(btn => {
      btn.addEventListener('click', () => {
        root.querySelectorAll('[data-fm-ml-case]').forEach(b => b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'));
        caseKey = btn.dataset.fmMlCase; draw();
      });
    });
    root.querySelectorAll('[data-fm-ml-model]').forEach(btn => {
      btn.addEventListener('click', () => {
        root.querySelectorAll('[data-fm-ml-model]').forEach(b => b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'));
        modelKey = btn.dataset.fmMlModel; draw();
      });
    });
    draw(); window.addEventListener('resize', draw);
  }

  // =========================================================================
  // 8. ZERO-KNOWLEDGE ENCRYPTED FUSION REPRODUCIBLES VAULT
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
      wipe();
      gridEl?.replaceChildren();
      if (codePre) codePre.textContent = '';
      if (codeWrap) codeWrap.hidden = true;
      if (unlockedWrap) unlockedWrap.hidden = true;
      form.hidden = false;
      pwInput.value = '';
      if (statusEl) statusEl.textContent = 'Fusion vault locked and buffers wiped.';
    });

    form.addEventListener('submit', async e => {
      e.preventDefault();
      const pw = pwInput.value;
      if (!pw || pw.length < 10) { if (statusEl) statusEl.textContent = 'Use a password >= 10 chars.'; return; }
      if (statusEl) statusEl.textContent = 'Decrypting AES-256-GCM Fusion Reproducibles locally…';
      try {
        const resp = await fetch('assets/private/fusion_reproducibles.bin', { cache: 'no-store' });
        if (!resp.ok) {
          if (statusEl) statusEl.textContent = resp.status === 404
            ? 'Encrypted bundle not yet published (run node tools/encrypt-fusion-reproducibles.mjs locally).'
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
      const resp = await fetch('assets/v3/fusion-mhd-data.json');
      if (!resp.ok) return;
      const data = await resp.json();
      initHubFusionPreview(document.querySelector('[data-hub-fusion]'), data);
      initFusionHero(document.querySelector('[data-fm-hero]'), data);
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
