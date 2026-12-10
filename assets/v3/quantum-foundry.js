/* Aphelion — Unified Tabbed Observatory & Mouse-Reactive Physics Engine
   1. Single-row domain tab switcher (Thermal & Fluids · Fusion & Cryogenics · Cosmology & Strings · Verification)
   2. Smooth sub-model switching inside Cosmology & Verification tabs (with lazy iframe loading)
   3. 60fps mouse-reactive Planck Blackbody hero field & interactive solver viewports (zero blue/purple)
*/
(() => {
  'use strict';

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dpr = () => Math.min(window.devicePixelRatio || 1, 2);

  function sizeCanvas(cv, fbW, fbH) {
    const r = cv.getBoundingClientRect();
    const w = Math.max(240, Math.round(r.width || fbW));
    const h = Math.max(150, Math.round(r.height || fbH));
    const s = dpr();
    if (cv.width !== Math.round(w * s) || cv.height !== Math.round(h * s)) {
      cv.width = Math.round(w * s);
      cv.height = Math.round(h * s);
    }
    const ctx = cv.getContext('2d');
    ctx.setTransform(s, 0, 0, s, 0, 0);
    return { ctx, w, h };
  }

  // ---------------- 1. Unified Domain Switcher ----------------
  const domainBtns = [...document.querySelectorAll('[data-aph-domain]')];
  const domainPanels = [...document.querySelectorAll('[data-aph-panel]')];

  function activateDomain(id, pushHash = false) {
    let found = false;
    domainPanels.forEach((p) => {
      const on = p.dataset.aphPanel === id;
      p.hidden = !on;
      if (on) {
        found = true;
        // Trigger lazy iframes inside visible active subpanel
        p.querySelectorAll('[data-sub-panel]:not([hidden]) iframe[data-lazy-src]').forEach((fr) => {
          if (!fr.getAttribute('src')) fr.setAttribute('src', fr.dataset.lazySrc);
        });
      }
    });
    if (!found && domainPanels[0]) {
      id = domainPanels[0].dataset.aphPanel;
      domainPanels[0].hidden = false;
    }
    domainBtns.forEach((b) => {
      const active = b.dataset.aphDomain === id;
      b.setAttribute('aria-selected', String(active));
      b.setAttribute('aria-pressed', String(active));
    });
    if (pushHash && history.replaceState) {
      history.replaceState(null, '', '#' + id);
    }
    window.dispatchEvent(new Event('resize'));
  }

  domainBtns.forEach((btn, idx) => {
    btn.addEventListener('click', () => activateDomain(btn.dataset.aphDomain, true));
    btn.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
        ev.preventDefault();
        const dir = ev.key === 'ArrowRight' ? 1 : -1;
        const nxt = domainBtns[(idx + dir + domainBtns.length) % domainBtns.length];
        nxt.focus();
        activateDomain(nxt.dataset.aphDomain, true);
      }
    });
  });

  // ---------------- 2. Sub-Model Switchers (inside Cosmology & Verification) ----------------
  document.querySelectorAll('[data-sub-group]').forEach((grp) => {
    const btns = [...grp.querySelectorAll('[data-sub-pick]')];
    const panels = [...grp.querySelectorAll('[data-sub-panel]')];
    const showSub = (id) => {
      panels.forEach((p) => {
        const on = p.dataset.subPanel === id;
        p.hidden = !on;
        if (on) {
          p.querySelectorAll('iframe[data-lazy-src]').forEach((fr) => {
            if (!fr.getAttribute('src')) fr.setAttribute('src', fr.dataset.lazySrc);
          });
        }
      });
      btns.forEach((b) => {
        const on = b.dataset.subPick === id;
        b.setAttribute('aria-selected', String(on));
        b.setAttribute('aria-pressed', String(on));
      });
    };
    btns.forEach((b) => b.addEventListener('click', () => showSub(b.dataset.subPick)));
    grp._showSub = showSub;
  });

  // Hash routing (#continuum, #thermal, #fusion, #cosmology, #kahler, #recollapse, #lrd, #wavedm, #heat, #bayes, #verification)
  const routeMap = {
    thermal: ['thermal', null],
    continuum: ['thermal', null],
    'twin-inline': ['thermal', null],
    fusion: ['fusion', null],
    cryo: ['fusion', null],
    cosmology: ['cosmology', 'kahler'],
    physics: ['cosmology', 'kahler'],
    kahler: ['cosmology', 'kahler'],
    recollapse: ['cosmology', 'recollapse'],
    lrd: ['cosmology', 'lrd'],
    wavedm: ['cosmology', 'wavedm'],
    verification: ['verification', 'heat'],
    heat: ['verification', 'heat'],
    bayes: ['verification', 'bayes'],
  };

  function applyHash() {
    const h = (location.hash || '').replace(/^#/, '');
    const target = routeMap[h] || ['thermal', null];
    activateDomain(target[0], false);
    if (target[1]) {
      const panel = document.querySelector(`[data-aph-panel="${target[0]}"]`);
      const grp = panel?.querySelector('[data-sub-group]');
      grp?._showSub?.(target[1]);
    }
  }
  window.addEventListener('hashchange', applyHash);
  applyHash();

  // ---------------- 3. Mouse-Reactive Aphelion Hero Orbital Field ----------------
  const hero = document.querySelector('.aph-hero');
  const heroCv = hero?.querySelector('[data-aph-hero]');
  if (hero && heroCv) {
    let vis = true;
    let t = 0;
    const ptr = { x: 0.74, y: 0.5, tx: 0.74, ty: 0.5, active: false };

    hero.addEventListener('pointermove', (ev) => {
      const r = hero.getBoundingClientRect();
      ptr.tx = Math.max(0.15, Math.min(0.95, (ev.clientX - r.left) / Math.max(1, r.width)));
      ptr.ty = Math.max(0.15, Math.min(0.85, (ev.clientY - r.top) / Math.max(1, r.height)));
      ptr.active = true;
    });
    hero.addEventListener('pointerleave', () => {
      ptr.tx = 0.74; ptr.ty = 0.50; ptr.active = false;
    });

    if ('IntersectionObserver' in window) {
      new IntersectionObserver((es) => { vis = es[0]?.isIntersecting ?? true; }, { threshold: 0.02 }).observe(hero);
    }

    // Flowing Planck Blackbody particles orbiting the aphelion focus
    const particles = Array.from({ length: 42 }, (_, i) => ({
      a: (i / 42) * Math.PI * 2,
      r: 0.18 + (i % 7) * 0.115,
      sp: (0.14 + (i % 5) * 0.05) * (i % 2 === 0 ? 1 : -0.7),
      sz: i % 5 === 0 ? 2.2 : 1.3,
    }));

    function drawHero() {
      requestAnimationFrame(drawHero);
      if (!vis) return;
      if (!reduced) t += 0.015;
      ptr.x += (ptr.tx - ptr.x) * 0.07;
      ptr.y += (ptr.ty - ptr.y) * 0.07;

      const { ctx, w, h } = sizeCanvas(heroCv, 1100, 340);
      ctx.clearRect(0, 0, w, h);

      const cx = w * ptr.x;
      const cy = h * ptr.y;
      const baseR = Math.min(w, h) * 0.62;

      const g = ctx.createRadialGradient(cx, cy, 4, cx, cy, baseR * 1.15);
      g.addColorStop(0, 'rgba(255, 246, 229, 0.22)');
      g.addColorStop(0.24, 'rgba(242, 185, 104, 0.14)');
      g.addColorStop(0.58, 'rgba(200, 100, 32, 0.07)');
      g.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);

      // Interactive deflected streamlines across the hero
      for (let row = 0; row < 7; row++) {
        const y0 = h * (0.14 + row * 0.12);
        ctx.strokeStyle = row === 3 ? 'rgba(242, 185, 104, 0.26)' : 'rgba(247, 244, 238, 0.07)';
        ctx.lineWidth = row === 3 ? 1.25 : 0.85;
        ctx.beginPath();
        for (let x = 0; x <= w; x += 14) {
          const dx = x - cx, dy = y0 - cy;
          const dist2 = dx * dx + dy * dy + 2400;
          const bend = (dy * 1650) / dist2;
          const wave = Math.sin(x * 0.012 - t * 1.3 + row * 0.6) * 4;
          const py = y0 + bend + wave;
          if (x === 0) ctx.moveTo(x, py); else ctx.lineTo(x, py);
        }
        ctx.stroke();
      }

      // Eccentric aphelion orbital rings & live tracers
      ctx.save();
      ctx.translate(cx, cy);
      for (let k = 1; k <= 4; k++) {
        const rx = baseR * (0.22 * k);
        const ry = baseR * (0.12 * k);
        ctx.strokeStyle = k === 2 ? 'rgba(242, 185, 104, 0.34)' : 'rgba(247, 244, 238, 0.08)';
        ctx.lineWidth = k === 2 ? 1.3 : 0.8;
        ctx.beginPath();
        ctx.ellipse(-rx * 0.16, 0, rx, ry, -0.18, 0, Math.PI * 2);
        ctx.stroke();
      }
      particles.forEach((p) => {
        const ang = p.a + t * p.sp;
        const rx = baseR * p.r * 0.92;
        const ry = baseR * p.r * 0.50;
        const px = Math.cos(ang) * rx - rx * 0.16;
        const py = Math.sin(ang) * ry;
        const rotX = px * Math.cos(-0.18) - py * Math.sin(-0.18);
        const rotY = px * Math.sin(-0.18) + py * Math.cos(-0.18);
        ctx.fillStyle = p.sz > 1.8 ? '#fff6e5' : 'rgba(242, 185, 104, 0.72)';
        ctx.beginPath(); ctx.arc(rotX, rotY, p.sz, 0, Math.PI * 2); ctx.fill();
      });
      ctx.restore();
    }
    requestAnimationFrame(drawHero);
  }

  // ---------------- 4. Mouse-Reactive Interactive Solver Stages ----------------
  const stages = [...document.querySelectorAll('[data-aph-stage]')].map((wrap) => {
    const cv = wrap.querySelector('canvas');
    const hud = wrap.querySelector('[data-stage-hud]');
    const st = {
      wrap, cv, hud,
      kind: wrap.dataset.aphStage,
      px: 0.55, py: 0.50, tpx: 0.55, tpy: 0.50,
      hover: false, vis: true, t: Math.random() * 5,
    };
    wrap.addEventListener('pointermove', (ev) => {
      const r = cv.getBoundingClientRect();
      st.tpx = Math.max(0.05, Math.min(0.95, (ev.clientX - r.left) / Math.max(1, r.width)));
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
    const { ctx, w, h } = sizeCanvas(s.cv, 580, 290);
    s.px += (s.tpx - s.px) * 0.12;
    s.py += (s.tpy - s.py) * 0.12;
    const t = s.t;

    ctx.fillStyle = '#040302';
    ctx.fillRect(0, 0, w, h);

    // Subtle measurement grid
    ctx.strokeStyle = 'rgba(247, 244, 238, 0.05)';
    ctx.lineWidth = 1;
    for (let i = 1; i < 8; i++) { ctx.beginPath(); ctx.moveTo((w / 8) * i, 0); ctx.lineTo((w / 8) * i, h); ctx.stroke(); }
    for (let j = 1; j < 5; j++) { ctx.beginPath(); ctx.moveTo(0, (h / 5) * j); ctx.lineTo(w, (h / 5) * j); ctx.stroke(); }

    if (s.kind === 'hbm') {
      // Cursor controls grading ratio -> sweeps 32-Hi HBM junction temp 222.7 C <-> 71.8 C live!
      const grade = s.hover ? s.px : (0.5 + 0.35 * Math.sin(t * 0.6));
      const tj = 222.7 - grade * (222.7 - 71.8);
      const bx = w * 0.10, bw = w * 0.80, by = h * 0.18, bh = h * 0.62;

      const hotAlpha = 0.25 + (1 - grade) * 0.55;
      const g = ctx.createRadialGradient(w * 0.5, h * 0.48, 8, w * 0.5, h * 0.48, bw * 0.55);
      g.addColorStop(0, grade > 0.65 ? `rgba(242, 185, 104, ${0.42})` : `rgba(255, 115, 58, ${hotAlpha})`);
      g.addColorStop(0.55, `rgba(212, 77, 39, ${0.18 + (1 - grade) * 0.3})`);
      g.addColorStop(1, 'rgba(4, 3, 2, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);

      for (let row = 0; row < 8; row++) {
        const y = by + (bh / 8) * row;
        ctx.strokeStyle = grade > 0.65 ? 'rgba(242, 185, 104, 0.55)' : 'rgba(212, 77, 39, 0.65)';
        ctx.lineWidth = 1;
        ctx.strokeRect(bx, y + 2, bw, bh / 8 - 4);
      }
      const nVias = Math.round(4 + grade * 12);
      for (let c = 0; c < nVias; c++) {
        const x = bx + bw * ((c + 0.5) / nVias);
        const ph = (t * (0.45 + grade * 0.75) + c * 0.19) % 1;
        ctx.strokeStyle = `rgba(255, 246, 229, ${0.18 + grade * 0.35})`;
        ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(x, by); ctx.lineTo(x, by + bh); ctx.stroke();
        ctx.fillStyle = '#fff6e5';
        ctx.beginPath(); ctx.arc(x, by + bh * ph, 2.2, 0, Math.PI * 2); ctx.fill();
      }
      if (s.hud) s.hud.textContent = `TSV & POROSITY GRADE ${(grade * 100).toFixed(0)}% · T_j = ${tj.toFixed(1)} °C · MOVE CURSOR TO SWEEP`;
    } else if (s.kind === 'cryo') {
      // Cursor sweeps inlet temperature 100 K -> 18 K live, growing the Kapitza discontinuity!
      const frac = s.hover ? s.px : (0.5 + 0.4 * Math.sin(t * 0.55));
      const tin = 100 - frac * 82;
      const dtK = 0.18 + Math.pow(frac, 2.6) * 4.85;
      const splitX = w * 0.64;

      for (let k = 0; k < 7; k++) {
        const y0 = h * (0.14 + k * 0.12);
        ctx.strokeStyle = k % 2 === 0 ? 'rgba(242, 185, 104, 0.70)' : 'rgba(200, 100, 32, 0.46)';
        ctx.lineWidth = k === 3 ? 1.8 : 1.1;
        ctx.beginPath();
        for (let x = 14; x < splitX - 8; x += 6) {
          const y = y0 + Math.sin(x * 0.044 - t * (1.2 + frac * 1.6) + k * 0.75) * (9 + frac * 5);
          if (x === 14) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      const ix = splitX + (w - splitX) * 0.46;
      const jumpPx = 12 + frac * (h * 0.30);
      const yTop = h * 0.34;
      ctx.strokeStyle = 'rgba(247, 244, 238, 0.25)'; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(ix, 18); ctx.lineTo(ix, h - 18); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = '#d44d27'; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(splitX + 10, h * 0.22); ctx.lineTo(ix - 1, yTop); ctx.stroke();
      ctx.strokeStyle = '#fff6e5'; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(ix, yTop); ctx.lineTo(ix, yTop + jumpPx); ctx.stroke();
      ctx.strokeStyle = '#f2b968'; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(ix + 1, yTop + jumpPx); ctx.quadraticCurveTo(ix + 26, yTop + jumpPx + 22, w - 14, h * 0.84); ctx.stroke();

      if (s.hud) s.hud.textContent = `T_in = ${tin.toFixed(0)} K · KAPITZA ΔT_K = ${dtK.toFixed(2)} K · MOVE CURSOR TO FREEZE`;
    } else if (s.kind === 'mhd') {
      // Cursor sweeps magnetic field 0 T -> 12 T live, compressing Hartmann layers!
      const bf = s.hover ? s.px : (0.5 + 0.35 * Math.sin(t * 0.5));
      const tesla = 1 + bf * 11;
      const ha = Math.round(tesla * 245);
      const cx = w * 0.5, cy = h * 0.5;

      const g = ctx.createRadialGradient(cx, cy, 8, cx, cy, h * 0.55);
      g.addColorStop(0, `rgba(242, 185, 104, ${0.22 + bf * 0.25})`);
      g.addColorStop(0.55, `rgba(212, 77, 39, ${0.14 + bf * 0.14})`);
      g.addColorStop(1, 'rgba(4, 3, 2, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);

      ctx.save();
      ctx.translate(cx, cy);
      for (let i = 1; i <= 7; i++) {
        const squeeze = 1 - bf * 0.22 * (7 - i) / 7;
        const rx = w * (0.04 + i * 0.046) * squeeze;
        const ry = h * (0.06 + i * 0.056);
        ctx.strokeStyle = i === 4 ? '#fff6e5' : (i % 2 === 0 ? 'rgba(242, 185, 104, 0.65)' : 'rgba(212, 77, 39, 0.45)');
        ctx.lineWidth = i === 4 ? 1.9 : 1.1;
        ctx.beginPath();
        for (let a = 0; a <= Math.PI * 2 + 0.1; a += 0.1) {
          const x = rx * Math.cos(a + (0.28 + bf * 0.22) * Math.sin(a));
          const y = ry * Math.sin(a);
          if (a === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      for (let k = 0; k < 6; k++) {
        const a = t * (0.6 + bf * 1.1) + (k * Math.PI) / 3;
        const x = w * 0.21 * Math.cos(a + 0.38 * Math.sin(a));
        const y = h * 0.28 * Math.sin(a);
        ctx.fillStyle = '#fff6e5';
        ctx.beginPath(); ctx.arc(x, y, 2.6, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
      if (s.hud) s.hud.textContent = `B = ${tesla.toFixed(1)} T · HARTMANN Ha ≈ ${ha} · ∇·(u,J) = 0 · MOVE CURSOR`;
    }
  }

  function loop() {
    requestAnimationFrame(loop);
    stages.forEach((s) => {
      if (!s.vis) return;
      if (!reduced) s.t += 0.018;
      drawStage(s);
    });
  }
  if (stages.length) requestAnimationFrame(loop);
})();
