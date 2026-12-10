/* Periastra Labs — Extensible Minimalist Workbench & Radiant Gold Physics Stages
   Zero hero animations (plain matte color-map header).
   1. Clean domain switcher (Index + 4 extensible domains) with hash deep-linking
   2. Single-instrument sub-switchers (zero stacked clutter, lazy iframe activation)
   3. Direct-launch triggers from the Index directory straight into any live workbench
   4. Tactile mouse-reactive gold-and-obsidian physics stages (DiffCool-3D, Cryo-TPMS, HELIX-MHD)
*/
(() => {
  'use strict';

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dpr = () => Math.min(window.devicePixelRatio || 1, 2);

  function sizeCanvas(cv, fbW, fbH) {
    const r = cv.getBoundingClientRect();
    const w = Math.max(240, Math.round(r.width || fbW));
    const h = Math.max(160, Math.round(r.height || fbH));
    const s = dpr();
    if (cv.width !== Math.round(w * s) || cv.height !== Math.round(h * s)) {
      cv.width = Math.round(w * s);
      cv.height = Math.round(h * s);
    }
    const ctx = cv.getContext('2d');
    ctx.setTransform(s, 0, 0, s, 0, 0);
    return { ctx, w, h };
  }

  // ---------------- 1. Domain Switcher ----------------
  const domainBtns = [...document.querySelectorAll('[data-pl-domain]')];
  const domainPanels = [...document.querySelectorAll('[data-pl-panel]')];

  function activateSub(domainId, subId) {
    if (!subId) return;
    const panel = document.querySelector(`[data-pl-panel="${domainId}"]`);
    const grp = panel?.querySelector('[data-sub-group]');
    grp?._showSub?.(subId);
  }

  function activateDomain(id, subId = null, pushHash = false) {
    let found = false;
    domainPanels.forEach((p) => {
      const on = p.dataset.plPanel === id;
      p.hidden = !on;
      if (on) {
        found = true;
        if (subId) {
          const grp = p.querySelector('[data-sub-group]');
          grp?._showSub?.(subId);
        }
        p.querySelectorAll('[data-sub-panel]:not([hidden]) iframe[data-lazy-src]').forEach((fr) => {
          if (!fr.getAttribute('src')) fr.setAttribute('src', fr.dataset.lazySrc);
        });
      }
    });
    if (!found && domainPanels[0]) {
      id = domainPanels[0].dataset.plPanel;
      domainPanels[0].hidden = false;
    }
    domainBtns.forEach((b) => {
      const active = b.dataset.plDomain === id;
      b.setAttribute('aria-selected', String(active));
      b.setAttribute('aria-pressed', String(active));
    });
    if (pushHash && history.replaceState) {
      const hashTarget = subId && id !== 'index' ? subId : id;
      history.replaceState(null, '', hashTarget === 'index' ? location.pathname : '#' + hashTarget);
    }
    window.dispatchEvent(new Event('resize'));
  }

  domainBtns.forEach((btn, idx) => {
    btn.addEventListener('click', () => activateDomain(btn.dataset.plDomain, null, true));
    btn.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
        ev.preventDefault();
        const dir = ev.key === 'ArrowRight' ? 1 : -1;
        const nxt = domainBtns[(idx + dir + domainBtns.length) % domainBtns.length];
        nxt.focus();
        activateDomain(nxt.dataset.plDomain, null, true);
      }
    });
  });

  // ---------------- 2. Sub-Instrument Switchers ----------------
  document.querySelectorAll('[data-sub-group]').forEach((grp) => {
    const btns = [...grp.querySelectorAll('[data-sub-pick]')];
    const panels = [...grp.querySelectorAll('[data-sub-panel]')];
    const showSub = (id) => {
      let matched = false;
      panels.forEach((p) => {
        const on = p.dataset.subPanel === id;
        p.hidden = !on;
        if (on) {
          matched = true;
          p.querySelectorAll('iframe[data-lazy-src]').forEach((fr) => {
            if (!fr.getAttribute('src')) fr.setAttribute('src', fr.dataset.lazySrc);
          });
        }
      });
      if (!matched && panels[0]) {
        id = panels[0].dataset.subPanel;
        panels[0].hidden = false;
      }
      btns.forEach((b) => {
        const on = b.dataset.subPick === id;
        b.setAttribute('aria-selected', String(on));
        b.setAttribute('aria-pressed', String(on));
      });
      window.dispatchEvent(new Event('resize'));
    };
    btns.forEach((b) => b.addEventListener('click', () => showSub(b.dataset.subPick)));
    grp._showSub = showSub;
  });

  // ---------------- 3. Index Direct-Launch Triggers ----------------
  document.querySelectorAll('[data-pl-launch]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const dom = btn.dataset.plLaunch;
      const sub = btn.dataset.plSub || null;
      activateDomain(dom, sub, true);
      const nav = document.querySelector('.pl-nav');
      if (nav) nav.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
    });
  });

  // ---------------- 4. Hash Routing (Backwards-Compatible with All Legacy Anchors) ----------------
  const routeMap = {
    index: ['index', null],
    thermal: ['thermal', 'coldplate'],
    continuum: ['thermal', 'coldplate'],
    coldplate: ['thermal', 'coldplate'],
    'twin-inline': ['thermal', 'coldplate'],
    hbm: ['thermal', 'hbm'],
    fusion: ['fusion', 'cryo'],
    cryo: ['fusion', 'cryo'],
    mhd: ['fusion', 'mhd'],
    quantum: ['quantum', 'kahler'],
    cosmology: ['quantum', 'kahler'],
    physics: ['quantum', 'kahler'],
    kahler: ['quantum', 'kahler'],
    recollapse: ['quantum', 'recollapse'],
    lrd: ['quantum', 'lrd'],
    wavedm: ['quantum', 'wavedm'],
    verification: ['verification', 'heat'],
    heat: ['verification', 'heat'],
    bayes: ['verification', 'bayes'],
  };

  function applyHash() {
    const h = (location.hash || '').replace(/^#/, '');
    const target = routeMap[h] || ['index', null];
    activateDomain(target[0], target[1], false);
  }
  window.addEventListener('hashchange', applyHash);
  applyHash();

  // ---------------- 5. Interactive Gold-and-Obsidian Solver Viewports ----------------
  const stages = [...document.querySelectorAll('[data-pl-stage]')].map((wrap) => {
    const cv = wrap.querySelector('canvas');
    const readout = wrap.parentElement?.querySelector('[data-pl-readout]') || wrap.querySelector('[data-pl-readout]');
    const st = {
      wrap, cv, readout,
      kind: wrap.dataset.plStage,
      px: 0.56, py: 0.50, tpx: 0.56, tpy: 0.50,
      hover: false, vis: true, t: Math.random() * 4,
    };
    wrap.addEventListener('pointermove', (ev) => {
      const r = cv.getBoundingClientRect();
      st.tpx = Math.max(0.04, Math.min(0.96, (ev.clientX - r.left) / Math.max(1, r.width)));
      st.tpy = Math.max(0.08, Math.min(0.92, (ev.clientY - r.top) / Math.max(1, r.height)));
      st.hover = true;
    });
    wrap.addEventListener('pointerleave', () => { st.hover = false; });
    return st;
  });

  if (stages.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => {
      es.forEach((en) => {
        const s = stages.find((x) => x.wrap === en.target);
        if (s) s.vis = en.isIntersecting;
      });
    }, { threshold: 0.02 });
    stages.forEach((s) => io.observe(s.wrap));
  }

  function drawStage(s) {
    if (!s.cv || s.wrap.offsetParent === null) return;
    const { ctx, w, h } = sizeCanvas(s.cv, 840, 320);
    s.px += (s.tpx - s.px) * 0.11;
    s.py += (s.tpy - s.py) * 0.11;
    const t = s.t;

    // Matte obsidian base gradient
    const bg = ctx.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, '#0a0807');
    bg.addColorStop(0.55, '#060505');
    bg.addColorStop(1, '#0d0906');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Subtle hairline calibration grid
    ctx.strokeStyle = 'rgba(244, 212, 138, 0.055)';
    ctx.lineWidth = 1;
    for (let i = 1; i < 8; i++) { ctx.beginPath(); ctx.moveTo((w / 8) * i, 0); ctx.lineTo((w / 8) * i, h); ctx.stroke(); }
    for (let j = 1; j < 5; j++) { ctx.beginPath(); ctx.moveTo(0, (h / 5) * j); ctx.lineTo(w, (h / 5) * j); ctx.stroke(); }

    if (s.kind === 'hbm') {
      const grade = s.hover ? s.px : (0.52 + 0.34 * Math.sin(t * 0.55));
      const tj = 222.7 - grade * (222.7 - 71.8);
      const bx = w * 0.09, bw = w * 0.82, by = h * 0.16, bh = h * 0.68;

      const g = ctx.createRadialGradient(w * 0.5, h * 0.5, 10, w * 0.5, h * 0.5, bw * 0.58);
      g.addColorStop(0, grade > 0.62 ? 'rgba(247, 203, 110, 0.38)' : `rgba(232, 112, 48, ${0.32 + (1 - grade) * 0.4})`);
      g.addColorStop(0.55, `rgba(186, 86, 26, ${0.15 + (1 - grade) * 0.22})`);
      g.addColorStop(1, 'rgba(6, 5, 5, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);

      for (let row = 0; row < 8; row++) {
        const y = by + (bh / 8) * row;
        ctx.strokeStyle = grade > 0.62 ? 'rgba(247, 203, 110, 0.58)' : 'rgba(224, 98, 42, 0.68)';
        ctx.lineWidth = 1.05;
        ctx.strokeRect(bx, y + 2, bw, bh / 8 - 4);
      }
      const nVias = Math.round(5 + grade * 13);
      for (let c = 0; c < nVias; c++) {
        const x = bx + bw * ((c + 0.5) / nVias);
        const ph = (t * (0.45 + grade * 0.72) + c * 0.19) % 1;
        ctx.strokeStyle = `rgba(255, 232, 176, ${0.18 + grade * 0.36})`;
        ctx.lineWidth = 1.25;
        ctx.beginPath(); ctx.moveTo(x, by); ctx.lineTo(x, by + bh); ctx.stroke();
        ctx.fillStyle = '#fff5dc';
        ctx.beginPath(); ctx.arc(x, by + bh * ph, 2.3, 0, Math.PI * 2); ctx.fill();
      }
      if (s.readout) s.readout.textContent = `Graded porosity ${(grade * 100).toFixed(0)}% · Peak Tj = ${tj.toFixed(1)} °C · Sweep cursor across viewport`;
    } else if (s.kind === 'cryo') {
      const frac = s.hover ? s.px : (0.5 + 0.38 * Math.sin(t * 0.5));
      const tin = 100 - frac * 82;
      const dtK = 0.18 + Math.pow(frac, 2.6) * 4.85;
      const splitX = w * 0.63;

      for (let k = 0; k < 7; k++) {
        const y0 = h * (0.14 + k * 0.12);
        ctx.strokeStyle = k % 2 === 0 ? 'rgba(247, 203, 110, 0.76)' : 'rgba(209, 114, 38, 0.48)';
        ctx.lineWidth = k === 3 ? 1.9 : 1.15;
        ctx.beginPath();
        for (let x = 16; x < splitX - 10; x += 6) {
          const y = y0 + Math.sin(x * 0.042 - t * (1.1 + frac * 1.5) + k * 0.75) * (9 + frac * 5.5);
          if (x === 16) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      const ix = splitX + (w - splitX) * 0.46;
      const jumpPx = 14 + frac * (h * 0.32);
      const yTop = h * 0.32;
      ctx.strokeStyle = 'rgba(255, 240, 206, 0.24)'; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(ix, 20); ctx.lineTo(ix, h - 20); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = '#d9572b'; ctx.lineWidth = 2.3;
      ctx.beginPath(); ctx.moveTo(splitX + 12, h * 0.20); ctx.lineTo(ix - 1, yTop); ctx.stroke();
      ctx.strokeStyle = '#fff5dc'; ctx.lineWidth = 2.6;
      ctx.beginPath(); ctx.moveTo(ix, yTop); ctx.lineTo(ix, yTop + jumpPx); ctx.stroke();
      ctx.strokeStyle = '#f5c25b'; ctx.lineWidth = 2.3;
      ctx.beginPath(); ctx.moveTo(ix + 1, yTop + jumpPx); ctx.quadraticCurveTo(ix + 28, yTop + jumpPx + 24, w - 16, h * 0.84); ctx.stroke();

      if (s.readout) s.readout.textContent = `Inlet T = ${tin.toFixed(0)} K · Kapitza jump ΔT_K = ${dtK.toFixed(2)} K · Sweep cursor to freeze`;
    } else if (s.kind === 'mhd') {
      const bf = s.hover ? s.px : (0.5 + 0.34 * Math.sin(t * 0.48));
      const tesla = 1 + bf * 11;
      const ha = Math.round(tesla * 245);
      const cx = w * 0.5, cy = h * 0.5;

      const g = ctx.createRadialGradient(cx, cy, 8, cx, cy, h * 0.60);
      g.addColorStop(0, `rgba(247, 203, 110, ${0.24 + bf * 0.28})`);
      g.addColorStop(0.55, `rgba(217, 87, 43, ${0.14 + bf * 0.16})`);
      g.addColorStop(1, 'rgba(6, 5, 5, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);

      ctx.save();
      ctx.translate(cx, cy);
      for (let i = 1; i <= 7; i++) {
        const squeeze = 1 - bf * 0.22 * (7 - i) / 7;
        const rx = w * (0.04 + i * 0.045) * squeeze;
        const ry = h * (0.06 + i * 0.056);
        ctx.strokeStyle = i === 4 ? '#fff5dc' : (i % 2 === 0 ? 'rgba(247, 203, 110, 0.72)' : 'rgba(217, 87, 43, 0.50)');
        ctx.lineWidth = i === 4 ? 2.0 : 1.15;
        ctx.beginPath();
        for (let a = 0; a <= Math.PI * 2 + 0.1; a += 0.1) {
          const x = rx * Math.cos(a + (0.28 + bf * 0.22) * Math.sin(a));
          const y = ry * Math.sin(a);
          if (a === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      for (let k = 0; k < 6; k++) {
        const a = t * (0.58 + bf * 1.05) + (k * Math.PI) / 3;
        const x = w * 0.20 * Math.cos(a + 0.38 * Math.sin(a));
        const y = h * 0.28 * Math.sin(a);
        ctx.fillStyle = '#fff5dc';
        ctx.beginPath(); ctx.arc(x, y, 2.7, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
      if (s.readout) s.readout.textContent = `Toroidal field B = ${tesla.toFixed(1)} T · Hartmann Ha ≈ ${ha} · ∇·(u, J) = 0 · Sweep cursor`;
    }
  }

  function loop() {
    requestAnimationFrame(loop);
    stages.forEach((s) => {
      if (!s.vis) return;
      if (!reduced) s.t += 0.017;
      drawStage(s);
    });
  }
  if (stages.length) requestAnimationFrame(loop);
})();
