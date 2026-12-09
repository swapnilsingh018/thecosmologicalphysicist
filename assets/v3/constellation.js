/* Interactive Knowledge Constellation Graph for /work.html & /publications.html.
   Connects theoretical physics papers & industrial engineering case studies via
   5 unifying mathematical engines so interdisciplinary mastery is visible at a glance. */
(() => {
  'use strict';

  const wrap = document.querySelector('[data-constellation]');
  if (!wrap) return;

  const prefix = document.documentElement.dataset.rootPrefix || '';
  const canvas = wrap.querySelector('[data-const-canvas]');
  const detail = wrap.querySelector('[data-const-detail]');
  const filterBtns = wrap.querySelectorAll('[data-const-engine]');
  const viewBtns = document.querySelectorAll('[data-view-toggle]');
  const listContainers = document.querySelectorAll('[data-filter-section], [data-pub-section]');

  const ENGINES = [
    { id: 'conservation', label: 'Exact Conservation FVM', col: '#d4563e', angle: -Math.PI / 2 },
    { id: 'operators', label: 'POD & Neural Operators', col: '#cfa05a', angle: -Math.PI / 2 + (Math.PI * 2) / 5 },
    { id: 'bayesian', label: 'Bayesian MCMC & UQ', col: '#749c7e', angle: -Math.PI / 2 + (Math.PI * 4) / 5 },
    { id: 'stability', label: 'Stability Walls & RG', col: '#b87a4b', angle: -Math.PI / 2 + (Math.PI * 6) / 5 },
    { id: 'geometry', label: 'Relativistic & Quantum Geometry', col: '#ede8dc', angle: -Math.PI / 2 + (Math.PI * 8) / 5 }
  ];

  const NODES = [
    { id: 'twin', label: 'Thermal Digital Twin', sub: '0.057% energy balance · 0.05 ms POD + MCMC', href: 'projects/thermal-digital-twin.html', engines: ['conservation', 'operators', 'bayesian'] },
    { id: 'diffcool', label: 'DiffCool-3D (32-Hi GPU)', sub: 'IFT adjoints · 156.2 °C → 71.8 °C', href: 'gpu-datacenter-physics.html', engines: ['conservation', 'operators'] },
    { id: 'cryocfd', label: 'Cryo-TPMS CFD × PC-UFNO', sub: '18 K Kapitza jump · 509× neural speedup', href: 'quantum-cfd-ml.html', engines: ['conservation', 'operators', 'geometry'] },
    { id: 'fusion', label: 'HELIX-FCI Fusion MHD', sub: 'GaugeCurl-FNO · ∇·(u,J) = 0 · 5.80× ΔP drop', href: 'fusion-mhd-ml.html', engines: ['conservation', 'operators', 'stability'] },
    { id: 'kahler', label: 'Kähler Stability Wall', sub: 'arXiv:2611.08491 · Exact saddle-node fold', href: 'research/kahler-stability-wall/', engines: ['stability', 'geometry'] },
    { id: 'qworlds', label: 'Quantum Worlds (QM → QG)', sub: 'Crank–Nicolson · 1-loop RG · Page islands', href: 'quantum-worlds.html', engines: ['stability', 'geometry'] },
    { id: 'recollapse', label: 'Cosmic Recollapse', sub: 'DESI DR2 + CMB + SNe MCMC chains', href: 'projects/recollapse.html', engines: ['bayesian', 'geometry'] },
    { id: 'lrd', label: 'JWST Little Red Dots', sub: '0.984 out-of-field ML AUC · z = 5.24 peak', href: 'projects/little-red-dots.html', engines: ['bayesian', 'operators'] },
    { id: 'hubble', label: 'Running H₀ Tomography', sub: '3,714 supernovae · R-hat ≤ 1.002', href: 'projects/running-hubble.html', engines: ['bayesian', 'geometry'] },
    { id: 'inflation', label: 'α-Attractor Inflation', sub: 'ACT DR6 + DESI DR2 · Supergravity', href: 'projects/inflation-act-desi.html', engines: ['stability', 'bayesian', 'geometry'] },
    { id: 'battery', label: 'Battery CHT + PCM', sub: '291.1 K steady cell temp at 1 kW/cell', href: 'projects/battery-thermal-management.html', engines: ['conservation'] },
    { id: 'aero', label: 'Bio-Inspired Aeroacoustics', sub: '−6 dB noise · RANS + FW–H wind tunnel', href: 'projects/bio-inspired-aeroacoustics.html', engines: ['conservation', 'stability'] }
  ];

  let activeEngine = 'all';
  let hoveredNode = null;
  let t = 0;
  let positions = [];

  function setView(mode) {
    const isGraph = mode === 'graph';
    wrap.hidden = !isGraph;
    listContainers.forEach(sec => {
      if (isGraph) {
        sec.dataset.prevHidden = sec.hidden ? '1' : '0';
        sec.hidden = true;
      } else {
        sec.hidden = sec.dataset.prevHidden === '1';
      }
    });
    viewBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.viewToggle === mode)));
  }

  viewBtns.forEach(b => b.addEventListener('click', () => setView(b.dataset.viewToggle)));

  filterBtns.forEach(b => b.addEventListener('click', () => {
    activeEngine = b.dataset.constEngine;
    filterBtns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    const eng = ENGINES.find(e => e.id === activeEngine);
    if (detail) {
      if (eng) {
        const count = NODES.filter(n => n.engines.includes(eng.id)).length;
        detail.innerHTML = `<span><strong>${eng.label}</strong> connects ${count} projects &amp; papers across theory and engineering. Click any glowing node to open it.</span>`;
      } else {
        detail.innerHTML = `<span>Hover or click any node to inspect how <strong>5 mathematical engines</strong> connect 30+ papers and industrial solvers.</span>`;
      }
    }
  }));

  function computePositions(w, h) {
    const cx = w * 0.5, cy = h * 0.5;
    const rEng = Math.min(w * 0.24, h * 0.27);
    const rOutX = Math.min(w * 0.42, 420);
    const rOutY = Math.min(h * 0.40, 170);

    const engPos = {};
    ENGINES.forEach(e => {
      engPos[e.id] = { x: cx + Math.cos(e.angle) * rEng, y: cy + Math.sin(e.angle) * rEng, ...e };
    });

    positions = NODES.map((n, i) => {
      const ang = (i / NODES.length) * Math.PI * 2 - Math.PI / 2;
      return {
        ...n,
        x: cx + Math.cos(ang) * rOutX,
        y: cy + Math.sin(ang) * rOutY
      };
    });
    return engPos;
  }

  function draw() {
    if (!canvas || wrap.hidden) {
      requestAnimationFrame(draw);
      return;
    }
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(320, Math.round(rect.width || 900));
    const h = 420;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    t += 0.015;

    ctx.fillStyle = '#12100e';
    ctx.fillRect(0, 0, w, h);

    const engPos = computePositions(w, h);

    // Draw edges + glowing signal pulses traveling from mathematical engines to projects
    let edgeIdx = 0;
    positions.forEach(n => {
      const nodeMatch = activeEngine === 'all' || n.engines.includes(activeEngine);
      const isHov = hoveredNode && hoveredNode.id === n.id;
      n.engines.forEach(eid => {
        edgeIdx++;
        const ep = engPos[eid];
        const edgeHi = isHov || activeEngine === eid;
        ctx.strokeStyle = edgeHi ? ep.col : (nodeMatch ? 'rgba(234,230,222,0.18)' : 'rgba(234,230,222,0.05)');
        ctx.lineWidth = edgeHi ? 1.9 : 1;
        ctx.beginPath();
        ctx.moveTo(ep.x, ep.y);
        ctx.lineTo(n.x, n.y);
        ctx.stroke();

        if (nodeMatch || edgeHi) {
          const ph = (t * 0.45 + edgeIdx * 0.17) % 1;
          const px = ep.x + (n.x - ep.x) * ph;
          const py = ep.y + (n.y - ep.y) * ph;
          ctx.fillStyle = ep.col;
          ctx.globalAlpha = edgeHi ? 0.95 : 0.48;
          ctx.beginPath();
          ctx.arc(px, py, edgeHi ? 2.6 : 1.7, 0, Math.PI * 2);
          ctx.fill();
          ctx.globalAlpha = 1;
        }
      });
    });

    // Draw central engine hubs
    Object.values(engPos).forEach(ep => {
      const hi = activeEngine === 'all' || activeEngine === ep.id;
      ctx.fillStyle = hi ? ep.col : 'rgba(150,145,135,0.35)';
      ctx.beginPath();
      ctx.arc(ep.x, ep.y, activeEngine === ep.id ? 9.5 + Math.sin(t * 3) * 1.2 : 7.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.font = '600 10.5px "Fira Sans", sans-serif';
      ctx.textAlign = 'center';
      ctx.fillStyle = hi ? '#f5efe4' : 'rgba(234,230,222,0.45)';
      ctx.fillText(ep.label, ep.x, ep.y - 13);
    });

    // Draw outer project/paper nodes
    const compact = w < 620;
    positions.forEach(n => {
      const match = activeEngine === 'all' || n.engines.includes(activeEngine);
      const isHov = hoveredNode && hoveredNode.id === n.id;
      const primaryCol = engPos[n.engines[0]].col;
      ctx.fillStyle = match ? primaryCol : 'rgba(120,115,108,0.28)';
      ctx.beginPath();
      ctx.arc(n.x, n.y, isHov ? 8 : (match ? 5.5 : 3.5), 0, Math.PI * 2);
      ctx.fill();
      if (isHov) {
        ctx.strokeStyle = '#fffaf3';
        ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.arc(n.x, n.y, 12, 0, Math.PI * 2); ctx.stroke();
      }
      if (!compact || match || isHov) {
        ctx.font = `${isHov ? '600' : '400'} ${compact ? '10px' : '11px'} "Fira Sans", sans-serif`;
        ctx.textAlign = 'center';
        ctx.fillStyle = match ? '#eae6de' : 'rgba(234,230,222,0.25)';
        ctx.fillText(n.label, n.x, n.y + 18);
      }
    });

    requestAnimationFrame(draw);
  }

  function findHit(ev) {
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left;
    const my = ev.clientY - rect.top;
    let best = null, bd = 26;
    for (const n of positions) {
      const d = Math.hypot(mx - n.x, my - n.y);
      if (d < bd) { bd = d; best = n; }
    }
    return best;
  }

  canvas?.addEventListener('pointermove', ev => {
    hoveredNode = findHit(ev);
    canvas.style.cursor = hoveredNode ? 'pointer' : 'default';
    if (hoveredNode && detail) {
      const engNames = hoveredNode.engines.map(id => ENGINES.find(e => e.id === id)?.label).join(' · ');
      detail.innerHTML = `<span><strong>${hoveredNode.label}</strong> — ${hoveredNode.sub} <em>(${engNames})</em></span><a class="text-link" href="${prefix}${hoveredNode.href}">Open study →</a>`;
    }
  });

  canvas?.addEventListener('click', ev => {
    const hit = findHit(ev);
    if (hit) location.href = prefix + hit.href;
  });

  requestAnimationFrame(draw);
})();
