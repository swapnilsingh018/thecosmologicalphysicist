/* Hero Stream & Glass Live Pipeline — volumetric sweeping light stream + animated DAG */
(() => {
  'use strict';

  const TRACKS = {
    twin: {
      badge: 'thermal-twin · 3 stages / 1 gate',
      link: 'projects/thermal-digital-twin.html',
      linkText: 'Inspect Thermal Twin →',
      rootT: '96² C++17 CHT Mesh',
      rootV: '26.0 ms · < 10⁻⁸ Err',
      topT: '28-Mode POD Ensemble',
      topV: '0.052 ms · 495× FVM',
      botT: 'Mahalanobis + σ_ens',
      botV: 'MD ≤ 3.94 · 100% OOD',
      outT: 'Verified Tj,max Field',
      outV: '1.33 °C ID · 0.057% ΔE',
      runs: [
        { k: 'thermal-twin/pod-28', m: 'MD 1.42 · certified', t: '0.052 ms', gate: false },
        { k: 'thermal-twin/mcmc-60', m: '95% CI coverage 91.7%', t: '1.33 °C', gate: false },
        { k: 'thermal-twin/starved-ood', m: 'MD 6.18 -> FVM route', t: '26.0 ms', gate: true }
      ]
    },
    cryo: {
      badge: 'cryo-tpms · 156 FVM / ML',
      link: 'quantum-cfd-ml.html',
      linkText: 'Inspect Cryo-TPMS →',
      rootT: '192×64 Cryo STL + FVM',
      rootV: '160,804 Δ · 6.28× τ₉₀',
      topT: 'PyTorch PC-UFNO',
      topV: '13.3 ms · 509× FVM',
      botT: 'First-Law Trust Gate',
      botV: '0.947 AUROC · τ₉₅=1.92',
      outT: 'Enthalpy Conservation',
      outV: '3.41% vs 42.8% UNet',
      runs: [
        { k: 'cryo-tpms/pc-ufno', m: '18 K Kapitza ΔH 3.41%', t: '13.3 ms', gate: false },
        { k: 'cryo-tpms/roache-gci', m: '384×128 p_obs 2.08', t: '7.05% ΔP', gate: false },
        { k: 'cryo-tpms/unseen-wake', m: 'MD 3.12 -> NS escalate', t: '6.78 s', gate: true }
      ]
    },
    fusion: {
      badge: 'helix-fci · 4-physics MHD',
      link: 'fusion-mhd-ml.html',
      linkText: 'Inspect Fusion MHD →',
      rootT: 'Braided SiC FCI 8–12 T',
      rootV: 'Ha 1,959 · $49.2M/yr',
      topT: 'GaugeCurl-FNO Curl',
      topV: '5.66 ms · 2,486× FVM',
      botT: '9D Mahalanobis Gate',
      botV: '0.946 AUROC · 100% OOD',
      outT: 'Solenoidal Exact Field',
      outV: 'div(u)=0 · div(J)=0',
      runs: [
        { k: 'fusion-mhd/gaugecurl', m: 'div(u)=0 · div(J)=0', t: '5.66 ms', gate: false },
        { k: 'fusion-mhd/adjoint-12', m: 'drag 487 -> 84.2 kPa', t: '450.4 MPa', gate: false },
        { k: 'fusion-mhd/11.1T-ood', m: '9D flag -> C++17 elast', t: '14.1 s', gate: true }
      ]
    }
  };

  function initHeroGlass() {
    const glass = document.querySelector('[data-hero-glass]');
    if (!glass) return;

    const svg = glass.querySelector('.hg-wires');
    const wires = {
      top: glass.querySelector('[data-hg-wire="top"]'),
      bot: glass.querySelector('[data-hg-wire="bot"]'),
      outTop: glass.querySelector('[data-hg-wire="outTop"]'),
      outBot: glass.querySelector('[data-hg-wire="outBot"]'),
      gTop: glass.querySelector('[data-hg-glow="top"]'),
      gBot: glass.querySelector('[data-hg-glow="bot"]'),
      gOutTop: glass.querySelector('[data-hg-glow="outTop"]'),
      gOutBot: glass.querySelector('[data-hg-glow="outBot"]')
    };
    const rootNode = glass.querySelector('.hg-node-root');
    const topNode = glass.querySelector('.hg-node-top');
    const botNode = glass.querySelector('.hg-node-bot');
    const outNode = glass.querySelector('.hg-node-out');

    function route(a, b) {
      const box = glass.querySelector('.hg-dag-wrap').getBoundingClientRect();
      if (!box.width || !box.height) return '';
      const ar = a.getBoundingClientRect();
      const br = b.getBoundingClientRect();
      const x1 = ar.right - box.left;
      const y1 = ar.top + ar.height * 0.5 - box.top;
      const x2 = br.left - box.left;
      const y2 = br.top + br.height * 0.5 - box.top;
      const dx = Math.max(24, (x2 - x1) * 0.52);
      return `M ${x1.toFixed(1)} ${y1.toFixed(1)} C ${(x1 + dx).toFixed(1)} ${y1.toFixed(1)}, ${(x2 - dx).toFixed(1)} ${y2.toFixed(1)}, ${x2.toFixed(1)} ${y2.toFixed(1)}`;
    }

    function syncWires() {
      if (!svg || !rootNode || !topNode || !botNode || !outNode) return;
      const box = glass.querySelector('.hg-dag-wrap').getBoundingClientRect();
      svg.setAttribute('viewBox', `0 0 ${Math.max(1, box.width).toFixed(0)} ${Math.max(1, box.height).toFixed(0)}`);
      const dTop = route(rootNode, topNode);
      const dBot = route(rootNode, botNode);
      const dOutTop = route(topNode, outNode);
      const dOutBot = route(botNode, outNode);
      if (wires.top && wires.gTop) { wires.top.setAttribute('d', dTop); wires.gTop.setAttribute('d', dTop); }
      if (wires.bot && wires.gBot) { wires.bot.setAttribute('d', dBot); wires.gBot.setAttribute('d', dBot); }
      if (wires.outTop && wires.gOutTop) { wires.outTop.setAttribute('d', dOutTop); wires.gOutTop.setAttribute('d', dOutTop); }
      if (wires.outBot && wires.gOutBot) { wires.outBot.setAttribute('d', dOutBot); wires.gOutBot.setAttribute('d', dOutBot); }
    }

    function applyTrack(key) {
      const t = TRACKS[key] || TRACKS.twin;
      glass.querySelectorAll('[data-hg-track]').forEach(btn => {
        btn.setAttribute('aria-pressed', btn.dataset.hgTrack === key ? 'true' : 'false');
      });
      const setText = (sel, val) => { const el = glass.querySelector(sel); if (el) el.textContent = val; };
      setText('[data-hg-badge]', t.badge);
      setText('[data-hg-root-t]', t.rootT);
      setText('[data-hg-root-v]', t.rootV);
      setText('[data-hg-top-t]', t.topT);
      setText('[data-hg-top-v]', t.topV);
      setText('[data-hg-bot-t]', t.botT);
      setText('[data-hg-bot-v]', t.botV);
      setText('[data-hg-out-t]', t.outT);
      setText('[data-hg-out-v]', t.outV);
      const lnk = glass.querySelector('[data-hg-link]');
      if (lnk) { lnk.href = t.link; lnk.textContent = t.linkText; }

      const feed = glass.querySelector('[data-hg-runs]');
      if (feed) {
        feed.innerHTML = t.runs.map((r, i) => `
          <div class="hg-run${r.gate ? ' is-gate' : ''}${i === 0 ? ' is-active' : ''}">
            <span class="hg-run-l"><span class="hg-run-dot" aria-hidden="true"></span><span>${r.k} · ${r.m}</span></span>
            <span class="hg-run-r">${r.t}</span>
          </div>`).join('');
      }
      requestAnimationFrame(syncWires);
    }

    glass.querySelectorAll('[data-hg-track]').forEach(btn => {
      btn.addEventListener('click', () => applyTrack(btn.dataset.hgTrack));
    });

    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const beads = [
      { el: glass.querySelector('[data-hg-bead="0"]'), path: wires.top, phase: 0.0, speed: 0.28 },
      { el: glass.querySelector('[data-hg-bead="1"]'), path: wires.outTop, phase: 0.48, speed: 0.28 },
      { el: glass.querySelector('[data-hg-bead="2"]'), path: wires.bot, phase: 0.22, speed: 0.22 },
      { el: glass.querySelector('[data-hg-bead="3"]'), path: wires.outBot, phase: 0.72, speed: 0.22 }
    ];

    let activeRun = 0;
    if (!reduce) {
      setInterval(() => {
        const rows = glass.querySelectorAll('.hg-run');
        if (!rows.length) return;
        activeRun = (activeRun + 1) % rows.length;
        rows.forEach((row, idx) => row.classList.toggle('is-active', idx === activeRun));
      }, 2400);

      let lastT = performance.now();
      function tickBeads(now) {
        const dt = Math.min(0.05, (now - lastT) / 1000);
        lastT = now;
        for (const b of beads) {
          if (!b.el || !b.path || !b.path.getTotalLength) continue;
          const len = b.path.getTotalLength();
          if (!len) continue;
          b.phase = (b.phase + dt * b.speed) % 1;
          const pt = b.path.getPointAtLength(b.phase * len);
          b.el.setAttribute('cx', pt.x.toFixed(1));
          b.el.setAttribute('cy', pt.y.toFixed(1));
          b.el.style.opacity = '1';
        }
        requestAnimationFrame(tickBeads);
      }
      requestAnimationFrame(tickBeads);
    }

    applyTrack('twin');
    window.addEventListener('resize', syncWires, { passive: true });
    if ('ResizeObserver' in window) {
      new ResizeObserver(syncWires).observe(glass.querySelector('.hg-dag-wrap'));
    }
  }

  function initHeroStream() {
    const canvas = document.querySelector('[data-hero-stream]');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const sparks = Array.from({ length: 34 }, (_, i) => ({
      u: (i * 0.031) % 1,
      v: (Math.sin(i * 7.1) * 0.5 + 0.5) * 46 - 23,
      speed: 0.045 + (i % 5) * 0.012,
      r: 0.8 + (i % 3) * 0.55,
      a: 0.35 + (i % 4) * 0.14
    }));

    let w = 0, h = 0, dpr = 1;
    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      w = Math.max(1, rect.width);
      h = Math.max(1, rect.height);
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    resize();
    window.addEventListener('resize', resize, { passive: true });

    function drawFrame(t) {
      ctx.clearRect(0, 0, w, h);
      const phase = t * 0.45;

      // Wide volumetric luminous halo sweeping up behind the glass panel
      const g1 = ctx.createRadialGradient(w * 0.56, h * 0.66, 0, w * 0.56, h * 0.66, Math.max(w, h) * 0.54);
      g1.addColorStop(0, 'rgba(255, 204, 108, 0.34)');
      g1.addColorStop(0.32, 'rgba(255, 146, 62, 0.17)');
      g1.addColorStop(0.68, 'rgba(86, 204, 242, 0.06)');
      g1.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = g1;
      ctx.fillRect(0, 0, w, h);

      // Layered smooth caustic stream ribbons arcing beneath .hero-glass
      const p0x = w * 0.14, p0y = h * 0.98;
      const c1x = w * (0.48 + Math.sin(phase) * 0.03), c1y = h * (0.94 - Math.cos(phase * 0.7) * 0.02);
      const c2x = w * (0.43 + Math.cos(phase * 0.6) * 0.025), c2y = h * 0.28;
      const p1x = w * 1.04, p1y = h * 0.22;

      const ribbons = [
        { width: 138, color: 'rgba(255, 152, 54, 0.085)', off: 12 },
        { width: 68,  color: 'rgba(255, 192, 82, 0.17)',  off: 4 },
        { width: 26,  color: 'rgba(255, 228, 168, 0.38)', off: 0 },
        { width: 7.0, color: 'rgba(255, 250, 232, 0.78)', off: -3 },
        { width: 18,  color: 'rgba(52, 211, 153, 0.12)',  off: 26 }
      ];

      ctx.save();
      ctx.lineCap = 'round';
      for (const rb of ribbons) {
        ctx.beginPath();
        ctx.moveTo(p0x, p0y + rb.off);
        ctx.bezierCurveTo(c1x, c1y + rb.off, c2x, c2y + rb.off, p1x, p1y + rb.off);
        ctx.strokeStyle = rb.color;
        ctx.lineWidth = rb.width;
        ctx.stroke();
      }
      ctx.restore();

      // Gliding caustic sparks along the luminous ribbon curve
      for (const s of sparks) {
        const u = reduce ? s.u : (s.u + t * s.speed) % 1;
        const mu = 1 - u;
        const x = mu * mu * mu * p0x + 3 * mu * mu * u * c1x + 3 * mu * u * u * c2x + u * u * u * p1x;
        const y = mu * mu * mu * p0y + 3 * mu * mu * u * c1y + 3 * mu * u * u * c2y + u * u * u * p1y + s.v * (1 - u * 0.45);
        const fade = Math.sin(u * Math.PI);
        ctx.fillStyle = `rgba(255, 236, 188, ${(s.a * fade).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(x, y, s.r, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    if (reduce) {
      drawFrame(0);
    } else {
      const loop = now => { drawFrame(now * 0.001); requestAnimationFrame(loop); };
      requestAnimationFrame(loop);
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    initHeroStream();
    initHeroGlass();
  });
})();
